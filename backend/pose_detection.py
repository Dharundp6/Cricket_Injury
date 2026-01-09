import cv2
import mediapipe as mp
from angle_calculation import calculate_angle
from injury_prediction import assess_injury_risk

# ================== ANGLE SMOOTHING ==================
angle_history = {}

def smooth_angle(joint_name, new_angle, alpha=0.7):
    """
    Exponential Moving Average smoothing
    alpha closer to 1 = smoother angle
    """
    if joint_name not in angle_history:
        angle_history[joint_name] = new_angle
    else:
        angle_history[joint_name] = (
            alpha * angle_history[joint_name]
            + (1 - alpha) * new_angle
        )
    return angle_history[joint_name]

# ================== MEDIAPIPE SETUP ==================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_draw = mp.solutions.drawing_utils

# ================== CAMERA SETUP ==================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

if not cap.isOpened():
    print("❌ Camera not accessible")
    exit()

# ================== MAIN LOOP ==================
while True:
    ret, frame = cap.read()
    if not ret or frame is None:
        continue

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(rgb)

    if results.pose_landmarks:
        lm = results.pose_landmarks.landmark

        # Draw skeleton
        mp_draw.draw_landmarks(
            frame, results.pose_landmarks, mp_pose.POSE_CONNECTIONS
        )

        # ================== COORDINATES ==================

        # Head / Neck
        nose = [lm[mp_pose.PoseLandmark.NOSE].x,
                lm[mp_pose.PoseLandmark.NOSE].y]

        l_shoulder = [lm[mp_pose.PoseLandmark.LEFT_SHOULDER].x,
                      lm[mp_pose.PoseLandmark.LEFT_SHOULDER].y]
        r_shoulder = [lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].x,
                      lm[mp_pose.PoseLandmark.RIGHT_SHOULDER].y]

        neck_mid = [(l_shoulder[0] + r_shoulder[0]) / 2,
                    (l_shoulder[1] + r_shoulder[1]) / 2]

        # Arms
        l_elbow = [lm[mp_pose.PoseLandmark.LEFT_ELBOW].x,
                   lm[mp_pose.PoseLandmark.LEFT_ELBOW].y]
        r_elbow = [lm[mp_pose.PoseLandmark.RIGHT_ELBOW].x,
                   lm[mp_pose.PoseLandmark.RIGHT_ELBOW].y]

        l_wrist = [lm[mp_pose.PoseLandmark.LEFT_WRIST].x,
                   lm[mp_pose.PoseLandmark.LEFT_WRIST].y]
        r_wrist = [lm[mp_pose.PoseLandmark.RIGHT_WRIST].x,
                   lm[mp_pose.PoseLandmark.RIGHT_WRIST].y]

        l_finger = [lm[mp_pose.PoseLandmark.LEFT_INDEX].x,
                    lm[mp_pose.PoseLandmark.LEFT_INDEX].y]
        r_finger = [lm[mp_pose.PoseLandmark.RIGHT_INDEX].x,
                    lm[mp_pose.PoseLandmark.RIGHT_INDEX].y]

        # Legs
        l_hip = [lm[mp_pose.PoseLandmark.LEFT_HIP].x,
                 lm[mp_pose.PoseLandmark.LEFT_HIP].y]
        r_hip = [lm[mp_pose.PoseLandmark.RIGHT_HIP].x,
                 lm[mp_pose.PoseLandmark.RIGHT_HIP].y]

        l_knee = [lm[mp_pose.PoseLandmark.LEFT_KNEE].x,
                  lm[mp_pose.PoseLandmark.LEFT_KNEE].y]
        r_knee = [lm[mp_pose.PoseLandmark.RIGHT_KNEE].x,
                  lm[mp_pose.PoseLandmark.RIGHT_KNEE].y]

        l_ankle = [lm[mp_pose.PoseLandmark.LEFT_ANKLE].x,
                   lm[mp_pose.PoseLandmark.LEFT_ANKLE].y]
        r_ankle = [lm[mp_pose.PoseLandmark.RIGHT_ANKLE].x,
                   lm[mp_pose.PoseLandmark.RIGHT_ANKLE].y]

        l_foot = [lm[mp_pose.PoseLandmark.LEFT_FOOT_INDEX].x,
                  lm[mp_pose.PoseLandmark.LEFT_FOOT_INDEX].y]
        r_foot = [lm[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX].x,
                  lm[mp_pose.PoseLandmark.RIGHT_FOOT_INDEX].y]

        # ================== ANGLES (SMOOTHED) ==================

        neck_angle = smooth_angle(
            "neck",
            calculate_angle(l_shoulder, neck_mid, nose)
        )

        r_elbow_angle = smooth_angle(
            "r_elbow",
            calculate_angle(r_shoulder, r_elbow, r_wrist)
        )

        r_wrist_angle = smooth_angle(
            "r_wrist",
            calculate_angle(r_elbow, r_wrist, r_finger)
        )

        r_hip_angle = smooth_angle(
            "r_hip",
            calculate_angle(r_shoulder, r_hip, r_knee)
        )

        r_knee_angle = smooth_angle(
            "r_knee",
            calculate_angle(r_hip, r_knee, r_ankle)
        )

        r_ankle_angle = smooth_angle(
            "r_ankle",
            calculate_angle(r_knee, r_ankle, r_foot)
        )

        # ================== INJURY PREDICTION ==================

        joint_angles = {
            "elbow": r_elbow_angle,
            "shoulder": r_hip_angle,
            "wrist": r_wrist_angle,
            "hip": r_hip_angle,
            "knee": r_knee_angle,
            "ankle": r_ankle_angle
        }

        risk_level, risk_details, risk_color = assess_injury_risk(joint_angles)

        # ================== DISPLAY ==================

        y = 30
        display_texts = [
            f"Neck: {int(neck_angle)}",
            f"Elbow: {int(r_elbow_angle)}",
            f"Wrist: {int(r_wrist_angle)}",
            f"Hip: {int(r_hip_angle)}",
            f"Knee: {int(r_knee_angle)}",
            f"Ankle: {int(r_ankle_angle)}"
        ]

        for text in display_texts:
            cv2.putText(frame, text, (20, y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        (0, 255, 0), 2)
            y += 25

        cv2.putText(frame, f"INJURY RISK: {risk_level}",
                    (350, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1,
                    risk_color, 3)

        y_warn = 80
        for r in risk_details:
            cv2.putText(frame, f"- {r}",
                        (350, y_warn),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        risk_color, 2)
            y_warn += 25

    cv2.imshow("Cricket Injury Prevention System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

