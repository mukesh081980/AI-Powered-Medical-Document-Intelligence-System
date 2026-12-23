import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Mukesh$1904",
        database="medisimplify"
    )

    if conn.is_connected():
        print("Successfully connected to MySQL!")
        print("Database: medisimplify")

    conn.close()

except mysql.connector.Error as error:
    print("Database connection failed:", error)