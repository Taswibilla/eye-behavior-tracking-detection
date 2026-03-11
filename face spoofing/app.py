from flask import Flask, request, jsonify, render_template, redirect, url_for
import os
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from models.face_spoof_detector import FaceSpoofDetector
import threading
import time

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Ensure the upload directory exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

spoof_detector = FaceSpoofDetector()
exam_active = False
exam_start_time = None

def monitor_exam():
    global exam_active, exam_start_time
    while exam_active:
        current_time = time.time()
        if exam_start_time and (current_time - exam_start_time) > 40:
            exam_active = False
            break
        time.sleep(1)

@app.route('/')
def index():
    return render_template('index.html', exam_active=exam_active)

@app.route('/upload', methods=['POST'])
def upload_image():
    global exam_active, exam_start_time
    if 'originalImage' not in request.files:
        return jsonify(success=False, message='No file part')
    
    file = request.files['originalImage']
    if file.filename == '':
        return jsonify(success=False, message='No selected file')
    
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    try:
        spoof_detector.set_original_image(file_path)
    except ValueError as e:
        return jsonify(success=False, message=str(e))
    
    exam_active = True
    exam_start_time = time.time()
    
    threading.Thread(target=monitor_exam).start()
    
    return jsonify(success=True)

@app.route('/verify', methods=['POST'])
def verify_frame():
    if not exam_active:
        return redirect(url_for('exam_stopped'))
    
    if 'frame' not in request.files:
        return jsonify(success=False, message='No frame data')
    
    file = request.files['frame']
    file_bytes = np.frombuffer(file.read(), np.uint8)
    frame = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
    
    is_spoof, frame_with_rectangle = spoof_detector.detect_spoof(frame)
    
    _, buffer = cv2.imencode('.jpg', frame_with_rectangle)
    frame_with_rectangle_bytes = buffer.tobytes()
    
    if is_spoof:
        exam_active = False
    
    return jsonify(success=not is_spoof, frame=frame_with_rectangle_bytes.decode('latin1'))

@app.route('/exam_stopped')
def exam_stopped():
    return render_template('exam_stopped.html')

def run_facespoofing_app():
    port = int(os.environ.get('FLASK_RUN_PORT', 5002))
    app.run(debug=True, port=port, use_reloader=False)

if __name__ == '__main__':
    run_facespoofing_app() # Default port for standalone run
