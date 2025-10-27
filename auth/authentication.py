import cv2
from deepface import DeepFace
import os

class FaceAuthentication:
    def __init__(self, db_path='students.db', faces_dir='faces'):
        self.db_path = db_path
        self.faces_dir = faces_dir
        if not os.path.exists(self.faces_dir):
            os.makedirs(self.faces_dir)

    def capture_and_recognize(self):
        cap = cv2.VideoCapture(0)
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            try:
                # Use DeepFace to find faces and recognize them
                dfs = DeepFace.find(img_path=frame, db_path=self.faces_dir, enforce_detection=False)
                for df in dfs:
                    if not df.empty:
                        identity = df['identity'].iloc[0]
                        student_name = os.path.basename(os.path.dirname(identity))
                        # Here you would typically look up the student's full info in the database
                        # For this example, we'll just use the name from the folder structure
                        return student_name, "12345", "Computer Science" # Dummy data
            except Exception as e:
                print(f"Error in face recognition: {e}")


            cv2.imshow('Authentication', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        return None, None, None

if __name__ == '__main__':
    auth = FaceAuthentication()
    student_name, student_roll, student_branch = auth.capture_and_recognize()
    if student_name:
        print(f"Authenticated: {student_name}, {student_roll}, {student_branch}")
        # Launch the interview application for this student
        # from interview import InterviewApp
        # import tkinter as tk
        # root = tk.Tk()
        # app = InterviewApp(root, student_name, student_roll, student_branch)
        # root.mainloop()
