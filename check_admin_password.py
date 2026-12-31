
from getpass import getpass
from database import get_connection
from werkzeug.security import check_password_hash

email = input("Enter admin email: ").strip().lower()
password = getpass("Enter your new password: ")

connection = None
cursor = None

try:
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        """
        SELECT password_hash, role, is_active
        FROM users
        WHERE email = %s
        """,
        (email,)
    )

    user = cursor.fetchone()

    if not user:
        print("Admin account not found.")

    else:
        print("Role:", user["role"])
        print("Active:", user["is_active"])

        if check_password_hash(user["password_hash"], password):
            print("Password verification: SUCCESS")
        else:
            print("Password verification: FAILED")

except Exception as error:
    print("Error:", error)

finally:
    if cursor:
        cursor.close()

    if connection:
        connection.close()
