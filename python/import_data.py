#!/usr/bin/env python3
"""Import LittleLemon_data.xlsx into the LittleLemonDB MySQL database.

Usage:
    export DB_SOCKET=/path/to/mysql.sock   # optional (local socket)
    export DB_HOST=127.0.0.1 DB_PORT=3306 DB_USER=root DB_PASSWORD=... DB_NAME=LittleLemonDB
    python3 import_data.py LittleLemon_data.xlsx
"""
import os
import sys

import mysql.connector
import openpyxl


def connect():
    kwargs = dict(
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "LittleLemonDB"),
        charset="utf8mb4",
        collation="utf8mb4_general_ci",
        autocommit=False,
    )
    if os.environ.get("DB_SOCKET"):
        kwargs["unix_socket"] = os.environ["DB_SOCKET"]
    else:
        kwargs["host"] = os.environ.get("DB_HOST", "127.0.0.1")
        kwargs["port"] = int(os.environ.get("DB_PORT", "3306"))
    return mysql.connector.connect(**kwargs)


def split_name(full):
    parts = (full or "").strip().split(" ", 1)
    if len(parts) == 2:
        return parts[0], parts[1]
    return parts[0] if parts else "", ""


def main(xlsx_path):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws = wb["Orders"]
    rows = [r for r in ws.iter_rows(min_row=2, values_only=True) if r[1]]

    # First occurrence of each order id = the order header
    orders = {}
    for r in rows:
        if r[1] not in orders:
            orders[r[1]] = r

    cnx = connect()
    cur = cnx.cursor()

    # --- Customers -------------------------------------------------
    cust_map = {}
    seen = set()
    for r in rows:
        ref = r[4]
        if not ref or ref in seen:
            continue
        seen.add(ref)
        first, last = split_name(r[5])
        cur.execute(
            "INSERT INTO Customers (CustomerRef, FirstName, LastName, City, Country, PostalCode, CountryCode)"
            " VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (ref, first, last, r[6], r[7], str(r[8]) if r[8] is not None else None, r[9]),
        )
        cust_map[ref] = cur.lastrowid
    print(f"Inserted {len(cust_map)} customers")

    # --- Menu items catalog ----------------------------------------
    menu_cols = [(15, "Course"), (16, "Cuisine"), (17, "Starter"),
                 (18, "Dessert"), (19, "Drink"), (20, "Side")]
    item_map = {}
    for ci, category in menu_cols:
        for r in rows:
            name = r[ci]
            if not name or (name, category) in item_map:
                continue
            cur.execute("INSERT INTO MenuItems (ItemName, Category) VALUES (%s, %s)",
                        (name, category))
            item_map[(name, category)] = cur.lastrowid
    print(f"Inserted {len(item_map)} menu items")

    # --- Orders + items + delivery status ---------------------------
    for ref, r in orders.items():
        cust_id = cust_map[r[4]]
        order_date = r[2].date() if r[2] else None
        delivery_date = r[3].date() if r[3] else None
        quantity = int(r[12] or 1)
        sales = float(r[11] or 0)
        delivery_cost = float(r[14] or 0)
        total = round(sales + delivery_cost, 2)
        cur.execute(
            "INSERT INTO Orders (OrderRef, CustomerID, OrderDate, Quantity, TotalCost, DeliveryCost)"
            " VALUES (%s,%s,%s,%s,%s,%s)",
            (ref, cust_id, order_date, quantity, total, delivery_cost),
        )
        order_id = cur.lastrowid
        course_id = item_map.get((r[15], "Course"))
        if course_id:
            cur.execute(
                "INSERT INTO OrderItems (OrderID, MenuItemID, Quantity, LineCost) VALUES (%s,%s,%s,%s)",
                (order_id, course_id, quantity, round(float(r[10] or 0), 2)),
            )
        status = "Delivered" if delivery_date else "Pending"
        cur.execute(
            "INSERT INTO OrderDeliveryStatus (OrderID, DeliveryDate, Status) VALUES (%s,%s,%s)",
            (order_id, delivery_date, status),
        )
    cnx.commit()
    print(f"Inserted {len(orders)} orders with items and delivery status")

    cur.execute("SELECT COUNT(*) FROM Customers"); print("Customers:", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM Orders"); print("Orders:", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM OrderItems"); print("OrderItems:", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM OrderDeliveryStatus"); print("Delivery rows:", cur.fetchone()[0])
    cur.execute("SELECT COUNT(*) FROM MenuItems"); print("MenuItems:", cur.fetchone()[0])
    cur.close()
    cnx.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "LittleLemon_data.xlsx")
