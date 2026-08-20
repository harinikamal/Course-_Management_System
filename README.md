# Aether Academy — Course Management System

A premium, modern Course Management System built using **Flask**, **SQLite**, and **vanilla CSS**. Features a dark dashboard UI with a fixed icon sidebar, neon lime + purple accent palette, role-based access control, and full Course CRUD operations.

---

## Application Screenshots

### 🏠 Home — Dashboard Overview
![Home Dashboard](static/screenshots/screenshot_01_home.png)

---

### 🔐 Login Page
![Login](static/screenshots/screenshot_02_login.png)

---

### 📝 Register Page
![Register](static/screenshots/screenshot_03_register.png)

---

### 📚 Course Catalog (Browse Courses)
![Course Catalog](static/screenshots/screenshot_04_courses.png)

---

### 🛠️ Admin Dashboard
![Admin Dashboard](static/screenshots/screenshot_05_admin.png)

---

### 📖 Course Detail Page
![Course Detail](static/screenshots/screenshot_06_course_detail.png)

---

### 🎓 My Enrollments (Student Dashboard)
![My Enrollments](static/screenshots/screenshot_07_my_courses.png)

---

## Features

- **Role-based Authentication** — Secure registration and login with `student` or `admin` roles, hashed passwords via `werkzeug`.
- **Course Discovery** — Browse all courses with live text search and category filter.
- **Student Dashboard** — Enroll in courses, view enrolled catalog, and unenroll anytime.
- **Admin Panel & CRUD** — View academy stats (total courses, students, enrollments) and add, edit, or delete courses.
- **Premium Dark UI** — Fixed icon sidebar, neon lime/purple accents, stat cards with progress bars, bar/donut/heatmap/area charts.
- **Fully Responsive** — Mobile hamburger sidebar, fluid CSS Grid layouts for all screen sizes.
- **Custom 404 Handler** — Clean error page.

---

## Technical Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11 + Flask 3.0 |
| **Database** | SQLite (`course_management.db`) |
| **Frontend** | Vanilla CSS + Bootstrap Icons |
| **Auth** | Werkzeug password hashing + Flask sessions |
| **Config** | `python-dotenv` (`.env` file) |

---

## Local Setup Instructions

### 1. Navigate to the project folder
```bash
cd CMS
```

### 2. Set up Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows (PowerShell)
.\venv\Scripts\activate

# Activate on Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables (`.env`)
The `.env` file is already included. Contents:
```ini
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_TYPE=sqlite
DATABASE_URL=course_management.db
SECRET_KEY=dev-secret-key-12345
```

### 5. Initialize the Database
```bash
python -c "import sqlite3; conn = sqlite3.connect('course_management.db'); f = open('schema.sql'); conn.executescript(f.read()); conn.commit(); conn.close()"
```

### 6. Run the Application
```bash
flask run
```
Access at [http://127.0.0.1:5000](http://127.0.0.1:5000)

---

## Seeding User Accounts

The database comes seeded with the following accounts:

| Role | Email | Password |
|---|---|---|
| **Administrator** | `admin@example.com` | `admin123` |
| **Student** | `harini@example.com` | `student123` |

---

## Project Structure

```
CMS/
├── app.py                  # Flask routes & business logic
├── schema.sql              # Database DDL + seed data
├── requirements.txt        # Python dependencies
├── .env                    # Environment config
├── course_management.db    # SQLite database
├── static/
│   ├── css/
│   │   └── style.css       # Complete design system
│   └── screenshots/        # Application screenshots
└── templates/
    ├── base.html           # Sidebar + topbar shell
    ├── index.html          # Home / dashboard
    ├── courses.html        # Course catalog
    ├── course_detail.html  # Course detail + enroll
    ├── my_courses.html     # Student enrolled courses
    ├── admin_courses.html  # Admin panel
    ├── course_form.html    # Add / edit course form
    ├── login.html          # Login page
    ├── register.html       # Registration page
    └── 404.html            # Custom error page
```

---

## Page Routes

| Route | Description | Access |
|---|---|---|
| `/` | Home dashboard | Public |
| `/courses` | Browse & search all courses | Public |
| `/courses/<id>` | Course detail + enrollment | Public |
| `/login` | User login | Public |
| `/register` | Create account | Public |
| `/my-courses` | View enrolled courses | Student |
| `/courses/<id>/enroll` | Enroll in course | Student |
| `/courses/<id>/unenroll` | Unenroll from course | Student |
| `/admin/courses` | Admin dashboard + stats | Admin |
| `/admin/courses/add` | Add new course | Admin |
| `/admin/courses/<id>/edit` | Edit course | Admin |
| `/admin/courses/<id>/delete` | Delete course | Admin |
