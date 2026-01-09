# CricketGuard AI

AI-powered cricket injury prevention system using real-time pose detection and biomechanical analysis.

## Features

- **Image Upload** - Analyze cricket posture from photos
- **Live Detection** - Real-time webcam pose analysis
- **Injury Risk Assessment** - LOW / MEDIUM / HIGH risk levels
- **Joint Angle Tracking** - Monitors elbow, shoulder, wrist, hip, knee, ankle
- **Cricket-Specific Alerts** - Detects bowling/batting technique issues

## Quick Start

### 1. Install Dependencies

```bash
pip install flask flask-cors opencv-python mediapipe numpy
```

### 2. Run the Application

```bash
cd backend
python app.py
```

### 3. Open in Browser

```
http://localhost:5000
```

## Project Structure

```
cricket_injury_prevention/
├── backend/
│   ├── app.py                 # Flask web server
│   ├── pose_detection.py      # Standalone pose detection
│   ├── angle_calculation.py   # Joint angle math
│   ├── injury_prediction.py   # Risk assessment
│   ├── cricket_rules.py       # Cricket-specific rules
│   └── fatigue_analysis.py    # Fatigue detection
├── frontend/
│   └── index.html             # Web interface
├── static/
│   ├── css/style.css          # Styling
│   └── js/app.js              # Frontend logic
└── requirements.txt
```

## Tech Stack

- Python, Flask
- MediaPipe, OpenCV
- HTML, CSS, JavaScript

---

**Made by dp**
