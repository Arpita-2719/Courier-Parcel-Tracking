import matplotlib.pyplot as plt

from db_connection import create_connection


def main():

    connection = create_connection()

    if connection is None:
        return

    cursor = None

    try:

        cursor = connection.cursor()

        # Chart 1: Parcels per Destination

        cursor.execute("""
            SELECT
                D.city_name,
                COUNT(P.parcel_id)
            FROM Destinations D
            LEFT JOIN Parcels P
                ON D.destination_id = P.destination_id
            GROUP BY D.destination_id, D.city_name
            ORDER BY D.city_name
        """)

        destination_data = cursor.fetchall()

        cities = [row[0] for row in destination_data]
        parcel_counts = [row[1] for row in destination_data]

        # Chart 2: Delivered vs Pending Parcels

        cursor.execute("""
            SELECT
                CASE
                    WHEN status = 'Delivered'
                    THEN 'Delivered'
                    ELSE 'Pending'
                END AS delivery_status,
                COUNT(*)
            FROM Parcels
            GROUP BY delivery_status
        """)

        status_data = cursor.fetchall()

        status_labels = [row[0] for row in status_data]
        status_counts = [row[1] for row in status_data]

        # Create two charts side by side

        fig, axes = plt.subplots(1, 2, figsize=(13, 5))

        # First Chart

        axes[0].bar(cities, parcel_counts)

        axes[0].set_title("Parcels per Destination")
        axes[0].set_xlabel("Destination Cities")
        axes[0].set_ylabel("Number of Parcels")

        axes[0].tick_params(axis='x', rotation=45)

        # Second Chart

        if status_counts:
            axes[1].pie(
                status_counts,
                labels=status_labels,
                autopct='%1.1f%%',
                startangle=90
            )
            axes[1].set_title("Delivered vs Pending Parcels")

        else:
            axes[1].set_title("No Parcel Data Available")
            axes[1].text(0.5, 0.5, "No parcels registered",
                         ha="center", va="center")

        plt.tight_layout()

        # Save chart

        plt.savefig("parcel_charts.png", dpi=300)

        print("\nCharts created successfully!")
        print("Saved as parcel_charts.png")

        plt.show()

    except Exception as e:

        print("Chart Generation Failed:", e)

    finally:

        if cursor is not None:
            cursor.close()

        connection.close()


if __name__ == "__main__":
    main()