from pydantic import BaseModel
from typing import Dict, Optional


class Observation(BaseModel):
    instagram_time: float
    youtube_time: float
    twitter_time: float
    linkedin_time: float
    addiction_score: float
    dopamine_dependency: float
    self_control: float
    fomo: float
    mood: float
    productivity: float
    social_connection: float
    notifications: int
    friend_activity: float
    peer_pressure: float
    upcoming_event: int
    streak: int
    relapse_risk: float
    day: int
    exam_period: int


class Action(BaseModel):
    action: int  # 0–9; see openenv.yaml for action descriptions


class Reward(BaseModel):
    total: float
    productivity_gain: float
    social_connection_maintained: float
    mental_health_score: float
    rebound_penalty: float
    streak_bonus: float


class StepOutput(BaseModel):
    observation: Observation
    reward: float
    done: bool
    info: Dict = {}