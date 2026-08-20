import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from functools import wraps

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-12345")

def get_db_connection():
    db_path = app.config.get("DATABASE_URL") or os.getenv("DATABASE_URL", "course_management.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

@app.teardown_appcontext
def close_connection(exception):
    pass

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash("Access denied. Admin privileges required.", "danger")
            return redirect(url_for('courses_list'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    conn = get_db_connection()
    courses = conn.execute("SELECT * FROM courses LIMIT 3").fetchall()
    conn.close()
    return render_template('index.html', courses=courses)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('courses_list'))
        
    errors = {}
    form_data = {}
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', 'student')
        
        form_data = {'name': name, 'email': email, 'role': role}
        
        if not name:
            errors['name'] = "Name is required."
        if not email:
            errors['email'] = "Email is required."
        elif "@" not in email:
            errors['email'] = "Invalid email format."
        if not password:
            errors['password'] = "Password is required."
        elif len(password) < 6:
            errors['password'] = "Password must be at least 6 characters."
        if role not in ['student', 'admin']:
            errors['role'] = "Invalid account type."
            
        if not errors:
            conn = get_db_connection()
            user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if user:
                errors['email'] = "An account with this email already exists."
                conn.close()
            else:
                password_hash = generate_password_hash(password)
                conn.execute(
                    "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
                    (name, email, password_hash, role)
                )
                conn.commit()
                conn.close()
                flash("Registration successful! You can now log in.", "success")
                return redirect(url_for('login'))
                
    return render_template('register.html', errors=errors, form_data=form_data)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('courses_list'))
        
    errors = {}
    form_data = {}
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        form_data = {'email': email}
        
        if not email:
            errors['email'] = "Email is required."
        if not password:
            errors['password'] = "Password is required."
            
        if not errors:
            conn = get_db_connection()
            user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            conn.close()
            
            if user and check_password_hash(user['password_hash'], password):
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['user_email'] = user['email']
                session['role'] = user['role']
                
                flash(f"Welcome back, {user['name']}!", "success")
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('courses_list'))
            else:
                errors['auth'] = "Invalid email or password."
                
    return render_template('login.html', errors=errors, form_data=form_data)

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))

@app.route('/courses')
def courses_list():
    query = request.args.get('search', '').strip()
    category_filter = request.args.get('category', '').strip()
    
    conn = get_db_connection()
    
    sql = "SELECT * FROM courses WHERE 1=1"
    params = []
    
    if query:
        sql += " AND (title LIKE ? OR description LIKE ? OR instructor LIKE ?)"
        search_param = f"%{query}%"
        params.extend([search_param, search_param, search_param])
        
    if category_filter:
        sql += " AND category = ?"
        params.append(category_filter)
        
    courses = conn.execute(sql, params).fetchall()
    
    categories = conn.execute("SELECT DISTINCT category FROM courses").fetchall()
    conn.close()
    
    return render_template('courses.html', courses=courses, categories=categories, query=query, category_filter=category_filter)

@app.route('/courses/<int:course_id>')
def course_detail(course_id):
    conn = get_db_connection()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    
    if course is None:
        conn.close()
        abort(404)
        
    is_enrolled = False
    if 'user_id' in session and session.get('role') == 'student':
        enrollment = conn.execute(
            "SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?",
            (session['user_id'], course_id)
        ).fetchone()
        is_enrolled = enrollment is not None
        
    conn.close()
    return render_template('course_detail.html', course=course, is_enrolled=is_enrolled)

@app.route('/courses/<int:course_id>/enroll', methods=['POST'])
@login_required
def enroll(course_id):
    if session.get('role') != 'student':
        flash("Only students can enroll in courses.", "warning")
        return redirect(url_for('course_detail', course_id=course_id))
        
    conn = get_db_connection()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    if not course:
        conn.close()
        abort(404)
        
    already = conn.execute(
        "SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?",
        (session['user_id'], course_id)
    ).fetchone()
    
    if already:
        flash("You are already enrolled in this course.", "info")
    else:
        conn.execute(
            "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
            (session['user_id'], course_id)
        )
        conn.commit()
        flash(f"Successfully enrolled in '{course['title']}'!", "success")
        
    conn.close()
    return redirect(url_for('my_courses'))

@app.route('/my-courses')
@login_required
def my_courses():
    if session.get('role') != 'student':
        flash("Only students have access to the enrollment portal.", "warning")
        return redirect(url_for('courses_list'))
        
    conn = get_db_connection()
    enrolled_courses = conn.execute(
        """
        SELECT c.*, e.enrolled_at 
        FROM courses c 
        JOIN enrollments e ON c.id = e.course_id 
        WHERE e.user_id = ?
        """, (session['user_id'],)
    ).fetchall()
    conn.close()
    
    return render_template('my_courses.html', courses=enrolled_courses)

@app.route('/courses/<int:course_id>/unenroll', methods=['POST'])
@login_required
def unenroll(course_id):
    if session.get('role') != 'student':
        flash("Only students can manage enrollments.", "warning")
        return redirect(url_for('courses_list'))
        
    conn = get_db_connection()
    enrollment = conn.execute(
        "SELECT 1 FROM enrollments WHERE user_id = ? AND course_id = ?",
        (session['user_id'], course_id)
    ).fetchone()
    
    if enrollment:
        conn.execute(
            "DELETE FROM enrollments WHERE user_id = ? AND course_id = ?",
            (session['user_id'], course_id)
        )
        conn.commit()
        flash("Successfully unenrolled from the course.", "success")
    else:
        flash("You are not enrolled in this course.", "warning")
        
    conn.close()
    return redirect(url_for('my_courses'))

@app.route('/admin/courses')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    courses = conn.execute(
        """
        SELECT c.*, COUNT(e.id) AS enrollment_count 
        FROM courses c 
        LEFT JOIN enrollments e ON c.id = e.course_id 
        GROUP BY c.id
        """
    ).fetchall()
    
    total_courses = len(courses)
    total_students = conn.execute("SELECT COUNT(id) FROM users WHERE role = 'student'").fetchone()[0]
    total_enrollments = conn.execute("SELECT COUNT(id) FROM enrollments").fetchone()[0]
    
    conn.close()
    return render_template('admin_courses.html', courses=courses, total_courses=total_courses, total_students=total_students, total_enrollments=total_enrollments)

@app.route('/admin/courses/add', methods=['GET', 'POST'])
@admin_required
def add_course():
    errors = {}
    form_data = {}
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        instructor = request.form.get('instructor', '').strip()
        description = request.form.get('description', '').strip()
        
        form_data = {'title': title, 'category': category, 'instructor': instructor, 'description': description}
        
        if not title:
            errors['title'] = "Course title is required."
        if not category:
            errors['category'] = "Category is required."
        if not instructor:
            errors['instructor'] = "Instructor name is required."
        if not description:
            errors['description'] = "Description is required."
            
        if not errors:
            conn = get_db_connection()
            conn.execute(
                "INSERT INTO courses (title, category, instructor, description) VALUES (?, ?, ?, ?)",
                (title, category, instructor, description)
            )
            conn.commit()
            conn.close()
            flash("Course added successfully!", "success")
            return redirect(url_for('admin_dashboard'))
            
    return render_template('course_form.html', action="Add New", errors=errors, course=form_data)

@app.route('/admin/courses/<int:course_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_course(course_id):
    conn = get_db_connection()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    
    if not course:
        conn.close()
        abort(404)
        
    errors = {}
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        instructor = request.form.get('instructor', '').strip()
        description = request.form.get('description', '').strip()
        
        if not title:
            errors['title'] = "Course title is required."
        if not category:
            errors['category'] = "Category is required."
        if not instructor:
            errors['instructor'] = "Instructor name is required."
        if not description:
            errors['description'] = "Description is required."
            
        if not errors:
            conn.execute(
                """
                UPDATE courses 
                SET title = ?, category = ?, instructor = ?, description = ? 
                WHERE id = ?
                """,
                (title, category, instructor, description, course_id)
            )
            conn.commit()
            conn.close()
            flash("Course updated successfully!", "success")
            return redirect(url_for('admin_dashboard'))
            
    conn.close()
    return render_template('course_form.html', action="Edit", errors=errors, course=course)

@app.route('/admin/courses/<int:course_id>/delete', methods=['POST'])
@admin_required
def delete_course(course_id):
    conn = get_db_connection()
    course = conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone()
    
    if not course:
        conn.close()
        abort(404)
        
    conn.execute("DELETE FROM courses WHERE id = ?", (course_id,))
    conn.commit()
    conn.close()
    
    flash(f"Course '{course['title']}' deleted successfully.", "success")
    return redirect(url_for('admin_dashboard'))

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    app.run(debug=True)
