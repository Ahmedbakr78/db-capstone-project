-- Seed bookings for LittleLemonDB. Run after import_data.py has
-- populated the Customers table.
USE LittleLemonDB;

INSERT INTO Bookings (BookingID, CustomerID, TableNumber, BookingDate, NumberOfGuests) VALUES
    (1, 1, 5, '2022-10-10', 4),
    (2, 3, 3, '2022-11-12', 2),
    (3, 2, 2, '2022-10-11', 6),
    (4, 1, 2, '2022-10-13', 2),
    (5, 4, 4, '2027-01-05', 3),
    (6, 5, 1, '2027-01-06', 5),
    (7, 6, 6, '2027-01-08', 2),
    (8, 7, 3, '2027-01-10', 4);
