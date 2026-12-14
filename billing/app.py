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


@app.get("/api/billing/plans/<plan_code>")
def get_plan(plan_code):
    row = query_one("SELECT * FROM insurance_plans WHERE plan_code=%s", (plan_code.upper(),))
    if row is None:
        return err("NOT_FOUND", f"Insurance plan {plan_code} not found", 404)
    return jsonify({"plan_code": row["plan_code"], "plan_name": row["plan_name"],
                    "coverage_percent": round(float(row["coverage_percent"]), 2),
                    "max_coverage": round(float(row["max_coverage"]), 2)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=False)
