
from db import get_connection

connection = None

try:
    connection = get_connection()

    print("SUCCESS: Connected to PostgreSQL!")

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT current_database(), current_user;"
        )

        result = cursor.fetchone()

        print("Database:", result[0])
        print("User:", result[1])

except Exception as error:
    print("DATABASE CONNECTION FAILED:")
    print(error)

finally:
    if connection is not None:
        connection.close()
        print("Database connection closed.")
