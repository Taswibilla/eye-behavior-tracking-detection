from flask import Flask, render_template, Response, jsonify,Blueprint
import cv2
import dlib
import numpy as np
import os

app2_blueprint = Blueprint('app2', __name__, template_folder='templates')

shape_predictor_path = os.path.join(os.path.dirname(__file__), 'shape_predictor_68_face_landmarks.dat')

# Initialize dlib's face detector (HOG-based) and create the facial landmark predictor
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(shape_predictor_path)

# Define indexes for the left and right eye
(lStart, lEnd) = (36, 42)
(rStart, rEnd) = (42, 48)

directions = {"left_eye": "N/A", "right_eye": "N/A"}

def get_eye_region(landmarks, eye_points, frame):
    points = np.array([landmarks[i] for i in eye_points], dtype=np.int32)
    rect = cv2.boundingRect(points)
    (x, y, w, h) = rect
    eye_region = frame[y:y+h, x:x+w]
    points = points - points.min(axis=0)
    return eye_region, points, (x, y, w, h)

def detect_eye_direction(eye_region, eye_points, eye_box):
    mask = np.zeros(eye_region.shape[:2], dtype=np.uint8)
    cv2.fillPoly(mask, [eye_points], 255)
    
    # Apply the mask to the eye region
    eye = cv2.bitwise_and(eye_region, eye_region, mask=mask)
    
    # Convert to grayscale and find the pupil's position
    gray_eye = cv2.cvtColor(eye, cv2.COLOR_BGR2GRAY)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(gray_eye, mask=mask)
    
    (x, y, w, h) = eye_box
    pupil_x = min_loc[0] + x  # Add the offset to the original eye box position
    eye_center_x = x + w // 2
    
    # Determine the direction based on the pupil's position
    if pupil_x < eye_center_x:
        return "left"
    else:
        return "right"

def generate_frames():
    global directions
    cap = cv2.VideoCapture(0)
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = detector(gray)
            
            for face in faces:
                landmarks = predictor(gray, face)
                landmarks = [(p.x, p.y) for p in landmarks.parts()]
                
                left_eye_region, left_eye_points, left_eye_box = get_eye_region(landmarks, range(lStart, lEnd), frame)
                right_eye_region, right_eye_points, right_eye_box = get_eye_region(landmarks, range(rStart, rEnd), frame)
                
                left_direction = detect_eye_direction(left_eye_region, left_eye_points, left_eye_box)
                right_direction = detect_eye_direction(right_eye_region, right_eye_points, right_eye_box)
                
                directions["left_eye"] = left_direction
                directions["right_eye"] = right_direction
                
                # Draw the eye regions
                for (x, y) in left_eye_points:
                    cv2.circle(left_eye_region, (x, y), 1, (0, 255, 0), -1)
                for (x, y) in right_eye_points:
                    cv2.circle(right_eye_region, (x, y), 1, (0, 255, 0), -1)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
            
    cap.release()

@app2_blueprint.route('/')
def index():
    return render_template('index.html')

@app2_blueprint.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app2_blueprint.route('/get_directions')
def get_directions():
    return jsonify(directions)

