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

*Note: Email delivery through SMTP is not configured yet. Reset links are currently available in the Flask terminal for local testing.*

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

*The structure above is representative. Update filenames to match your final project.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone <https://github.com/mvaishnavi1106-lang/AuthSphere-/tree/main>
```

### 2. Navigate to the Project Folder

```bash
cd AuthSphere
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

**Important:** Never upload real database passwords, email credentials, or secret keys to GitHub. Use environment variables for sensitive information.

### 6. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```
### Demo video

https://drive.google.com/drive/folders/1cw3aOZKEq7M9qm5o0hvscioTg9YrYH_4


## 🔒 Security Notes

- Passwords are stored using secure hashing rather than plain text.
- Protected routes restrict unauthorized access.
- Role-based permissions separate admin and user access.
- Password reset uses time-limited tokens.
- Sensitive configuration values should be stored securely outside the public repository.

## 🎯 Project Objectives

- Understand full-stack web application development.
- Implement secure authentication workflows.
- Work with relational databases using MySQL.
- Apply session management and access control.
- Develop practical web security features.

## 🚀 Future Enhancements

- 📧 SMTP-based password recovery emails.
- 📩 Email verification during registration.
- 🔐 Two-factor authentication.
- 📱 Improved responsive design.
- 📈 Advanced security analytics.

## 👩‍💻 Internship Project

**Internship Organization:** Prodigy InfoTech  
**Domain:** Full-Stack Web Development  
**Project:** Task 01 – AuthSphere

 Muthu Vaishnavi S
---

⭐ If you find this project interesting, feel free to explore the repository!
