#!/usr/bin/env python3
"""Little Lemon booking/order client.

Connects to LittleLemonDB and exposes the stored procedures as
menu-driven operations. Connection settings come from environment
variables:

    DB_SOCKET   path to a unix socket (optional)
    DB_HOST     default 127.0.0.1
    DB_PORT     default 3306
    DB_USER     default root
    DB_PASSWORD default (empty)
    DB_NAME     default LittleLemonDB
"""
import os
import sys

import mysql.connector


def get_connection():
    kwargs = dict(
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "LittleLemonDB"),
        charset="utf8mb4",
        collation="utf8mb4_general_ci",
    )
    if os.environ.get("DB_SOCKET"):
        kwargs["unix_socket"] = os.environ["DB_SOCKET"]
    else:
        kwargs["host"] = os.environ.get("DB_HOST", "127.0.0.1")
        kwargs["port"] = int(os.environ.get("DB_PORT", "3306"))
    return mysql.connector.connect(**kwargs)


def show(cursor):
    for row in cursor:
        if cursor.column_names:
            print(" | ".join(str(v) for v in row))
        else:
            print(row)
    print()


MENU = """
=============================================
  Little Lemon Database Client
=============================================
  1. Show the maximum ordered quantity
  2. Check a table booking
  3. Manage a booking request
  4. Add a booking
  5. Update a booking date
  6. Cancel a booking
  7. Cancel an order
  0. Exit
=============================================
"""


def main():
    cnx = get_connection()
    cur = cnx.cursor()
    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            break
        if choice == "1":
            cur.callproc("GetMaxQuantity")
            for result in cur.stored_results():
                print("Max quantity in order:", result.fetchone()[0])
        elif choice == "2":
            date = input("Booking date (YYYY-MM-DD): ").strip()
            table = int(input("Table number: ").strip())
            cur.callproc("CheckBooking", [date, table])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        elif choice == "3":
            table = int(input("Table number: ").strip())
            date = input("Booking date (YYYY-MM-DD): ").strip()
            cur.callproc("ManageBooking", [table, date])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        elif choice == "4":
            booking_id = int(input("Booking id: ").strip())
            customer_id = int(input("Customer id: ").strip())
            date = input("Booking date (YYYY-MM-DD): ").strip()
            table = int(input("Table number: ").strip())
            cur.callproc("AddBooking", [booking_id, customer_id, date, table])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        elif choice == "5":
            booking_id = int(input("Booking id: ").strip())
            date = input("New booking date (YYYY-MM-DD): ").strip()
            cur.callproc("UpdateBooking", [booking_id, date])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        elif choice == "6":
            booking_id = int(input("Booking id: ").strip())
            cur.callproc("CancelBooking", [booking_id])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        elif choice == "7":
            order_id = int(input("Order id: ").strip())
            cur.callproc("CancelOrder", [order_id])
            for result in cur.stored_results():
                print(result.fetchone()[0])
        else:
            print("Unknown option")
            continue
        cnx.commit()
    cur.close()
    cnx.close()
    print("Goodbye!")


if __name__ == "__main__":
    sys.exit(main())
