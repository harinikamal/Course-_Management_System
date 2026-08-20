DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('student', 'admin'))
);

CREATE TABLE courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    category TEXT NOT NULL,
    instructor TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    enrolled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (course_id) REFERENCES courses(id) ON DELETE CASCADE,
    UNIQUE(user_id, course_id)
);

INSERT INTO users (name, email, password_hash, role) VALUES
('Admin User', 'admin@example.com', 'scrypt:32768:8:1$1YW4O94vpaX3RxZp$1e3237a1c8753d95ecf18075f0c06bacafc95be4f9dcca0864ebe77297fb8584c781d3641bf2aeeed94f59075a1515fff790bed32d7fd9780a0d0cc7e2436a8e', 'admin'),
('Harini', 'harini@example.com', 'scrypt:32768:8:1$rnaYkCkiO4E3Tln8$986b60480107c4fc977c2b200994411018518bd2608d99e0a5f212229eff4309be53ee604904a0321fb957e81de15aaf246b536a4afe4c23a62db45a681d8181', 'student');

INSERT INTO courses (title, category, instructor, description) VALUES
('Intro to Computer Science', 'Computer Science', 'Prof. Alan Turing', 'Learn the basics of computation, variables, loops, functions, and standard algorithms.'),
('Advanced Web Development', 'Web Development', 'Dr. Tim Berners-Lee', 'Deep dive into modern web technologies, frontend frameworks, backend integrations, databases, and hosting solutions.'),
('Database Systems', 'Data Science', 'Grace Hopper', 'Understanding relational algebra, SQL design patterns, normalization, indices, performance optimization, and database theory.'),
('Data Structures & Algorithms', 'Computer Science', 'Donald Knuth', 'Dive deep into sorting, trees, graphs, search algorithms, time and space complexity, and dynamic programming.');
