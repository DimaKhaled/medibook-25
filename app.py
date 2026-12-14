from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import mysql.connector

import config
import requests
from decimal import Decimal, ROUND_HALF_UP

app = Flask(__name__)
app.json.sort_keys = False


def err(code, message, status):
    return jsonify({"error": {"code": code, "message": message}}), status


def get_conn():
    return mysql.connector.connect(**config.DB)


def query_all(sql, params=()):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        conn.close()


def query_one(sql, params=()):
    rows = query_all(sql, params)
    return rows[0] if rows else None


def json_body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@app.get("/health")
def health():
    return jsonify({"service": config.SERVICE_NAME, "status": "UP"})


ERROR_CODES = {400: "VALIDATION_ERROR", 404: "NOT_FOUND", 405: "METHOD_NOT_ALLOWED"}


@app.errorhandler(Exception)
def handle_any_error(e):
    if isinstance(e, HTTPException):
        code = ERROR_CODES.get(e.code, "HTTP_ERROR")
        msg = "Resource not found" if e.code == 404 else e.description
        return err(code, msg, e.code)
    if isinstance(e, mysql.connector.Error):
        app.logger.exception("database error")
        return err("SERVICE_UNAVAILABLE", "The database is unavailable", 503)
    app.logger.exception("unexpected error")
    return err("INTERNAL_ERROR", "Unexpected server error", 500)


@app.get("/api/billing/plans/<plan_code>")
def get_plan(plan_code):
    row = query_one("SELECT * FROM insurance_plans WHERE plan_code=%s", (plan_code.upper(),))
    if row is None:
        return err("NOT_FOUND", f"Insurance plan {plan_code} not found", 404)
    return jsonify({"plan_code": row["plan_code"], "plan_name": row["plan_name"],
                    "coverage_percent": round(float(row["coverage_percent"]), 2),
                    "max_coverage": round(float(row["max_coverage"]), 2)})



def money(value):
    """Round a Decimal to 2 decimals (EGP)."""
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def num(value):
    """Money as a JSON number rounded to 2 decimals (ground rule 2)."""
    return float(money(Decimal(str(value))))


def invoice_json(row):
    created = row["created_at"]
    return {
        "invoice_id": row["invoice_id"],
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "consultation_fee": num(row["consultation_fee"]),
        "loyalty_discount": num(row["loyalty_discount"]),
        "insurance_covered": num(row["insurance_covered"]),
        "booking_fee": num(row["booking_fee"]),
        "total": num(row["total"]),
        "status": row["status"],
        "created_at": created.strftime("%Y-%m-%d %H:%M") if created else None,
    }


def call_service(label, url):
    """GET another service. Returns (json, None) or (None, error_response)."""
    try:
        resp = requests.get(url, timeout=config.REQUEST_TIMEOUT)
    except requests.RequestException:
        return None, err("SERVICE_UNAVAILABLE", f"{label} service is unavailable", 503)
    if resp.status_code == 404:
        return None, err("NOT_FOUND", f"{label} not found", 404)
    if resp.status_code != 200:
        return None, err("SERVICE_UNAVAILABLE", f"{label} service returned an error", 503)
    try:
        return resp.json(), None
    except ValueError:
        return None, err("SERVICE_UNAVAILABLE", f"{label} service returned an invalid reply", 503)


def get_quote_data(patient_id, doctor_id):
    """Section 5.3 calculation. Returns (dict of Decimals, None) or (None, error)."""
    doctor, error = call_service("Doctor", f"{config.DOCTOR_URL}/api/doctors/{doctor_id}")
    if error:
        return None, error

    patient, error = call_service("Patient", f"{config.PATIENT_URL}/api/patients/{patient_id}")
    if error:
        return None, error

    fee = Decimal(str(doctor["consultation_fee"]))
    completed_visits = int(patient["completed_visits"])
    plan_code = patient["insurance_plan_code"]

    # 2. loyalty discount
    if completed_visits >= config.LOYALTY_THRESHOLD:
        loyalty_discount = fee * Decimal(config.LOYALTY_DISCOUNT_PERCENT) / Decimal("100")
    else:
        loyalty_discount = Decimal("0")

    # 3. after discount
    after_discount = fee - loyalty_discount

    # 4. insurance (own table), capped by max_coverage
    insurance_covered = Decimal("0")
    if plan_code:
        plan = query_one("SELECT * FROM insurance_plans WHERE plan_code=%s", (plan_code,))
        if plan is None:
            return None, err("NOT_FOUND", "Insurance plan not found", 404)
        insurance_covered = after_discount * Decimal(str(plan["coverage_percent"])) / Decimal("100")
        insurance_covered = min(insurance_covered, Decimal(str(plan["max_coverage"])))

    # 5. booking fee (never covered by insurance), 6. total
    booking_fee = Decimal(config.BOOKING_FEE)
    total = after_discount - insurance_covered + booking_fee

    return {
        "patient_id": patient_id,
        "doctor_id": doctor_id,
        "consultation_fee": money(fee),
        "loyalty_discount": money(loyalty_discount),
        "insurance_plan": plan_code,
        "insurance_covered": money(insurance_covered),
        "booking_fee": money(booking_fee),
        "total": money(total),
    }, None


def valid_id(value):
    return type(value) is int and value > 0


@app.post("/api/billing/quote")
def create_quote():
    data = json_body()
    patient_id = data.get("patient_id")
    doctor_id = data.get("doctor_id")

    if not valid_id(patient_id) or not valid_id(doctor_id):
        return err("VALIDATION_ERROR", "Valid patient_id and doctor_id are required", 400)

    quote, error = get_quote_data(patient_id, doctor_id)
    if error:
        return error

    # Saves nothing. Money goes out as JSON numbers.
    for key in ("consultation_fee", "loyalty_discount", "insurance_covered", "booking_fee", "total"):
        quote[key] = num(quote[key])
    return jsonify(quote), 200


@app.post("/api/billing/invoices")
def create_invoice():
    data = json_body()
    appointment_id = data.get("appointment_id")
    patient_id = data.get("patient_id")
    doctor_id = data.get("doctor_id")

    if not valid_id(appointment_id) or not valid_id(patient_id) or not valid_id(doctor_id):
        return err("VALIDATION_ERROR",
                   "Valid appointment_id, patient_id and doctor_id are required", 400)

    quote, error = get_quote_data(patient_id, doctor_id)
    if error:
        return error

    if query_one("SELECT invoice_id FROM invoices WHERE appointment_id=%s", (appointment_id,)):
        return err("INVOICE_EXISTS", "This appointment already has an invoice", 409)

    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "INSERT INTO invoices (appointment_id, patient_id, consultation_fee, "
                "loyalty_discount, insurance_covered, booking_fee, total) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (appointment_id, patient_id, quote["consultation_fee"],
                 quote["loyalty_discount"], quote["insurance_covered"],
                 quote["booking_fee"], quote["total"]))
        except mysql.connector.IntegrityError as e:
            if e.errno == 1062:   # two requests created the same invoice at once
                return err("INVOICE_EXISTS", "This appointment already has an invoice", 409)
            raise
        conn.commit()
        cur.execute("SELECT * FROM invoices WHERE invoice_id=%s", (cur.lastrowid,))
        return jsonify(invoice_json(cur.fetchone())), 201
    finally:
        conn.close()


@app.get("/api/billing/invoices/<int:appointment_id>")
def get_invoice(appointment_id):
    row = query_one("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
    if row is None:
        return err("NOT_FOUND", f"No invoice for appointment {appointment_id}", 404)
    return jsonify(invoice_json(row))


@app.put("/api/billing/invoices/<int:appointment_id>/cancel")
def cancel_invoice(appointment_id):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
        row = cur.fetchone()
        if row is None:
            return err("NOT_FOUND", f"No invoice for appointment {appointment_id}", 404)
        if row["status"] != "ISSUED":
            return err("INVALID_STATUS", "Invoice is already cancelled", 409)
        cur.execute("UPDATE invoices SET status='CANCELLED' WHERE appointment_id=%s AND status='ISSUED'",
                    (appointment_id,))
        changed = cur.rowcount
        conn.commit()
        if changed == 0:
            return err("INVALID_STATUS", "Invoice is already cancelled", 409)
        cur.execute("SELECT * FROM invoices WHERE appointment_id=%s", (appointment_id,))
        return jsonify(invoice_json(cur.fetchone()))
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
