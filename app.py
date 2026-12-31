
import secrets
import hashlib
from datetime import datetime, timedelta
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_connection
from config import Config


app = Flask(__name__)
app.config.from_object(Config)


# LOGIN ACTIVITY TRACKING
def record_login_attempt(cursor, email, is_successful, attempt_status):
    cursor.execute(
        """
        INSERT INTO login_attempts
        (email, ip_address, is_successful, attempt_status)
        VALUES (%s, %s, %s, %s)
        """,
        (
            email,
            request.remote_addr,
            is_successful,
            attempt_status
        )
    )


# LOGIN PROTECTION
def login_required(route_function):
    @wraps(route_function)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# ADMIN ACCESS PROTECTION
def admin_required(route_function):
    @wraps(route_function)
    @login_required
    def wrapper(*args, **kwargs):
        if session.get("user_role") != "admin":
            flash(
                "Access denied. Admin privileges required.",
                "danger"
            )
            return redirect(url_for("dashboard"))

        return route_function(*args, **kwargs)

    return wrapper


# HOME PAGE
@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():

    stats = None
    activities = []

    if session.get("user_role") == "admin":

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute("""
                SELECT
                    COUNT(*) AS total_attempts,
                    COALESCE(SUM(attempt_status = 'success'), 0)
                        AS successful_attempts,
                    COALESCE(SUM(attempt_status = 'failed'), 0)
                        AS failed_attempts,
                    COALESCE(SUM(attempt_status = 'blocked'), 0)
                        AS blocked_attempts
                FROM login_attempts
            """)

            stats = cursor.fetchone()

            cursor.execute("""
                SELECT
                    id,
                    email,
                    ip_address,
                    attempted_at,
                    attempt_status
                FROM login_attempts
                ORDER BY attempted_at DESC
                LIMIT 100
            """)

            activities = cursor.fetchall()

        except Exception:
            app.logger.exception("Dashboard Security Activity Error")
            flash("Unable to load security activity.", "danger")

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template(
        "dashboard.html",
        stats=stats,
        activities=activities
    )


# ADMIN SECURITY ACTIVITY
@app.route("/admin/security-activity")
@admin_required
def admin_security_activity():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id,
                email,
                ip_address,
                attempted_at,
                attempt_status
            FROM login_attempts
            ORDER BY attempted_at DESC
            LIMIT 100
        """)

        activities = cursor.fetchall()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_attempts,
                COALESCE(SUM(attempt_status = 'success'), 0)
                    AS successful_attempts,
                COALESCE(SUM(attempt_status = 'failed'), 0)
                    AS failed_attempts,
                COALESCE(SUM(attempt_status = 'blocked'), 0)
                    AS blocked_attempts
            FROM login_attempts
        """)

        stats = cursor.fetchone()

        return render_template(
            "security_activity.html",
            activities=activities,
            stats=stats
        )

    except Exception:
        app.logger.exception("Admin Security Activity Error")
        flash("Unable to load security activity.", "danger")
        return redirect(url_for("dashboard"))

    finally:
        if cursor:
            cursor.close()

        if connection:
            connection.close()


# ACCOUNT SECURITY
@app.route("/security")
@login_required
def security():
    return render_template("security.html")


# USER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not full_name or not email or not password or not confirm_password:
            flash("Please fill in all required fields.", "warning")
            return redirect(url_for("register"))

        if len(full_name) < 2 or len(full_name) > 100:
            flash("Please enter a valid full name.", "warning")
            return redirect(url_for("register"))

        if len(email) > 150:
            flash("Email address is too long.", "warning")
            return redirect(url_for("register"))

        if len(password) < 8 or len(password) > 128:
            flash("Password must contain 8 to 128 characters.", "warning")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("register"))

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                flash(
                    "An account with this email already exists.",
                    "warning"
                )
                return redirect(url_for("register"))

            password_hash = generate_password_hash(password)

            cursor.execute(
                """
                INSERT INTO users (full_name, email, password_hash)
                VALUES (%s, %s, %s)
                """,
                (full_name, email, password_hash)
            )

            connection.commit()

            flash(
                "Account created successfully! Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        except Exception:
            if connection:
                connection.rollback()

            app.logger.exception("Registration failed")

            flash(
                "Something went wrong. Please try again.",
                "danger"
            )

            return redirect(url_for("register"))

        finally:
            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("register.html")


# USER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash(
                "Please enter your email and password.",
                "warning"
            )
            return redirect(url_for("login"))

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            # CHECK FAILED LOGIN ATTEMPTS
            cursor.execute(
                """
                SELECT COUNT(*) AS failed_count
                FROM login_attempts
                WHERE email = %s
                  AND attempt_status = 'failed'
                  AND attempted_at >= DATE_SUB(NOW(), INTERVAL 15 MINUTE)
                  AND attempted_at > COALESCE(
                      (
                          SELECT MAX(attempted_at)
                          FROM login_attempts
                          WHERE email = %s
                            AND is_successful = TRUE
                      ),
                      '1970-01-01'
                  )
                """,
                (email, email)
            )

            attempt_data = cursor.fetchone()

            if attempt_data and attempt_data["failed_count"] >= 5:

                record_login_attempt(
                    cursor,
                    email,
                    False,
                    "blocked"
                )

                connection.commit()

                flash(
                    "Too many failed login attempts. "
                    "Please try again after 15 minutes.",
                    "danger"
                )

                return redirect(url_for("login"))

            # FIND USER ACCOUNT
            cursor.execute(
                """
                SELECT
                    id,
                    full_name,
                    email,
                    password_hash,
                    role,
                    is_active
                FROM users
                WHERE email = %s
                """,
                (email,)
            )

            user = cursor.fetchone()

            # CHECK ACCOUNT EXISTENCE
            if not user:

                record_login_attempt(
                    cursor,
                    email,
                    False,
                    "failed"
                )

                connection.commit()

                flash("Invalid email or password.", "danger")
                return redirect(url_for("login"))

            # CHECK ACCOUNT STATUS
            if not user["is_active"]:

                flash(
                    "Your account is currently inactive.",
                    "danger"
                )

                return redirect(url_for("login"))

            # VERIFY PASSWORD
            password_match = check_password_hash(
                user["password_hash"],
                password
            )

            if not password_match:

                record_login_attempt(
                    cursor,
                    email,
                    False,
                    "failed"
                )

                connection.commit()

                flash("Invalid email or password.", "danger")
                return redirect(url_for("login"))

            # SUCCESSFUL LOGIN
            session.clear()

            session["user_id"] = user["id"]
            session["user_name"] = user["full_name"]
            session["user_role"] = user["role"]

            # UPDATE LAST LOGIN TIME
            cursor.execute(
                """
                UPDATE users
                SET last_login = NOW()
                WHERE id = %s
                """,
                (user["id"],)
            )

            # RECORD SUCCESSFUL LOGIN
            record_login_attempt(
                cursor,
                email,
                True,
                "success"
            )

            connection.commit()

            flash(
                "Welcome back, " + user["full_name"] + "!",
                "success"
            )

            return redirect(url_for("dashboard"))

        except Exception:

            if connection:
                connection.rollback()

            app.logger.exception("Login failed")

            flash(
                "Unable to process login. Please try again.",
                "danger"
            )

            return redirect(url_for("login"))

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("login.html")


# USER LOGOUT
@app.route("/logout")
@login_required
def logout():

    session.clear()

    flash(
        "You have been securely logged out.",
        "success"
    )

    return redirect(url_for("login"))


# USER PROFILE
@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            full_name = request.form.get("full_name", "").strip()

            if len(full_name) < 2 or len(full_name) > 100:
                flash(
                    "Please enter a valid full name.",
                    "warning"
                )
                return redirect(url_for("profile"))

            cursor.execute(
                """
                UPDATE users
                SET full_name = %s
                WHERE id = %s
                """,
                (full_name, session["user_id"])
            )

            connection.commit()

            session["user_name"] = full_name

            flash(
                "Your profile has been updated successfully.",
                "success"
            )

            return redirect(url_for("profile"))

        # RETRIEVE LOGGED-IN USER INFORMATION
        cursor.execute(
            """
            SELECT
                id,
                full_name,
                email,
                role,
                is_active,
                created_at,
                last_login
            FROM users
            WHERE id = %s
            """,
            (session["user_id"],)
        )

        user = cursor.fetchone()

        if not user:

            session.clear()

            flash("Please log in again.", "warning")
            return redirect(url_for("login"))

        return render_template("profile.html", user=user)

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Profile operation failed")

        flash(
            "Unable to load or update your profile.",
            "danger"
        )

        return redirect(url_for("dashboard"))

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


# CHANGE PASSWORD
@app.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():

    if request.method == "POST":

        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not current_password or not new_password or not confirm_password:
            flash(
                "Please complete all password fields.",
                "warning"
            )
            return redirect(url_for("change_password"))

        if len(new_password) < 8 or len(new_password) > 128:
            flash(
                "New password must contain 8 to 128 characters.",
                "warning"
            )
            return redirect(url_for("change_password"))

        if new_password != confirm_password:
            flash("New passwords do not match.", "danger")
            return redirect(url_for("change_password"))

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT password_hash FROM users WHERE id = %s",
                (session["user_id"],)
            )

            user = cursor.fetchone()

            if not user:

                session.clear()

                flash("Please log in again.", "warning")
                return redirect(url_for("login"))

            if not check_password_hash(
                user["password_hash"],
                current_password
            ):

                flash(
                    "Your current password is incorrect.",
                    "danger"
                )

                return redirect(url_for("change_password"))

            if check_password_hash(
                user["password_hash"],
                new_password
            ):

                flash(
                    "Choose a different password.",
                    "warning"
                )

                return redirect(url_for("change_password"))

            new_password_hash = generate_password_hash(new_password)

            cursor.execute(
                """
                UPDATE users
                SET password_hash = %s
                WHERE id = %s
                """,
                (new_password_hash, session["user_id"])
            )

            connection.commit()

            flash(
                "Your password has been changed successfully.",
                "success"
            )

            return redirect(url_for("profile"))

        except Exception:

            if connection:
                connection.rollback()

            app.logger.exception("Password change failed")

            flash(
                "Unable to change your password. Please try again.",
                "danger"
            )

            return redirect(url_for("change_password"))

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("change_password.html")


# FORGOT PASSWORD
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        if not email:
            flash(
                "Please enter your registered email address.",
                "warning"
            )
            return redirect(url_for("forgot_password"))

        connection = None
        cursor = None

        try:
            connection = get_connection()
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT id FROM users WHERE email = %s",
                (email,)
            )

            user = cursor.fetchone()

            if user:

                token = secrets.token_urlsafe(32)

                token_hash = hashlib.sha256(
                    token.encode()
                ).hexdigest()

                expiry = datetime.now() + timedelta(minutes=15)

                cursor.execute(
                    """
                    INSERT INTO password_resets
                        (user_id, token_hash, expires_at)
                    VALUES (%s, %s, %s)
                    """,
                    (user["id"], token_hash, expiry)
                )

                connection.commit()

                # LOCAL DEVELOPMENT RESET LINK
                print("\nAUTHSPHERE DEVELOPMENT RESET LINK:")

                print(
                    url_for(
                        "reset_password",
                        token=token,
                        _external=True
                    )
                )

            flash(
                "If an account exists for that email, "
                "password recovery instructions will be sent.",
                "info"
            )

            return redirect(url_for("login"))

        except Exception:

            if connection:
                connection.rollback()

            app.logger.exception("Forgot-password request failed")

            flash(
                "Unable to process your request. Please try again.",
                "danger"
            )

            return redirect(url_for("forgot_password"))

        finally:

            if cursor:
                cursor.close()

            if connection:
                connection.close()

    return render_template("forgot_password.html")


# RESET PASSWORD
@app.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):

    token_hash = hashlib.sha256(token.encode()).hexdigest()

    connection = None
    cursor = None

    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT id, user_id
            FROM password_resets
            WHERE token_hash = %s
              AND expires_at > NOW()
              AND used_at IS NULL
            """,
            (token_hash,)
        )

        reset_record = cursor.fetchone()

        if not reset_record:

            flash(
                "This password reset link is invalid or has expired.",
                "danger"
            )

            return redirect(url_for("forgot_password"))

        if request.method == "POST":

            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")

            if len(password) < 8 or len(password) > 128:

                flash(
                    "Password must contain 8 to 128 characters.",
                    "warning"
                )

                return redirect(
                    url_for("reset_password", token=token)
                )

            if password != confirm_password:

                flash(
                    "Passwords do not match.",
                    "danger"
                )

                return redirect(
                    url_for("reset_password", token=token)
                )

            new_password_hash = generate_password_hash(password)

            cursor.execute(
                """
                UPDATE users
                SET password_hash = %s
                WHERE id = %s
                """,
                (new_password_hash, reset_record["user_id"])
            )

            # MARK RESET LINKS AS USED
            cursor.execute(
                """
                UPDATE password_resets
                SET used_at = NOW()
                WHERE user_id = %s
                  AND used_at IS NULL
                """,
                (reset_record["user_id"],)
            )

            connection.commit()

            flash(
                "Your password has been reset successfully. Please log in.",
                "success"
            )

            return redirect(url_for("login"))

        return render_template("reset_password.html")

    except Exception:

        if connection:
            connection.rollback()

        app.logger.exception("Password reset failed")

        flash(
            "Unable to reset your password. Please try again.",
            "danger"
        )

        return redirect(url_for("forgot_password"))

    finally:

        if cursor:
            cursor.close()

        if connection:
            connection.close()


if __name__ == "__main__":
    app.run(debug=True)
