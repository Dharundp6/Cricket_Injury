"""
Cricket Injury Prevention System - Flask Web Application
Provides both image upload analysis and live webcam detection
"""

from flask import Flask, render_template, Response, request, jsonify
from flask_cors import CORS
import cv2
import mediapipe as mp
import numpy as np
import base64
import os
from werkzeug.utils import secure_filename

from angle_calculation import calculate_angle
from injury_prediction import assess_injury_risk
from cricket_rules import cricket_specific_analysis
from fatigue_analysis import analyze_fatigue

app = Flask(__name__,
            template_folder='../frontend',
            static_folder='../static')
CORS(app)

# Configure upload folder
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# MediaPipe setup
mp_pose = mp.solutions.pose
mp_draw = mp.solutions.drawing_utils

# Angle smoothing for live detection
angle_history = {}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def smooth_angle(joint_name, new_angle, alpha=0.7):
    """Exponential Moving Average smoothing for angles"""
    if joint_name not in angle_history:
        angle_history[joint_name] = new_angle
    else:
        angle_history[joint_name] = alpha * angle_history[joint_name] + (1 - alpha) * new_angle
    return angle_history[joint_name]

def extract_landmarks(results):
    """Extract body landmarks from MediaPipe results"""
    if not results.pose_landmarks:
        return None

    lm = results.pose_landmarks.landmark

    # Head / Neck
    nose = [lm[mp_pose.PoseLandmark.NOSE].x, lm[mp_pose.PoseLandmark.NOSE].y]
    l_shoulder = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER].x, lm[mp_pose.PoseLandmark.LEFT_SHOULDER].y]
    r_shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].x, lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].y]
    neck_mid = [(l_shoulder[0] + r_shoulder[0]) / 2, (l_shoulder[1] + r_shoulder[1]) / 2]

    # Arms
    l_elbow = [lm[mp_pose.PoseLandmark.LEFT_ELBOW].x, lm[mp_pose.PoseLandmark.LEFT_ELBOW].y]
    r_elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW].x, lm[mp_pose.PoseLandmark.RIGHT_ELBOW].y]
    l_wrist = [lm[mp_pose.PoseLandmark.LEFT_WRIST].x, lm[mp_pose.PoseLandmark.LEFT_WRIST].y]
    r_wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST].x, lm[mp_pose.PoseLandmark.RIGHT_WRIST].y]
    l_finger = [lm[mp_pose.PoseLandmark.LEFT_INDEX].x, lm[mp_pose.PoseLandmark.LEFT_INDEX].y]
    r_finger = [lm[mp_pose.PoseLandmark.RIGHT_INDEX].x, lm[mp_pose.PoseLandmark.RIGHT_INDEX].y]

    # Legs
    l_hip = [lm[mp_pose.PoseLandmark.LEFT_HIP].x, lm[mp_pose.PoseLandmark.LEFT_HIP].y]
    r_hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP].x, lm[mp_pose.PoseLandmark.RIGHT_HIP].y]
    l_knee = [lm[mp_pose.PoseLandmark.LEFT_KNEE].x, lm[mp_pose.PoseLandmark.LEFT_KNEE].y]
    r_knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE].x, lm[mp_pose.PoseLandmark.RIGHT_KNEE].y]
    l_ankle = [lm[mp_pose.PoseLandmark.LEFT_ANKLE].x, lm[mp_pose.PoseLandmark.LEFT_ANKLE].y]
    r_ankle = [lm[mp_pose.PoseLandmark.RIGHT_ANKLE].x, lm[mp_pose.PoseLandmark.RIGHT_ANKLE].y]
    l_foot = [lm[mp_pose.PoseLandmark.LEFT_FOOT_INDEX].x, lm[mp_pose.PoseLandmark.LEFT_FOOT_INDEX].y]
    r_foot = [lm[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX].x, lm[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX].y]

    return {
        'nose': nose, 'neck_mid': neck_mid,
        'l_shoulder': l_shoulder, 'r_shoulder': r_shoulder,
        'l_elbow': l_elbow, 'r_elbow': r_elbow,
        'l_wrist': l_wrist, 'r_wrist': r_wrist,
        'l_finger': l_finger, 'r_finger': r_finger,
        'l_hip': l_hip, 'r_hip': r_hip,
        'l_knee': l_knee, 'r_knee': r_knee,
        'l_ankle': l_ankle, 'r_ankle': r_ankle,
        'l_foot': l_foot, 'r_foot': r_foot
    }

def calculate_all_angles(landmarks, use_smoothing=False):
    """Calculate all joint angles from landmarks"""
    lm = landmarks

    neck_angle = calculate_angle(lm['l_shoulder'], lm['neck_mid'], lm['nose'])
    r_elbow_angle = calculate_angle(lm['r_shoulder'], lm['r_elbow'], lm['r_wrist'])
    l_elbow_angle = calculate_angle(lm['l_shoulder'], lm['l_elbow'], lm['l_wrist'])
    r_wrist_angle = calculate_angle(lm['r_elbow'], lm['r_wrist'], lm['r_finger'])
    l_wrist_angle = calculate_angle(lm['l_elbow'], lm['l_wrist'], lm['l_finger'])
    r_hip_angle = calculate_angle(lm['r_shoulder'], lm['r_hip'], lm['r_knee'])
    l_hip_angle = calculate_angle(lm['l_shoulder'], lm['l_hip'], lm['l_knee'])
    r_knee_angle = calculate_angle(lm['r_hip'], lm['r_knee'], lm['r_ankle'])
    l_knee_angle = calculate_angle(lm['l_hip'], lm['l_knee'], lm['l_ankle'])
    r_ankle_angle = calculate_angle(lm['r_knee'], lm['r_ankle'], lm['r_foot'])
    l_ankle_angle = calculate_angle(lm['l_knee'], lm['l_ankle'], lm['l_foot'])

    if use_smoothing:
        neck_angle = smooth_angle("neck", neck_angle)
        r_elbow_angle = smooth_angle("r_elbow", r_elbow_angle)
        r_wrist_angle = smooth_angle("r_wrist", r_wrist_angle)
        r_hip_angle = smooth_angle("r_hip", r_hip_angle)
        r_knee_angle = smooth_angle("r_knee", r_knee_angle)
        r_ankle_angle = smooth_angle("r_ankle", r_ankle_angle)

    return {
        'neck': neck_angle,
        'right_elbow': r_elbow_angle,
        'left_elbow': l_elbow_angle,
        'right_wrist': r_wrist_angle,
        'left_wrist': l_wrist_angle,
        'right_hip': r_hip_angle,
        'left_hip': l_hip_angle,
        'right_knee': r_knee_angle,
        'left_knee': l_knee_angle,
        'right_ankle': r_ankle_angle,
        'left_ankle': l_ankle_angle
    }

def analyze_pose(image, use_smoothing=False):
    """Analyze pose from image and return results"""
    with mp_pose.Pose(static_image_mode=not use_smoothing,
                      min_detection_confidence=0.5,
                      min_tracking_confidence=0.5) as pose:

        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_image)

        if not results.pose_landmarks:
            return None, image

        # Draw skeleton on image
        annotated_image = image.copy()
        mp_draw.draw_landmarks(
            annotated_image,
            results.pose_landmarks,
            mp_pose.POSE_CONNECTIONS,
            mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
            mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
        )

        # Extract landmarks and calculate angles
        landmarks = extract_landmarks(results)
        if not landmarks:
            return None, annotated_image

        angles = calculate_all_angles(landmarks, use_smoothing)

        # Prepare joint angles for injury assessment (using right side primarily)
        joint_angles = {
            "elbow": angles['right_elbow'],
            "shoulder": angles['right_hip'],  # Using hip angle as shoulder rotation proxy
            "wrist": angles['right_wrist'],
            "hip": angles['right_hip'],
            "knee": angles['right_knee'],
            "ankle": angles['right_ankle']
        }

        # Assess injury risk
        risk_level, risk_details, risk_color = assess_injury_risk(joint_angles)

        # Get cricket-specific alerts
        cricket_alerts = cricket_specific_analysis(joint_angles)

        # Analyze fatigue (for live mode)
        fatigue_warning = analyze_fatigue(risk_level) if use_smoothing else None

        # Draw info on image
        y = 30
        cv2.putText(annotated_image, f"INJURY RISK: {risk_level}", (10, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, risk_color, 2)

        # Convert BGR color to RGB for display
        display_color = (risk_color[2], risk_color[1], risk_color[0])

        return {
            'angles': {k: round(v, 1) for k, v in angles.items()},
            'risk_level': risk_level,
            'risk_details': risk_details,
            'risk_color': f'rgb{display_color}',
            'cricket_alerts': cricket_alerts,
            'fatigue_warning': fatigue_warning
        }, annotated_image


# Global camera object for live streaming
camera = None

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera

def release_camera():
    global camera
    if camera is not None:
        camera.release()
        camera = None

def generate_frames():
    """Generator for live video streaming with pose detection"""
    cam = get_camera()

    with mp_pose.Pose(static_image_mode=False,
                      min_detection_confidence=0.5,
                      min_tracking_confidence=0.5) as pose:
        while True:
            success, frame = cam.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(rgb)

            if results.pose_landmarks:
                # Draw skeleton
                mp_draw.draw_landmarks(
                    frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS,
                    mp_draw.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                    mp_draw.DrawingSpec(color=(0, 0, 255), thickness=2)
                )

                # Extract and analyze
                landmarks = extract_landmarks(results)
                if landmarks:
                    angles = calculate_all_angles(landmarks, use_smoothing=True)

                    joint_angles = {
                        "elbow": angles['right_elbow'],
                        "shoulder": angles['right_hip'],
                        "wrist": angles['right_wrist'],
                        "hip": angles['right_hip'],
                        "knee": angles['right_knee'],
                        "ankle": angles['right_ankle']
                    }

                    risk_level, risk_details, risk_color = assess_injury_risk(joint_angles)

                    # Display angles
                    y = 30
                    angle_texts = [
                        f"Neck: {int(angles['neck'])}",
                        f"R.Elbow: {int(angles['right_elbow'])}",
                        f"R.Wrist: {int(angles['right_wrist'])}",
                        f"R.Hip: {int(angles['right_hip'])}",
                        f"R.Knee: {int(angles['right_knee'])}",
                        f"R.Ankle: {int(angles['right_ankle'])}"
                    ]

                    for text in angle_texts:
                        cv2.putText(frame, text, (10, y),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
                        y += 22

                    # Display risk level
                    cv2.putText(frame, f"INJURY RISK: {risk_level}", (350, 30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, risk_color, 2)

                    # Display warnings
                    y_warn = 60
                    for detail in risk_details[:3]:  # Show top 3 warnings
                        cv2.putText(frame, detail[:50], (350, y_warn),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, risk_color, 1)
                        y_warn += 18

            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()

            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')


# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Live video streaming route"""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/stop_camera', methods=['POST'])
def stop_camera():
    """Stop the camera"""
    release_camera()
    angle_history.clear()
    return jsonify({'status': 'success', 'message': 'Camera stopped'})

@app.route('/analyze_image', methods=['POST'])
def analyze_image():
    """Analyze uploaded image for injury risk"""
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, gif, webp'}), 400

    try:
        # Read image
        file_bytes = np.frombuffer(file.read(), np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if image is None:
            return jsonify({'error': 'Could not read image'}), 400

        # Analyze pose
        analysis_result, annotated_image = analyze_pose(image)

        if analysis_result is None:
            return jsonify({'error': 'No person detected in image. Please upload an image with a visible person.'}), 400

        # Encode annotated image to base64
        _, buffer = cv2.imencode('.jpg', annotated_image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')

        return jsonify({
            'success': True,
            'annotated_image': f'data:image/jpeg;base64,{img_base64}',
            'analysis': analysis_result
        })

    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'Cricket Injury Prevention System'})


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Cricket Injury Prevention System")
    print("  Open http://localhost:5000 in your browser")
    print("="*60 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)
