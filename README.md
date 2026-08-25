# Hotel Management System

A console-based Hotel Management System built in Python with a MySQL backend. Developed as part of my Class 12 (CBSE) Computer Science curriculum.

## Features

- **Room Enquiry** — Search available rooms by type (Single/Double/Suite) with live pricing
- **Room Booking** — Book a room for a customer with check-in/check-out dates; automatically updates room availability
- **Billing** — Generates a bill for a reservation by calculating total nights stayed × room price, pulling data via SQL joins across rooms and reservations tables

## Tech Stack

- **Language:** Python
- **Database:** MySQL
- **Connector:** `mysql-connector-python` (or `PyMySQL`)

## How It Works

The system uses three main functions:

1. `enquire_room()` — Queries the `rooms` table for available rooms of a given type
2. `book_room()` — Checks room availability, inserts a new reservation, and marks the room as unavailable
3. `generate_bill()` — Joins `reservations` and `rooms` tables to calculate the total bill based on length of stay

## Database Schema (Tables Used)

- `rooms` — room_number, room_type, price, available
- `reservations` — reservation_id, name, phone, room_number, check_in, check_out
- `bills` — reservation_id, total_amount

## What I Learned

- Writing parameterized SQL queries to prevent SQL injection
- Structuring a multi-table relational database (rooms, reservations, bills)
- Handling dates and calculating durations in Python
- Connecting Python applications to a MySQL database

## How to Run

1. Set up a MySQL database with the `rooms`, `reservations`, and `bills` tables
2. Install dependencies: `pip install mysql-connector-python`
3. Update database credentials in the connection setup
4. Run the script: `python hotel_management.py`

## Future Improvements

- Add a GUI (Tkinter) instead of console-based interaction
- Add room cancellation and modification features
- Add admin login/authentication
- Export bills as PDF
