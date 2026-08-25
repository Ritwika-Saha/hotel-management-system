import mysql.connector
from datetime import datetime

# Connection with MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="your_password_here",
    database="hotel_management"
)

cur = conn.cursor()


# Enquiry
def enquire_room():
    room_type = input("Enter room type (Single/Double/Suite): ")

    cur.execute(
        "SELECT room_number, price FROM rooms WHERE room_type=%s AND available=1",
        (room_type,)
    )

    rooms = cur.fetchall()

    print("\nAvailable rooms:")

    for room in rooms:
        print("Room", room["room_number"], "- ₹", room["price"], "per night")


# Booking
def book_room():
    name = input("Enter customer name: ")
    phone = input("Enter customer phone number: ")
    room_number = int(input("Enter room number to book: "))
    check_in = input("Enter check-in date (YYYY-MM-DD): ")
    check_out = input("Enter check-out date (YYYY-MM-DD): ")

    cur.execute(
        "SELECT * FROM rooms WHERE room_number=%s AND available=1",
        (room_number,)
    )

    room = cur.fetchone()

    if room:
        cur.execute(
            """INSERT INTO reservations
            (name, phone, room_number, check_in, check_out)
            VALUES (%s, %s, %s, %s, %s)""",
            (name, phone, room_number, check_in, check_out)
        )

        reservation_id = cur.lastrowid

        cur.execute(
            "UPDATE rooms SET available=0 WHERE room_number=%s",
            (room_number,)
        )

        conn.commit()

        print("\nReservation successful! Reservation ID:", reservation_id)

    else:
        print("\nRoom is not available.")


# Billing
def generate_bill():
    reservation_id = int(input("Enter reservation ID for billing: "))

    cur.execute(
        """SELECT r.name, r.phone, r.room_number,
        r.check_in, r.check_out, rm.price
        FROM reservations r, rooms rm
        WHERE r.room_number = rm.room_number
        AND r.reservation_id = %s""",
        (reservation_id,)
    )

    res = cur.fetchone()

    if res:
        check_in = datetime.strptime(str(res["check_in"]), "%Y-%m-%d")
        check_out = datetime.strptime(str(res["check_out"]), "%Y-%m-%d")

        nights = (check_out - check_in).days
        total = res["price"] * nights

        cur.execute(
            "INSERT INTO bills (reservation_id, total_amount) VALUES (%s, %s)",
            (reservation_id, total)
        )

        conn.commit()

        print("\n=== BILL ===")
        print("Customer:", res["name"], "(", res["phone"], ")")
        print("Room:", res["room_number"], "@ ₹", res["price"], "per night")
        print("Nights:", nights)
        print("Total: ₹", total)
        print("================")

    else:
        print("Reservation not found.")


# Menu System
def main_menu():
    while True:
        print("\n--- Hotel Management Menu ---")
        print("1. Enquiry")
        print("2. Booking")
        print("3. Billing")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            enquire_room()

        elif choice == "2":
            book_room()

        elif choice == "3":
            generate_bill()

        elif choice == "4":
            break

        else:
            print("Invalid choice. Try again.")


# Run Program
main_menu()

cur.close()
conn.close()
