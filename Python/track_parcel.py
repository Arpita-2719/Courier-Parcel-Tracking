from db_connection import create_connection


def main():

    connection = create_connection()

    if connection is None:
        return

    cursor = None

    try:
        cursor = connection.cursor()

        print("\n========== SWIFT COURIER PARCEL TRACKING ==========")

        tracking_number = input(
            "\nEnter your tracking number: "
        ).strip().upper()

        cursor.execute(
            """
            SELECT
                P.tracking_number,
                D.city_name,
                P.weight_kg,
                P.delivery_type,
                P.parcel_category,
                P.delivery_charge,
                P.status,
                P.created_at,
                P.updated_at

            FROM Parcels P

            INNER JOIN Destinations D
                ON P.destination_id = D.destination_id

            WHERE P.tracking_number = %s
            """,
            (tracking_number,)
        )

        parcel = cursor.fetchone()

        if parcel:

            print("\n========== PARCEL DETAILS ==========")

            print("Tracking Number:", parcel[0])
            print("Destination:", parcel[1])
            print("Weight:", parcel[2], "KG")
            print("Delivery Type:", parcel[3])
            print("Category:", parcel[4])
            print("Delivery Charge: Rs.", parcel[5])
            print("Current Status:", parcel[6])
            print("Booking Date:", parcel[7])
            print("Last Updated:", parcel[8])

        else:
            print("\nNo parcel found with this tracking number.")

    except Exception as e:
        print("Tracking Failed:", e)

    finally:
        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    main()