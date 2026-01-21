# HairHub – Hair Salon Web Platform

## Overview

HairHub is a full-stack **Flask-based web application** that simulates a real-world hair salon management system.  
The platform supports **clients, professionals, and administrators**, allowing users to register, manage profiles, book and manage appointments, and access administrative dashboards.

This project was developed as part of the **Winter 2025 – Web Development III (Python Server-Side Programming)** course at Dawson College and focuses on modular backend architecture, role-based access control, and database-driven workflows.

> **Deployment:**  
> There is currently **no public deployment** available for this project. The application is intended to be run **locally**.

---

## Team Members

| Name               | ID        | Role   |
|--------------------|-----------|--------|
| **Artem Brandt**       | 2139953   | Team Lead, Appointments, Authentication, Styling, Profile tab |
| Byron Yang         | 2336031   | Admin, Reports tab |
| Habibullah Safari  | 2238126   | Structure, Database, Appointments tab, Caching, APIs, JWT |

---

## Features

### User-Facing Features
- User registration and authentication (clients & professionals)
- User profile management with avatar support
- Appointment creation, modification, and cancellation
- Personal appointment history view
- Public pages (Home, About)

### Administrative Features
- Admin dashboard with protected access
- User management (view, promote users)
- Appointment oversight
- Report generation and management
- Role-based route protection

---

## Technical Features

- Modular **Flask Blueprint** architecture
- Server-side form handling with **WTForms**
- Role-based authorization and access control
- PostgreSQL database integration
- REST-style API endpoints
- Static asset management (CSS, JS, images)
- Docker support for consistent environment setup

---

## Technology Stack

### Backend
- Python 3.11
- Flask (Blueprints, Sessions)
- WTForms
- PostgreSQL
- Flask-Caching
- Gunicorn

### Frontend
- HTML5 (Jinja templates)
- CSS3 (Flexbox & Grid)
- JavaScript (UI interactions, form behavior)

### Tooling
- Docker
- pip / virtual environments

---

## Project Structure (High-Level)

```
app/
├── bp_main/            # Home & about pages
├── bp_user/            # Authentication & user profiles
├── bp_appointment/     # Appointment creation & management
├── bp_admin/           # Admin dashboard & controls
├── bp_api/             # API routes
├── report_bp/          # Reports & admin analytics
├── models/             # Data models & DB services
├── static/
│   ├── images/         # Logos & profile pictures
│   └── styles/         # Global and page-specific CSS
├── templates/          # Shared base templates & error pages
├── extensions.py       # Flask extensions setup
└── __init__.py         # App factory
```

Additional root files:
```
database.sql            # Database schema
database.py             # Database connection logic
Dockerfile              # Container configuration
requirements.txt        # Python dependencies
run.py                  # Application entry point
config.py               # Environment configuration
```

---

## Running the Project Locally

### Requirements
- Python 3.10+
- PostgreSQL
- (Optional) Docker

### Setup Instructions

1. **Clone the repository**
```bash
git clone <repository-url>
cd HairHub
```

2. **Create and activate a virtual environment**
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
- Update `config.py` or environment variables with your PostgreSQL credentials.

5. **Initialize the database**
```bash
psql -U <user> -d <database> -f database.sql
```

6. **Run the application**
```bash
python run.py
```

7. Open your browser at:
```
http://127.0.0.1:5000
```

---

## Notes

- This project is intended for **local execution only**.
- Admin and API routes are protected and require appropriate roles.
- Docker support is included but optional.

---

© 2025 Dawson College – Web Development III  
Educational project developed for academic purposes.
