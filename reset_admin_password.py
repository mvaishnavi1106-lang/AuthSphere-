
from getpass import getpass
from database import get_connection
from werkzeug.security import generate_password_hash


def reset_admin_password():

    email = input("Enter your admin email: ").strip().lower()

    password = getpass("Enter your new password: ")
    confirm_password = getpass("Confirm your new password: ")

    if not password:
        print("Password cannot be empty.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    if len(password) < 10:
        print("Please use at least 10 characters.")
        return

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        password_hash = generate_password_hash(password)

        cursor.execute(
            """
            UPDATE users
            SET password_hash = %s
            WHERE email = %s
              AND role = 'admin'
              AND is_active = 1
            """,
            (password_hash, email)
        )

        if cursor.rowcount == 1:
            connection.commit()
            print("\nAdmin password updated successfully!")
            print("You can now log in to AuthSphere.")

        else:
            connection.rollback()
            print("\nAdmin account not found or inactive.")

    except Exception as error:
        if connection:
            connection.rollback()

        print("\nError updating password:", error)

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    reset_admin_password()

