import tkinter as tk
from tkinter import messagebox
import cv2
import os
import threading
import pyttsx3
import speech_recognition as sr
from deepface import DeepFace
import numpy as np
from PIL import Image, ImageTk
from analysis.behavior_analysis import BehaviorAnalysis
from analysis.cheating_detection import CheatingDetection

class InterviewApp:
    def __init__(self, root, student_name, student_roll, student_branch):
        self.root = root
        self.root.title("AI Video Interview")
        self.student_name = student_name
        self.student_roll = student_roll
        self.student_branch = student_branch

        self.video_capture = cv2.VideoCapture(0)
        self.is_recording = False
        self.video_writer = None
        self.audio_recorder = None
        self.frames = []
        self.analysis_results = []

        self.behavior_analyzer = BehaviorAnalysis()
        self.cheating_detector = CheatingDetection()

        self.questions = [
            "Tell me about yourself.",
            "What are your strengths and weaknesses?",
            "Why do you want to work for our company?",
            "Describe a challenging situation you faced and how you handled it.",
            "What are your future goals?"
        ]
        self.current_question_index = 0
        self.warnings = 0

        self.setup_ui()
        self.update_camera()

    def setup_ui(self):
        # Student Info
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=10)
        tk.Label(info_frame, text=f"Name: {self.student_name}").pack(side=tk.LEFT, padx=10)
        tk.Label(info_frame, text=f"Roll No: {self.student_roll}").pack(side=tk.LEFT, padx=10)
        tk.Label(info_frame, text=f"Branch: {self.student_branch}").pack(side=tk.LEFT, padx=10)

        # Video Frame
        self.video_label = tk.Label(self.root)
        self.video_label.pack()

        # Question and Warning Labels
        self.question_label = tk.Label(self.root, text="", font=("Helvetica", 16))
        self.question_label.pack(pady=20)
        self.warnings_label = tk.Label(self.root, text="Warnings: 0", font=("Helvetica", 12), fg="red")
        self.warnings_label.pack()

        # Controls
        controls_frame = tk.Frame(self.root)
        controls_frame.pack()
        self.start_button = tk.Button(controls_frame, text="Start Interview", command=self.start_interview)
        self.start_button.pack(side=tk.LEFT, padx=5)
        self.next_button = tk.Button(controls_frame, text="Next Question", command=self.next_question, state=tk.DISABLED)
        self.next_button.pack(side=tk.LEFT, padx=5)

    def update_camera(self):
        ret, frame = self.video_capture.read()
        if ret:
            if self.is_recording:
                self.frames.append(frame)
                
                # Perform analysis
                analysis_result = self.behavior_analyzer.analyze_frame(frame)
                is_cheating, warnings = self.cheating_detector.detect_cheating(frame)
                
                self.analysis_results.append(analysis_result)
                self.warnings = warnings
                self.warnings_label.config(text=f"Warnings: {self.warnings}")
                
                if self.warnings > self.cheating_detector.max_warnings:
                    self.disqualify()

            cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
        self.root.after(10, self.update_camera)

    def start_interview(self):
        self.is_recording = True
        self.start_button.config(state=tk.DISABLED)
        self.next_button.config(state=tk.NORMAL)
        self.ask_question()

    def ask_question(self):
        if self.current_question_index < len(self.questions):
            question = self.questions[self.current_question_index]
            self.question_label.config(text=question)
            threading.Thread(target=self.speak_question, args=(question,)).start()
            threading.Thread(target=self.listen_for_answer).start()
        else:
            self.end_interview()

    def speak_question(self, text):
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()

    def listen_for_answer(self):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            print("Listening...")
            audio = r.listen(source)
            try:
                text = r.recognize_google(audio)
                print(f"Transcript: {text}")
                # Save transcript
            except sr.UnknownValueError:
                print("Could not understand audio")
            except sr.RequestError as e:
                print(f"Could not request results; {e}")

    def next_question(self):
        self.current_question_index += 1
        self.ask_question()

    def end_interview(self):
        self.is_recording = False
        messagebox.showinfo("Interview Complete", "Thank you for completing the interview.")
        self.root.destroy()
        # Here you would save the video, audio, and analysis results
        # and then generate the report.

    def disqualify(self):
        self.is_recording = False
        messagebox.showerror("Disqualified", "You have been disqualified due to excessive warnings.")
        self.root.destroy()

if __name__ == '__main__':
    root = tk.Tk()
    app = InterviewApp(root, "John Doe", "12345", "Computer Science")
    root.mainloop()
