"""
Interview models for Operate-I
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class InterviewStage(str, Enum):
    SCREENING = "screening"
    TECHNICAL = "technical"
    MANAGERIAL = "managerial"
    HR = "hr"
    CLIENT = "client"


class InterviewStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class InterviewResult(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    HOLD = "hold"
    PENDING = "pending"


class Interview(BaseModel):
    interview_id: str
    demand_id: str
    employee_id: str
    stage: InterviewStage
    status: InterviewStatus = InterviewStatus.SCHEDULED
    scheduled_at: datetime
    duration_minutes: int = 60
    interviewer_ids: List[str]
    feedback: Optional[str] = None
    result: InterviewResult = InterviewResult.PENDING


class InterviewCreate(BaseModel):
    demand_id: str
    employee_id: str
    stage: InterviewStage
    scheduled_at: datetime
    interviewer_ids: List[str]


class InterviewUpdate(BaseModel):
    status: Optional[InterviewStatus] = None
    result: Optional[InterviewResult] = None
    feedback: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    interviewer_ids: Optional[List[str]] = None


