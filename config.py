class Config:
    SECRET_KEY = "change_this_to_a_new_random_secret_key"

    # MySQL Configuration
    DB_HOST = "localhost"
    DB_USER = "root"
    DB_PASSWORD = "12345"
    DB_NAME = "authsphere_db"

    # Gmail SMTP Configuration
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USE_SSL = False

    MAIL_USERNAME = "vaishnavi@gmail.com"
    MAIL_PASSWORD = "12345"
    MAIL_DEFAULT_SENDER = ("AuthSphere", MAIL_USERNAME)
