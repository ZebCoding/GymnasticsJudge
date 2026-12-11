from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional


class RoutineState(Enum):
    WAITING = 'waiting'
    SETUP = 'setup'
    ACTIVE = 'active'
    FINISHED = 'finished'


@dataclass
class Deduction:
    time: float
    reason: str
    amount: float
    score: float


@dataclass
class CircleDetectionState:
    mushroom_center_x: Optional[float] = None
    mushroom_center_y: Optional[float] = None
    last_foot_position: Optional[Dict] = None
    oscillation_state: str = 'center'
    last_circle_time: float = 0
    rotation_direction: Optional[str] = None
    step_sequence: List[str] = field(default_factory=list)
    last_direct_circle_time: float = 0


@dataclass
class JudgeState:
    score: float = 10.0
    routine_state: RoutineState = RoutineState.WAITING
    routine_start_time: float = 0
    circle_count: int = 0
    waiting_for_salute: bool = False
    waiting_for_bow: bool = False
    gesture_hold_frames: int = 0
    baseline_center_x: Optional[float] = None
    has_stepped_off: bool = False
    step_off_grace_period: float = 0
    landing_position: Optional[Dict] = None
    last_step_check_time: float = 0
    last_deduction_time: float = 0
    pending_deductions: List[Dict] = field(default_factory=list)
    deduction_timestamps: List[Deduction] = field(default_factory=list)
    circle_state: CircleDetectionState = field(default_factory=CircleDetectionState)
    window_step_count: int = 0
    dismount_frame_count: int = 0
