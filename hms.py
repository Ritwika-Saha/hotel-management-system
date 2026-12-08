import os
from datetime import datetime, date

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-in-production")

GST_RATE = 0.12  # 12% GST on room charges


# ---------- Database helpers ----------
def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "hotel_management"),
    )


def query(sql, params=(), one=False, commit=False):
    conn = get_db()
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, params)
        if commit:
            conn.commit()
            return cur.lastrowid
        rows = cur.fetchall()
        if one:
            return rows[0] if rows else None
        return rows
    finally:
        cur.close()
        conn.close()


SCHEMA = [
    """CREATE TABLE IF NOT EXISTS rooms (
        room_number INT PRIMARY KEY,
        room_type VARCHAR(20) NOT NULL,
        price INT NOT NULL,
        available TINYINT(1) NOT NULL DEFAULT 1
    )""",
    """CREATE TABLE IF NOT EXISTS reservations (
        reservation_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        phone VARCHAR(15) NOT NULL,
        room_number INT NOT NULL,
        check_in DATE NOT NULL,
        check_out DATE NOT NULL,
        status VARCHAR(20) NOT NULL DEFAULT 'Booked',
        FOREIGN KEY (room_number) REFERENCES rooms(room_number)
    )""",
    """CREATE TABLE IF NOT EXISTS bills (
        bill_id INT AUTO_INCREMENT PRIMARY KEY,
        reservation_id INT NOT NULL UNIQUE,
        subtotal INT NOT NULL,
        gst INT NOT NULL,
        total_amount INT NOT NULL,
        FOREIGN KEY (reservation_id) REFERENCES reservations(reservation_id)
            ON DELETE CASCADE
    )""",
]

SEED_ROOMS = [
    (101, "Single", 1500), (102, "Single", 1500), (103, "Single", 1600),
    (201, "Double", 2500), (202, "Double", 2500), (203, "Double", 2700),
    (301, "Suite", 5000), (302, "Suite", 5500),
]


def init_db():
    """Create tables and sample rooms on first run, so no manual SQL is needed."""
    conn = get_db()
    cur = conn.cursor()
    for stmt in SCHEMA:
        cur.execute(stmt)
    cur.execute("SELECT COUNT(*) FROM rooms")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO rooms (room_number, room_type, price) VALUES (%s, %s, %s)",
            SEED_ROOMS,
        )
    conn.commit()
    cur.close()
    conn.close()


try:
    init_db()
except Exception as e:  # app still starts so you can read the error in logs
    print("Database setup failed:", e)


# ---------- Pages ----------
@app.route("/")
def dashboard():
    stats = query(
        """SELECT COUNT(*) AS total, COALESCE(SUM(available), 0) AS free
           FROM rooms""", one=True)
    active = query(
        "SELECT COUNT(*) AS n FROM reservations WHERE status='Booked'", one=True)
    revenue = query("SELECT COALESCE(SUM(total_amount), 0) AS r FROM bills", one=True)
    return render_template(
        "index.html", stats=stats, active=active["n"], revenue=revenue["r"])


@app.route("/rooms")
def rooms():
    room_type = request.args.get("type", "All")
    if room_type in ("Single", "Double", "Suite"):
        data = query(
            "SELECT * FROM rooms WHERE room_type=%s ORDER BY room_number",
            (room_type,))
    else:
        room_type = "All"
        data = query("SELECT * FROM rooms ORDER BY room_number")
    return render_template("rooms.html", rooms=data, selected=room_type)


@app.route("/book", methods=["GET", "POST"])
def book():
    free_rooms = query(
        "SELECT * FROM rooms WHERE available=1 ORDER BY room_number")
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        room_number = request.form.get("room_number", "")
        try:
            check_in = datetime.strptime(request.form["check_in"], "%Y-%m-%d").date()
            check_out = datetime.strptime(request.form["check_out"], "%Y-%m-%d").date()
            room_number = int(room_number)
        except (ValueError, KeyError):
            flash("Please fill in all fields with valid values.", "error")
            return render_template("book.html", rooms=free_rooms, today=date.today())

        if not name or not phone.isdigit() or len(phone) < 10:
            flash("Enter a name and a phone number with at least 10 digits.", "error")
        elif check_out <= check_in:
            flash("Check-out date must be after the check-in date.", "error")
        else:
            conn = get_db()
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute(
                    "SELECT * FROM rooms WHERE room_number=%s AND available=1 FOR UPDATE",
                    (room_number,))
                if not cur.fetchone():
                    flash("That room is no longer available.", "error")
                else:
                    cur.execute(
                        """INSERT INTO reservations
                           (name, phone, room_number, check_in, check_out)
                           VALUES (%s, %s, %s, %s, %s)""",
                        (name, phone, room_number, check_in, check_out))
                    rid = cur.lastrowid
                    cur.execute(
                        "UPDATE rooms SET available=0 WHERE room_number=%s",
                        (room_number,))
                    conn.commit()
                    flash(f"Room {room_number} booked. Reservation ID: {rid}", "ok")
                    return redirect(url_for("reservations"))
            except mysql.connector.Error as e:
                conn.rollback()
                flash(f"Database error: {e}", "error")
            finally:
                cur.close()
                conn.close()
        free_rooms = query(
            "SELECT * FROM rooms WHERE available=1 ORDER BY room_number")
    return render_template("book.html", rooms=free_rooms, today=date.today())


@app.route("/reservations")
def reservations():
    q = request.args.get("q", "").strip()
    sql = """SELECT r.*, rm.room_type, rm.price
             FROM reservations r JOIN rooms rm ON r.room_number = rm.room_number"""
    params = ()
    if q:
        sql += " WHERE r.name LIKE %s OR r.phone LIKE %s"
        params = (f"%{q}%", f"%{q}%")
    sql += " ORDER BY r.reservation_id DESC"
    return render_template("reservations.html", items=query(sql, params), q=q)


@app.route("/bill/<int:rid>")
def bill(rid):
    res = query(
        """SELECT r.*, rm.room_type, rm.price
           FROM reservations r JOIN rooms rm ON r.room_number = rm.room_number
           WHERE r.reservation_id=%s""", (rid,), one=True)
    if not res:
        flash("Reservation not found.", "error")
        return redirect(url_for("reservations"))

    nights = (res["check_out"] - res["check_in"]).days
    subtotal = res["price"] * nights
    gst = round(subtotal * GST_RATE)
    total = subtotal + gst

    if res["status"] != "Cancelled":
        query(
            """INSERT IGNORE INTO bills (reservation_id, subtotal, gst, total_amount)
               VALUES (%s, %s, %s, %s)""", (rid, subtotal, gst, total), commit=True)
    return render_template(
        "bill.html", r=res, nights=nights, subtotal=subtotal,
        gst=gst, total=total, rate=int(GST_RATE * 100))


@app.route("/checkout/<int:rid>", methods=["POST"])
def checkout(rid):
    res = query("SELECT * FROM reservations WHERE reservation_id=%s", (rid,), one=True)
    if res and res["status"] == "Booked":
        query("UPDATE reservations SET status='Checked out' WHERE reservation_id=%s",
              (rid,), commit=True)
        query("UPDATE rooms SET available=1 WHERE room_number=%s",
              (res["room_number"],), commit=True)
        flash(f"Room {res['room_number']} checked out and is available again.", "ok")
    return redirect(url_for("reservations"))


@app.route("/cancel/<int:rid>", methods=["POST"])
def cancel(rid):
    res = query("SELECT * FROM reservations WHERE reservation_id=%s", (rid,), one=True)
    if res and res["status"] == "Booked":
        query("UPDATE reservations SET status='Cancelled' WHERE reservation_id=%s",
              (rid,), commit=True)
        query("UPDATE rooms SET available=1 WHERE room_number=%s",
              (res["room_number"],), commit=True)
        flash(f"Reservation {rid} cancelled.", "ok")
    return redirect(url_for("reservations"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)), debug=False)
