# backend/injury_prediction.py

def assess_injury_risk(joint_angles):
    """
    Explainable rule-based injury prediction
    Returns:
    - risk_level (LOW / MEDIUM / HIGH)
    - risk_reasons (list of strings)
    - display_color (BGR)
    """

    risk_score = 0
    risk_reasons = []

    # ---------------- ELBOW (Bowling hyperextension) ----------------
    elbow = joint_angles["elbow"]
    if elbow > 175:
        risk_score += 3
        risk_reasons.append(
            f"Elbow hyperextension ({int(elbow)}°) – high ligament stress"
        )
    elif elbow > 165:
        risk_score += 2
        risk_reasons.append(
            f"Elbow overuse risk ({int(elbow)}°) – monitor bowling action"
        )

    # ---------------- SHOULDER (Rotation overload) ----------------
    shoulder = joint_angles["shoulder"]
    if shoulder > 160:
        risk_score += 3
        risk_reasons.append(
            f"Shoulder overload ({int(shoulder)}°) – rotator cuff strain risk"
        )
    elif shoulder < 40:
        risk_score += 2
        risk_reasons.append(
            f"Restricted shoulder motion ({int(shoulder)}°) – mobility issue"
        )

    # ---------------- WRIST (Flexion strain) ----------------
    wrist = joint_angles["wrist"]
    if wrist > 100:
        risk_score += 2
        risk_reasons.append(
            f"Wrist over-flexion ({int(wrist)}°) – tendon strain risk"
        )
    elif wrist > 80:
        risk_score += 1
        risk_reasons.append(
            f"Wrist stress detected ({int(wrist)}°)"
        )

    # ---------------- HIP (Core & stability) ----------------
    hip = joint_angles["hip"]
    if hip < 50:
        risk_score += 2
        risk_reasons.append(
            f"Poor hip engagement ({int(hip)}°) – lower back injury risk"
        )
    elif hip < 70:
        risk_score += 1
        risk_reasons.append(
            f"Limited hip rotation ({int(hip)}°)"
        )

    # ---------------- KNEE (Collapse & landing) ----------------
    knee = joint_angles["knee"]
    if knee < 110:
        risk_score += 3
        risk_reasons.append(
            f"Knee collapse ({int(knee)}°) – ACL injury risk"
        )
    elif knee < 130:
        risk_score += 2
        risk_reasons.append(
            f"Knee instability ({int(knee)}°) – improper landing"
        )

    # ---------------- ANKLE (Over-rotation) ----------------
    ankle = joint_angles["ankle"]
    if ankle > 130:
        risk_score += 3
        risk_reasons.append(
            f"Ankle over-rotation ({int(ankle)}°) – sprain risk"
        )
    elif ankle > 110:
        risk_score += 2
        risk_reasons.append(
            f"Ankle stress ({int(ankle)}°) – balance issue"
        )

    # ---------------- FINAL CLASSIFICATION ----------------
    if risk_score <= 2:
        risk_level = "LOW"
        color = (0, 255, 0)
        if not risk_reasons:
            risk_reasons.append("All joint angles within safe biomechanical range")

    elif risk_score <= 6:
        risk_level = "MEDIUM"
        color = (0, 255, 255)
        risk_reasons.insert(
            0,
            "Moderate injury risk – corrective action recommended"
        )

    else:
        risk_level = "HIGH"
        color = (0, 0, 255)
        risk_reasons.insert(
            0,
            "High injury risk – stop activity and correct posture"
        )

    return risk_level, risk_reasons, color
