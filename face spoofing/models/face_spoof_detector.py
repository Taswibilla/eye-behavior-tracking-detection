import face_recognition
import cv2

class FaceSpoofDetector:
    def __init__(self):
        self.original_image_encoding = None

    def set_original_image(self, image_path):
        image = face_recognition.load_image_file(image_path)
        face_locations = face_recognition.face_locations(image)
        if len(face_locations) == 0:
            raise ValueError("No face detected in the original image.")
        self.original_image_encoding = face_recognition.face_encodings(image, known_face_locations=face_locations)[0]

    def detect_spoof(self, frame):
        face_locations = face_recognition.face_locations(frame)
        if len(face_locations) == 0:
            return True, frame  # No face detected in the frame
        
        face_encodings = face_recognition.face_encodings(frame, known_face_locations=face_locations)
        matches = face_recognition.compare_faces([self.original_image_encoding], face_encodings[0])

        if not matches[0]:
            return True, frame  # Face does not match the original face
        
        (top, right, bottom, left) = face_locations[0]
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
        
        return False, frame  # No spoof detected
