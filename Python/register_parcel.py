import random
import re

from decimal import Decimal, InvalidOperation
from db_connection import create_connection
from calculate_charges import calculate_delivery_charge


ALLOWED_CITIES = [
    "Karachi", "Lahore", "Islamabad", "Hyderabad",
    "Rawalpindi", "Faisalabad", "Multan", "Peshawar"
]

DELIVERY_TYPES = ["Local", "City to City", "Express"]

PARCEL_CATEGORIES = [
    "Documents", "Clothing", "Electronics", "Books", "Other"
]

PAYMENT_METHODS = ["Cash on Booking", "Cash on Delivery"]


def get_required_input(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


def get_phone(prompt):
    while True:
        phone = input(prompt).strip()
        if re.fullmatch(r"03[0-9]{9}", phone):
            return phone
        print("Enter a valid Pakistani phone number.")


def get_email():
    while True:
        email = input("Enter sender email (or press Enter to skip): ").strip()

        if email == "":
            return None

        if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return email

        print("Enter a valid email.")


def get_city(prompt):
    while True:
        print("\nAvailable Cities:")
        for city in ALLOWED_CITIES:
            print("-", city)

        city = input(prompt).strip().title()

        if city in ALLOWED_CITIES:
            return city

        print("Select a city from the list.")


def get_choice(prompt, choices):
    while True:
        print("\nAvailable Options:")
        for choice in choices:
            print("-", choice)

        value = input(prompt).strip()

        if value in choices:
            return value

        print("Invalid choice.")


def get_weight():
    while True:
        try:
            weight = Decimal(input("Enter parcel weight in KG: ").strip())

            if not weight.is_finite():
                print("Enter a valid weight.")
                continue

            if weight < Decimal("0.1") or weight > Decimal("100"):
                print("Weight must be between 0.1 and 100 KG.")
                continue

            if weight % Decimal("0.1") != 0:
                print("Use increments of 0.1 KG.")
                continue

            return weight

        except InvalidOperation:
            print("Enter a valid numeric weight.")


def generate_tracking_number(cursor):
    while True:
        tracking_number = "SWC" + str(random.randint(100000, 999999))

        cursor.execute(
            "SELECT parcel_id FROM Parcels WHERE tracking_number = %s",
            (tracking_number,)
        )

        if cursor.fetchone() is None:
            return tracking_number


def main():

    connection = create_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        print("\n========== SWIFT COURIER PARCEL REGISTRATION ==========")

        print("\n--- Sender Information ---")

        sender_name = get_required_input("Enter sender name: ")
        sender_phone = get_phone("Enter sender phone: ")
        sender_email = get_email()
        sender_city = get_city("Enter sender city: ")
        sender_address = get_required_input("Enter sender address: ")

        print("\n--- Receiver Information ---")

        receiver_name = get_required_input("Enter receiver name: ")
        receiver_phone = get_phone("Enter receiver phone: ")
        destination_city = get_city("Enter destination city: ")
        receiver_address = get_required_input("Enter receiver address: ")

        print("\n--- Parcel Information ---")

        weight = get_weight()

        delivery_type = get_choice(
            "Select delivery type: ", DELIVERY_TYPES
        )

        parcel_category = get_choice(
            "Select parcel category: ", PARCEL_CATEGORIES
        )

        payment_method = get_choice(
            "Select payment method: ", PAYMENT_METHODS
        )

        description = input("Enter description (optional): ").strip()

        if not description:
            description = None

        cursor.execute(
            """
            SELECT destination_id, base_charge, additional_per_kg
            FROM Destinations
            WHERE city_name = %s
            """,
            (destination_city,)
        )

        destination = cursor.fetchone()

        if destination is None:
            raise ValueError("Destination not found in database.")

        destination_id, base_charge, additional_per_kg = destination

        delivery_charge = calculate_delivery_charge(
            base_charge,
            additional_per_kg,
            weight
        )

        tracking_number = generate_tracking_number(cursor)

        cursor.execute(
            """
            INSERT INTO Customers
            (full_name, phone, email, city, address)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (sender_name, sender_phone, sender_email,
             sender_city, sender_address)
        )

        sender_customer_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO Customers
            (full_name, phone, email, city, address)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (receiver_name, receiver_phone, None,
             destination_city, receiver_address)
        )

        receiver_customer_id = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO Parcels
            (
                tracking_number,
                sender_customer_id,
                receiver_customer_id,
                destination_id,
                weight_kg,
                delivery_type,
                parcel_category,
                payment_method,
                description,
                delivery_charge
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                tracking_number,
                sender_customer_id,
                receiver_customer_id,
                destination_id,
                weight,
                delivery_type,
                parcel_category,
                payment_method,
                description,
                delivery_charge
            )
        )

        connection.commit()

        print("\n========== BOOKING SUCCESSFUL ==========")
        print("Tracking Number:", tracking_number)
        print("Sender:", sender_name)
        print("Receiver:", receiver_name)
        print("Destination:", destination_city)
        print("Weight:", weight, "KG")
        print("Delivery Charge: Rs.", delivery_charge)
        print("Payment Method:", payment_method)
        print("Status: Booked")

    except Exception as e:
        connection.rollback()
        print("\nRegistration Failed:", e)

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    main()