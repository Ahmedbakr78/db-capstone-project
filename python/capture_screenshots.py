#!/usr/bin/env python3
"""Capture real mysql client output and render it to PNG screenshots."""
import os
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

MYSQL_BIN = os.environ.get("MYSQL_BIN_DIR", "/tmp/opencode/mdb/bin")
SOCKET = os.environ.get("DB_SOCKET", "/tmp/opencode/mysql.sock")
LIBS = os.environ.get("MYSQL_LIBS", "/tmp/opencode/mdb/lib/compat")
OUT = os.path.join(os.path.dirname(__file__), "..", "screenshots")
os.makedirs(OUT, exist_ok=True)

SHOTS = {
    "01_show_databases": "SHOW DATABASES;",
    "02_show_tables": "USE LittleLemonDB;\nSHOW TABLES;",
    "03_describe_bookings": "USE LittleLemonDB;\nDESCRIBE Bookings;",
    "04_describe_orders": "USE LittleLemonDB;\nDESCRIBE Orders;",
    "05_get_max_quantity": "USE LittleLemonDB;\nCALL GetMaxQuantity();",
    "06_check_booking": "USE LittleLemonDB;\nCALL CheckBooking('2022-11-12', 3);\nCALL CheckBooking('2027-02-01', 3);",
    "07_manage_booking": "USE LittleLemonDB;\nCALL ManageBooking(5, '2022-10-10');\nCALL ManageBooking(5, '2027-03-01');",
    "08_add_update_cancel": (
        "USE LittleLemonDB;\n"
        "CALL AddBooking(9, 5, '2027-02-14', 4);\n"
        "CALL UpdateBooking(9, '2027-02-15');\n"
        "CALL CancelBooking(9);"
    ),
    "09_valid_booking_txn": (
        "USE LittleLemonDB;\n"
        "CALL AddValidBooking('2022-10-10', 5);\n"
        "CALL AddValidBooking('2027-03-05', 5);"
    ),
    "10_table_counts": (
        "USE LittleLemonDB;\n"
        "SELECT 'Customers' AS tbl, COUNT(*) AS rows_ FROM Customers\n"
        "UNION ALL SELECT 'Orders', COUNT(*) FROM Orders\n"
        "UNION ALL SELECT 'OrderItems', COUNT(*) FROM OrderItems\n"
        "UNION ALL SELECT 'OrderDeliveryStatus', COUNT(*) FROM OrderDeliveryStatus\n"
        "UNION ALL SELECT 'MenuItems', COUNT(*) FROM MenuItems\n"
        "UNION ALL SELECT 'Bookings', COUNT(*) FROM Bookings\n"
        "UNION ALL SELECT 'Staff', COUNT(*) FROM Staff;"
    ),
}


def run_sql(sql):
    env = dict(os.environ)
    env["LD_LIBRARY_PATH"] = LIBS
    cmd = [os.path.join(MYSQL_BIN, "mariadb"), "--no-defaults", "-uroot",
           f"--socket={SOCKET}", "-t"]
    p = subprocess.run(cmd, input=sql, capture_output=True, text=True, env=env)
    return (p.stdout + p.stderr).strip()


def render(name, title, sql, output):
    lines = output.splitlines() or ["(no output)"]
    height = max(2.5, 0.38 * (len(lines) + 3))
    fig, ax = plt.subplots(figsize=(11, height))
    ax.axis("off")
    fig.patch.set_facecolor("#1e1e1e")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                              facecolor="#1e1e1e", zorder=0))
    ax.text(0.01, 0.98, f"$ {title}", transform=ax.transAxes,
            fontsize=10, fontweight="bold", color="#7ec699",
            va="top", family="monospace")
    ax.text(0.01, 0.90, "\n".join(lines), transform=ax.transAxes,
            fontsize=8.2, color="#e8e8e8", va="top", family="monospace")
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=130,
                bbox_inches="tight", facecolor="#1e1e1e")
    plt.close(fig)


def main():
    for name, sql in SHOTS.items():
        out = run_sql(sql)
        with open(os.path.join(OUT, name + ".txt"), "w") as f:
            f.write(out + "\n")
        title = sql.splitlines()[-1] if len(sql.splitlines()) == 1 else name.replace("_", " ")
        render(name, title, sql, out)
        print("saved", name)


if __name__ == "__main__":
    main()
