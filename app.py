from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import mysql.connector

import config
import requests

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


def appointment_json(row):
    def stamp(v):
        return v.strftime("%Y-%m-%d %H:%M") if v else None
    return {
        "appointment_id": row["appointment_id"],
        "patient_id": row["patient_id"],
        "doctor_id": row["doctor_id"],
        "slot_id": row["slot_id"],
        "reason": row["reason"],
        "status": row["status"],
        "created_at": stamp(row["created_at"]),
        "updated_at": stamp(row["updated_at"]),
    }


def valid_id(value):
    return type(value) is int and value > 0


def call(method, url, body=None):
    try:
        return requests.request(method, url, json=body, timeout=config.REQUEST_TIMEOUT)
    except requests.RequestException:
        app.logger.warning("call failed: %s %s", method, url)
        return None


def reply_json(resp):
    try:
        return resp.json()
    except ValueError:
        return None


def undo_booking(appointment_id, slot_id):
    call("PUT", f"{config.DOCTOR_URL}/api/slots/{slot_id}/release")
    if appointment_id is not None:
        call("PUT", f"{config.BILLING_URL}/api/billing/invoices/{appointment_id}/cancel")
        try:
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("UPDATE appointments SET status='CANCELLED' WHERE appointment_id=%s",
                            (appointment_id,))
                conn.commit()
            finally:
                conn.close()
        except mysql.connector.Error:
            app.logger.exception("could not mark appointment %s as CANCELLED", appointment_id)


@app.post("/api/appointments/book")
def book_appointment():
    data = json_body()
    patient_id = data.get("patient_id")
    doctor_id = data.get("doctor_id")
    slot_id = data.get("slot_id")
    reason = data.get("reason")

    if not valid_id(patient_id) or not valid_id(doctor_id) or not valid_id(slot_id):
        return err("VALIDATION_ERROR",
                   "patient_id, doctor_id and slot_id must be positive integers", 400)
    if not isinstance(reason, str) or not reason.strip() or len(reason.strip()) > 255:
        return err("VALIDATION_ERROR", "reason is required (1 to 255 characters)", 400)
    reason = reason.strip()

    resp = call("GET", f"{config.PATIENT_URL}/api/patients/{patient_id}")
    if resp is None:
        return err("SERVICE_UNAVAILABLE", "Patient Service is unavailable", 503)
    if resp.status_code == 404:
        return err("NOT_FOUND", f"Patient {patient_id} not found", 404)
    if resp.status_code != 200:
        return err("SERVICE_UNAVAILABLE", "Patient Service returned an error", 503)

    resp = call("GET", f"{config.DOCTOR_URL}/api/slots/{slot_id}")
    if resp is None:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service is unavailable", 503)
    if resp.status_code == 404:
        return err("NOT_FOUND", f"Slot {slot_id} not found", 404)
    if resp.status_code != 200:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service returned an error", 503)
    slot = reply_json(resp) or {}
    if slot.get("doctor_id") != doctor_id:
        return err("VALIDATION_ERROR", f"Slot {slot_id} does not belong to doctor {doctor_id}", 400)

    resp = call("GET", f"{config.DOCTOR_URL}/api/doctors/{doctor_id}")
    if resp is None:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service is unavailable", 503)
    if resp.status_code == 404:
        return err("NOT_FOUND", f"Doctor {doctor_id} not found", 404)
    if resp.status_code != 200:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service returned an error", 503)
    doctor = reply_json(resp) or {}

    resp = call("PUT", f"{config.DOCTOR_URL}/api/slots/{slot_id}/reserve")
    if resp is None:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service is unavailable", 503)
    if resp.status_code == 409:
        return err("SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked", 409)
    if resp.status_code == 404:
        return err("NOT_FOUND", f"Slot {slot_id} not found", 404)
    if resp.status_code != 200:
        return err("SERVICE_UNAVAILABLE", "Doctor & Schedule Service returned an error", 503)

    appointment_id = None
    try:
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO appointments (patient_id, doctor_id, slot_id, reason, status) "
                "VALUES (%s, %s, %s, %s, 'CONFIRMED')",
                (patient_id, doctor_id, slot_id, reason))
            conn.commit()
            appointment_id = cur.lastrowid
        finally:
            conn.close()
    except mysql.connector.Error:
        app.logger.exception("could not save appointment")
        undo_booking(None, slot_id)
        return err("SERVICE_UNAVAILABLE", "Could not save the appointment; the slot was released", 503)

    resp = call("POST", f"{config.BILLING_URL}/api/billing/invoices",
                {"appointment_id": appointment_id, "patient_id": patient_id, "doctor_id": doctor_id})
    invoice = reply_json(resp) if resp is not None and resp.status_code == 201 else None
    if not isinstance(invoice, dict) or "total" not in invoice:
        undo_booking(appointment_id, slot_id)
        return err("SERVICE_UNAVAILABLE",
                   "Billing could not create the invoice; the booking was undone", 503)

    resp = call("POST", f"{config.NOTIFICATION_URL}/api/notifications/send",
                {"appointment_id": appointment_id, "type": "CONFIRMED"})
    notification = "SENT" if resp is not None and resp.status_code == 201 else "FAILED"

    return jsonify({
        "appointment_id": appointment_id,
        "status": "CONFIRMED",
        "doctor": {"doctor_id": doctor.get("doctor_id"), "name": doctor.get("name"),
                   "room": doctor.get("room")},
        "slot": {"slot_id": slot.get("slot_id"), "slot_date": slot.get("slot_date"),
                 "start_time": slot.get("start_time")},
        "invoice": {"total": invoice["total"], "insurance_covered": invoice["insurance_covered"],
                    "booking_fee": invoice["booking_fee"]},
        "notification": notification,
    }), 201


@app.get("/api/appointments/<int:appointment_id>")
def get_appointment(appointment_id):
    row = query_one("SELECT * FROM appointments WHERE appointment_id=%s", (appointment_id,))
    if row is None:
        return err("NOT_FOUND", f"Appointment {appointment_id} not found", 404)
    return jsonify(appointment_json(row))


@app.get("/api/appointments")
def list_appointments():
    patient_id = request.args.get("patient_id", type=int)
    if patient_id is None or patient_id <= 0:
        return err("VALIDATION_ERROR", "patient_id is required (positive integer)", 400)
    rows = query_all("SELECT * FROM appointments WHERE patient_id=%s "
                     "ORDER BY created_at DESC, appointment_id DESC", (patient_id,))
    return jsonify([appointment_json(r) for r in rows])


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
