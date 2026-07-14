import os
import unittest
from db_manager import DatabaseManager
from models import Student, GradeCalculator

class TestStudentValidation(unittest.TestCase):
    def test_email_validation(self):
        self.assertTrue(Student.validate_email("test@example.com"))
        self.assertTrue(Student.validate_email("john.doe+123@sub.domain.co"))
        self.assertFalse(Student.validate_email("invalid-email"))
        self.assertFalse(Student.validate_email("invalid@"))
        self.assertFalse(Student.validate_email("@domain.com"))

    def test_phone_validation(self):
        self.assertTrue(Student.validate_phone("1234567890"))
        self.assertTrue(Student.validate_phone("+1 234-567-8900"))
        self.assertTrue(Student.validate_phone("(123) 456-7890"))
        self.assertFalse(Student.validate_phone("123"))  # Too short
        self.assertFalse(Student.validate_phone("12345678901234567"))  # Too long
        self.assertFalse(Student.validate_phone("abc-def-ghij"))  # Non-numeric chars

    def test_age_validation(self):
        self.assertTrue(Student.validate_age(18))
        self.assertTrue(Student.validate_age("25"))
        self.assertTrue(Student.validate_age(5))
        self.assertTrue(Student.validate_age(100))
        self.assertFalse(Student.validate_age(4))  # Too young
        self.assertFalse(Student.validate_age(101))  # Too old
        self.assertFalse(Student.validate_age("not_an_age"))


class TestGradeCalculator(unittest.TestCase):
    def test_get_grade_and_points(self):
        self.assertEqual(GradeCalculator.get_grade_and_points(95), ('A', 4.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(90), ('A', 4.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(85), ('B', 3.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(72.5), ('C', 2.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(60), ('D', 1.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(55), ('F', 0.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(-5), ('F', 0.0))
        self.assertEqual(GradeCalculator.get_grade_and_points(105), ('F', 0.0))

    def test_calculate_gpa(self):
        # 3 credits of A (4.0), 4 credits of B (3.0), 3 credits of C (2.0)
        # Weighted points: (3*4) + (4*3) + (3*2) = 12 + 12 + 6 = 30
        # Total credits: 3 + 4 + 3 = 10
        # Expected GPA: 30 / 10 = 3.00
        grades = [
            {'credits': 3, 'score': 95},
            {'credits': 4, 'score': 82},
            {'credits': 3, 'score': 75}
        ]
        self.assertEqual(GradeCalculator.calculate_gpa(grades), 3.00)

        # Empty grades
        self.assertEqual(GradeCalculator.calculate_gpa([]), 0.00)


class TestDatabaseManager(unittest.TestCase):
    db_file = "test_students.db"

    def setUp(self):
        # Force remove the database file if it exists before running the test
        if os.path.exists(self.db_file):
            try:
                os.remove(self.db_file)
            except OSError:
                pass
        self.db = DatabaseManager(self.db_file)

    def tearDown(self):
        # Delete database file to keep workspace clean
        if os.path.exists(self.db_file):
            try:
                os.remove(self.db_file)
            except OSError:
                pass

    def test_student_crud(self):
        # Add student
        stud_id = self.db.add_student("Alice Smith", "alice@example.com", "1234567890", 20)
        self.assertIsNotNone(stud_id)
        
        # Get student
        student = self.db.get_student(stud_id)
        self.assertEqual(student['name'], "Alice Smith")
        self.assertEqual(student['email'], "alice@example.com")
        
        # Email uniqueness
        with self.assertRaises(ValueError):
            self.db.add_student("Duplicate Email", "alice@example.com", "0987654321", 21)

        # Update student
        updated = self.db.update_student(stud_id, name="Alice Johnson", age=21)
        self.assertTrue(updated)
        student = self.db.get_student(stud_id)
        self.assertEqual(student['name'], "Alice Johnson")
        self.assertEqual(student['age'], 21)

        # Search student
        results = self.db.search_students("Johnson")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['id'], stud_id)

        # Delete student
        deleted = self.db.delete_student(stud_id)
        self.assertTrue(deleted)
        self.assertIsNone(self.db.get_student(stud_id))

    def test_course_and_enrollments(self):
        # Add course
        self.db.add_course("CS101", "Introduction to Programming", 3)
        self.db.add_course("MATH101", "Calculus I", 4)
        
        courses = self.db.get_all_courses()
        self.assertEqual(len(courses), 2)
        
        # Add student
        stud_id = self.db.add_student("Bob", "bob@example.com", "1234567890", 19)
        
        # Enroll student
        self.db.enroll_student(stud_id, "CS101")
        self.db.enroll_student(stud_id, "MATH101")
        
        # Get student enrollments
        enrollments = self.db.get_student_enrollments(stud_id)
        self.assertEqual(len(enrollments), 2)
        self.assertEqual(enrollments[0]['course_code'], "CS101")
        
        # Get course roster
        roster = self.db.get_course_enrollments("CS101")
        self.assertEqual(len(roster), 1)
        self.assertEqual(roster[0]['name'], "Bob")

        # Unenroll student
        self.db.unenroll_student(stud_id, "CS101")
        self.assertEqual(len(self.db.get_student_enrollments(stud_id)), 1)

    def test_grades(self):
        stud_id = self.db.add_student("Charlie", "charlie@example.com", "1234567890", 22)
        self.db.add_course("CS101", "Intro CS", 3)
        
        # Grading student when not enrolled should fail
        with self.assertRaises(ValueError):
            self.db.record_grade(stud_id, "CS101", 85.0, "B")

        # Enroll and grade
        self.db.enroll_student(stud_id, "CS101")
        self.db.record_grade(stud_id, "CS101", 85.0, "B")
        
        grades = self.db.get_student_grades(stud_id)
        self.assertEqual(len(grades), 1)
        self.assertEqual(grades[0]['score'], 85.0)
        self.assertEqual(grades[0]['grade_letter'], "B")

    def test_attendance(self):
        stud_id = self.db.add_student("Diana", "diana@example.com", "1234567890", 20)
        
        # Record attendance
        self.db.record_attendance(stud_id, "2026-07-14", "Present")
        self.db.record_attendance(stud_id, "2026-07-15", "Late")
        
        records = self.db.get_student_attendance(stud_id)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]['status'], "Late")  # Ordered by date desc
        
        # Get attendance by date
        date_records = self.db.get_attendance_by_date("2026-07-14")
        self.assertEqual(len(date_records), 1)
        self.assertEqual(date_records[0]['status'], "Present")


if __name__ == '__main__':
    unittest.main()
