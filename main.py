import tkinter as tk
from auth.authentication import FaceAuthentication
from interview.interview import InterviewApp
from reporting.report_generator import ReportGenerator
from database.database import Database
import os

def main():
    # Setup database
    db = Database()

    # Authenticate the user
    auth = FaceAuthentication()
    student_name, student_roll, student_branch = auth.capture_and_recognize()

    if student_name:
        print(f"Authenticated: {student_name}")
        # Fetch full student details from the database
        # For this example, we'll use dummy data if not found
        student_record = db.conn.execute("SELECT * FROM students WHERE name=?", (student_name,)).fetchone()
        if student_record:
            student_id, _, student_roll, student_branch = student_record
        else:
            student_id = db.add_student(student_name, "N/A", "N/A")
            student_roll, student_branch = "N/A", "N/A"

        # Start the interview
        root = tk.Tk()
        app = InterviewApp(root, student_name, student_roll, student_branch)
        root.mainloop()

        # After the interview, generate the report
        # In a real app, you'd collect the analysis results from the InterviewApp instance
        # For now, we'll use dummy data
        student_info = {
            "name": student_name,
            "roll_number": student_roll,
            "branch": student_branch
        }
        interview_results = {
            "Eye Contact Percentage": "85%",
            "Dominant Emotion": "Neutral",
            "Speech Pace (WPM)": "150",
            "Filler Words": "5",
            "Cheating Warnings": "2"
        }
        
        report_filename = f"reports/interview_report_{student_name.replace(' ', '_')}.pdf"
        if not os.path.exists('reports'):
            os.makedirs('reports')
            
        report_generator = ReportGenerator(filename=report_filename)
        report_generator.generate_report(student_info, interview_results)

        # Save interview data to the database
        db.conn.execute("""
            INSERT INTO interviews (student_id, report_path)
            VALUES (?, ?)
        """, (student_id, report_filename))
        db.conn.commit()
    else:
        print("Authentication failed.")

    db.conn.close()

if __name__ == '__main__':
    main()
