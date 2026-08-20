# Online Student Course Management System
## Technical Project Documentation

---

### 1. Project Overview & Objectives
The **Online Student Course Management System** is a lightweight, responsive, and secure full-stack web application. It empowers students to browse the academic course catalog and manage their enrollments, while providing administrators with a robust control dashboard to create, update, and delete course registry listings.

The primary objective of this project is to implement a clean, responsive, and modern interface coupled with a secure backend database structure, adhering strictly to clean code practices (no inline comment clutter).

---

### 2. System Architecture
The application is built on a standard Model-View-Controller (MVC) style structure using a lightweight and efficient modern stack:

```mermaid
graph TD
    A[Client Browser] -->|HTTP Requests| B[Flask Backend Controller]
    B -->|Jinja2 Templates| A
    B -->|SQL Queries| C[SQLite Database Model]
    B -->|Session Context| D[In-Memory Session Store]
```

- **Backend Controller**: Python 3.11 + Flask. Manages routing, user session state verification, form validation, password hashing, database operations, and authentication middleware.
- **Frontend Views**: Semantic HTML5, CSS3 Custom Properties (Design System), and Vanilla JavaScript for SVG charting and layout animations. No heavy JS frameworks required.
- **Database Model**: SQLite3. Runs on a localized relational file database (`course_management.db`) utilizing strict foreign key cascades for parent-child relationship integrity.

---

### 3. Database Schema Design
The system uses a clean relational structure consisting of three main tables: `users`, `courses`, and `enrollments`.

```mermaid
erDiagram
    users ||--o{ enrollments : "places"
    courses ||--o{ enrollments : "receives"
    
    users {
        int id PK
        string name
        string email UNIQUE
        string password_hash
        string role "student | admin"
    }
    
    courses {
        int id PK
        string title
        string category
        string instructor
        string description
    }
    
    enrollments {
        int id PK
        int user_id FK
        int course_id FK
        datetime enrolled_at
    }
```

#### Table Definitions
1. **`users` Table**:
   - `id`: Primary key (autoincrementing integer).
   - `name`: Full name of the user.
   - `email`: Unique string used for authentication.
   - `password_hash`: Securely hashed password string (hashed using `scrypt`).
   - `role`: Role constraint (`student` or `admin`).

2. **`courses` Table**:
   - `id`: Primary key (autoincrementing integer).
   - `title`: Title of the course.
   - `category`: Subject classification.
   - `instructor`: Name of the professor.
   - `description`: Syllabus description.

3. **`enrollments` Table**:
   - `id`: Primary key (autoincrementing integer).
   - `user_id`: Foreign key referencing `users.id` with `ON DELETE CASCADE`.
   - `course_id`: Foreign key referencing `courses.id` with `ON DELETE CASCADE`.
   - `enrolled_at`: Automated timestamp set at registration.
   - `UNIQUE(user_id, course_id)`: Constraint preventing duplicate student registrations in the same course.

---

### 4. Core Features & User Workflows

#### 4.1 Authentication Workflow
- Users register via `/register` specifying name, email, password (min. 6 characters), and role.
- Passwords are salted and hashed using standard Python security practices before SQL insertion.
- Login via `/login` sets secure session variables (`user_id`, `user_name`, `role`).
- Logout via `/logout` clears session memory.

#### 4.2 Student Workflow
- **Browse Catalog**: Students search courses via query string `/courses?search=...` or filter by categories.
- **Course Details**: Clicking a course displays the description, format, tuition fee status, and instructor.
- **Enrollment**: One-click enrollment registers the student.
- **Student Dashboard**: `/my-courses` lists enrolled courses and enables unenrollment.

#### 4.3 Administrator Workflow
- **Control Dashboard**: `/admin/courses` displays statistics (Total Courses, Students, and Active Registrations) and tabular registry.
- **Course CRUD**:
  - **Create**: Add a course via interactive form validator.
  - **Update**: Pre-filled update forms edit title, category, instructor, and description.
  - **Delete**: Automated prompt confirms course removal, cascading deletes to student enrollments automatically.

---

### 5. UI/UX Design System
The user interface implements a premium, cohesive **Dark Dashboard** design system structured around responsive modular cards.

- **Theme Colors**:
  - App Background: `#181a1f` (Dark Charcoal)
  - Card/Panel Background: `#23262d` (Sleek Slate)
  - Primary Accent: `#c8f04a` (Neon Lime)
  - Secondary Accent: `#7b5ea7` (Deep Purple)
  - Text Primary: `#f0f1f3`
- **Responsive Layout**:
  - Large screens utilize a fixed left-aligned narrow icon sidebar (`width: 68px`) and a top navigation/search bar.
  - Mobile screens fold the sidebar and display a hamburger navigation button with a dark overlay backdrop.
- **Visual Analytics**: Interactive bar chart, donut chart, heatmap, and area charts rendered with pure SVGs and vanilla JS.
