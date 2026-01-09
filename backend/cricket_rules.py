# backend/cricket_rules.py

def cricket_specific_analysis(joint_angles):
    """
    Cricket-specific injury logic based on biomechanics
    """
    alerts = []

    # Bowling elbow (ICC concern)
    if joint_angles["elbow"] > 170:
        alerts.append("Bowling elbow hyperextension – illegal action risk")

    # Front knee collapse during delivery stride
    if joint_angles["knee"] < 115:
        alerts.append("Front knee collapse – ACL injury risk")

    # Shoulder overload in fast bowlers
    if joint_angles["shoulder"] > 160:
        alerts.append("Shoulder overload – rotator cuff strain")

    # Ankle landing stress
    if joint_angles["ankle"] > 125:
        alerts.append("Ankle over-rotation during landing – sprain risk")

    # Wrist stress in spin bowlers / batting
    if joint_angles["wrist"] > 95:
        alerts.append("Wrist over-flexion – tendon strain risk")

    return alerts
