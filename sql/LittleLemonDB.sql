-- ============================================================
-- Little Lemon Database (LittleLemonDB)
-- Meta Database Engineer Capstone
-- Schema: 3NF relational model for bookings, orders, delivery
-- status, menu, customers and staff.
-- Target: MySQL 8.x / MariaDB 10.x+
-- ============================================================

DROP DATABASE IF EXISTS LittleLemonDB;
CREATE DATABASE LittleLemonDB;
USE LittleLemonDB;

-- ------------------------------------------------------------
-- Customers: one row per customer, contact details included
-- ------------------------------------------------------------
CREATE TABLE Customers (
    CustomerID   INT           NOT NULL AUTO_INCREMENT,
    CustomerRef  VARCHAR(20)   NOT NULL,
    FirstName    VARCHAR(50)   NOT NULL,
    LastName     VARCHAR(50)   NOT NULL,
    City         VARCHAR(80),
    Country      VARCHAR(80),
    PostalCode   VARCHAR(32),
    CountryCode  CHAR(2),
    PRIMARY KEY (CustomerID),
    UNIQUE KEY uq_customers_ref (CustomerRef)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Staff: role and salary tracked per employee
-- ------------------------------------------------------------
CREATE TABLE Staff (
    StaffID    INT           NOT NULL AUTO_INCREMENT,
    FirstName  VARCHAR(50)   NOT NULL,
    LastName   VARCHAR(50)   NOT NULL,
    Role       VARCHAR(40)   NOT NULL,
    Salary     DECIMAL(9,2)  NOT NULL,
    PRIMARY KEY (StaffID)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- MenuItems: catalog of everything on the menu
-- Category is one of Cuisine / Course / Starter / Dessert /
-- Drink / Side.
-- ------------------------------------------------------------
CREATE TABLE MenuItems (
    MenuItemID  INT           NOT NULL AUTO_INCREMENT,
    ItemName    VARCHAR(60)   NOT NULL,
    Category    VARCHAR(10)   NOT NULL,
    Price       DECIMAL(8,2),
    PRIMARY KEY (MenuItemID),
    UNIQUE KEY uq_menuitem (ItemName, Category)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Orders: one row per order placed by a customer
-- ------------------------------------------------------------
CREATE TABLE Orders (
    OrderID       INT            NOT NULL AUTO_INCREMENT,
    OrderRef      VARCHAR(20)    NOT NULL,
    CustomerID    INT            NOT NULL,
    OrderDate     DATE           NOT NULL,
    Quantity      INT            NOT NULL DEFAULT 1,
    TotalCost     DECIMAL(10,2)  NOT NULL,
    DeliveryCost  DECIMAL(10,2)  NOT NULL DEFAULT 0,
    PRIMARY KEY (OrderID),
    KEY idx_orders_customer (CustomerID),
    KEY idx_orders_date (OrderDate),
    CONSTRAINT fk_orders_customer FOREIGN KEY (CustomerID)
        REFERENCES Customers (CustomerID)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- OrderItems: the menu items contained in each order (N:M)
-- ------------------------------------------------------------
CREATE TABLE OrderItems (
    OrderItemID  INT            NOT NULL AUTO_INCREMENT,
    OrderID      INT            NOT NULL,
    MenuItemID   INT            NOT NULL,
    Quantity     INT            NOT NULL DEFAULT 1,
    LineCost     DECIMAL(10,2)  NOT NULL,
    PRIMARY KEY (OrderItemID),
    KEY idx_items_order (OrderID),
    KEY idx_items_menu (MenuItemID),
    CONSTRAINT fk_items_order FOREIGN KEY (OrderID)
        REFERENCES Orders (OrderID) ON DELETE CASCADE,
    CONSTRAINT fk_items_menu FOREIGN KEY (MenuItemID)
        REFERENCES MenuItems (MenuItemID)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- OrderDeliveryStatus: delivery tracking, one row per order
-- ------------------------------------------------------------
CREATE TABLE OrderDeliveryStatus (
    DeliveryID    INT          NOT NULL AUTO_INCREMENT,
    OrderID       INT          NOT NULL,
    DeliveryDate  DATE,
    Status        VARCHAR(20)  NOT NULL DEFAULT 'Pending',
    PRIMARY KEY (DeliveryID),
    UNIQUE KEY uq_delivery_order (OrderID),
    CONSTRAINT fk_delivery_order FOREIGN KEY (OrderID)
        REFERENCES Orders (OrderID) ON DELETE CASCADE
) ENGINE=InnoDB;

-- ------------------------------------------------------------
-- Bookings: table reservations linked to a customer
-- ------------------------------------------------------------
CREATE TABLE Bookings (
    BookingID        INT        NOT NULL,
    CustomerID       INT        NOT NULL,
    TableNumber      INT        NOT NULL,
    BookingDate      DATE       NOT NULL,
    NumberOfGuests   INT        NOT NULL DEFAULT 2,
    PRIMARY KEY (BookingID),
    KEY idx_bookings_customer (CustomerID),
    KEY idx_bookings_date_table (BookingDate, TableNumber),
    CONSTRAINT fk_bookings_customer FOREIGN KEY (CustomerID)
        REFERENCES Customers (CustomerID)
) ENGINE=InnoDB;

-- ============================================================
-- Seed data: staff and bookings
-- ============================================================
INSERT INTO Staff (FirstName, LastName, Role, Salary) VALUES
    ('Mario',  'Gollini',  'Manager',          65000.00),
    ('Adrian', 'Gollini',  'Head Chef',        58000.00),
    ('Giorgia', 'Rossi',   'Sous Chef',        42000.00),
    ('Ahmed',  'Abobakr',  'Database Engineer', 71000.00),
    ('Yusuf',  'Kaya',     'Waiter',           24000.00);

-- Bookings are seeded after the customer data is imported:
-- see seed_bookings.sql

-- ============================================================
-- Stored procedures
-- ============================================================
DELIMITER //

-- Maximum ordered quantity across all orders
CREATE PROCEDURE GetMaxQuantity()
BEGIN
    SELECT MAX(Quantity) AS `Max quantity in order` FROM Orders;
END //

-- Manage a booking: report whether a table is free on a date,
-- and either confirm or decline a reservation request.
CREATE PROCEDURE ManageBooking(IN p_tableNumber INT, IN p_bookingDate DATE)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    SELECT COUNT(*) INTO v_count
    FROM Bookings
    WHERE TableNumber = p_tableNumber AND BookingDate = p_bookingDate;

    IF v_count > 0 THEN
        SELECT CONCAT('Table ', p_tableNumber, ' is already booked on ',
                      p_bookingDate, '. Please choose another table or date.') AS BookingStatus;
    ELSE
        SELECT CONCAT('Table ', p_tableNumber, ' is available on ',
                      p_bookingDate, '. Reservation confirmed.') AS BookingStatus;
    END IF;
END //

-- Check whether a table is already booked (prints status)
CREATE PROCEDURE CheckBooking(IN p_bookingDate DATE, IN p_tableNumber INT)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    SELECT COUNT(*) INTO v_count
    FROM Bookings
    WHERE BookingDate = p_bookingDate AND TableNumber = p_tableNumber;

    IF v_count > 0 THEN
        SELECT CONCAT('Table ', p_tableNumber, ' is already booked') AS `Booking status`;
    ELSE
        SELECT CONCAT('Table ', p_tableNumber, ' is not booked yet') AS `Booking status`;
    END IF;
END //

-- Add a booking inside a transaction, rolling back if the
-- table is already taken on that date.
CREATE PROCEDURE AddValidBooking(IN p_bookingDate DATE, IN p_tableNumber INT)
BEGIN
    DECLARE v_count INT DEFAULT 0;
    DECLARE v_nextID INT DEFAULT 0;
    START TRANSACTION;
    SELECT COUNT(*) INTO v_count
    FROM Bookings
    WHERE BookingDate = p_bookingDate AND TableNumber = p_tableNumber;

    IF v_count > 0 THEN
        ROLLBACK;
        SELECT CONCAT('Booking declined: table ', p_tableNumber,
                      ' is already booked on ', p_bookingDate) AS Result;
    ELSE
        SELECT COALESCE(MAX(BookingID), 0) + 1 INTO v_nextID FROM Bookings;
        INSERT INTO Bookings (BookingID, CustomerID, TableNumber, BookingDate, NumberOfGuests)
        VALUES (v_nextID, 1, p_tableNumber, p_bookingDate, 2);
        COMMIT;
        SELECT CONCAT('Booking confirmed: table ', p_tableNumber,
                      ' booked on ', p_bookingDate) AS Result;
    END IF;
END //

-- Add a new booking record
CREATE PROCEDURE AddBooking(IN p_bookingID INT, IN p_customerID INT,
                            IN p_bookingDate DATE, IN p_tableNumber INT)
BEGIN
    INSERT INTO Bookings (BookingID, CustomerID, TableNumber, BookingDate, NumberOfGuests)
    VALUES (p_bookingID, p_customerID, p_tableNumber, p_bookingDate, 2);
    SELECT CONCAT('New booking added: booking ', p_bookingID,
                  ' for customer ', p_customerID) AS Confirmation;
END //

-- Update the date of an existing booking
CREATE PROCEDURE UpdateBooking(IN p_bookingID INT, IN p_bookingDate DATE)
BEGIN
    UPDATE Bookings SET BookingDate = p_bookingDate WHERE BookingID = p_bookingID;
    SELECT CONCAT('Booking ', p_bookingID, ' updated to ', p_bookingDate) AS Confirmation;
END //

-- Cancel (delete) a booking
CREATE PROCEDURE CancelBooking(IN p_bookingID INT)
BEGIN
    DELETE FROM Bookings WHERE BookingID = p_bookingID;
    SELECT CONCAT('Booking ', p_bookingID, ' cancelled') AS Confirmation;
END //

-- Cancel (delete) an order
CREATE PROCEDURE CancelOrder(IN p_orderID INT)
BEGIN
    DELETE FROM Orders WHERE OrderID = p_orderID;
    SELECT CONCAT('Order ', p_orderID, ' is cancelled') AS Confirmation;
END //

DELIMITER ;
