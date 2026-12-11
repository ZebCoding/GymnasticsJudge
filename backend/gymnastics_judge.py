import time
from typing import Dict, List

from models import CircleDetectionState, Deduction, JudgeState, RoutineState
from pose_utils import calculate_angle, detect_bow, detect_salute, distance


class GymnasticsJudge:
    def __init__(self):
        self.state = JudgeState()

    def reset_routine(self):
        """Reset all state for new routine"""
        self.state = JudgeState()

    def start_setup_mode(self):
        """Enter setup mode waiting for salute"""
        self.state.routine_state = RoutineState.SETUP
        self.state.waiting_for_salute = True
        self.state.waiting_for_bow = False
        self.state.gesture_hold_frames = 0

    def start_routine(self):
        """Start active routine mode"""
        self.state.routine_state = RoutineState.ACTIVE
        self.state.routine_start_time = time.time()
        self.state.score = 10.0
        self.state.circle_count = 0
        self.state.waiting_for_salute = False
        self.state.waiting_for_bow = True
        self.state.deduction_timestamps = []
        self.state.baseline_center_x = None
        self.state.has_stepped_off = False
        self.state.circle_state = CircleDetectionState()
        self.state.window_step_count = 0

    def end_routine(self):
        """End routine and finish scoring"""
        self.state.routine_state = RoutineState.FINISHED
        self.state.waiting_for_bow = False

    def process_frame(self, landmarks: List[Dict]) -> Dict:
        """Process a single frame of pose landmarks"""
        now = time.time()
        results = {
            'pose_status': 'tracking',
            'score': self.state.score,
            'circle_count': self.state.circle_count,
            'routine_state': self.state.routine_state.value,
            'deductions': [],
            'events': []
        }

        if not landmarks:
            results['pose_status'] = 'no_landmarks'
            return results

        # Extract key landmarks
        left_hip = landmarks[23]
        right_hip = landmarks[24]
        left_knee = landmarks[25]
        right_knee = landmarks[26]
        left_ankle = landmarks[27]
        right_ankle = landmarks[28]

        required_landmarks = [left_hip, right_hip, left_knee, right_knee, left_ankle, right_ankle]
        if any(not lm or lm.get('visibility', 0) < 0.5 for lm in required_landmarks):
            results['pose_status'] = 'low_confidence'
            return results

        # Gesture detection
        if self.state.routine_state == RoutineState.SETUP and self.state.waiting_for_salute:
            if detect_salute(landmarks):
                self.state.gesture_hold_frames += 1
                if self.state.gesture_hold_frames >= 1:
                    self.start_routine()
                    results['events'].append('salute_detected')
                    results['pose_status'] = 'salute_detected'
            else:
                self.state.gesture_hold_frames = 0
                results['pose_status'] = 'waiting_salute'

        elif self.state.routine_state == RoutineState.ACTIVE and self.state.waiting_for_bow:
            if detect_bow(landmarks):
                self.end_routine()
                results['events'].append('bow_detected')
                results['pose_status'] = 'routine_complete'
            else:
                results['pose_status'] = 'routine_active'

        # Calculate measurements
        left_knee_angle = calculate_angle(left_hip, left_knee, left_ankle)
        right_knee_angle = calculate_angle(right_hip, right_knee, right_ankle)

        hip_distance = distance(left_hip, right_hip)
        ankle_dist = distance(left_ankle, right_ankle)
        knee_dist = distance(left_knee, right_knee)

        # Active routine deductions
        if self.state.routine_state == RoutineState.ACTIVE:
            has_bending = False
            has_spreading = False

            # Check bending
            knee_threshold = 120
            left_bend = max(0, knee_threshold - left_knee_angle)
            right_bend = max(0, knee_threshold - right_knee_angle)
            has_bending = max(left_bend, right_bend) > 3

            # Check spreading
            ankle_ratio = ankle_dist / hip_distance
            knee_ratio = knee_dist / hip_distance
            ankle_spread = max(0, ankle_ratio - 1.0)
            knee_spread = max(0, knee_ratio - 1.0)
            has_spreading = max(ankle_spread, knee_spread) > 0.2

            if has_bending or has_spreading:
                self._apply_deduction(has_bending, has_spreading, now)

        return results

    def _apply_deduction(self, has_bending: bool, has_spreading: bool, now: float):
        """Apply deduction with grouping logic"""
        video_time = now - self.state.routine_start_time
        time_since_last = now - self.state.last_deduction_time

        if time_since_last <= 0.3 and self.state.pending_deductions:
            existing = self.state.pending_deductions[-1]
            if has_bending:
                existing['bending'] = True
            if has_spreading:
                existing['spreading'] = True
            existing['time'] = video_time
        else:
            self.state.pending_deductions.append({
                'bending': has_bending,
                'spreading': has_spreading,
                'time': video_time,
                'applied': False
            })

            # Schedule deduction after grouping delay
            import threading
            timer = threading.Timer(0.3, self._process_pending_deduction)
            timer.daemon = True
            timer.start()

        self.state.last_deduction_time = now

    def _process_pending_deduction(self):
        """Process pending deduction after grouping delay"""
        if not self.state.pending_deductions:
            return

        deduction = self.state.pending_deductions[-1]
        if deduction['applied']:
            return

        deduction['applied'] = True

        amount = 0.0
        reason = ""

        if deduction['bending'] and deduction['spreading']:
            amount = 0.2
            reason = "Bending and spreading"
        elif deduction['bending']:
            amount = 0.1
            reason = "Leg bending"
        elif deduction['spreading']:
            amount = 0.1
            reason = "Legs spread"

        if amount > 0:
            self.state.score = max(5.0, self.state.score - amount)

            adjusted_time = max(0, deduction['time'] - 0.2)
            self.state.deduction_timestamps.append(Deduction(
                time=adjusted_time,
                reason=reason,
                amount=amount,
                score=self.state.score
            ))
