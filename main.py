import sqlite3
import os
from datetime import datetime
from tabulate import tabulate

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper

class TrainBookingSystem:
    def __init__(self):
        self.db_file = "train_bookings.db"
        self.setup_database()

    def setup_database(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()

        # Create trains table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trains (
                train_id INTEGER PRIMARY KEY,
                train_name TEXT,
                source TEXT,
                destination TEXT,
                departure_time TEXT,
                total_seats INTEGER,
                available_seats INTEGER
            )
        ''')

        # Create bookings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id INTEGER PRIMARY KEY,
                train_id INTEGER,
                passenger_name TEXT,
                seats INTEGER,
                booking_date TEXT,
                FOREIGN KEY (train_id) REFERENCES trains (train_id)
            )
        ''')

        # Insert sample train data if table is empty
        cursor.execute("SELECT COUNT(*) FROM trains")
        if cursor.fetchone()[0] == 0:
            sample_trains = [
                (1, "Express 101", "New York", "Boston", "10:00 AM", 100, 100),
                (2, "Rapid 202", "Boston", "Washington", "02:30 PM", 150, 150),
                (3, "Super Fast 303", "Washington", "Chicago", "08:45 AM", 200, 200)
            ]
            cursor.executemany("INSERT INTO trains VALUES (?,?,?,?,?,?,?)", sample_trains)

        conn.commit()
        conn.close()

    def display_menu(self):
        menu = """
        Train Ticket Booking System
        -------------------------
        1. View Available Trains
        2. Book Tickets
        3. Cancel Booking
        4. View Booking History
        5. Exit
        """
        print(menu)

    def view_trains(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM trains")
        trains = cursor.fetchall()
        conn.close()

        headers = ["Train ID", "Name", "Source", "Destination", "Departure", "Total Seats", "Available"]
        print("\nAvailable Trains:")
        print(tabulate(trains, headers=headers, tablefmt="grid"))

    def book_ticket(self):
        self.view_trains()
        try:
            train_id = int(input("\nEnter Train ID: "))
            passenger_name = input("Enter Passenger Name: ")
            num_seats = int(input("Enter Number of Seats: "))

            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()

            # Check train existence and available seats
            cursor.execute("SELECT available_seats FROM trains WHERE train_id = ?", (train_id,))
            result = cursor.fetchone()
            
            if not result:
                print("\nInvalid Train ID!")
                return
            
            available_seats = result[0]
            if available_seats < num_seats:
                print("\nNot enough seats available!")
                return

            # Update available seats
            cursor.execute("UPDATE trains SET available_seats = available_seats - ? WHERE train_id = ?",
                         (num_seats, train_id))

            # Create booking
            booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cursor.execute("""
                INSERT INTO bookings (train_id, passenger_name, seats, booking_date)
                VALUES (?, ?, ?, ?)
            """, (train_id, passenger_name, num_seats, booking_date))

            conn.commit()
            print(f"\nBooking successful! Booking ID: {cursor.lastrowid}")
            conn.close()

        except ValueError:
            print("\nPlease enter valid numbers for Train ID and seats!")

    def cancel_booking(self):
        try:
            booking_id = int(input("\nEnter Booking ID to cancel: "))
            
            conn = sqlite3.connect(self.db_file)
            cursor = conn.cursor()

            # Get booking details
            cursor.execute("SELECT train_id, seats FROM bookings WHERE booking_id = ?", (booking_id,))
            booking = cursor.fetchone()

            if not booking:
                print("\nInvalid Booking ID!")
                return

            train_id, seats = booking

            # Update available seats
            cursor.execute("UPDATE trains SET available_seats = available_seats + ? WHERE train_id = ?",
                         (seats, train_id))

            # Delete booking
            cursor.execute("DELETE FROM bookings WHERE booking_id = ?", (booking_id,))

            conn.commit()
            print("\nBooking cancelled successfully!")
            conn.close()

        except ValueError:
            print("\nPlease enter a valid Booking ID!")

    def view_bookings(self):
        conn = sqlite3.connect(self.db_file)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT b.booking_id, t.train_name, b.passenger_name, b.seats, b.booking_date
            FROM bookings b
            JOIN trains t ON b.train_id = t.train_id
        """)
        bookings = cursor.fetchall()
        conn.close()

        if not bookings:
            print("\nNo bookings found!")
            return

        headers = ["Booking ID", "Train Name", "Passenger", "Seats", "Booking Date"]
        print("\nBooking History:")
        print(tabulate(bookings, headers=headers, tablefmt="grid"))

    def run(self):
        while True:
            self.display_menu()
            choice = input("Enter your choice (1-5): ")

            if choice == '1':
                self.view_trains()
            elif choice == '2':
                self.book_ticket()
            elif choice == '3':
                self.cancel_booking()
            elif choice == '4':
                self.view_bookings()
            elif choice == '5':
                print("\nThank you for using Train Ticket Booking System!")
                break
            else:
                print("\nInvalid choice! Please try again.")

            input("\nPress Enter to continue...")

if __name__ == "__main__":
    booking_system = TrainBookingSystem()
    booking_system.run()
