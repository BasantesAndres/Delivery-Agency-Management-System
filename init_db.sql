CREATE DATABASE IF NOT EXISTS DeliveryAgencyDB;
USE DeliveryAgencyDB;

-- =========================
-- TABLA CUSTOMER
-- =========================
CREATE TABLE IF NOT EXISTS Customer (
    CustomerID VARCHAR(10) NOT NULL PRIMARY KEY,
    FirstName  VARCHAR(50) NOT NULL,
    LastName   VARCHAR(50) NOT NULL,
    Email      VARCHAR(50) NOT NULL,
    Phone      VARCHAR(20) NOT NULL,
    Address    VARCHAR(100) NOT NULL
);

-- =========================
-- TABLA STATUS
-- =========================
CREATE TABLE IF NOT EXISTS Status (
    StatusID    VARCHAR(10) NOT NULL PRIMARY KEY,
    StatusName  VARCHAR(50) NOT NULL,
    IsActive    VARCHAR(10) NOT NULL,
    Description VARCHAR(100) NOT NULL
);

-- =========================
-- TABLA COURIER
-- =========================
CREATE TABLE IF NOT EXISTS Courier (
    CourierID   VARCHAR(10) NOT NULL PRIMARY KEY,
    FirstName   VARCHAR(50) NOT NULL,
    LastName    VARCHAR(50) NOT NULL,
    Email       VARCHAR(50) NOT NULL,
    Phone       VARCHAR(20) NOT NULL,
    VehicleType VARCHAR(50)
);

-- =========================
-- TABLA DELIVERY
-- =========================
CREATE TABLE IF NOT EXISTS Delivery (
    DeliveryID   VARCHAR(10) NOT NULL PRIMARY KEY,
    CourierID    VARCHAR(10) NOT NULL,
    StatusID     VARCHAR(10) NOT NULL,
    Notes        VARCHAR(50),
    RequestDate  DATE NOT NULL,
    DeliveryDate DATE,
    FOREIGN KEY (CourierID) REFERENCES Courier (CourierID),
    FOREIGN KEY (StatusID)  REFERENCES Status (StatusID)
);

-- =========================
-- TABLA PACKAGE
-- =========================
CREATE TABLE IF NOT EXISTS Package (
    PackageID   VARCHAR(10) NOT NULL PRIMARY KEY,
    SenderID    VARCHAR(10) NOT NULL,
    RecipientID VARCHAR(10) NOT NULL,
    DeliveryID  VARCHAR(10) NOT NULL,
    Weight      DECIMAL(5,2) NOT NULL,
    Dimensions  VARCHAR(25) NOT NULL,
    Category    VARCHAR(35) NOT NULL,
    FOREIGN KEY (SenderID)    REFERENCES Customer (CustomerID),
    FOREIGN KEY (RecipientID) REFERENCES Customer (CustomerID),
    FOREIGN KEY (DeliveryID)  REFERENCES Delivery (DeliveryID)
);

-- =========================
-- DATOS DE PRUEBA
-- =========================

INSERT INTO Customer (CustomerID, FirstName, LastName, Email, Phone, Address) VALUES
('C001', 'Juan',  'Pérez',   'juan@example.com',  '0999999999', 'Quito'),
('C002', 'Ana',   'García',  'ana@example.com',   '0988888888', 'Ibarra')
ON DUPLICATE KEY UPDATE FirstName = VALUES(FirstName);

INSERT INTO Status (StatusID, StatusName, IsActive, Description) VALUES
('S001', 'Pending',   'true',  'Package registered'),
('S002', 'InTransit', 'true',  'Package on the way'),
('S003', 'Delivered', 'true',  'Package delivered')
ON DUPLICATE KEY UPDATE StatusName = VALUES(StatusName);

INSERT INTO Courier (CourierID, FirstName, LastName, Email, Phone, VehicleType) VALUES
('R001', 'Carlos', 'Lopez', 'carlos@example.com', '0977777777', 'Motorbike'),
('R002', 'Luis',   'Mora',  'luis@example.com',   '0966666666', 'Car')
ON DUPLICATE KEY UPDATE FirstName = VALUES(FirstName);

INSERT INTO Delivery (DeliveryID, CourierID, StatusID, Notes, RequestDate, DeliveryDate) VALUES
('D001', 'R001', 'S001', 'Fragile',  '2025-11-01', NULL),
('D002', 'R002', 'S003', 'Delivered','2025-11-02', '2025-11-03')
ON DUPLICATE KEY UPDATE Notes = VALUES(Notes);

INSERT INTO Package (PackageID, SenderID, RecipientID, DeliveryID, Weight, Dimensions, Category) VALUES
('P001', 'C001', 'C002', 'D001', 2.50, '30x20x10', 'Electronics'),
('P002', 'C002', 'C001', 'D002', 1.20, '20x15x10', 'Documents')
ON DUPLICATE KEY UPDATE Category = VALUES(Category);
