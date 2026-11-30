# MediBook-25: Clinic Appointment System

IS434 Service-Oriented Architecture project, team number T = 25.

Database access uses mysql-connector-python with SQL written by hand (not the Lab 08 SQLAlchemy approach).

## Github Repo
https://github.com/DimaKhaled/medibook-25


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

### 2. Python services

Create a virtual environment in the project folder and install the packages once:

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

### 3. Web app

```
cd webapp
mvn clean package
```

Copy `webapp/target/medibook.war` into Tomcat's `webapps` folder, start Tomcat and open
http://localhost:8080/medibook/

### 4. Postman

Import `postman/medibook-25.postman_collection.json` into Postman and run the collection.
For the last request (error 503), stop the Billing service first.
