import os
import shutil
import sqlite3
from deepface import DeepFace

class Migration:
    def __init__(self, db_path='students.db', faces_dir='faces'):
        self.db_path = db_path
        self.faces_dir = faces_dir
        self.conn = sqlite3.connect(db_path)

    def add_student(self, name, roll_number, branch, images_paths):
        # Add student to the database
        cursor = self.conn.execute("INSERT INTO students (name, roll_number, branch) VALUES (?, ?, ?)",
                                 (name, roll_number, branch))
        student_id = cursor.lastrowid
        self.conn.commit()

        # Create a directory for the student's face images
        student_face_dir = os.path.join(self.faces_dir, name)
        if not os.path.exists(student_face_dir):
            os.makedirs(student_face_dir)

        # Copy images to the directory
        for img_path in images_paths:
            shutil.copy(img_path, student_face_dir)

        # Represent the student's face for DeepFace
        try:
            # This will create a pickle file with the face embeddings
            DeepFace.find(img_path=images_paths[0], db_path=self.faces_dir)
            print(f"Successfully added and indexed student: {name}")
        except Exception as e:
            print(f"Error indexing face for {name}: {e}")

    def close_connection(self):
        self.conn.close()

if __name__ == '__main__':
    migration = Migration()
    
    # Example usage:
    # Create dummy image files for a new student
    # In a real application, these would be paths to actual image files
    dummy_images = ["dummy_face1.jpg", "dummy_face2.jpg"]
    for img_file in dummy_images:
        # Create a dummy image file for demonstration
        with open(img_file, 'w') as f:
            f.write("This is a dummy image.")

    migration.add_student("Jane Doe", "67890", "Electrical Engineering", dummy_images)
    
    # Clean up dummy files
    for img_file in dummy_images:
        os.remove(img_file)
        
    migration.close_connection()
