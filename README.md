# Hotel Management System

A web app for a hotel front desk: check room availability, book guests, track reservations, check out, and print bills with 12% GST.

**Tech stack:** Python, Flask, MySQL, HTML/CSS, deployed with Docker.

## Features
- Dashboard: free rooms, active bookings, total billed
- Room list with filter by type (Single, Double, Suite)
- Booking form with date and phone validation
- Reservation list with search by name or phone
- Check out and cancel (the room becomes available again)
- Bill with subtotal, GST and total, ready to print

## Run locally
1. Install Python 3.10+ and MySQL, then create an empty database:
   ```sql
   CREATE DATABASE hotel_management;
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set your database details (Windows PowerShell: use `$env:DB_PASSWORD="..."`):
   ```bash
   export DB_HOST=localhost DB_USER=root DB_PASSWORD=yourpassword DB_NAME=hotel_management
   ```
4. Start the app and open http://localhost:8080
   ```bash
   python app.py
   ```
Tables and sample rooms are created automatically on first run (see also `database.sql`).

## Environment variables
| Name | Purpose | Default |
|---|---|---|
| DB_HOST | MySQL host | localhost |
| DB_PORT | MySQL port | 3306 |
| DB_USER | MySQL user | root |
| DB_PASSWORD | MySQL password | (empty) |
| DB_NAME | Database name | hotel_management |
| SECRET_KEY | Flask session key | dev value |

## Deploy on Google Cloud Run
```bash
gcloud run deploy hotel-management --source . --region asia-south1 --allow-unauthenticated \
  --set-env-vars DB_HOST=...,DB_PORT=...,DB_USER=...,DB_PASSWORD=...,DB_NAME=...
```

## Deploy on Render
Build command `pip install -r requirements.txt`, start command `gunicorn app:app`, plus the environment variables above. Note: free instances sleep when idle, so the first load can take up to a minute.

## Original version
The first version of this project was a terminal app (Python + MySQL). This version turns it into a web app.
