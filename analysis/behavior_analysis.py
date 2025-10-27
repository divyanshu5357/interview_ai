import cv2
import mediapipe as mp
from deepface import DeepFace

class BehaviorAnalysis:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

    def analyze_frame(self, frame):
        # Convert the BGR image to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Process the frame with MediaPipe Face Mesh
        results = self.face_mesh.process(rgb_frame)

        analysis_results = {
            "eye_contact": False,
            "emotion": None,
            "attention": False
        }

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                analysis_results["attention"] = True # Student is in the frame
                # A simple heuristic for eye contact: check if the iris landmarks are roughly centered.
                # This is a simplification and a more robust method would be needed for accurate gaze tracking.
                # For this example, we'll just assume eye contact if the face is detected.
                analysis_results["eye_contact"] = True


            # Emotion analysis using DeepFace
            try:
                emotion_analysis = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
                # The result of DeepFace.analyze is a list of dictionaries, one for each face.
                # Since we have one face, we take the first element.
                if isinstance(emotion_analysis, list) and len(emotion_analysis) > 0:
                    analysis_results["emotion"] = emotion_analysis[0]['dominant_emotion']
            except Exception as e:
                print(f"Error in emotion analysis: {e}")


        return analysis_results

if __name__ == '__main__':
    analysis = BehaviorAnalysis()
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        success, image = cap.read()
        if not success:
            break

        results = analysis.analyze_frame(image)
        print(results)

        cv2.imshow('MediaPipe Face Mesh', image)
        if cv2.waitKey(5) & 0xFF == 27:
            break
    cap.release()
