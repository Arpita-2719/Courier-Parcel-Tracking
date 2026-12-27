from db_connection import create_connection

connection = create_connection()

if connection:
    print("Connection Test Successful")
    connection.close()
else:
    print("Connection Test Failed")