import re

class Student:
    def __init__(self, student_id, name, email, phone, age, enrollment_date=None):
        self.student_id = student_id
        self.name = name
        self.email = email
        self.phone = phone
        self.age = age
        self.enrollment_date = enrollment_date

    @staticmethod
    def validate_email(email):
        pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
        return bool(re.match(pattern, email.strip()))

    @staticmethod
    def validate_phone(phone):
        # Allow numbers, spaces, dashes, parentheses, and leading plus sign
        pattern = r"^\+?[0-9\s\-()]{7,15}$"
        return bool(re.match(pattern, phone.strip()))

    @staticmethod
    def validate_age(age):
        try:
            val = int(age)
            return 5 <= val <= 100
        except (ValueError, TypeError):
            return False

    @staticmethod
    def validate_name(name):
        return len(name.strip()) >= 2


class GradeCalculator:
    GRADE_SCALE = [
        (90, 'A', 4.0),
        (80, 'B', 3.0),
        (70, 'C', 2.0),
        (60, 'D', 1.0),
        (0,  'F', 0.0)
    ]

    @classmethod
    def get_grade_and_points(cls, score):
        """Converts score (0-100) to (Grade Letter, GPA Points)."""
        try:
            val = float(score)
        except (ValueError, TypeError):
            return 'F', 0.0

        if not (0 <= val <= 100):
            return 'F', 0.0

        for min_score, letter, points in cls.GRADE_SCALE:
            if val >= min_score:
                return letter, points
        return 'F', 0.0

    @classmethod
    def calculate_gpa(cls, student_grades):
        """
        Calculates cumulative GPA based on course credits and grades.
        student_grades is a list of dicts, each with 'credits' and 'score'.
        """
        total_credits = 0
        total_weighted_points = 0

        for item in student_grades:
            credits = item.get('credits')
            score = item.get('score')
            if credits is not None and score is not None:
                try:
                    c = int(credits)
                    s = float(score)
                    _, points = cls.get_grade_and_points(s)
                    total_credits += c
                    total_weighted_points += points * c
                except (ValueError, TypeError):
                    continue

        if total_credits == 0:
            return 0.0

        return round(total_weighted_points / total_credits, 2)
