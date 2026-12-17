# Little Lemon Database - Meta Database Engineer Capstone

A relational database system for the Little Lemon restaurant built with MySQL.
It stores bookings, orders, order delivery status, the menu, customer details
and staff information, and exposes a set of stored procedures used by a Python
client.

## Project structure

```
db-capstone-project/
├── sql/
│   ├── LittleLemonDB.sql      -- schema, tables, FKs, stored procedures
│   └── seed_bookings.sql      -- sample bookings (run after the data import)
├── python/
│   ├── import_data.py         -- imports LittleLemon_data.xlsx into the database
│   ├── littlelemon_client.py  -- menu-driven Python client for the procedures
│   ├── make_er_diagram.py     -- renders diagrams/LittleLemonDM.png
│   ├── make_reports.py       -- SQL-driven data reports for Tableau/analysis
│   └── capture_screenshots.py-- captures real command output as PNG screenshots
├── diagrams/
│   └── LittleLemonDM.png      -- ER diagram (data model)
├── reports/                   -- worksheet + dashboard PNGs and CSV exports
├── screenshots/               -- PNG captures of real command output
└── LittleLemon_data.xlsx      -- course-provided sample data
```

## Data model (3NF)

![ER diagram](diagrams/LittleLemonDM.png)

| Table | Purpose | Key |
|-------|---------|-----|
| `Customers` | Customer names and contact details | `CustomerID` PK |
| `Staff` | Staff role and salary | `StaffID` PK |
| `MenuItems` | Menu catalog (cuisine, courses, starters, desserts, drinks, sides) | `MenuItemID` PK |
| `Orders` | One row per order (date, quantity, total cost) | `OrderID` PK, `CustomerID` FK |
| `OrderItems` | Menu items contained in each order | `OrderItemID` PK, FKs to `Orders`, `MenuItems` |
| `OrderDeliveryStatus` | Delivery tracking per order | `DeliveryID` PK, `OrderID` FK |
| `Bookings` | Table reservations | `BookingID` PK, `CustomerID` FK |

The model is normalized to 3NF: every column is atomic (1NF), every non-key
column depends on the whole primary key (2NF) and there are no transitive
dependencies between non-key attributes (3NF).

## Stored procedures

| Procedure | Parameters | Purpose |
|-----------|------------|---------|
| `GetMaxQuantity()` | - | Maximum ordered quantity |
| `ManageBooking()` | table number, date | Check availability and confirm/decline |
| `CheckBooking()` | date, table number | Is a table already booked? |
| `AddValidBooking()` | date, table number | Transactional booking with rollback |
| `AddBooking()` | booking id, customer id, date, table number | Add a booking |
| `UpdateBooking()` | booking id, new date | Change a booking date |
| `CancelBooking()` | booking id | Delete a booking |
| `CancelOrder()` | order id | Delete an order |

All procedures were executed against the live database; outputs are captured
in `screenshots/`.

## Setup

```bash
# 1. Create the database (schema + procedures)
mysql -u root -p < sql/LittleLemonDB.sql

# 2. Import the sample data (requires openpyxl and mysql-connector-python)
export DB_HOST=127.0.0.1 DB_PORT=3306 DB_USER=root DB_PASSWORD=...
python3 python/import_data.py LittleLemon_data.xlsx

# 3. Seed sample bookings
mysql -u root -p < sql/seed_bookings.sql

# 4. Use the client
python3 python/littlelemon_client.py
```

Connection settings are read from the `DB_HOST`, `DB_PORT`, `DB_USER`,
`DB_PASSWORD`, `DB_NAME` and optional `DB_SOCKET` environment variables.

## Data reports

`python/make_reports.py` runs aggregation queries against the database and
produces worksheet PNGs plus a combined dashboard in `reports/` (orders by
country, monthly revenue, top courses, delivery status, bookings per table).
Each result set is also exported as CSV so it can be loaded straight into
Tableau (Connect to Text File) to rebuild the same worksheets and dashboards
there.

## Results

* 1,000 customers, 1,000 orders with items and delivery status, 33 menu items
* Average order value: 272.32
* All stored procedures verified with real output (`screenshots/`)
