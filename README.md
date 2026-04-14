# 👁️ VisionCare — Eye Doctor Appointment System

A complete, responsive Flask web application for managing eye doctor appointments with Client and Admin panels.

---

## 🚀 Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the app
```bash
python app.py
```

### 3. Open in browser
```
http://localhost:5000
```

---

## 🔐 Default Credentials

| Role  | URL          | Username | Password  |
|-------|-------------|----------|-----------|
| Admin | /admin       | admin    | admin123  |
| User  | /register    | *(create your own)* | — |

---

## 📁 Project Structure

```
vision-care/
├── app.py                    ← Flask backend (routes, auth, DB)
├── database.sql              ← SQL schema (auto-created as .db on first run)
├── requirements.txt          ← Python dependencies
├── static/
│   ├── css/style.css         ← Main stylesheet (luxury navy/gold theme)
│   └── js/main.js            ← Navbar, animations, interactions
└── templates/
    ├── base.html             ← Shared navbar + footer layout
    ├── index.html            ← Homepage with hero, services, CTA
    ├── about.html            ← About page with team
    ├── services.html         ← Services listing page
    ├── contact.html          ← Contact form page
    ├── login.html            ← User login
    ├── register.html         ← User registration
    ├── dashboard.html        ← User dashboard (stats + appointments)
    ├── appointment.html      ← Book appointment form
    ├── status.html           ← View appointment status
    ├── admin_login.html      ← Admin login
    ├── admin_dashboard.html  ← Admin overview dashboard
    └── manage_appointments.html ← Full admin appointment management
```

---

## ✨ Features

### Client Panel
- Register / Login with hashed passwords (SHA-256)
- Book appointments with doctor selection, date/time picker
- View all personal appointments with live status badges
- User dashboard with statistics

### Admin Panel
- Secure admin login (separate session)
- Dashboard with total/pending/accepted/rejected counts
- Full appointment table with Accept / Reject / Delete actions
- Search appointments by name, email, or phone
- Persistent sidebar navigation

### UI/UX
- Medical luxury aesthetic: deep navy + gold accent palette
- Playfair Display (serif display) + DM Sans (body)
- Fully responsive — mobile, tablet, desktop
- Animated hero, scroll-triggered fade-ups, number counter animations
- Flash notification system with auto-dismiss

---

## 🗄️ Database

SQLite database (`vision_care.db`) is auto-created on first run.

**Tables:**
- `users` — registered patients
- `appointments` — all appointment records with status
- `admin` — admin accounts (1 default seeded)

---

## 🔧 Customization

| What to change | Where |
|----------------|-------|
| Color scheme | `static/css/style.css` → `:root` CSS variables |
| Doctor list | `templates/appointment.html` → `<select name="doctor_name">` |
| Admin credentials | `app.py` → `init_db()` function |
| Add email notifications | Install Flask-Mail and hook into `update_appointment()` |
| Switch to MySQL | Replace `sqlite3` with `flask-sqlalchemy` + MySQL connector |

---

## 📦 Tech Stack

- **Backend:** Python 3.10+, Flask 3.0
- **Database:** SQLite (via stdlib `sqlite3`)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Icons:** Font Awesome 6.5
- **Fonts:** Google Fonts (Playfair Display, DM Sans)
