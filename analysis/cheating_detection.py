import cv2
import mediapipe as mp
import numpy as np

class CheatingDetection:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.warnings = 0
        self.max_warnings = 5

    def detect_cheating(self, frame):
        # Convert the BGR image to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img_h, img_w, _ = frame.shape
        
        # Process the frame with MediaPipe Face Mesh
        results = self.face_mesh.process(rgb_frame)

        cheating_detected = False

        if results.multi_face_landmarks:
            for face_landmarks in results.multi_face_landmarks:
                # Head Pose Estimation (simplified)
                face_3d = []
                face_2d = []

                for idx, lm in enumerate(face_landmarks.landmark):
                    if idx in [33, 263, 1, 61, 291, 199]: # Key facial landmarks for pose
                        x, y = int(lm.x * img_w), int(lm.y * img_h)
                        face_2d.append([x, y])
                        face_3d.append([x, y, lm.z])
                
                face_2d = np.array(face_2d, dtype=np.float64)
                face_3d = np.array(face_3d, dtype=np.float64)

                # Camera matrix
                focal_length = 1 * img_w
                cam_matrix = np.array([ [focal_length, 0, img_h / 2],
                                        [0, focal_length, img_w / 2],
                                        [0, 0, 1]])
                
                # Distortion parameters
                dist_matrix = np.zeros((4, 1), dtype=np.float64)

                # Solve PnP
                success, rot_vec, trans_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)

                # Get rotational matrix
                rmat, _ = cv2.Rodrigues(rot_vec)

                # Get angles
                angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)
                x_angle, y_angle, z_angle = angles

                # Simple thresholding to detect looking away
                if y_angle > 20 or y_angle < -20 or x_angle > 20 or x_angle < -20:
                    cheating_detected = True
                    self.warnings += 1
                    # A beep sound can be played here
                    print("Warning: Cheating detected!")

                # Blink detection (simplified)
                # This would require tracking the eye aspect ratio (EAR)
                # For this example, we'll just check if the eyes are present
                # A more robust implementation is needed for real anti-spoofing
                
        return cheating_detected, self.warnings

if __name__ == '__main__':
    cheating_detector = CheatingDetection()
    cap = cv2.VideoCapture(0)

    while cap.isOpened():
        success, image = cap.read()
        if not success:
            break

        is_cheating, warnings = cheating_detector.detect_cheating(image)
        
        cv2.putText(image, f"Warnings: {warnings}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        if is_cheating:
            cv2.putText(image, "CHEATING!", (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)


        cv2.imshow('Cheating Detection', image)
        if cv2.waitKey(5) & 0xFF == 27:
            break
            
    cap.release()
