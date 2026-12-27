CREATE DATABASE IF NOT EXISTS CourierDB;

USE CourierDB;

CREATE TABLE Destinations (
    destination_id INT AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(50) NOT NULL UNIQUE,
    base_charge DECIMAL(10,2) NOT NULL,
    additional_per_kg DECIMAL(10,2) NOT NULL,

    CHECK (base_charge >= 0),
    CHECK (additional_per_kg >= 0)
);
CREATE TABLE Customers (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    city VARCHAR(50) NOT NULL,
    address VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE Parcels (
    parcel_id INT AUTO_INCREMENT PRIMARY KEY,

    tracking_number VARCHAR(30) NOT NULL UNIQUE,

    sender_customer_id INT NOT NULL,
    receiver_customer_id INT NOT NULL,
    destination_id INT NOT NULL,

    weight_kg DECIMAL(8,2) NOT NULL,

    delivery_type ENUM(
        'Local',
        'City to City',
        'Express'
    ) NOT NULL,

    parcel_category ENUM(
        'Documents',
        'Clothing',
        'Electronics',
        'Books',
        'Other'
    ) NOT NULL,

    payment_method ENUM(
        'Cash on Booking',
        'Cash on Delivery'
    ) NOT NULL,

    description TEXT,

    delivery_charge DECIMAL(10,2) NOT NULL,

    status ENUM(
        'Booked',
        'Received',
        'In Transit',
        'Delivered'
    ) NOT NULL DEFAULT 'Booked',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,

    CONSTRAINT fk_sender
        FOREIGN KEY (sender_customer_id)
        REFERENCES Customers(customer_id),

    CONSTRAINT fk_receiver
        FOREIGN KEY (receiver_customer_id)
        REFERENCES Customers(customer_id),

    CONSTRAINT fk_destination
        FOREIGN KEY (destination_id)
        REFERENCES Destinations(destination_id),

    CHECK (weight_kg > 0),
    CHECK (delivery_charge >= 0)
);


INSERT INTO Customers (full_name, phone, email, city, address) VALUES
('Ali Khan',    '03001111111', 'ali@example.com', 'Karachi',   'Gulshan'),
('Sara Ahmed',  '03002222222', NULL,              'Lahore',    'Gulberg'),
('Hamza Raza',  '03003333333', NULL,              'Karachi',   'Clifton'),
('Ayesha Noor', '03004444444', NULL,              'Karachi',   'Saddar'),
('Bilal Shah',  '03005555555', NULL,              'Islamabad', 'F-8'),
('Fatima Ali',  '03006666666', NULL,              'Lahore',    'Model Town'),
('Usman Tariq', '03007777777', NULL,              'Multan',    'Cantt'),
('Hina Malik',  '03008888888', NULL,              'Peshawar',  'University Road');

INSERT INTO Parcels
(tracking_number, sender_customer_id, receiver_customer_id, destination_id, weight_kg,
 delivery_type, parcel_category, payment_method, description, delivery_charge, status)
VALUES
('SWC123456', 1, 2, 2, 2, 'City to City', 'Clothing',    'Cash on Booking',  'Clothes', 310, 'Booked'),
('SWC100002', 3, 4, 1, 1, 'Local',        'Documents',   'Cash on Delivery', 'Papers',  225, 'Delivered'),
('SWC100003', 5, 6, 2, 3, 'Express',      'Electronics', 'Cash on Booking',  'Phone',   340, 'In Transit'),
('SWC100004', 7, 8, 8, 4, 'City to City', 'Books',       'Cash on Delivery', 'Books',   440, 'Received');

INSERT INTO Destinations
(city_name, base_charge, additional_per_kg)
VALUES
('Karachi', 200.00, 25.00),
('Lahore', 250.00, 30.00),
('Islamabad', 270.00, 32.00),
('Hyderabad', 220.00, 25.00),
('Rawalpindi', 270.00, 32.00),
('Faisalabad', 250.00, 28.00),
('Multan', 240.00, 27.00),
('Peshawar', 300.00, 35.00);
SELECT
    P.parcel_id,
    P.tracking_number,

    S.full_name AS sender_name,
    S.phone AS sender_phone,

    R.full_name AS receiver_name,
    R.phone AS receiver_phone,

    D.city_name AS destination,

    P.weight_kg,
    P.delivery_type,
    P.parcel_category,
    P.payment_method,
    P.delivery_charge,
    P.status,
    P.created_at

FROM Parcels P

INNER JOIN Customers S
    ON P.sender_customer_id = S.customer_id

INNER JOIN Customers R
    ON P.receiver_customer_id = R.customer_id

INNER JOIN Destinations D
    ON P.destination_id = D.destination_id;
SELECT
    D.city_name,
    COUNT(P.parcel_id) AS total_parcels

FROM Destinations D

LEFT JOIN Parcels P
    ON D.destination_id = P.destination_id

GROUP BY
    D.destination_id,
    D.city_name

ORDER BY total_parcels DESC;

SELECT
    P.tracking_number,
    S.full_name AS sender_name,
    R.full_name AS receiver_name,
    D.city_name AS destination,
    P.weight_kg,
    P.delivery_charge,
    P.status,
    P.created_at
FROM Parcels P
INNER JOIN Customers S
    ON P.sender_customer_id = S.customer_id
INNER JOIN Customers R
    ON P.receiver_customer_id = R.customer_id
INNER JOIN Destinations D
    ON P.destination_id = D.destination_id
WHERE P.tracking_number = 'SWC123456';

UPDATE Parcels
SET status = 'In Transit'
WHERE tracking_number = 'SWC123456';

SELECT *
FROM Parcels
WHERE status = 'In Transit';

SELECT COUNT(*) AS total_parcels
FROM Parcels;

SELECT
    SUM(delivery_charge) AS total_revenue
FROM Parcels;

SELECT * FROM Parcels;
SELECT COUNT(*) AS total_parcels
FROM Parcels;

SELECT * FROM Destinations;
SELECT * FROM Customers;
