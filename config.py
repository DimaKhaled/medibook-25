T = 25
CLINIC_NAME = f"MediBook-{T}"
BOOKING_FEE = 20 + T
LOYALTY_THRESHOLD = 3 + (T % 3)
LOYALTY_DISCOUNT_PERCENT = 10

SERVICE_NAME = "appointment"
PORT = 5001

DB = {
    "host": "localhost",
    "port": 3306,
    "user": "clinic_user",
    "password": "Clinic@2026",
    "database": "clinic_system",
}

APPOINTMENT_URL = "http://127.0.0.1:5001"
DOCTOR_URL = "http://127.0.0.1:5002"
BILLING_URL = "http://127.0.0.1:5003"
PATIENT_URL = "http://127.0.0.1:5004"
NOTIFICATION_URL = "http://127.0.0.1:5005"

REQUEST_TIMEOUT = 3
