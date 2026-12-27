from db_connection import create_connection


ALLOWED_STATUSES = [
    "Booked",
    "Received",
    "In Transit",
    "Delivered"
]


def main():

    connection = create_connection()

    if connection is None:
        return

    cursor = None

    try:

        cursor = connection.cursor()

        print("\n========== UPDATE PARCEL STATUS ==========\n")

        tracking_number = input(
            "Enter tracking number: "
        ).strip().upper()

        # Check whether parcel exists

        cursor.execute(
            """
            SELECT status
            FROM Parcels
            WHERE tracking_number = %s
            """,
            (tracking_number,)
        )

        parcel = cursor.fetchone()

        if parcel is None:

            print("\nParcel not found.")
            return

        print("\nCurrent Status:", parcel[0])

        print("\nAvailable Statuses:")

        for status in ALLOWED_STATUSES:
            print("-", status)

        new_status = input(
            "\nEnter new delivery status: "
        ).strip()

        if new_status not in ALLOWED_STATUSES:

            print("\nInvalid delivery status.")
            return

        if new_status == parcel[0]:

            print("\nParcel already has this status.")
            return

        # Update Parcel Status

        cursor.execute(
            """
            UPDATE Parcels
            SET status = %s
            WHERE tracking_number = %s
            """,
            (new_status, tracking_number)
        )

        connection.commit()

        print("\n========== STATUS UPDATED ==========")

        print("Tracking Number:", tracking_number)
        print("Previous Status:", parcel[0])
        print("New Status:", new_status)

        print("\nParcel status updated successfully!")

    except Exception as e:

        connection.rollback()

        print("\nStatus Update Failed:", e)

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    main()