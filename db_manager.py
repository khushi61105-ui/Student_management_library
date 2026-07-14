import sqlite3
import os
import contextlib

class DatabaseManager:
    def __init__(self, db_path="students.db"):
        self.db_path = db_path
        self.initialize_db()

    @contextlib.contextmanager
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_db(self):
        """Creates tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Create students table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    phone TEXT,
                    age INTEGER,
                    enrollment_date TEXT DEFAULT (date('now'))
                )
            """)

            # Create courses table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS courses (
                    course_code TEXT PRIMARY KEY,
                    course_name TEXT NOT NULL,
                    credits INTEGER NOT NULL
                )
            """)

            # Create enrollments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS enrollments (
                    student_id INTEGER,
                    course_code TEXT,
                    enrollment_date TEXT DEFAULT (date('now')),
                    PRIMARY KEY (student_id, course_code),
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                    FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE
                )
            """)

            # Create grades table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS grades (
                    student_id INTEGER,
                    course_code TEXT,
                    score REAL CHECK(score >= 0 AND score <= 100),
                    grade_letter TEXT,
                    PRIMARY KEY (student_id, course_code),
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                    FOREIGN KEY (course_code) REFERENCES courses(course_code) ON DELETE CASCADE
                )
            """)

            # Create attendance table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id INTEGER,
                    date TEXT DEFAULT (date('now')),
                    status TEXT CHECK(status IN ('Present', 'Absent', 'Late')),
                    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                    UNIQUE(student_id, date)
                )
            """)
            conn.commit()

    # --- Student Operations ---
    def add_student(self, name, email, phone, age):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO students (name, email, phone, age) VALUES (?, ?, ?, ?)",
                    (name, email, phone, age)
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed: students.email" in str(e):
                raise ValueError(f"A student with email '{email}' already exists.")
            raise e

    def get_student(self, student_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_all_students(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM students ORDER BY id")
            return [dict(row) for row in cursor.fetchall()]

    def search_students(self, query):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Search by ID (if query is digit), name (like), or email (like)
            if query.isdigit():
                cursor.execute("SELECT * FROM students WHERE id = ? OR name LIKE ? OR email LIKE ?", (int(query), f"%{query}%", f"%{query}%"))
            else:
                cursor.execute("SELECT * FROM students WHERE name LIKE ? OR email LIKE ?", (f"%{query}%", f"%{query}%"))
            return [dict(row) for row in cursor.fetchall()]

    def update_student(self, student_id, name=None, email=None, phone=None, age=None):
        updates = []
        params = []
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        if email is not None:
            updates.append("email = ?")
            params.append(email)
        if phone is not None:
            updates.append("phone = ?")
            params.append(phone)
        if age is not None:
            updates.append("age = ?")
            params.append(age)
        
        if not updates:
            return False

        params.append(student_id)
        query = f"UPDATE students SET {', '.join(updates)} WHERE id = ?"
        
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, tuple(params))
                conn.commit()
                return cursor.rowcount > 0
        except sqlite3.IntegrityError as e:
            if "UNIQUE constraint failed: students.email" in str(e):
                raise ValueError(f"A student with email '{email}' already exists.")
            raise e

    def delete_student(self, student_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
            conn.commit()
            return cursor.rowcount > 0

    # --- Course Operations ---
    def add_course(self, course_code, course_name, credits):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO courses (course_code, course_name, credits) VALUES (?, ?, ?)",
                    (course_code.upper().strip(), course_name.strip(), credits)
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            raise ValueError(f"Course code '{course_code.upper()}' already exists.")

    def get_all_courses(self):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM courses ORDER BY course_code")
            return [dict(row) for row in cursor.fetchall()]

    def get_course(self, course_code):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM courses WHERE course_code = ?", (course_code.upper().strip(),))
            row = cursor.fetchone()
            return dict(row) if row else None

    def delete_course(self, course_code):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM courses WHERE course_code = ?", (course_code.upper().strip(),))
            conn.commit()
            return cursor.rowcount > 0

    # --- Enrollment Operations ---
    def enroll_student(self, student_id, course_code):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO enrollments (student_id, course_code) VALUES (?, ?)",
                    (student_id, course_code.upper().strip())
                )
                conn.commit()
                return True
        except sqlite3.IntegrityError as e:
            # Check if student/course doesn't exist (FK violation)
            err_msg = str(e)
            if "FOREIGN KEY constraint failed" in err_msg:
                # Check which one failed
                if not self.get_student(student_id):
                    raise ValueError(f"Student ID {student_id} does not exist.")
                if not self.get_course(course_code):
                    raise ValueError(f"Course code '{course_code}' does not exist.")
            # Or if already enrolled
            raise ValueError(f"Student is already enrolled in course '{course_code}'.")

    def unenroll_student(self, student_id, course_code):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM enrollments WHERE student_id = ? AND course_code = ?",
                (student_id, course_code.upper().strip())
            )
            conn.commit()
            return cursor.rowcount > 0

    def get_student_enrollments(self, student_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT c.course_code, c.course_name, c.credits, e.enrollment_date 
                FROM enrollments e
                JOIN courses c ON e.course_code = c.course_code
                WHERE e.student_id = ?
                ORDER BY c.course_code
            """, (student_id,))
            return [dict(row) for row in cursor.fetchall()]

    def get_course_enrollments(self, course_code):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT s.id, s.name, s.email, e.enrollment_date
                FROM enrollments e
                JOIN students s ON e.student_id = s.id
                WHERE e.course_code = ?
                ORDER BY s.id
            """, (course_code.upper().strip(),))
            return [dict(row) for row in cursor.fetchall()]

    # --- Grading Operations ---
    def record_grade(self, student_id, course_code, score, grade_letter):
        # Ensure enrollment exists first
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT 1 FROM enrollments WHERE student_id = ? AND course_code = ?",
                (student_id, course_code.upper().strip())
            )
            if not cursor.fetchone():
                raise ValueError(f"Student is not enrolled in course '{course_code}'. Please enroll them first.")

            # Record or update grade
            try:
                cursor.execute("""
                    INSERT INTO grades (student_id, course_code, score, grade_letter)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(student_id, course_code) DO UPDATE SET
                        score = excluded.score,
                        grade_letter = excluded.grade_letter
                """, (student_id, course_code.upper().strip(), score, grade_letter))
                conn.commit()
                return True
            except sqlite3.IntegrityError as e:
                raise ValueError(f"Error saving grade: {e}")

    def get_student_grades(self, student_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT g.course_code, c.course_name, c.credits, g.score, g.grade_letter
                FROM grades g
                JOIN courses c ON g.course_code = c.course_code
                WHERE g.student_id = ?
                ORDER BY g.course_code
            """, (student_id,))
            return [dict(row) for row in cursor.fetchall()]

    def get_course_grades(self, course_code):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT g.student_id, s.name, g.score, g.grade_letter
                FROM grades g
                JOIN students s ON g.student_id = s.id
                WHERE g.course_code = ?
                ORDER BY g.score DESC
            """, (course_code.upper().strip(),))
            return [dict(row) for row in cursor.fetchall()]

    # --- Attendance Operations ---
    def record_attendance(self, student_id, date, status):
        # Verify student exists
        if not self.get_student(student_id):
            raise ValueError(f"Student ID {student_id} does not exist.")
            
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO attendance (student_id, date, status)
                    VALUES (?, ?, ?)
                    ON CONFLICT(student_id, date) DO UPDATE SET
                        status = excluded.status
                """, (student_id, date, status))
                conn.commit()
                return True
        except sqlite3.IntegrityError as e:
            raise ValueError(f"Error saving attendance: {e}")

    def get_student_attendance(self, student_id):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT date, status FROM attendance
                WHERE student_id = ?
                ORDER BY date DESC
            """, (student_id,))
            return [dict(row) for row in cursor.fetchall()]

    def get_attendance_by_date(self, date):
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT a.student_id, s.name, a.status
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                WHERE a.date = ?
                ORDER BY s.id
            """, (date,))
            return [dict(row) for row in cursor.fetchall()]
