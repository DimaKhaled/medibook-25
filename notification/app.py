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


@app.post("/api/notifications/send")
def send_notification():

    data = json_body()
    appointment_id = data.get("appointment_id")
    notification_type = data.get("type")

    if type(appointment_id) is not int or appointment_id <= 0:
        return err("VALIDATION_ERROR",
                   "Valid appointment_id is required", 400)

    if notification_type not in (
            "CONFIRMED", "CANCELLED", "COMPLETED", "RESCHEDULED"):
        return err("VALIDATION_ERROR",
                   "Invalid notification type", 400)

    try:
        appointment_response = requests.get(
            f"{config.APPOINTMENT_URL}/api/appointments/{appointment_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if appointment_response.status_code == 404:
            return err("NOT_FOUND", "Appointment not found", 404)

        if appointment_response.status_code != 200:
            return err("SERVICE_UNAVAILABLE",
                       "Appointment Service is unavailable", 503)

        appointment = appointment_response.json()
        patient_id = appointment["patient_id"]
        doctor_id = appointment["doctor_id"]
        slot_id = appointment["slot_id"]

        patient_response = requests.get(
            f"{config.PATIENT_URL}/api/patients/{patient_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if patient_response.status_code == 404:
            return err("NOT_FOUND", "Patient not found", 404)

        if patient_response.status_code != 200:
            return err("SERVICE_UNAVAILABLE",
                       "Patient Service is unavailable", 503)

        patient = patient_response.json()
        patient_name = patient["name"]
        patient_email = patient["email"]
        patient_phone = patient["phone"]

        doctor_response = requests.get(
            f"{config.DOCTOR_URL}/api/doctors/{doctor_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if doctor_response.status_code == 404:
            return err("NOT_FOUND", "Doctor not found", 404)

        if doctor_response.status_code != 200:
            return err("SERVICE_UNAVAILABLE",
                       "Doctor Service is unavailable", 503)

        doctor = doctor_response.json()
        doctor_name = doctor["name"]
        room = doctor["room"]

        slot_response = requests.get(
            f"{config.DOCTOR_URL}/api/slots/{slot_id}",
            timeout=config.REQUEST_TIMEOUT
        )

        if slot_response.status_code == 404:
            return err("NOT_FOUND", "Slot not found", 404)

        if slot_response.status_code != 200:
            return err("SERVICE_UNAVAILABLE",
                       "Could not retrieve slot details", 503)

        slot = slot_response.json()
        slot_date = slot["slot_date"]
        slot_time = slot["start_time"]

        amount_due = None

        if notification_type == "CONFIRMED":
            invoice_response = requests.get(
                f"{config.BILLING_URL}/api/billing/invoices/{appointment_id}",
                timeout=config.REQUEST_TIMEOUT
            )

            if invoice_response.status_code == 404:
                return err("NOT_FOUND", "Invoice not found", 404)

            if invoice_response.status_code != 200:
                return err("SERVICE_UNAVAILABLE",
                           "Could not retrieve invoice", 503)

            invoice = invoice_response.json()
            amount_due = f"{float(invoice['total']):.2f}"

        clinic_name = config.CLINIC_NAME
        date_text = str(slot_date)
        time_text = str(slot_time)[:5]

        status_text = notification_type.lower()

        email_subject = (
            f"[{clinic_name}] Appointment #{appointment_id} {status_text}"
        )
        if amount_due is not None:
            email_body = (
                f"Dear {patient_name}, your appointment with "
                f"{doctor_name} is on {date_text} at "
                f"{time_text}, room {room}. "
                f"Amount due: {amount_due} EGP."
            )
        else:
            email_body = (
                f"Dear {patient_name}, your appointment with "
                f"{doctor_name} is on {date_text} at "
                f"{time_text}, room {room}."
            )

        sms_message = (
            f"{clinic_name}: Appt #{appointment_id} "
            f"{status_text} {date_text} {time_text}"
        )

        if amount_due is not None:
            sms_message += f". Pay {amount_due} EGP."

        print(f"\nEMAIL TO: {patient_email}")
        print(f"Subject: {email_subject}")
        print(f"Body: {email_body}")

        print(f"\nSMS TO: {patient_phone} | {sms_message}")

        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO notification_log
                (appointment_id, patient_id, channel, type, message)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (appointment_id, patient_id, "EMAIL",
                 notification_type, email_body)
            )
            cur.execute(
                """
                INSERT INTO notification_log
                (appointment_id, patient_id, channel, type, message)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (appointment_id, patient_id, "SMS",
                 notification_type, sms_message)
            )

            conn.commit()
            return jsonify({"logged": 2}), 201

        except mysql.connector.Error:
            conn.rollback()
            app.logger.exception("Could not save notifications")
            return err("SERVICE_UNAVAILABLE",
                       "Could not save notifications", 503)

        finally:
            conn.close()

    except requests.exceptions.RequestException:
        app.logger.exception("Another service is unavailable")
        return err("SERVICE_UNAVAILABLE",
                   "Could not communicate with another service", 503)


@app.get("/api/notifications")
def get_notifications():

    patient_id = request.args.get("patient_id", type=int)

    if patient_id is None or patient_id <= 0:
        return err("VALIDATION_ERROR",
                   "Valid patient_id is required", 400)

    notifications = query_all(
        """
        SELECT *
        FROM notification_log
        WHERE patient_id = %s
        ORDER BY sent_at DESC, notification_id DESC
        """,
        (patient_id,)
    )

    for n in notifications:
        n["sent_at"] = n["sent_at"].strftime("%Y-%m-%d %H:%M") if n["sent_at"] else None

    return jsonify(notifications), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
