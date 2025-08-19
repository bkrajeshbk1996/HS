"""
Demand/Job database model with full implementation
Real job posting management with requirements and matching
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
import uuid

from backend.shared.core.database import Base

class DemandStatus(str, Enum):
    DRAFT = "draft"
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    ON_HOLD = "on_hold"
    CANCELLED = "cancelled"

class DemandPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class EmploymentType(str, Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    CONTRACTOR = "contractor"
    INTERN = "intern"
    TEMPORARY = "temporary"

class WorkArrangement(str, Enum):
    ONSITE = "onsite"
    REMOTE = "remote"
    HYBRID = "hybrid"

class Demand(Base):
    __tablename__ = "demands"
    
    # Primary fields
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    demand_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # Human readable ID
    
    # Basic job information
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)  # Short summary for job boards
    
    # Organizational information
    department: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    team: Mapped[Optional[str]] = mapped_column(String(100))
    reporting_manager: Mapped[Optional[str]] = mapped_column(String(255))
    
    # Job details
    employment_type: Mapped[EmploymentType] = mapped_column(String(50), default=EmploymentType.FULL_TIME)
    work_arrangement: Mapped[WorkArrangement] = mapped_column(String(50), default=WorkArrangement.ONSITE)
    
    # Location information
    primary_location: Mapped[str] = mapped_column(String(255), nullable=False)
    additional_locations: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    is_remote_eligible: Mapped[bool] = mapped_column(Boolean, default=False)
    travel_percentage: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100
    
    # Position details
    positions_required: Mapped[int] = mapped_column(Integer, default=1)
    positions_filled: Mapped[int] = mapped_column(Integer, default=0)
    
    # Status and priority
    status: Mapped[DemandStatus] = mapped_column(String(20), default=DemandStatus.DRAFT, index=True)
    priority: Mapped[DemandPriority] = mapped_column(String(20), default=DemandPriority.MEDIUM)
    
    # Requirements (stored as JSON for flexibility)
    required_skills: Mapped[List[str]] = mapped_column(JSON, default=list)
    preferred_skills: Mapped[List[str]] = mapped_column(JSON, default=list)
    required_experience_years: Mapped[Optional[int]] = mapped_column(Integer)
    preferred_experience_years: Mapped[Optional[int]] = mapped_column(Integer)
    education_requirements: Mapped[Optional[List[Dict]]] = mapped_column(JSON, default=list)
    certifications_required: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    certifications_preferred: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    languages_required: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    
    # Salary and benefits
    salary_min: Mapped[Optional[int]] = mapped_column(Integer)
    salary_max: Mapped[Optional[int]] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='USD')
    is_salary_negotiable: Mapped[bool] = mapped_column(Boolean, default=True)
    benefits: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    equity_offered: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Special requirements
    visa_sponsorship_available: Mapped[bool] = mapped_column(Boolean, default=False)
    background_check_required: Mapped[bool] = mapped_column(Boolean, default=True)
    drug_test_required: Mapped[bool] = mapped_column(Boolean, default=False)
    security_clearance_required: Mapped[Optional[str]] = mapped_column(String(50))
    
    # Timeline
    target_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    application_deadline: Mapped[Optional[datetime]] = mapped_column(DateTime)
    target_fill_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    actual_fill_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Budget and approval
    budget_allocated: Mapped[Optional[int]] = mapped_column(Integer)
    budget_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    approval_required: Mapped[bool] = mapped_column(Boolean, default=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # External posting
    post_to_job_boards: Mapped[bool] = mapped_column(Boolean, default=True)
    job_board_settings: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    external_job_ids: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)  # Job board specific IDs
    
    # Internal information
    internal_notes: Mapped[Optional[str]] = mapped_column(Text)
    public_job_description: Mapped[Optional[str]] = mapped_column(Text)  # Cleaned for external posting
    interview_process: Mapped[Optional[List[Dict]]] = mapped_column(JSON, default=list)
    
    # Metadata
    tags: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    custom_fields: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    hiring_manager_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    hiring_manager: Mapped["User"] = relationship("User", foreign_keys=[hiring_manager_id])
    updater: Mapped[Optional["User"]] = relationship("User", foreign_keys=[updated_by])
    approver: Mapped[Optional["User"]] = relationship("User", foreign_keys=[approved_by])
    deleter: Mapped[Optional["User"]] = relationship("User", foreign_keys=[deleted_by])
    
    # Hiring process relationships
    applications: Mapped[List["CandidateApplication"]] = relationship("CandidateApplication", back_populates="demand")
    interviews: Mapped[List["Interview"]] = relationship("Interview", back_populates="demand")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_demand_status_priority', 'status', 'priority'),
        Index('idx_demand_location', 'primary_location'),
        Index('idx_demand_skills', 'required_skills', postgresql_using='gin'),
        Index('idx_demand_department_status', 'department', 'status'),
        Index('idx_demand_created_hiring_manager', 'created_at', 'hiring_manager_id'),
        Index('idx_demand_salary_range', 'salary_min', 'salary_max'),
    )
    
    def __repr__(self):
        return f"<Demand {self.demand_id}: {self.title}>"
    
    @property
    def is_open(self) -> bool:
        """Check if demand is open for applications"""
        return self.status in [DemandStatus.OPEN, DemandStatus.IN_PROGRESS]
    
    @property
    def positions_remaining(self) -> int:
        """Get number of positions still needed"""
        return max(0, self.positions_required - self.positions_filled)
    
    @property
    def is_urgent(self) -> bool:
        """Check if demand is urgent based on priority and timeline"""
        if self.priority == DemandPriority.CRITICAL:
            return True
        if self.target_fill_date and self.target_fill_date <= datetime.utcnow():
            return True
        return False
    
    @property
    def days_open(self) -> int:
        """Get number of days since demand was created"""
        return (datetime.utcnow() - self.created_at).days
    
    def generate_demand_id(self) -> str:
        """Generate human-readable demand ID"""
        # Format: REQ-YYYY-DEPT-XXXXXX (e.g., REQ-2024-ENG-000001)
        year = datetime.utcnow().year
        dept_code = self.department[:3].upper()
        # This would need a sequence in production
        return f"REQ-{year}-{dept_code}-{str(uuid.uuid4().hex[:6]).upper()}"
    
    def calculate_urgency_score(self) -> float:
        """Calculate urgency score (0-1) based on multiple factors"""
        score = 0.0
        
        # Priority weight (40%)
        priority_weights = {
            DemandPriority.LOW: 0.25,
            DemandPriority.MEDIUM: 0.5,
            DemandPriority.HIGH: 0.75,
            DemandPriority.CRITICAL: 1.0
        }
        score += priority_weights.get(self.priority, 0.5) * 0.4
        
        # Timeline weight (30%)
        if self.target_fill_date:
            days_until_target = (self.target_fill_date - datetime.utcnow()).days
            if days_until_target <= 0:
                score += 0.3  # Overdue
            elif days_until_target <= 7:
                score += 0.25  # Due within a week
            elif days_until_target <= 30:
                score += 0.2   # Due within a month
            else:
                score += 0.1   # More than a month
        
        # Age weight (20%)
        if self.days_open > 60:
            score += 0.2  # Very old
        elif self.days_open > 30:
            score += 0.15  # Old
        elif self.days_open > 14:
            score += 0.1   # Moderately old
        
        # Fill ratio weight (10%)
        fill_ratio = self.positions_filled / self.positions_required if self.positions_required > 0 else 0
        score += (1 - fill_ratio) * 0.1
        
        return min(1.0, score)
    
    def matches_candidate(self, candidate) -> Dict[str, Any]:
        """Calculate how well a candidate matches this demand"""
        from backend.operate_i.models.candidate_db import Candidate
        
        if not isinstance(candidate, Candidate):
            return {"match_score": 0.0, "details": {}}
        
        scores = {}
        
        # Skills match (40% weight)
        required_skills_lower = [skill.lower() for skill in self.required_skills]
        candidate_skills_lower = [skill.lower() for skill in (candidate.skills or [])]
        
        if required_skills_lower:
            matching_skills = set(required_skills_lower) & set(candidate_skills_lower)
            skills_score = len(matching_skills) / len(required_skills_lower)
        else:
            skills_score = 1.0
        scores['skills'] = skills_score
        
        # Experience match (25% weight)
        if self.required_experience_years and candidate.total_experience_years:
            if candidate.total_experience_years >= self.required_experience_years:
                exp_score = 1.0
            elif candidate.total_experience_years >= self.required_experience_years * 0.75:
                exp_score = 0.8
            else:
                exp_score = 0.5
        else:
            exp_score = 0.5
        scores['experience'] = exp_score
        
        # Salary match (20% weight)
        salary_score = 0.5  # Default neutral
        if self.salary_min and candidate.expected_salary_max:
            if candidate.expected_salary_max >= self.salary_min:
                if self.salary_max and candidate.expected_salary_min <= self.salary_max:
                    salary_score = 1.0  # Perfect overlap
                else:
                    salary_score = 0.7  # Partial compatibility
            else:
                salary_score = 0.2  # Candidate expects too little
        scores['salary'] = salary_score
        
        # Location match (15% weight)
        location_score = 0.5  # Default
        if candidate.current_location and self.primary_location:
            if self.primary_location.lower() in candidate.current_location.lower():
                location_score = 1.0
            elif self.is_remote_eligible:
                location_score = 0.8
            elif candidate.willing_to_relocate:
                location_score = 0.6
        scores['location'] = location_score
        
        # Calculate weighted average
        weights = {'skills': 0.4, 'experience': 0.25, 'salary': 0.2, 'location': 0.15}
        total_score = sum(scores[key] * weights[key] for key in scores)
        
        return {
            "match_score": round(total_score, 3),
            "details": scores,
            "matching_skills": list(set(required_skills_lower) & set(candidate_skills_lower)),
            "missing_skills": list(set(required_skills_lower) - set(candidate_skills_lower))
        }
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert demand to dictionary"""
        data = {
            "id": str(self.id),
            "demand_id": self.demand_id,
            "title": self.title,
            "description": self.description,
            "summary": self.summary,
            "department": self.department,
            "employment_type": self.employment_type,
            "work_arrangement": self.work_arrangement,
            "primary_location": self.primary_location,
            "is_remote_eligible": self.is_remote_eligible,
            "positions_required": self.positions_required,
            "positions_filled": self.positions_filled,
            "positions_remaining": self.positions_remaining,
            "status": self.status,
            "priority": self.priority,
            "required_skills": self.required_skills,
            "preferred_skills": self.preferred_skills,
            "required_experience_years": self.required_experience_years,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "currency": self.currency,
            "visa_sponsorship_available": self.visa_sponsorship_available,
            "target_start_date": self.target_start_date.isoformat() if self.target_start_date else None,
            "application_deadline": self.application_deadline.isoformat() if self.application_deadline else None,
            "is_urgent": self.is_urgent,
            "days_open": self.days_open,
            "urgency_score": self.calculate_urgency_score(),
            "hiring_manager_id": str(self.hiring_manager_id),
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
        
        if include_sensitive:
            data.update({
                "internal_notes": self.internal_notes,
                "budget_allocated": self.budget_allocated,
                "budget_approved": self.budget_approved,
                "custom_fields": self.custom_fields,
                "interview_process": self.interview_process
            })
            
        return data
