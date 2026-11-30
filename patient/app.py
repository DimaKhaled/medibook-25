import re
from urllib.parse import quote

import requests
from werkzeug.security import check_password_hash, generate_password_hash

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


def patient_json(r):
    return {"patient_id": r["patient_id"], "name": r["name"], "email": r["email"],
            "phone": r["phone"], "insurance_plan_code": r["insurance_plan_code"],
            "completed_visits": r["completed_visits"]}


@app.post("/api/patients/register")
def register():
    d = json_body()
    name = str(d.get("name") or "").strip()
    email = str(d.get("email") or "").strip().lower()
    phone = str(d.get("phone") or "").strip()
    password = d.get("password")
    plan = str(d.get("insurance_plan_code") or "").strip().upper() or None

    if not name:
        return err("VALIDATION_ERROR", "name must not be empty", 400)
    if "@" not in email:
        return err("VALIDATION_ERROR", "email must contain @", 400)
    if not re.fullmatch(r"01[0-9]{9}", phone):
        return err("VALIDATION_ERROR", "phone must be 11 digits starting with 01", 400)
    if not isinstance(password, str) or len(password) < 6:
        return err("VALIDATION_ERROR", "password must be at least 6 characters", 400)

    if plan:
        try:
            r = requests.get(f"{config.BILLING_URL}/api/billing/plans/{quote(plan)}",
                             timeout=config.REQUEST_TIMEOUT)
        except requests.RequestException:
            return err("SERVICE_UNAVAILABLE", "Billing service is unavailable", 503)
        if r.status_code == 404:
            return err("VALIDATION_ERROR", f"Unknown insurance plan {plan}", 400)
        if r.status_code != 200:
            return err("SERVICE_UNAVAILABLE", "Billing service returned an error", 503)

    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "INSERT INTO patients (name, email, phone, password_hash, insurance_plan_code) "
                "VALUES (%s, %s, %s, %s, %s)",
                (name, email, phone, generate_password_hash(password), plan))
        except mysql.connector.IntegrityError as e:
            if e.errno == 1062:
                return err("EMAIL_EXISTS", f"Email {email} is already registered", 409)
            raise
        conn.commit()
        cur.execute("SELECT * FROM patients WHERE patient_id=%s", (cur.lastrowid,))
        return jsonify(patient_json(cur.fetchone())), 201
    finally:
        conn.close()


@app.post("/api/patients/login")
def login():
    d = json_body()
    email = str(d.get("email") or "").strip().lower()
    password = d.get("password")
    if not email or not isinstance(password, str) or not password:
        return err("VALIDATION_ERROR", "email and password are required", 400)
    row = query_one("SELECT * FROM patients WHERE email=%s", (email,))
    if row is None or not check_password_hash(row["password_hash"], password):
        return err("INVALID_CREDENTIALS", "Wrong email or password", 401)
    return jsonify({"patient_id": row["patient_id"], "name": row["name"]})


@app.get("/api/patients/<int:patient_id>")
def get_patient(patient_id):
    row = query_one("SELECT * FROM patients WHERE patient_id=%s", (patient_id,))
    if row is None:
        return err("NOT_FOUND", f"Patient {patient_id} not found", 404)
    return jsonify(patient_json(row))


@app.put("/api/patients/<int:patient_id>/visits")
def add_visit(patient_id):
    conn = get_conn()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("UPDATE patients SET completed_visits = completed_visits + 1 "
                    "WHERE patient_id=%s", (patient_id,))
        updated = cur.rowcount
        conn.commit()
        if updated == 0:
            return err("NOT_FOUND", f"Patient {patient_id} not found", 404)
        cur.execute("SELECT * FROM patients WHERE patient_id=%s", (patient_id,))
        return jsonify(patient_json(cur.fetchone()))
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
