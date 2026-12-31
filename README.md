# 🔐 AuthSphere – Secure Identity & Access Management Platform

A secure and user-friendly authentication and identity management web application built using **Python Flask, MySQL, HTML, CSS, and JavaScript**.

AuthSphere provides user authentication, role-based access control, account management, and security monitoring through a centralized platform.

## ✨ Features

### 🔑 Authentication & Account Management
- User registration and login.
- Secure password hashing.
- Session-based authentication.
- User logout.
- Duplicate email validation.
- Protected routes for authenticated users.

### 🛡️ Security Features
- Role-based access control (Admin and User).
- Admin-only dashboard access.
- Failed login attempt tracking.
- Login activity monitoring.
- Account lockout mechanism.
- Secure password change functionality.

### 🔄 Password Recovery
- Forgot password functionality.
- Secure password reset tokens.
- Password reset functionality.
- Token-based password recovery flow.

*Note: Password reset links are currently displayed in the Flask terminal for local testing. SMTP email delivery is not configured yet.*

### 👤 User Profile
- View account details.
- Manage profile information.
- Change account password.

### 📊 Admin Dashboard
- Centralized admin dashboard.
- User and account management.
- Security activity monitoring.
- Login statistics and tracking.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MySQL | Database management |
| HTML5 | Page structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| Werkzeug | Password hashing and security |

## 📁 Project Structure

```text
AuthSphere/
│
├── app.py
├── config.py
├── database.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── README.md
```



## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/mvaishnavi1106-lang/AuthSphere-.git
```

### 2. Navigate to the Project Folder

```bash
cd AuthSphere-
```

### 3. Install Dependencies

```bash
python -m pip install flask mysql-connector-python
```

### 4. Create the MySQL Database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE authsphere_db;
```

Create the required tables using the SQL schema included with the project.

### 5. Configure Database Credentials

Update your local configuration with your MySQL connection details.

Configure the MySQL database credentials in your local configuration file before running the application. Never upload passwords or secret keys to GitHub.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```


### 🎥 Demo video

▶️https://drive.google.com/drive/folders/1cw3aOZKEq7M9qm5o0hvscioTg9YrYH_4



## 🔒 Security Notes

- Passwords are stored using secure hashing rather than plain text.
- Protected routes restrict unauthorized access.
- Role-based permissions separate admin and user access.
- Password reset uses time-limited tokens.
- Sensitive configuration values should be stored securely outside the public repository.

## 🎯 Project Objectives

- Implement secure user authentication and authorization.
- Integrate Flask with MySQL for database management.
- Apply role-based access control.
- Implement session management and password security.
- Monitor login activity and security events.
## 🚀 Future Enhancements

- 📧 SMTP-based password recovery emails.
- 📩 Email verification during registration.
- 🔐 Two-factor authentication.
- 📱 Improved responsive design.
- 📈 Advanced security analytics.
## 👩‍💻 Developed By

**Muthu Vaishnavi S**

**Organization:** Prodigy InfoTech  
**Internship Domain:** Full-Stack Web Development  
**Project:** Task 01 – AuthSphere
