from flask import Flask, render_template, Response, redirect, url_for, Blueprint
import cv2
import os

app5_blueprint = Blueprint('app5', __name__, template_folder='templates')

# Global variable to control video capture
video_capture = None
is_running = False

# Object Detection Setup
thres = 0.45  # Threshold to detect object

classNames = []
classFile = os.path.join(os.path.dirname(__file__), 'coco.names')
with open(classFile, 'rt') as f:
    classNames = f.read().rstrip('\n').split('\n')

configPath = os.path.join(os.path.dirname(__file__), 'ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt')
weightsPath = os.path.join(os.path.dirname(__file__), 'frozen_inference_graph.pb')

net = cv2.dnn_DetectionModel(weightsPath, configPath)
net.setInputSize(320, 320)
net.setInputScale(1.0 / 127.5)
net.setInputMean((127.5, 127.5, 127.5))
net.setInputSwapRB(True)

def generate_frames():
    global video_capture, is_running

    while is_running:
        success, img = video_capture.read()
        if not success:
            break

        classIds, confs, bbox = net.detect(img, confThreshold=thres)

        if len(classIds) != 0:
            for classId, confidence, box in zip(classIds.flatten(), confs.flatten(), bbox):
                cv2.rectangle(img, box, color=(0, 255, 0), thickness=2)
                cv2.putText(img, classNames[classId - 1].upper(), (box[0] + 10, box[1] + 30),
                            cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(img, str(round(confidence * 100, 2)), (box[0] + 200, box[1] + 30),
                            cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)

        ret, buffer = cv2.imencode('.jpg', img)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app5_blueprint.route('/')
def index():
    return render_template('index.html')

@app5_blueprint.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app5_blueprint.route('/start_video')
def start_video():
    global video_capture, is_running
    if video_capture is None:
        video_capture = cv2.VideoCapture(0)
    if not is_running:
        is_running = True
    return redirect(url_for('app5.index'))

@app5_blueprint.route('/stop_video')
def stop_video():
    global video_capture, is_running
    if video_capture is not None:
        is_running = False
        video_capture.release()
        video_capture = None
    return redirect(url_for('app5.index'))
