-- Optional: the app creates these tables automatically on first run.
-- Use this file if you prefer to set up the database manually.
CREATE DATABASE IF NOT EXISTS hotel_management;
USE hotel_management;

CREATE TABLE IF NOT EXISTS rooms (
  room_number INT PRIMARY KEY,
  room_type VARCHAR(20) NOT NULL,
  price INT NOT NULL,
  available TINYINT(1) NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS reservations (
  reservation_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  phone VARCHAR(15) NOT NULL,
  room_number INT NOT NULL,
  check_in DATE NOT NULL,
  check_out DATE NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'Booked',
  FOREIGN KEY (room_number) REFERENCES rooms(room_number)
);

CREATE TABLE IF NOT EXISTS bills (
  bill_id INT AUTO_INCREMENT PRIMARY KEY,
  reservation_id INT NOT NULL UNIQUE,
  subtotal INT NOT NULL,
  gst INT NOT NULL,
  total_amount INT NOT NULL,
  FOREIGN KEY (reservation_id) REFERENCES reservations(reservation_id) ON DELETE CASCADE
);

INSERT INTO rooms (room_number, room_type, price) VALUES
(101,'Single',1500),(102,'Single',1500),(103,'Single',1600),
(201,'Double',2500),(202,'Double',2500),(203,'Double',2700),
(301,'Suite',5000),(302,'Suite',5500);
