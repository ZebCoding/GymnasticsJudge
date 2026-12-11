import math
from typing import Dict, List


def calculate_angle(A: Dict, B: Dict, C: Dict) -> float:
    """Calculate angle between three points in degrees"""
    AB = {'x': B['x'] - A['x'], 'y': B['y'] - A['y']}
    CB = {'x': B['x'] - C['x'], 'y': B['y'] - C['y']}

    dot = AB['x'] * CB['x'] + AB['y'] * CB['y']
    mag_ab = math.hypot(AB['x'], AB['y'])
    mag_cb = math.hypot(CB['x'], CB['y'])

    if mag_ab == 0 or mag_cb == 0:
        return 180.0

    cos_angle = dot / (mag_ab * mag_cb)
    clamped_cos = max(-1.0, min(1.0, cos_angle))
    return math.degrees(math.acos(clamped_cos))


def distance(A: Dict, B: Dict) -> float:
    """Calculate Euclidean distance between two points"""
    return math.hypot(A['x'] - B['x'], A['y'] - B['y'])


def detect_salute(landmarks: List[Dict]) -> bool:
    """Detect salute gesture (one arm raised above shoulder)"""
    nose = landmarks[0]
    left_shoulder = landmarks[11]
    right_shoulder = landmarks[12]
    left_elbow = landmarks[13]
    right_elbow = landmarks[14]
    left_wrist = landmarks[15]
    right_wrist = landmarks[16]

    required = [nose, left_shoulder, right_shoulder, left_elbow, right_elbow, left_wrist, right_wrist]
    if any(not lm or lm.get('visibility', 1.0) < 0.5 for lm in required):
        return False

    left_raised = (left_wrist['y'] < left_shoulder['y'] - 0.08 and left_elbow['y'] < left_shoulder['y'] - 0.04) or (left_wrist['y'] < (nose['y'] + 0.05))
    right_raised = (right_wrist['y'] < right_shoulder['y'] - 0.08 and right_elbow['y'] < right_shoulder['y'] - 0.04) or (right_wrist['y'] < (nose['y'] + 0.05))

    return left_raised or right_raised


def detect_bow(landmarks: List[Dict]) -> bool:
    """Detect bow gesture for routine end"""
    nose = landmarks[0]
    left_shoulder = landmarks[11]
    right_shoulder = landmarks[12]
    left_hip = landmarks[23]
    right_hip = landmarks[24]

    required = [nose, left_shoulder, right_shoulder, left_hip, right_hip]
    if any(not lm or lm.get('visibility', 1.0) < 0.4 for lm in required):
        return False

    shoulder_y = (left_shoulder['y'] + right_shoulder['y']) / 2
    head_drop = nose['y'] - shoulder_y
    bowing_down = head_drop > 0.04

    left_wrist = landmarks[15]
    right_wrist = landmarks[16]
    left_elbow = landmarks[13]
    right_elbow = landmarks[14]

    arms_at_sides = True
    if left_wrist and right_wrist and left_elbow and right_elbow:
        left_arm_reaching = left_wrist['y'] > left_shoulder['y'] + 0.3
        right_arm_reaching = right_wrist['y'] > right_shoulder['y'] + 0.3
        left_elbow_reaching = left_elbow['y'] > left_shoulder['y'] + 0.25
        right_elbow_reaching = right_elbow['y'] > right_shoulder['y'] + 0.25

        obvious_reaching = (left_arm_reaching and left_elbow_reaching) or (right_arm_reaching and right_elbow_reaching)
        arms_at_sides = not obvious_reaching

    return bowing_down and arms_at_sides


def evaluate_step_severity(movement_distance: float) -> float:
    """Evaluate step severity for landing deductions"""
    move_percent = movement_distance * 100
    if move_percent <= 3:
        return 0.0
    if move_percent <= 8:
        return 0.1
    if move_percent <= 15:
        return 0.2
    return 0.3


def detect_legs_apart(landmarks: List[Dict], hip_distance: float, ankle_dist: float, knee_dist: float) -> bool:
    """Detect if legs are apart beyond allowed threshold"""
    ankle_ratio = ankle_dist / hip_distance
    knee_ratio = knee_dist / hip_distance

    return (ankle_ratio > 1.4) or (knee_ratio > 1.5) or (ankle_dist > 0.25)
