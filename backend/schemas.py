from typing import Dict, List

from pydantic import BaseModel


class LandmarkRequest(BaseModel):
    landmarks: List[Dict]


class ProcessResponse(BaseModel):
    pose_status: str
    score: float
    circle_count: int
    routine_state: str
    deductions: List[Dict]
    events: List[str]
