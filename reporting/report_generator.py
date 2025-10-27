from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

class ReportGenerator:
    def __init__(self, filename="interview_report.pdf"):
        self.filename = filename
        self.c = canvas.Canvas(self.filename, pagesize=letter)
        self.width, self.height = letter

    def generate_report(self, student_info, interview_results):
        # Title
        self.c.setFont("Helvetica-Bold", 24)
        self.c.drawString(1 * inch, self.height - 1 * inch, "Interview Report")

        # Student Info
        self.c.setFont("Helvetica", 12)
        y_position = self.height - 1.5 * inch
        self.c.drawString(1 * inch, y_position, f"Name: {student_info['name']}")
        y_position -= 0.25 * inch
        self.c.drawString(1 * inch, y_position, f"Roll No: {student_info['roll_number']}")
        y_position -= 0.25 * inch
        self.c.drawString(1 * inch, y_position, f"Branch: {student_info['branch']}")

        # Interview Results
        y_position -= 0.5 * inch
        self.c.setFont("Helvetica-Bold", 16)
        self.c.drawString(1 * inch, y_position, "Interview Analysis")
        
        y_position -= 0.25 * inch
        self.c.setFont("Helvetica", 12)
        for key, value in interview_results.items():
            self.c.drawString(1.2 * inch, y_position, f"{key}: {value}")
            y_position -= 0.25 * inch

        self.c.save()
        print(f"Report saved as {self.filename}")

if __name__ == '__main__':
    student_info = {
        "name": "John Doe",
        "roll_number": "12345",
        "branch": "Computer Science"
    }
    interview_results = {
        "Eye Contact Percentage": "85%",
        "Dominant Emotion": "Neutral",
        "Speech Pace (WPM)": "150",
        "Filler Words": "5",
        "Cheating Warnings": "2"
    }
    report_generator = ReportGenerator()
    report_generator.generate_report(student_info, interview_results)
