# MediBook-25: Clinic Appointment System

IS434 Service-Oriented Architecture project, team number T = 25.

Database access uses mysql-connector-python with SQL written by hand (not the Lab 08 SQLAlchemy approach).

## Github Repo
https://github.com/DimaKhaled/medibook-25

## Team

| Student | ID | Owns (Phase 2) | Owns (Phase 3) |
|---|---|---|---|
| Sandy Emad | 20230170 | Billing Service: quote, invoices, price calculation (`billing/`) | Patient Service: profile + appointments, `GET /api/patients/{id}/appointments` (`patient/`) |
| Dima Khaled | 20230134 | Appointment Service: book flow, compensation, GET endpoints (`appointment/`) | Appointment Service: cancel and complete flows with compensation, section 6.2 and 6.3 (`appointment/`) |
| Rawan Rushdy | 20230140 | Confirmation and error pages (`BookServlet`, `confirmation.jsp`, `error.jsp`) | Appointment Service: F1 list by doctor and date, F2 reschedule (`appointment/`) |
| Youssef Ahmed | 20230479 | Notification Service: send EMAIL + SMS, notification log (`notification/`) | Notification Service: messages for CANCELLED, COMPLETED, RESCHEDULED (`notification/`) |
| Karin Zaki | 20230290 | Booking page with price breakdown (`QuoteServlet`, `book.jsp`, `style.css`) | All Phase 3 pages: `my-appointments.jsp`, `reschedule.jsp`, `doctor.jsp`, `error.jsp` and their servlets |
| Youana Joseph | 20230520 | Postman collection (`postman/medibook-25.postman_collection.json`) | Postman Phase 3 + failure tests, README |

## Requirements

- MySQL 8
- Python 3.8 or newer
- Java JDK 17 or newer, Maven
- Apache Tomcat 10.x

## How to run

### 1. Database

Run the two SQL files as the MySQL root user, schema first:

```
mysql -u root -p < database/schema.sql
mysql -u root -p < database/sample_data.sql
```

In PowerShell use:

```
Get-Content database\schema.sql | mysql -u root -p
Get-Content database\sample_data.sql | mysql -u root -p
```

To start again from an empty database, first run `DROP DATABASE IF EXISTS clinic_system;`.

### 2. Python services

Create a virtual environment in the project folder and install the packages once
(all five services use the same `requirements.txt`):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r services/doctor/requirements.txt
```

On macOS / Linux activate it with `source .venv/bin/activate`.

Start each service in its own terminal, with the virtual environment activated:

```
cd services/doctor
python app.py
```

Do the same for `patient`, `billing`, `appointment` and `notification`.

| Service | Port | Owns tables |
|---|---|---|
| Appointment | 5001 | `appointments` |
| Doctor & Schedule | 5002 | `doctors`, `slots` |
| Billing | 5003 | `insurance_plans`, `invoices` |
| Patient | 5004 | `patients` |
| Notification | 5005 | `notification_log` |

Every service answers `GET /health`. A service only runs SQL on its own tables and gets
other data through the other services' REST APIs (`requests`, `timeout=3`).

### 3. Web app

```
cd webapp
mvn clean package
```

Copy `webapp/target/medibook.war` into Tomcat's `webapps` folder, start Tomcat and open
http://localhost:8080/medibook/

### 4. Postman

Import `postman/medibook-25.postman_collection.json` into Postman and run the folders from
top to bottom on a fresh database (`schema.sql` + `sample_data.sql`): 120 requests, 195 checks.
The last folder, "Failure tests - stop a service first", needs one service stopped before each
request (the request description says which one). Start the service again afterwards.

## Team parameters (T = 25)

Booking fee 45 EGP (never covered by insurance), loyalty threshold 4 completed visits,
loyalty discount 10%, clinic name MediBook-25. They live in each service's `config.py`
and in the web app's `config.properties` (`team.number=25`).


## Demo checklist

1. Register three patients (no insurance, BASIC, GOLD), log in, book a slot: the price matches the team parameters.
2. My appointments: Reschedule to another time of the same doctor, then Cancel. The cancelled slot can be booked again.
3. Doctor dashboard: pick the doctor and the date, press "Mark completed". The patient's completed visits go up by 1.
4. Stop one service (Ctrl+C) and use the pages: they show a clean "temporarily unavailable" message, and the rest keeps working.
