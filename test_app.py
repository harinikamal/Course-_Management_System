import unittest
import os
import sqlite3
from app import app, get_db_connection
from flask import session

class CourseManagementSystemTests(unittest.TestCase):
    
    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['DATABASE_URL'] = 'test_course_management.db'
        self.client = app.test_client()
        
        self.db_path = 'test_course_management.db'
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
            
        conn = sqlite3.connect(self.db_path)
        with open('schema.sql', 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()

    def tearDown(self):
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_homepage_loads(self):
        """Verify the homepage renders correctly with featured courses."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Aether Academy', response.data)
        self.assertIn(b'Intro to Computer Science', response.data)

    def test_user_registration(self):
        """Test account registration including verification checks."""
        response = self.client.post('/register', data={
            'name': 'Test Student',
            'email': 'newstudent@example.com',
            'password': 'password123',
            'role': 'student'
        }, follow_redirects=True)
        self.assertIn(b'Registration successful! You can now log in.', response.data)
        
        response = self.client.post('/register', data={
            'name': 'Duplicate User',
            'email': 'newstudent@example.com',
            'password': 'password123',
            'role': 'student'
        })
        self.assertIn(b'An account with this email already exists.', response.data)

    def test_user_login_and_logout(self):
        response = self.client.post('/login', data={
            'email': 'harini@example.com',
            'password': 'wrongpassword'
        })
        self.assertIn(b'Invalid email or password.', response.data)
        
        response = self.client.post('/login', data={
            'email': 'harini@example.com',
            'password': 'student123'
        }, follow_redirects=True)
        self.assertIn(b'Welcome back, Harini!', response.data)
        
        response = self.client.get('/logout', follow_redirects=True)
        self.assertIn(b'You have been logged out.', response.data)

    def test_course_searching_and_filtering(self):
        """Test course catalog listing search filter query parameters."""
        response = self.client.get('/courses')
        self.assertIn(b'Database Systems', response.data)
        self.assertIn(b'Intro to Computer Science', response.data)
        
        response = self.client.get('/courses?category=Computer+Science')
        self.assertIn(b'Intro to Computer Science', response.data)
        self.assertNotIn(b'Database Systems', response.data)
        
        response = self.client.get('/courses?search=Computer')
        self.assertIn(b'Intro to Computer Science', response.data)
        self.assertNotIn(b'Database Systems', response.data)

    def test_student_course_enrollment_workflow(self):
        self.client.post('/login', data={
            'email': 'harini@example.com',
            'password': 'student123'
        })
        
        response = self.client.get('/courses/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Enroll in Course', response.data)
        
        response = self.client.post('/courses/1/enroll', follow_redirects=True)
        self.assertIn(b"Successfully enrolled in &#39;Intro to Computer Science&#39;!", response.data)
        self.assertIn(b'Intro to Computer Science', response.data)
        
        response = self.client.get('/courses/1')
        self.assertIn(b'Enrolled in this course', response.data)
        
        response = self.client.post('/courses/1/unenroll', follow_redirects=True)
        self.assertIn(b'Successfully unenrolled from the course.', response.data)
        self.assertIn(b"You haven't enrolled in any courses yet", response.data)

    def test_admin_crud_workflow(self):
        self.client.post('/login', data={
            'email': 'harini@example.com',
            'password': 'student123'
        })
        response = self.client.get('/admin/courses', follow_redirects=True)
        self.assertIn(b'Access denied. Admin privileges required.', response.data)
        self.client.get('/logout')
        
        self.client.post('/login', data={
            'email': 'admin@example.com',
            'password': 'admin123'
        })
        
        response = self.client.get('/admin/courses')
        self.assertIn(b'Admin Control Dashboard', response.data)
        
        response = self.client.post('/admin/courses/add', data={
            'title': 'Intro to Astronomy',
            'category': 'Physics',
            'instructor': 'Galileo Galilei',
            'description': 'Study the stars and planetary motion.'
        }, follow_redirects=True)
        self.assertIn(b'Course added successfully!', response.data)
        self.assertIn(b'Intro to Astronomy', response.data)
        
        response = self.client.post('/admin/courses/5/edit', data={
            'title': 'Intro to Astronomy',
            'category': 'Astronomy',
            'instructor': 'Galileo Galilei',
            'description': 'Study the stars, planetary motion, and galaxies.'
        }, follow_redirects=True)
        self.assertIn(b'Course updated successfully!', response.data)
        self.assertIn(b'Astronomy', response.data)
        
        response = self.client.post('/admin/courses/5/delete', follow_redirects=True)
        self.assertIn(b"Course &#39;Intro to Astronomy&#39; deleted successfully.", response.data)
        self.assertNotIn(b'adminCourseRow-5', response.data)

if __name__ == '__main__':
    unittest.main()
