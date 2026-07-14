import os
import sys
from datetime import datetime
from db_manager import DatabaseManager
from models import Student, GradeCalculator
from reports import ReportGenerator

# Enable ANSI escape sequences on Windows
if os.name == 'nt':
    os.system('')

# Style Utilities
CLR_HEADER = '\033[95m'
CLR_BLUE = '\033[94m'
CLR_CYAN = '\033[96m'
CLR_GREEN = '\033[92m'
CLR_WARNING = '\033[93m'
CLR_FAIL = '\033[91m'
CLR_END = '\033[0m'
CLR_BOLD = '\033[1m'

def print_header(title):
    print(f"\n{CLR_HEADER}{CLR_BOLD}{'=' * 60}")
    print(f" {title.center(58)}")
    print(f"{'=' * 60}{CLR_END}")

def print_success(msg):
    print(f"{CLR_GREEN}{CLR_BOLD}[OK] {msg}{CLR_END}")

def print_error(msg):
    print(f"{CLR_FAIL}{CLR_BOLD}[ERROR] {msg}{CLR_END}")

def print_warning(msg):
    print(f"{CLR_WARNING}{CLR_BOLD}[WARNING] {msg}{CLR_END}")

def print_info(msg):
    print(f"{CLR_BLUE}[INFO] {msg}{CLR_END}")

def print_table(headers, rows):
    if not rows:
        print_info("No records found.")
        return
    
    # Calculate column widths
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for idx, cell in enumerate(row):
            val_str = str(cell) if cell is not None else ""
            widths[idx] = max(widths[idx], len(val_str))
            
    # Print border and headers
    border = "+" + "+".join(["-" * (w + 2) for w in widths]) + "+"
    print(border)
    header_line = "|" + "|".join([f" {CLR_BOLD}{str(h).ljust(widths[idx])}{CLR_END} " for idx, h in enumerate(headers)]) + "|"
    print(header_line)
    print(border)
    
    # Print rows
    for row in rows:
        cells = []
        for idx, cell in enumerate(row):
            val_str = str(cell) if cell is not None else ""
            cells.append(f" {val_str.ljust(widths[idx])} ")
        print("|" + "|".join(cells) + "|")
        
    print(border)

def get_validated_input(prompt, validator, error_msg, allow_cancel=True):
    """Loops until the user enters a valid input or requests to cancel."""
    while True:
        suffix = f" (or type 'q' to cancel): " if allow_cancel else ": "
        user_input = input(f"{CLR_CYAN}{prompt}{CLR_END}{suffix}").strip()
        
        if allow_cancel and user_input.lower() == 'q':
            return None
            
        if validator(user_input):
            return user_input
            
        print_error(error_msg)


class StudentManagementApp:
    def __init__(self):
        self.db = DatabaseManager()

    def run(self):
        while True:
            print_header("STUDENT MANAGEMENT SYSTEM")
            print(f"{CLR_BLUE}1.{CLR_END} Student Profiles")
            print(f"{CLR_BLUE}2.{CLR_END} Course Catalog")
            print(f"{CLR_BLUE}3.{CLR_END} Enrollments & Grades")
            print(f"{CLR_BLUE}4.{CLR_END} Attendance Tracking")
            print(f"{CLR_BLUE}5.{CLR_END} Reports & Exports")
            print(f"{CLR_BLUE}6.{CLR_END} Exit")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-6): {CLR_END}").strip()
            
            if choice == '1':
                self.menu_students()
            elif choice == '2':
                self.menu_courses()
            elif choice == '3':
                self.menu_grades()
            elif choice == '4':
                self.menu_attendance()
            elif choice == '5':
                self.menu_reports()
            elif choice == '6':
                print_info("Thank you for using Student Management System. Goodbye!")
                sys.exit(0)
            else:
                print_error("Invalid option. Please enter a number between 1 and 6.")

    # ==========================================
    # 1. STUDENT PROFILE MENU
    # ==========================================
    def menu_students(self):
        while True:
            print_header("STUDENT PROFILES")
            print(f"1. Add Student")
            print(f"2. Search & View Students")
            print(f"3. Update Student")
            print(f"4. Delete Student")
            print(f"5. Back to Main Menu")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-5): {CLR_END}").strip()
            
            if choice == '1':
                self.add_student()
            elif choice == '2':
                self.search_students()
            elif choice == '3':
                self.update_student()
            elif choice == '4':
                self.delete_student()
            elif choice == '5':
                break
            else:
                print_error("Invalid option. Please enter a number between 1 and 5.")

    def add_student(self):
        print_header("ADD NEW STUDENT")
        
        name = get_validated_input(
            "Enter full name", 
            Student.validate_name, 
            "Name must be at least 2 characters long."
        )
        if name is None: return
        
        email = get_validated_input(
            "Enter email address", 
            Student.validate_email, 
            "Invalid email format (e.g., student@example.com)."
        )
        if email is None: return
        
        phone = get_validated_input(
            "Enter phone number", 
            Student.validate_phone, 
            "Invalid phone format. Use 7-15 digits. Spaces, dashes, and '+' are allowed."
        )
        if phone is None: return
        
        age_str = get_validated_input(
            "Enter age (5-100)", 
            Student.validate_age, 
            "Age must be an integer between 5 and 100."
        )
        if age_str is None: return
        age = int(age_str)

        try:
            student_id = self.db.add_student(name, email, phone, age)
            print_success(f"Student added successfully! Generated Student ID: {student_id}")
        except ValueError as e:
            print_error(str(e))

    def search_students(self):
        print_header("SEARCH & VIEW STUDENTS")
        query = input(f"{CLR_CYAN}Enter search term (ID, Name, or Email) or leave blank for all: {CLR_END}").strip()
        
        if query:
            results = self.db.search_students(query)
        else:
            results = self.db.get_all_students()
            
        headers = ["ID", "Name", "Email", "Phone", "Age", "Enrollment Date"]
        rows = [[s['id'], s['name'], s['email'], s['phone'], s['age'], s['enrollment_date']] for s in results]
        print_table(headers, rows)

    def update_student(self):
        print_header("UPDATE STUDENT PROFILE")
        
        student_id_str = get_validated_input(
            "Enter Student ID to update", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)
        
        student = self.db.get_student(student_id)
        if not student:
            print_error(f"Student with ID {student_id} not found.")
            return
            
        print_info(f"Current Info - Name: {student['name']}, Email: {student['email']}, Phone: {student['phone']}, Age: {student['age']}")
        print("Press Enter to skip modifying a field.\n")
        
        name = input(f"{CLR_CYAN}Enter new name [{student['name']}]: {CLR_END}").strip() or None
        if name and not Student.validate_name(name):
            print_error("Invalid name. Skipping update for name.")
            name = None
            
        email = input(f"{CLR_CYAN}Enter new email [{student['email']}]: {CLR_END}").strip() or None
        if email and not Student.validate_email(email):
            print_error("Invalid email format. Skipping update for email.")
            email = None
            
        phone = input(f"{CLR_CYAN}Enter new phone [{student['phone']}]: {CLR_END}").strip() or None
        if phone and not Student.validate_phone(phone):
            print_error("Invalid phone format. Skipping update for phone.")
            phone = None
            
        age_str = input(f"{CLR_CYAN}Enter new age [{student['age']}]: {CLR_END}").strip() or None
        age = None
        if age_str:
            if Student.validate_age(age_str):
                age = int(age_str)
            else:
                print_error("Invalid age range. Skipping update for age.")

        if not any([name, email, phone, age]):
            print_info("No updates requested.")
            return

        try:
            updated = self.db.update_student(student_id, name, email, phone, age)
            if updated:
                print_success("Student profile updated successfully!")
            else:
                print_error("Update failed. No changes were saved.")
        except ValueError as e:
            print_error(str(e))

    def delete_student(self):
        print_header("DELETE STUDENT")
        student_id_str = get_validated_input(
            "Enter Student ID to delete", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)

        student = self.db.get_student(student_id)
        if not student:
            print_error(f"Student with ID {student_id} not found.")
            return
            
        confirm = input(f"{CLR_WARNING}Are you sure you want to permanently delete {student['name']} and all associated grade/attendance records? (yes/no): {CLR_END}").strip().lower()
        if confirm == 'yes':
            deleted = self.db.delete_student(student_id)
            if deleted:
                print_success(f"Student ID {student_id} has been deleted.")
            else:
                print_error("Failed to delete student.")
        else:
            print_info("Deletion cancelled.")

    # ==========================================
    # 2. COURSE CATALOG MENU
    # ==========================================
    def menu_courses(self):
        while True:
            print_header("COURSE CATALOG")
            print(f"1. Add Course")
            print(f"2. View All Courses")
            print(f"3. View Course Enrollment")
            print(f"4. Delete Course")
            print(f"5. Back to Main Menu")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-5): {CLR_END}").strip()
            
            if choice == '1':
                self.add_course()
            elif choice == '2':
                self.view_courses()
            elif choice == '3':
                self.view_course_roster()
            elif choice == '4':
                self.delete_course()
            elif choice == '5':
                break
            else:
                print_error("Invalid option. Please enter a number between 1 and 5.")

    def add_course(self):
        print_header("ADD NEW COURSE")
        
        course_code = get_validated_input(
            "Enter Course Code (e.g., CS101)", 
            lambda x: len(x.strip()) >= 2, 
            "Course code must be at least 2 characters."
        )
        if course_code is None: return
        
        course_name = get_validated_input(
            "Enter Course Name (e.g., Introduction to Programming)", 
            lambda x: len(x.strip()) >= 3, 
            "Course name must be at least 3 characters."
        )
        if course_name is None: return
        
        credits_str = get_validated_input(
            "Enter Course Credits (1-5)", 
            lambda x: x.isdigit() and 1 <= int(x) <= 5, 
            "Credits must be an integer between 1 and 5."
        )
        if credits_str is None: return
        credits = int(credits_str)

        try:
            self.db.add_course(course_code, course_name, credits)
            print_success(f"Course '{course_code.upper()}' added successfully!")
        except ValueError as e:
            print_error(str(e))

    def view_courses(self):
        print_header("COURSE LIST")
        courses = self.db.get_all_courses()
        headers = ["Course Code", "Course Name", "Credits"]
        rows = [[c['course_code'], c['course_name'], c['credits']] for c in courses]
        print_table(headers, rows)

    def view_course_roster(self):
        print_header("COURSE ENROLLMENT ROSTER")
        course_code = input(f"{CLR_CYAN}Enter Course Code (e.g., CS101): {CLR_END}").strip().upper()
        
        course = self.db.get_course(course_code)
        if not course:
            print_error(f"Course '{course_code}' does not exist.")
            return

        print_info(f"Course: {course['course_name']} ({course['course_code']}) - Credits: {course['credits']}")
        roster = self.db.get_course_enrollments(course_code)
        
        headers = ["Student ID", "Name", "Email", "Enrollment Date"]
        rows = [[s['id'], s['name'], s['email'], s['enrollment_date']] for s in roster]
        print_table(headers, rows)

    def delete_course(self):
        print_header("DELETE COURSE")
        course_code = input(f"{CLR_CYAN}Enter Course Code to delete: {CLR_END}").strip().upper()
        
        course = self.db.get_course(course_code)
        if not course:
            print_error(f"Course '{course_code}' not found.")
            return

        confirm = input(f"{CLR_WARNING}Are you sure you want to permanently delete course '{course_code}'? Enrolled students will be unenrolled. (yes/no): {CLR_END}").strip().lower()
        if confirm == 'yes':
            deleted = self.db.delete_course(course_code)
            if deleted:
                print_success(f"Course '{course_code}' has been deleted.")
            else:
                print_error("Failed to delete course.")
        else:
            print_info("Deletion cancelled.")

    # ==========================================
    # 3. ENROLLMENTS & GRADES MENU
    # ==========================================
    def menu_grades(self):
        while True:
            print_header("ENROLLMENTS & GRADES")
            print(f"1. Enroll Student in Course")
            print(f"2. Unenroll Student from Course")
            print(f"3. Record/Update Grade")
            print(f"4. View Student Grade Sheet & GPA")
            print(f"5. Back to Main Menu")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-5): {CLR_END}").strip()
            
            if choice == '1':
                self.enroll_student()
            elif choice == '2':
                self.unenroll_student()
            elif choice == '3':
                self.record_grade()
            elif choice == '4':
                self.view_student_grades()
            elif choice == '5':
                break
            else:
                print_error("Invalid option. Please enter a number between 1 and 5.")

    def enroll_student(self):
        print_header("ENROLL STUDENT IN COURSE")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)
        
        course_code = get_validated_input(
            "Enter Course Code", 
            lambda x: len(x.strip()) >= 2, 
            "Course code must be entered."
        )
        if course_code is None: return
        course_code = course_code.upper()

        try:
            self.db.enroll_student(student_id, course_code)
            print_success(f"Successfully enrolled student ID {student_id} in course '{course_code}'!")
        except ValueError as e:
            print_error(str(e))

    def unenroll_student(self):
        print_header("UNENROLL STUDENT FROM COURSE")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)
        
        course_code = input(f"{CLR_CYAN}Enter Course Code to unenroll from: {CLR_END}").strip().upper()

        confirm = input(f"{CLR_WARNING}Are you sure you want to unenroll student ID {student_id} from '{course_code}'? (yes/no): {CLR_END}").strip().lower()
        if confirm == 'yes':
            un_enrolled = self.db.unenroll_student(student_id, course_code)
            if un_enrolled:
                print_success(f"Successfully unenrolled student ID {student_id} from course '{course_code}'.")
            else:
                print_error("Enrollment record not found.")
        else:
            print_info("Unenrollment cancelled.")

    def record_grade(self):
        print_header("RECORD/UPDATE GRADE")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)
        
        course_code = get_validated_input(
            "Enter Course Code", 
            lambda x: len(x.strip()) >= 2, 
            "Course code must be entered."
        )
        if course_code is None: return
        course_code = course_code.upper()
        
        score_str = get_validated_input(
            "Enter Score (0-100)", 
            lambda x: x.replace('.', '', 1).isdigit() and 0 <= float(x) <= 100, 
            "Score must be a decimal/integer between 0 and 100."
        )
        if score_str is None: return
        score = float(score_str)
        
        # Calculate grade letter
        grade_letter, _ = GradeCalculator.get_grade_and_points(score)

        try:
            self.db.record_grade(student_id, course_code, score, grade_letter)
            print_success(f"Grade recorded: {score:.1f} ({grade_letter}) for course '{course_code}'")
        except ValueError as e:
            print_error(str(e))

    def view_student_grades(self):
        print_header("STUDENT GRADE SHEET")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)

        student = self.db.get_student(student_id)
        if not student:
            print_error(f"Student ID {student_id} not found.")
            return

        print_info(f"Student: {student['name']} | Email: {student['email']}")
        grades = self.db.get_student_grades(student_id)
        
        headers = ["Course Code", "Course Name", "Credits", "Score", "Grade Letter"]
        rows = [[g['course_code'], g['course_name'], g['credits'], f"{g['score']:.1f}", g['grade_letter']] for g in grades]
        print_table(headers, rows)
        
        gpa = GradeCalculator.calculate_gpa(grades)
        print(f"\n{CLR_BOLD}Cumulative GPA: {gpa:.2f}{CLR_END}")

    # ==========================================
    # 4. ATTENDANCE TRACKING MENU
    # ==========================================
    def menu_attendance(self):
        while True:
            print_header("ATTENDANCE TRACKING")
            print(f"1. Record Daily Attendance")
            print(f"2. View Student Attendance History")
            print(f"3. View Attendance by Date")
            print(f"4. Back to Main Menu")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-4): {CLR_END}").strip()
            
            if choice == '1':
                self.record_attendance()
            elif choice == '2':
                self.view_student_attendance()
            elif choice == '3':
                self.view_attendance_by_date()
            elif choice == '4':
                break
            else:
                print_error("Invalid option. Please enter a number between 1 and 4.")

    def record_attendance(self):
        print_header("RECORD ATTENDANCE")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)
        
        date_str = input(f"{CLR_CYAN}Enter Date (YYYY-MM-DD) [Leave blank for today's date]: {CLR_END}").strip()
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
        else:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                print_error("Invalid date format. Use YYYY-MM-DD.")
                return

        status = get_validated_input(
            "Enter Status (Present/Absent/Late)", 
            lambda x: x.capitalize() in ('Present', 'Absent', 'Late'), 
            "Status must be 'Present', 'Absent', or 'Late'."
        )
        if status is None: return
        status = status.capitalize()

        try:
            self.db.record_attendance(student_id, date_str, status)
            print_success(f"Attendance recorded for Student ID {student_id} on {date_str}: {status}")
        except ValueError as e:
            print_error(str(e))

    def view_student_attendance(self):
        print_header("STUDENT ATTENDANCE HISTORY")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)

        student = self.db.get_student(student_id)
        if not student:
            print_error(f"Student ID {student_id} not found.")
            return

        print_info(f"Attendance History for: {student['name']}")
        records = self.db.get_student_attendance(student_id)
        
        headers = ["Date", "Status"]
        rows = [[r['date'], r['status']] for r in records]
        print_table(headers, rows)

        # Print statistics summary
        if records:
            total = len(records)
            presents = sum(1 for r in records if r['status'] == 'Present')
            lates = sum(1 for r in records if r['status'] == 'Late')
            absents = sum(1 for r in records if r['status'] == 'Absent')
            attendance_pct = ((presents + lates * 0.5) / total) * 100
            print(f"\n{CLR_BOLD}Summary: Present = {presents}, Late = {lates}, Absent = {absents} | Attendance Rate: {attendance_pct:.1f}%{CLR_END}")

    def view_attendance_by_date(self):
        print_header("ATTENDANCE BY DATE")
        date_str = input(f"{CLR_CYAN}Enter Date (YYYY-MM-DD) [Leave blank for today]: {CLR_END}").strip()
        if not date_str:
            date_str = datetime.now().strftime("%Y-%m-%d")
        else:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                print_error("Invalid date format. Use YYYY-MM-DD.")
                return

        records = self.db.get_attendance_by_date(date_str)
        headers = ["Student ID", "Student Name", "Status"]
        rows = [[r['student_id'], r['name'], r['status']] for r in records]
        print_table(headers, rows)

    # ==========================================
    # 5. REPORTS & EXPORTS MENU
    # ==========================================
    def menu_reports(self):
        while True:
            print_header("REPORTS & EXPORTS")
            print(f"1. Generate Student Transcript (TXT)")
            print(f"2. Export Student Directory (CSV)")
            print(f"3. Export Course Enrollment Roster (CSV)")
            print(f"4. Back to Main Menu")
            
            choice = input(f"\n{CLR_CYAN}Select an option (1-4): {CLR_END}").strip()
            
            if choice == '1':
                self.generate_transcript()
            elif choice == '2':
                self.export_student_directory()
            elif choice == '3':
                self.export_course_roster()
            elif choice == '4':
                break
            else:
                print_error("Invalid option. Please enter a number between 1 and 4.")

    def generate_transcript(self):
        print_header("GENERATE STUDENT TRANSCRIPT")
        
        student_id_str = get_validated_input(
            "Enter Student ID", 
            lambda x: x.isdigit(), 
            "Student ID must be a numeric integer."
        )
        if student_id_str is None: return
        student_id = int(student_id_str)

        student = self.db.get_student(student_id)
        if not student:
            print_error(f"Student ID {student_id} not found.")
            return

        enrollments = self.db.get_student_enrollments(student_id)
        grades = self.db.get_student_grades(student_id)
        gpa = GradeCalculator.calculate_gpa(grades)

        try:
            file_path = ReportGenerator.generate_student_transcript(student, enrollments, grades, gpa)
            print_success(f"Transcript generated successfully!")
            print_info(f"File saved to: {os.path.abspath(file_path)}")
        except Exception as e:
            print_error(f"Failed to generate transcript: {e}")

    def export_student_directory(self):
        print_header("EXPORT STUDENT DIRECTORY")
        students = self.db.get_all_students()
        
        if not students:
            print_error("No student records available to export.")
            return

        file_path = "reports/student_list.csv"
        try:
            saved_path = ReportGenerator.export_students_to_csv(students, file_path)
            print_success("Student directory exported successfully!")
            print_info(f"CSV saved to: {os.path.abspath(saved_path)}")
        except Exception as e:
            print_error(f"Failed to export CSV: {e}")

    def export_course_roster(self):
        print_header("EXPORT COURSE ROSTER")
        course_code = input(f"{CLR_CYAN}Enter Course Code: {CLR_END}").strip().upper()
        
        course = self.db.get_course(course_code)
        if not course:
            print_error(f"Course '{course_code}' not found.")
            return

        roster = self.db.get_course_enrollments(course_code)
        if not roster:
            print_warning(f"No students enrolled in course '{course_code}' to export.")
            return

        try:
            saved_path = ReportGenerator.export_course_roster_to_csv(course, roster)
            print_success(f"Course '{course_code}' roster exported successfully!")
            print_info(f"CSV saved to: {os.path.abspath(saved_path)}")
        except Exception as e:
            print_error(f"Failed to export roster: {e}")


if __name__ == '__main__':
    app = StudentManagementApp()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n")
        print_info("Program interrupted by user. Exiting.")
        sys.exit(0)
