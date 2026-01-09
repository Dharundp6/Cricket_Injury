# backend/fatigue_analysis.py

from collections import deque

# Store recent risk levels (sliding window)
risk_history = deque(maxlen=120)  # ~4 seconds at 30 FPS

def analyze_fatigue(risk_level):
    """
    Detect fatigue based on repeated MEDIUM / HIGH risk
    """
    risk_history.append(risk_level)

    high_count = risk_history.count("HIGH")
    medium_count = risk_history.count("MEDIUM")

    if high_count >= 30:
        return "SEVERE FATIGUE – stop training"

    if medium_count >= 50:
        return "FATIGUE BUILDING – reduce workload"

    return None
