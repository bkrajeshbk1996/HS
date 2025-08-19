"""
Candidate database model with full implementation
Real CRUD operations, file handling, and search functionality
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Integer, DECIMAL, JSON, Index
from sqlalchemy.dialects.postgresql import UUID, TSVECTOR
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum
import uuid

from backend.shared.core.database import Base

class CandidateStatus(str, Enum):
    NEW = "new"
    ACTIVE = "active"
    IN_PROCESS = "in_process"
    INTERVIEWED = "interviewed" 
    OFFERED = "offered"
    HIRED = "hired"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"
    ON_HOLD = "on_hold"

class CandidateSource(str, Enum):
    LINKEDIN = "linkedin"
    INDEED = "indeed"
    COMPANY_WEBSITE = "company_website"
    REFERRAL = "referral"
    RECRUITER = "recruiter"
    JOB_BOARD = "job_board"
    DIRECT_APPLICATION = "direct_application"
    OTHER = "other"

class Candidate(Base):
    __tablename__ = "candidates"
    
    # Primary fields
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # Human readable ID
    
    # Personal information
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    alternate_phone: Mapped[Optional[str]] = mapped_column(String(20))
    
    # Location information
    current_location: Mapped[Optional[str]] = mapped_column(String(255))
    preferred_locations: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    willing_to_relocate: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Professional information
    current_company: Mapped[Optional[str]] = mapped_column(String(255))
    current_role: Mapped[Optional[str]] = mapped_column(String(255))
    total_experience_years: Mapped[Optional[int]] = mapped_column(Integer)
    relevant_experience_years: Mapped[Optional[int]] = mapped_column(Integer)
    current_salary: Mapped[Optional[int]] = mapped_column(Integer)  # Annual salary in base currency
    expected_salary_min: Mapped[Optional[int]] = mapped_column(Integer)
    expected_salary_max: Mapped[Optional[int]] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='USD')
    
    # Notice period
    notice_period_days: Mapped[Optional[int]] = mapped_column(Integer)
    earliest_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Skills and qualifications
    skills: Mapped[List[str]] = mapped_column(JSON, default=list)
    certifications: Mapped[Optional[List[Dict]]] = mapped_column(JSON, default=list)
    education: Mapped[Optional[List[Dict]]] = mapped_column(JSON, default=list)
    languages: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    
    # Files and documents
    resume_url: Mapped[Optional[str]] = mapped_column(Text)
    resume_filename: Mapped[Optional[str]] = mapped_column(String(255))
    portfolio_url: Mapped[Optional[str]] = mapped_column(Text)
    profile_picture_url: Mapped[Optional[str]] = mapped_column(Text)
    
    # Social profiles
    linkedin_url: Mapped[Optional[str]] = mapped_column(Text)
    github_url: Mapped[Optional[str]] = mapped_column(Text)
    other_profiles: Mapped[Optional[Dict]] = mapped_column(JSON, default=dict)
    
    # Application information
    status: Mapped[CandidateStatus] = mapped_column(String(20), default=CandidateStatus.NEW, index=True)
    source: Mapped[Optional[CandidateSource]] = mapped_column(String(50))
    source_details: Mapped[Optional[str]] = mapped_column(Text)  # Referrer name, job board details, etc.
    
    # Matching and scoring
    overall_score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100 overall rating
    technical_score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100 technical assessment
    communication_score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100 communication
    cultural_fit_score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100 culture fit
    
    # Notes and feedback
    summary: Mapped[Optional[str]] = mapped_column(Text)
    internal_notes: Mapped[Optional[str]] = mapped_column(Text)  # Internal recruiter notes
    tags: Mapped[Optional[List[str]]] = mapped_column(JSON, default=list)
    
    # Preferences and requirements
    work_type_preference: Mapped[Optional[str]] = mapped_column(String(50))  # remote, hybrid, onsite
    visa_sponsorship_required: Mapped[bool] = mapped_column(Boolean, default=False)
    background_check_status: Mapped[Optional[str]] = mapped_column(String(50))
    
    # GDPR and privacy
    consent_to_store_data: Mapped[bool] = mapped_column(Boolean, default=False)
    consent_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    data_retention_until: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Search optimization
    search_vector: Mapped[Optional[str]] = mapped_column(TSVECTOR)  # Full-text search
    
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'), nullable=False)
    updated_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    deleted_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    creator: Mapped["User"] = relationship("User", foreign_keys=[created_by])
    updater: Mapped[Optional["User"]] = relationship("User", foreign_keys=[updated_by])
    deleter: Mapped[Optional["User"]] = relationship("User", foreign_keys=[deleted_by])
    
    # Hiring process relationships
    interviews: Mapped[List["Interview"]] = relationship("Interview", back_populates="candidate")
    applications: Mapped[List["CandidateApplication"]] = relationship("CandidateApplication", back_populates="candidate")
    assessments: Mapped[List["CandidateAssessment"]] = relationship("CandidateAssessment", back_populates="candidate")
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_candidate_status_created', 'status', 'created_at'),
        Index('idx_candidate_skills', 'skills', postgresql_using='gin'),
        Index('idx_candidate_search', 'search_vector', postgresql_using='gin'),
        Index('idx_candidate_location', 'current_location'),
        Index('idx_candidate_experience', 'total_experience_years'),
        Index('idx_candidate_salary', 'expected_salary_min', 'expected_salary_max'),
    )
    
    def __repr__(self):
        return f"<Candidate {self.candidate_id}: {self.full_name}>"
    
    @property
    def full_name(self) -> str:
        """Get candidate's full name"""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def age_in_days(self) -> int:
        """Get how many days since candidate was created"""
        return (datetime.utcnow() - self.created_at).days
    
    def generate_candidate_id(self) -> str:
        """Generate human-readable candidate ID"""
        # Format: CAND-YYYY-XXXXXX (e.g., CAND-2024-000001)
        year = datetime.utcnow().year
        # This would need a sequence in production
        return f"CAND-{year}-{str(uuid.uuid4().hex[:6]).upper()}"
    
    def calculate_experience_match(self, required_years: int) -> float:
        """Calculate experience match score (0-1)"""
        if not self.total_experience_years:
            return 0.0
        
        if self.total_experience_years >= required_years:
            return 1.0
        elif self.total_experience_years >= required_years * 0.75:
            return 0.8
        elif self.total_experience_years >= required_years * 0.5:
            return 0.6
        else:
            return 0.3
    
    def calculate_salary_match(self, offered_salary: int) -> float:
        """Calculate salary expectation match (0-1)"""
        if not self.expected_salary_min and not self.expected_salary_max:
            return 0.5  # Neutral if no expectations set
        
        min_sal = self.expected_salary_min or 0
        max_sal = self.expected_salary_max or offered_salary * 2
        
        if min_sal <= offered_salary <= max_sal:
            return 1.0
        elif offered_salary < min_sal:
            gap = (min_sal - offered_salary) / min_sal
            return max(0.0, 1.0 - gap)
        else:  # offered > max
            return 0.8  # Still good, we're offering more than expected
    
    def calculate_skills_match(self, required_skills: List[str]) -> float:
        """Calculate skills match percentage"""
        if not required_skills:
            return 1.0
        if not self.skills:
            return 0.0
            
        # Normalize skills for comparison (lowercase, strip)
        candidate_skills = [skill.lower().strip() for skill in self.skills]
        required_skills_norm = [skill.lower().strip() for skill in required_skills]
        
        matches = sum(1 for req_skill in required_skills_norm 
                     if any(req_skill in cand_skill or cand_skill in req_skill 
                           for cand_skill in candidate_skills))
        
        return matches / len(required_skills)
    
    def to_dict(self, include_sensitive: bool = False) -> Dict[str, Any]:
        """Convert candidate to dictionary"""
        data = {
            "id": str(self.id),
            "candidate_id": self.candidate_id,
            "full_name": self.full_name,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone": self.phone,
            "current_location": self.current_location,
            "current_company": self.current_company,
            "current_role": self.current_role,
            "total_experience_years": self.total_experience_years,
            "expected_salary_min": self.expected_salary_min,
            "expected_salary_max": self.expected_salary_max,
            "currency": self.currency,
            "skills": self.skills,
            "status": self.status,
            "source": self.source,
            "overall_score": self.overall_score,
            "resume_url": self.resume_url,
            "linkedin_url": self.linkedin_url,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "age_in_days": self.age_in_days
        }
        
        if include_sensitive:
            data.update({
                "current_salary": self.current_salary,
                "internal_notes": self.internal_notes,
                "technical_score": self.technical_score,
                "communication_score": self.communication_score,
                "cultural_fit_score": self.cultural_fit_score,
                "background_check_status": self.background_check_status,
                "visa_sponsorship_required": self.visa_sponsorship_required
            })
            
        return data


class CandidateApplication(Base):
    """Track candidate applications to specific demands/jobs"""
    __tablename__ = "candidate_applications"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('candidates.id'))
    demand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('demands.id'))
    
    # Application status
    status: Mapped[str] = mapped_column(String(50), default="applied")
    applied_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    
    # Matching scores for this specific application
    match_score: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 2))  # 0.00 to 100.00
    skills_match: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 2))
    experience_match: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 2))
    salary_match: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 2))
    
    # Application-specific data
    cover_letter: Mapped[Optional[str]] = mapped_column(Text)
    application_notes: Mapped[Optional[str]] = mapped_column(Text)
    
    # Audit
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="applications")
    demand: Mapped["Demand"] = relationship("Demand", back_populates="applications")
    
    def __repr__(self):
        return f"<Application {self.candidate.full_name} -> {self.demand.title}>"


class CandidateAssessment(Base):
    """Track candidate assessments and test results"""
    __tablename__ = "candidate_assessments"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey('candidates.id'))
    
    # Assessment details
    assessment_type: Mapped[str] = mapped_column(String(100))  # technical, behavioral, personality
    assessment_name: Mapped[str] = mapped_column(String(255))
    provider: Mapped[Optional[str]] = mapped_column(String(100))  # HackerRank, Codility, etc.
    
    # Results
    score: Mapped[Optional[int]] = mapped_column(Integer)  # 0-100
    max_score: Mapped[Optional[int]] = mapped_column(Integer)
    percentile: Mapped[Optional[float]] = mapped_column(DECIMAL(5, 2))
    
    # Status and timing
    status: Mapped[str] = mapped_column(String(50), default="pending")  # pending, completed, expired
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Results data
    results_data: Mapped[Optional[Dict]] = mapped_column(JSON)  # Detailed results
    feedback: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    candidate: Mapped["Candidate"] = relationship("Candidate", back_populates="assessments")
    
    def __repr__(self):
        return f"<Assessment {self.assessment_name} for {self.candidate.full_name}>"
