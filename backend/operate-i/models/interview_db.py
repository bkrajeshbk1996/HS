"""
Interview database model with full implementation
Comprehensive interview scheduling, feedback, and analytics
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer, DECIMAL, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from enum import Enum
import uuid

from backend.shared.core.database import Base

class InterviewStatus(str, Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    RESCHEDULED = "rescheduled"
    NO_SHOW = "no_show"

class InterviewType(str, Enum):
    PHONE_SCREEN = "phone_screen"
    VIDEO_CALL = "video_call"
    TECHNICAL = "technical"
    BEHAVIORAL = "behavioral"
    PANEL = "panel"
    ONSITE = "onsite"
    CULTURE_FIT = "culture_fit"
    FINAL = "final"
    EXECUTIVE = "executive"

class InterviewMode(str, Enum):
    IN_PERSON = "in_person"
    VIDEO_CONFERENCE = "video_conference"
    PHONE_CALL = "phone_call"
    HYBRID = "hybrid"

class Interview(Base):
    __tablename__ = "interviews"
    
    # Primary fields
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    interview_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    
    # Relationships
    candidate_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('candidates.id'), nullable=False)
    demand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('demands.id'), nullable=False)
    interviewer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    
    # Panel interviews (additional interviewers)
    panel_interviewer_ids: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    interview_coordinator_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Interview details
    interview_type: Mapped[InterviewType] = mapped_column(String(50), nullable=False)
    interview_mode: Mapped[InterviewMode] = mapped_column(String(50), default=InterviewMode.VIDEO_CONFERENCE)
    round_number: Mapped[int] = mapped_column(Integer, default=1)  # 1st round, 2nd round, etc.
    
    # Scheduling
    scheduled_start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, index=True)
    scheduled_end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    actual_start_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    actual_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    
    # Location and meeting details
    location: Mapped[Optional[str]] = mapped_column(String(255))  # Office address, room number
    meeting_link: Mapped[Optional[str]] = mapped_column(Text)  # Zoom, Teams, etc.
    meeting_id: Mapped[Optional[str]] = mapped_column(String(255))  # External meeting ID
    phone_number: Mapped[Optional[str]] = mapped_column(String(50))  # For phone interviews
    
    # Status and tracking
    status: Mapped[InterviewStatus] = mapped_column(String(50), default=InterviewStatus.SCHEDULED, index=True)
    confirmation_status: Mapped[str] = mapped_column(String(50), default='pending')  # pending, confirmed, declined
    
    # Preparation and agenda
    agenda: Mapped[Optional[str]] = mapped_column(Text)
    preparation_notes: Mapped[Optional[str]] = mapped_column(Text)  # For interviewer
    candidate_instructions: Mapped[Optional[str]] = mapped_column(Text)  # For candidate
    required_materials: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)  # Portfolio, code samples
    
    # Feedback and scoring
    feedback: Mapped[Optional[str]] = mapped_column(Text)
    technical_score: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10 scale
    communication_score: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10 scale
    cultural_fit_score: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10 scale
    overall_rating: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10 scale
    
    # Structured feedback (JSON for flexibility)
    structured_feedback: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    strengths: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    concerns: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    
    # Decision and next steps
    recommendation: Mapped[Optional[str]] = mapped_column(String(50))  # hire, no_hire, maybe, strong_hire
    next_round_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    next_round_type: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Technical assessment (if applicable)
    technical_assessment_url: Mapped[Optional[str]] = mapped_column(Text)
    coding_challenge_score: Mapped[Optional[int]] = mapped_column(Integer)
    problem_solving_score: Mapped[Optional[int]] = mapped_column(Integer)
    
    # Follow-up actions
    follow_up_required: Mapped[bool] = mapped_column(Boolean, default=False)
    follow_up_notes: Mapped[Optional[str]] = mapped_column(Text)
    follow_up_deadline: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Notifications and reminders
    reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    confirmation_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    feedback_reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Metadata
    timezone: Mapped[str] = mapped_column(String(50), default='UTC')
    calendar_event_id: Mapped[Optional[str]] = mapped_column(String(255))  # Google Calendar, Outlook event ID
    recording_url: Mapped[Optional[str]] = mapped_column(Text)  # If interview was recorded
    
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="interviews")
    demand: Mapped["Demand"] = relationship("Demand", back_populates="interviews")
    interviewer: Mapped["User"] = relationship("User", foreign_keys=[interviewer_id])
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    updater: Mapped[Optional["User"]] = relationship("User", foreign_keys=[updated_by])
    coordinator: Mapped[Optional["User"]] = relationship("User", foreign_keys=[interview_coordinator_id])
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_interview_scheduled_time', 'scheduled_start_time'),
        Index('idx_interview_status_type', 'status', 'interview_type'),
        Index('idx_interview_interviewer_date', 'interviewer_id', 'scheduled_start_time'),
        Index('idx_interview_candidate_demand', 'candidate_id', 'demand_id'),
    )
    
    def __repr__(self):
        return f"<Interview {self.interview_id}: {self.candidate.full_name} for {self.demand.title}>"
    
    @property
    def duration_actual_minutes(self) -> Optional[int]:
        """Calculate actual interview duration"""
        if self.actual_start_time and self.actual_end_time:
            return int((self.actual_end_time - self.actual_start_time).total_seconds() / 60)
        return None
    
    @property
    def is_upcoming(self) -> bool:
        """Check if interview is upcoming"""
        return (self.status == InterviewStatus.SCHEDULED and 
                self.scheduled_start_time > datetime.utcnow())
    
    @property
    def is_overdue_feedback(self) -> bool:
        """Check if feedback is overdue"""
        return (self.status == InterviewStatus.COMPLETED and
                not self.feedback and
                self.actual_end_time and
                datetime.utcnow() > self.actual_end_time + timedelta(days=2))
    
    @property
    def average_score(self) -> Optional[float]:
        """Calculate average score across all rating dimensions"""
        scores = [
            self.technical_score,
            self.communication_score,
            self.cultural_fit_score
        ]
        valid_scores = [score for score in scores if score is not None]
        
        if valid_scores:
            return sum(valid_scores) / len(valid_scores)
        return None
    
    def is_conflict_with(self, other_start: datetime, other_end: datetime) -> bool:
        """Check if this interview conflicts with another time slot"""
        return not (
            self.scheduled_end_time <= other_start or
            self.scheduled_start_time >= other_end
        )
    
    def generate_interview_id(self) -> str:
        """Generate human-readable interview ID"""
        year = datetime.utcnow().year
        return f"INT-{year}-{str(uuid.uuid4().hex[:8]).upper()}"
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert interview to dictionary"""
        data = {
            "id": str(self.id),
            "interview_id": self.interview_id,
            "candidate_id": str(self.candidate_id),
            "candidate_name": self.candidate.full_name if self.candidate else None,
            "demand_id": str(self.demand_id),
            "job_title": self.demand.title if self.demand else None,
            "interviewer_id": str(self.interviewer_id),
            "interviewer_name": self.interviewer.full_name if self.interviewer else None,
            "interview_type": self.interview_type,
            "interview_mode": self.interview_mode,
            "round_number": self.round_number,
            "scheduled_start_time": self.scheduled_start_time.isoformat(),
            "scheduled_end_time": self.scheduled_end_time.isoformat(),
            "duration_minutes": self.duration_minutes,
            "location": self.location,
            "meeting_link": self.meeting_link,
            "status": self.status,
            "confirmation_status": self.confirmation_status,
            "agenda": self.agenda,
            "candidate_instructions": self.candidate_instructions,
            "is_upcoming": self.is_upcoming,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
        
        # Add feedback and scores if interview is completed
        if self.status == InterviewStatus.COMPLETED:
            data.update({
                "feedback": self.feedback,
                "technical_score": self.technical_score,
                "communication_score": self.communication_score,
                "cultural_fit_score": self.cultural_fit_score,
                "overall_rating": self.overall_rating,
                "average_score": self.average_score,
                "recommendation": self.recommendation,
                "strengths": self.strengths,
                "concerns": self.concerns,
                "next_round_recommended": self.next_round_recommended
            })
        
        if include_sensitive:
            data.update({
                "preparation_notes": self.preparation_notes,
                "structured_feedback": self.structured_feedback,
                "follow_up_notes": self.follow_up_notes,
                "panel_interviewer_ids": self.panel_interviewer_ids
            })
        
        return data


class InterviewFeedback(Base):
    """Structured feedback model for interviews"""
    __tablename__ = "interview_feedback"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    interview_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('interviews.id'))
    interviewer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Feedback categories
    category: Mapped[str] = mapped_column(String(100))  # technical, communication, cultural_fit
    rating: Mapped[int] = mapped_column(Integer)  # 1-10 scale
    comments: Mapped[Optional[str]] = mapped_column(Text)
    
    # Specific feedback items
    feedback_items: Mapped[Dict] = mapped_column(JSON, default=dict)
    
    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    
    def __repr__(self):
        return f"<InterviewFeedback {self.category}: {self.rating}/10>"


class InterviewScheduleConflict(Base):
    """Track scheduling conflicts and resolutions"""
    __tablename__ = "interview_schedule_conflicts"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    interview_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('interviews.id'))
    
    conflict_type: Mapped[str] = mapped_column(String(50))  # interviewer_busy, room_booked, etc.
    conflict_description: Mapped[str] = mapped_column(Text)
    original_time: Mapped[datetime] = mapped_column(DateTime)
    suggested_times: Mapped[List[Dict]] = mapped_column(JSON, default=list)
    
    resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    resolution_notes: Mapped[Optional[str]] = mapped_column(Text)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
