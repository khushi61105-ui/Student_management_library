import csv
import os
from datetime import datetime
from models import GradeCalculator

class ReportGenerator:
    @staticmethod
    def generate_student_transcript(student, enrollments, grades, gpa, output_dir="reports"):
        """Generates a text transcript (report card) for a student."""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        filename = f"transcript_{student['id']}_{student['name'].replace(' ', '_')}.txt"
        file_path = os.path.join(output_dir, filename)

        # Prepare course grade information
        grade_map = {g['course_code']: g for g in grades}

        with open(file_path, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write(" " * 18 + "OFFICIAL ACADEMIC TRANSCRIPT\n")
            f.write("=" * 60 + "\n\n")
            
            f.write(f"Student ID   : {student['id']}\n")
            f.write(f"Student Name : {student['name']}\n")
            f.write(f"Email        : {student['email']}\n")
            f.write(f"Phone        : {student['phone'] or 'N/A'}\n")
            f.write(f"Age          : {student['age'] or 'N/A'}\n")
            f.write(f"Enroll Date  : {student['enrollment_date']}\n")
            f.write(f"Report Date  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("-" * 60 + "\n")
            f.write(f"{'Code':<10} {'Course Name':<28} {'Credits':<9} {'Score':<6} {'Grade':<5}\n")
            f.write("-" * 60 + "\n")
            
            total_credits = 0
            for e in enrollments:
                code = e['course_code']
                name = e['course_name']
                credits = e['credits']
                total_credits += credits
                
                grade_info = grade_map.get(code)
                if grade_info:
                    score_str = f"{grade_info['score']:.1f}"
                    grade_str = grade_info['grade_letter']
                else:
                    score_str = "N/A"
                    grade_str = "N/A"
                
                f.write(f"{code:<10} {name[:26]:<28} {credits:<9} {score_str:<6} {grade_str:<5}\n")
            
            f.write("-" * 60 + "\n")
            f.write(f"Total Enrolled Credits : {total_credits}\n")
            f.write(f"Cumulative GPA         : {gpa:.2f}\n")
            f.write("=" * 60 + "\n")

        return file_path

    @staticmethod
    def export_students_to_csv(students, file_path="reports/student_list.csv"):
        """Exports the list of students to a CSV file."""
        dir_name = os.path.dirname(file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name)

        fields = ["id", "name", "email", "phone", "age", "enrollment_date"]
        
        with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fields)
            writer.writeheader()
            for student in students:
                # Filter student dict to only contain required fields
                row = {f: student.get(f) for f in fields}
                writer.writerow(row)
        
        return file_path

    @staticmethod
    def export_course_roster_to_csv(course, roster, file_path=None):
        """Exports a course's enrollment roster to CSV."""
        if not file_path:
            filename = f"roster_{course['course_code']}.csv"
            file_path = os.path.join("reports", filename)

        dir_name = os.path.dirname(file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name)

        fields = ["id", "name", "email", "enrollment_date"]
        
        with open(file_path, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fields)
            writer.writeheader()
            for s in roster:
                row = {f: s.get(f) for f in fields}
                writer.writerow(row)
                
        return file_path
