#!/usr/bin/env python3
"""Render the Little Lemon ER diagram (LittleLemonDM.png) from the schema."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

TABLES = {
    "Customers": {
        "cols": [("PK", "CustomerID", "INT"),
                 ("UK", "CustomerRef", "VARCHAR(20)"),
                 ("", "FirstName", "VARCHAR(50)"),
                 ("", "LastName", "VARCHAR(50)"),
                 ("", "City", "VARCHAR(80)"),
                 ("", "Country", "VARCHAR(80)"),
                 ("", "PostalCode", "VARCHAR(32)"),
                 ("", "CountryCode", "CHAR(2)")],
        "pos": (0.5, 7.6),
    },
    "Bookings": {
        "cols": [("PK", "BookingID", "INT"),
                 ("FK", "CustomerID", "INT"),
                 ("", "TableNumber", "INT"),
                 ("", "BookingDate", "DATE"),
                 ("", "NumberOfGuests", "INT")],
        "pos": (0.5, 4.6),
    },
    "Orders": {
        "cols": [("PK", "OrderID", "INT"),
                 ("UK", "OrderRef", "VARCHAR(20)"),
                 ("FK", "CustomerID", "INT"),
                 ("", "OrderDate", "DATE"),
                 ("", "Quantity", "INT"),
                 ("", "TotalCost", "DECIMAL(10,2)"),
                 ("", "DeliveryCost", "DECIMAL(10,2)")],
        "pos": (5.6, 7.6),
    },
    "OrderDeliveryStatus": {
        "cols": [("PK", "DeliveryID", "INT"),
                 ("FK", "OrderID", "INT"),
                 ("", "DeliveryDate", "DATE"),
                 ("", "Status", "VARCHAR(20)")],
        "pos": (5.6, 4.9),
    },
    "OrderItems": {
        "cols": [("PK", "OrderItemID", "INT"),
                 ("FK", "OrderID", "INT"),
                 ("FK", "MenuItemID", "INT"),
                 ("", "Quantity", "INT"),
                 ("", "LineCost", "DECIMAL(10,2)")],
        "pos": (10.6, 7.6),
    },
    "MenuItems": {
        "cols": [("PK", "MenuItemID", "INT"),
                 ("UK", "ItemName", "VARCHAR(60)"),
                 ("", "Category", "VARCHAR(10)"),
                 ("", "Price", "DECIMAL(8,2)")],
        "pos": (10.6, 5.0),
    },
    "Staff": {
        "cols": [("PK", "StaffID", "INT"),
                 ("", "FirstName", "VARCHAR(50)"),
                 ("", "LastName", "VARCHAR(50)"),
                 ("", "Role", "VARCHAR(40)"),
                 ("", "Salary", "DECIMAL(9,2)")],
        "pos": (10.6, 2.4),
    },
}

# (parent, child, label)
RELATIONSHIPS = [
    ("Customers", "Orders", "1 : N"),
    ("Customers", "Bookings", "1 : N"),
    ("Orders", "OrderItems", "1 : N"),
    ("MenuItems", "OrderItems", "1 : N"),
    ("Orders", "OrderDeliveryStatus", "1 : 1"),
]

ROW_H = 0.32
HEADER_H = 0.45
WIDTH = 3.6


def draw_table(ax, name, spec):
    x, y = spec["pos"]
    n = len(spec["cols"])
    h = HEADER_H + n * ROW_H + 0.08
    box = FancyBboxPatch((x, y - h), WIDTH, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                         linewidth=1.4, edgecolor="#1f3a5f", facecolor="#eaf1f8", zorder=2)
    ax.add_patch(box)
    ax.add_patch(plt.Rectangle((x, y - HEADER_H), WIDTH, HEADER_H - 0.02,
                              facecolor="#1f3a5f", edgecolor="none", zorder=3))
    ax.text(x + 0.12, y - 0.30, name, fontsize=10.5, fontweight="bold",
            color="white", zorder=4)
    for i, (key, col, typ) in enumerate(spec["cols"]):
        cy = y - HEADER_H - 0.06 - i * ROW_H - 0.20
        key_color = {"PK": "#b8860b", "FK": "#1f7a4d", "UK": "#6a4fa3"}.get(key, "#888")
        if key:
            ax.text(x + 0.10, cy, key, fontsize=6.5, fontweight="bold",
                    color=key_color, zorder=4)
        weight = "bold" if key == "PK" else "normal"
        ax.text(x + 0.38, cy, col, fontsize=7.6, fontweight=weight, zorder=4)
        ax.text(x + WIDTH - 0.10, cy, typ, fontsize=6.6, color="#555",
                ha="right", zorder=4)
    return (x, y - h, WIDTH, h)


def edge_point(rect, target):
    x, y, w, h = rect
    tx, ty = target
    cx, cy = x + w / 2, y + h / 2
    if abs(tx - cx) > abs(ty - cy):
        return (x + w, cy) if tx > cx else (x, cy)
    return (cx, y + h) if ty > cy else (cx, y)


def main():
    fig, ax = plt.subplots(figsize=(17, 11), dpi=120)
    ax.set_xlim(0, 14.9)
    ax.set_ylim(0, 11)
    ax.axis("off")
    ax.set_title("Little Lemon Booking System - ER Diagram (LittleLemonDM)",
                 fontsize=16, fontweight="bold", pad=16)

    rects = {}
    for name, spec in TABLES.items():
        rects[name] = draw_table(ax, name, spec)

    for parent, child, label in RELATIONSHIPS:
        px, py = TABLES[parent]["pos"]
        cx, cy = TABLES[child]["pos"]
        p_center = (px + WIDTH / 2, py - 1.2)
        c_center = (cx + WIDTH / 2, cy - 1.2)
        p1 = edge_point(rects[parent], c_center)
        p2 = edge_point(rects[child], p_center)
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="-", color="#1f3a5f", lw=1.6,
                                    connectionstyle="arc3,rad=0.0"))
        ax.plot(mx, my, "o", color="#1f3a5f", ms=4)
        ax.text(mx, my + 0.18, label, fontsize=8, ha="center",
                color="#1f3a5f", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))

    ax.text(0.5, 0.35,
            "PK = primary key    FK = foreign key    UK = unique key\n"
            "LittleLemonDB - normalized to 3NF (1NF atomic values, 2NF full-key "
            "dependencies, 3NF no transitive dependencies)",
            fontsize=8.5, color="#555")

    fig.savefig("diagrams/LittleLemonDM.png", bbox_inches="tight",
                facecolor="white")
    print("saved diagrams/LittleLemonDM.png")


if __name__ == "__main__":
    main()
