from datetime import datetime

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException
import mysql.connector

import config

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


def fmt_time(t):
    return (datetime.min + t).strftime("%H:%M")


def doctor_json(r):
    return {"doctor_id": r["doctor_id"], "name": r["name"], "specialty": r["specialty"],
            "consultation_fee": round(float(r["consultation_fee"]), 2), "room": r["room"]}


def slot_json(r):
    return {"slot_id": r["slot_id"], "doctor_id": r["doctor_id"],
            "slot_date": r["slot_date"].isoformat(), "start_time": fmt_time(r["start_time"]),
            "status": r["status"]}


def find_doctor(doctor_id):
    return query_one("SELECT * FROM doctors WHERE doctor_id=%s", (doctor_id,))


@app.get("/api/doctors")
def list_doctors():
    specialty = (request.args.get("specialty") or "").strip()
    if specialty:
        rows = query_all("SELECT * FROM doctors WHERE specialty=%s ORDER BY doctor_id", (specialty,))
    else:
        rows = query_all("SELECT * FROM doctors ORDER BY doctor_id")
    return jsonify([doctor_json(r) for r in rows])


@app.get("/api/doctors/<int:doctor_id>")
def get_doctor(doctor_id):
    row = find_doctor(doctor_id)
    if row is None:
        return err("NOT_FOUND", f"Doctor {doctor_id} not found", 404)
    return jsonify(doctor_json(row))


@app.get("/api/doctors/<int:doctor_id>/slots")
def doctor_slots(doctor_id):
    date = request.args.get("date")
    if date:
        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return err("VALIDATION_ERROR", "date must be YYYY-MM-DD", 400)
    if find_doctor(doctor_id) is None:
        return err("NOT_FOUND", f"Doctor {doctor_id} not found", 404)
    sql = "SELECT * FROM slots WHERE doctor_id=%s AND status='AVAILABLE'"
    params = [doctor_id]
    if date:
        sql += " AND slot_date=%s"
        params.append(date)
    sql += " ORDER BY slot_date, start_time"
    return jsonify([slot_json(r) for r in query_all(sql, tuple(params))])


@app.get("/api/slots/<int:slot_id>")
def get_slot(slot_id):
    row = query_one("SELECT * FROM slots WHERE slot_id=%s", (slot_id,))
    if row is None:
        return err("NOT_FOUND", f"Slot {slot_id} not found", 404)
    return jsonify(slot_json(row))


def change_slot_status(slot_id, new_status, required_status, conflict_code, conflict_msg):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("UPDATE slots SET status=%s WHERE slot_id=%s AND status=%s",
                    (new_status, slot_id, required_status))
        changed = cur.rowcount
        conn.commit()
        if changed == 0:
            cur.execute("SELECT slot_id FROM slots WHERE slot_id=%s", (slot_id,))
            if cur.fetchone() is None:
                return err("NOT_FOUND", f"Slot {slot_id} not found", 404)
            return err(conflict_code, conflict_msg, 409)
        cur.execute("SELECT * FROM slots WHERE slot_id=%s", (slot_id,))
        return jsonify(slot_json(cur.fetchone()))
    finally:
        conn.close()


@app.put("/api/slots/<int:slot_id>/reserve")
def reserve_slot(slot_id):
    return change_slot_status(slot_id, "BOOKED", "AVAILABLE",
                              "SLOT_NOT_AVAILABLE", f"Slot {slot_id} is already booked")


@app.put("/api/slots/<int:slot_id>/release")
def release_slot(slot_id):
    return change_slot_status(slot_id, "AVAILABLE", "BOOKED",
                              "INVALID_STATUS", f"Slot {slot_id} is not booked")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
