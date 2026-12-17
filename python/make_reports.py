#!/usr/bin/env python3
"""Generate data reports (worksheets + dashboard) from LittleLemonDB.

Queries run against the live database; charts are written to reports/.
Also exports the underlying result sets as CSV for Tableau.
"""
import csv
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mysql.connector

OUT = os.path.join(os.path.dirname(__file__), "..", "reports")
os.makedirs(OUT, exist_ok=True)

QUERIES = {
    "orders_by_country": """
        SELECT c.Country, COUNT(*) AS orders
        FROM Orders o JOIN Customers c ON c.CustomerID = o.CustomerID
        GROUP BY c.Country ORDER BY orders DESC LIMIT 10""",
    "revenue_by_month": """
        SELECT DATE_FORMAT(OrderDate, '%Y-%m') AS month, ROUND(SUM(TotalCost), 2) AS revenue
        FROM Orders GROUP BY month ORDER BY month""",
    "top_courses": """
        SELECT m.ItemName, SUM(oi.Quantity) AS units
        FROM OrderItems oi JOIN MenuItems m ON m.MenuItemID = oi.MenuItemID
        WHERE m.Category = 'Course'
        GROUP BY m.ItemName ORDER BY units DESC""",
    "delivery_status": """
        SELECT Status, COUNT(*) AS cnt FROM OrderDeliveryStatus GROUP BY Status""",
    "avg_order_value": """
        SELECT ROUND(AVG(TotalCost), 2) AS avg_value, COUNT(*) AS orders FROM Orders""",
    "bookings_by_table": """
        SELECT TableNumber, COUNT(*) AS bookings FROM Bookings
        GROUP BY TableNumber ORDER BY TableNumber""",
}


def connect():
    kwargs = dict(user=os.environ.get("DB_USER", "root"),
                  password=os.environ.get("DB_PASSWORD", ""),
                  database=os.environ.get("DB_NAME", "LittleLemonDB"),
                  charset="utf8mb4", collation="utf8mb4_general_ci")
    if os.environ.get("DB_SOCKET"):
        kwargs["unix_socket"] = os.environ["DB_SOCKET"]
    else:
        kwargs["host"] = os.environ.get("DB_HOST", "127.0.0.1")
        kwargs["port"] = int(os.environ.get("DB_PORT", "3306"))
    return mysql.connector.connect(**kwargs)


def run(cnx, sql):
    cur = cnx.cursor()
    cur.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    cur.close()
    return cols, rows


def export_csv(name, cols, rows):
    with open(os.path.join(OUT, name + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


def bar(name, title, cols, rows, rotation=0, figsize=(8, 4.5), color="#2a9d8f"):
    labels = [str(r[0]) for r in rows]
    values = [float(r[1]) for r in rows]
    fig, ax = plt.subplots(figsize=figsize)
    ax.bar(labels, values, color=color)
    ax.set_title(title, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="x", rotation=rotation)
    for i, v in enumerate(values):
        ax.text(i, v, f"{v:,.0f}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=130)
    plt.close(fig)


def line(name, title, cols, rows):
    labels = [str(r[0]) for r in rows]
    values = [float(r[1]) for r in rows]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(labels, values, color="#e76f51", linewidth=2)
    ax.fill_between(labels, values, alpha=0.15, color="#e76f51")
    ax.set_title(title, fontweight="bold")
    ax.spines[["top", "right"]].set_visible(False)
    step = max(1, len(labels) // 12)
    ax.set_xticks(range(0, len(labels), step))
    ax.set_xticklabels(labels[::step], rotation=45, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=130)
    plt.close(fig)


def pie(name, title, cols, rows):
    labels = [str(r[0]) for r in rows]
    values = [float(r[1]) for r in rows]
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90,
           colors=["#2a9d8f", "#e9c46a", "#e76f51", "#264653"])
    ax.set_title(title, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=130)
    plt.close(fig)


def dashboard(cnx):
    """Combine four result sets into a single 2x2 dashboard."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Little Lemon Sales Dashboard", fontsize=16, fontweight="bold")

    _, rows = run(cnx, QUERIES["orders_by_country"])
    ax = axes[0][0]
    ax.barh([str(r[0]) for r in rows][::-1], [float(r[1]) for r in rows][::-1], color="#2a9d8f")
    ax.set_title("Orders by country (top 10)")
    ax.spines[["top", "right"]].set_visible(False)

    _, rows = run(cnx, QUERIES["revenue_by_month"])
    ax = axes[0][1]
    vals = [float(r[1]) for r in rows]
    ax.plot(range(len(vals)), vals, color="#e76f51", linewidth=1.8)
    ax.set_title("Monthly revenue")
    ax.spines[["top", "right"]].set_visible(False)

    _, rows = run(cnx, QUERIES["top_courses"])
    ax = axes[1][0]
    ax.bar([str(r[0]) for r in rows], [float(r[1]) for r in rows], color="#e9c46a")
    ax.set_title("Top courses by units sold")
    ax.tick_params(axis="x", rotation=30)
    ax.spines[["top", "right"]].set_visible(False)

    _, rows = run(cnx, QUERIES["delivery_status"])
    ax = axes[1][1]
    ax.pie([float(r[1]) for r in rows], labels=[str(r[0]) for r in rows],
           autopct="%1.1f%%", colors=["#2a9d8f", "#e9c46a"])
    ax.set_title("Delivery status")

    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "dashboard.png"), dpi=130)
    plt.close(fig)
    print("saved dashboard.png")


def main():
    cnx = connect()
    results = {name: run(cnx, sql) for name, sql in QUERIES.items()}

    for name, (cols, rows) in results.items():
        export_csv(name, cols, rows)

    bar("orders_by_country", "Orders by country (top 10)", *results["orders_by_country"])
    line("revenue_by_month", "Monthly revenue", *results["revenue_by_month"])
    bar("top_courses", "Top courses by units sold", *results["top_courses"],
        rotation=30, color="#e9c46a")
    pie("delivery_status", "Delivery status", *results["delivery_status"])
    bar("bookings_by_table", "Bookings per table", *results["bookings_by_table"],
        color="#264653")

    cols, rows = results["avg_order_value"]
    print(f"Average order value: {rows[0][0]} across {rows[0][1]} orders")
    dashboard(cnx)
    cnx.close()


if __name__ == "__main__":
    main()
