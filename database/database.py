import sqlite3

class Database:
    def __init__(self, db_path='students.db'):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    roll_number TEXT NOT NULL,
                    branch TEXT NOT NULL
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS interviews (
                    id INTEGER PRIMARY KEY,
                    student_id INTEGER,
                    video_path TEXT,
                    audio_path TEXT,
                    transcript_path TEXT,
                    report_path TEXT,
                    FOREIGN KEY(student_id) REFERENCES students(id)
                )
            """)

    def add_student(self, name, roll_number, branch):
        with self.conn:
            cursor = self.conn.execute("INSERT INTO students (name, roll_number, branch) VALUES (?, ?, ?)",
                                     (name, roll_number, branch))
            return cursor.lastrowid

    def get_student_by_id(self, student_id):
        with self.conn:
            cursor = self.conn.execute("SELECT * FROM students WHERE id = ?", (student_id,))
            return cursor.fetchone()

if __name__ == '__main__':
    db = Database()
    student_id = db.add_student("John Doe", "12345", "Computer Science")
    print(f"Added student with ID: {student_id}")
    print(db.get_student_by_id(student_id))
