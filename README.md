# 💇‍♀️ HairHub – Hair Salon Web Platform

## Overview

HairHub is a full-stack Flask-based web application developed by Artem Brandt, Byron Yang, and Habibullah Safari as part of the **Winter 2025 Web Development III – Python Server-Side Programming** course.

This platform simulates a real-world **hair salon appointment and feedback system**, supporting different user types (clients, professionals, and admins) and secure interactions such as user registration, profile management, appointment booking, and RESTful API access.

---

## 👥 Team Members

| Name               | ID        | Role   |
|--------------------|-----------|--------|
| Artem Brandt       | 2139953   | Team Lead, Appointments, Authentication, Styling, Profile |
| Byron Yang         | 2336031   | Admin, Reports |
| Habibullah Safari  | 2238126   | Structure, Database, Appointments, Caching, APIs, JWT |

### 🧪 Admin Test Credentials (for teacher):
- Super Admin:  
  **Email**: `nasrh@gmail.com`  
  **Password**: `nasr1234`

---

## 💻 Technologies Used

### Server-side
- Python 3.11
- Flask (Blueprints, Sessions, WTForms)
- PostgreSQL
- Flask-Caching
- Gunicorn (for production)

### Client-side
- HTML5 (with Jinja templating)
- CSS3 (Grid + Flexbox)
- JavaScript (Form validation, tab toggling)

---

## 🔍 Notable Features

- JWT-secured APIs
- Paginated and searchable appointment view
- Dual-role registration (client or professional)
- Admin activity logging
- Modular Blueprint Architecture
- Role-based route protection

---

## ⚠ Known Issues

> The following features worked during development but are broken in the final merged `develop` branch due to caching conflicts and admin merge bugs:

- **Profile picture update does not reflect due to stale caching**
  - ✅ Works perfectly in `Artem` branch
- **Some admin views crash when cache is enabled**
- **Some functionality (e.g., sorting or flags, create appoint or modify appoint) may be unstable in `develop`**

---

## 📚 Learning Outcomes

- Designed and implemented Flask MVC/MVT pattern
- Used WTForms, PostgreSQL, REST APIs
- Structured project into decoupled blueprints
- Built custom admin hierarchy and user roles
- Collaborated via GitLab with merge request tracking

---

## 🔗 Repository & Version Control

- Source code hosted and version-controlled on GitLab
- Multiple feature branches merged to `develop`
- Commits tracked across team members
- Merge Requests used for peer collaboration

---

## ✅ Final Thoughts

HairHub is a complete demonstration of full-stack development with Flask and PostgreSQL. It showcases advanced features such as role-based access, modular routing, secure API access, caching, image handling, and UI interactivity.

---