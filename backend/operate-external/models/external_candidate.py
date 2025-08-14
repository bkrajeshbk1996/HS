"""
External Candidate models for Operate-External
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

class CandidateStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    BLACKLISTED = "blacklisted"
    HIRED = "hired"
    REJECTED = "rejected"
    ON_HOLD = "on_hold"

class InterviewStage(str, Enum):
    SCREENING = "screening"
    TECHNICAL_ROUND_1 = "technical_round_1"
    TECHNICAL_ROUND_2 = "technical_round_2"
    MANAGERIAL_ROUND = "managerial_round"
    HR_ROUND = "hr_round"
    CLIENT_ROUND = "client_round"
    FINAL_ROUND = "final_round"
    OFFER_DISCUSSION = "offer_discussion"

class InterviewStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"

class InterviewResult(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    ON_HOLD = "on_hold"
    PENDING = "pending"

class AllocationStatus(str, Enum):
    ALLOCATED = "allocated"
    PARTIAL_ALLOCATION = "partial_allocation"
    REJECTED = "rejected"
    PENDING = "pending"
    CANCELLED = "cancelled"

class SourceType(str, Enum):
    DIRECT_APPLICATION = "direct_application"
    REFERRAL = "referral"
    AGENCY = "agency"
    SOCIAL_MEDIA = "social_media"
    JOB_PORTAL = "job_portal"
    CAMPUS_HIRING = "campus_hiring"
    WALK_IN = "walk_in"

class ExternalCandidate(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    candidate_id: str = Field(..., description="Unique external candidate identifier")
    
    # Personal Information
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    alternate_phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    nationality: Optional[str] = None
    current_location: str
    preferred_locations: Optional[List[str]] = None
    
    # Professional Information
    current_designation: str
    current_company: Optional[str] = None
    total_experience_years: float
    relevant_experience_years: Optional[float] = None
    current_ctc: Optional[float] = None
    expected_ctc: Optional[float] = None
    notice_period: Optional[int] = None  # in days
    
    # Skills and Qualifications
    primary_skills: List[str]
    secondary_skills: Optional[List[str]] = None
    certifications: Optional[List[str]] = None
    highest_qualification: str
    university: Optional[str] = None
    graduation_year: Optional[int] = None
    
    # Candidate Status and Source
    status: CandidateStatus = CandidateStatus.ACTIVE
    source: SourceType
    source_details: Optional[str] = None
    referred_by: Optional[str] = None
    agency_name: Optional[str] = None
    
    # Resume and Documents
    resume_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    linkedin_profile: Optional[str] = None
    github_profile: Optional[str] = None
    documents: Optional[List[str]] = None
    
    # Matching and Scoring
    matching_demands: Optional[List[str]] = None
    match_scores: Optional[Dict[str, float]] = None
    overall_score: Optional[float] = None
    
    # Interview Tracking
    current_interview_stage: Optional[InterviewStage] = None
    interview_history: Optional[List[Dict[str, Any]]] = None
    
    # Availability and Preferences
    availability_date: Optional[date] = None
    remote_work_preference: bool = False
    travel_willingness: Optional[str] = None
    shift_preference: Optional[str] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    created_by: str
    updated_by: Optional[str] = None
    last_contacted: Optional[datetime] = None
    notes: Optional[List[Dict[str, Any]]] = None
    tags: Optional[List[str]] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

class ExternalCandidateCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    phone: str
    current_location: str
    current_designation: str
    total_experience_years: float
    primary_skills: List[str]
    highest_qualification: str
    source: SourceType
    source_details: Optional[str] = None
    referred_by: Optional[str] = None
    resume_url: Optional[str] = None

class ExternalCandidateUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    current_location: Optional[str] = None
    current_designation: Optional[str] = None
    current_company: Optional[str] = None
    total_experience_years: Optional[float] = None
    primary_skills: Optional[List[str]] = None
    secondary_skills: Optional[List[str]] = None
    status: Optional[CandidateStatus] = None
    expected_ctc: Optional[float] = None
    notice_period: Optional[int] = None
    availability_date: Optional[date] = None

class Interview(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    interview_id: str
    candidate_id: str
    demand_id: str
    
    # Interview Details
    stage: InterviewStage
    round_number: int
    interview_type: str = "technical"  # technical, hr, managerial, client
    
    # Scheduling
    scheduled_date: datetime
    duration_minutes: int = 60
    interview_mode: str = "online"  # online, offline, phone
    meeting_link: Optional[str] = None
    location: Optional[str] = None
    
    # Participants
    interviewer_ids: List[str]
    interviewer_names: List[str]
    panel_size: int = 1
    
    # Status and Results
    status: InterviewStatus = InterviewStatus.SCHEDULED
    result: Optional[InterviewResult] = None
    score: Optional[float] = None
    max_score: Optional[float] = None
    
    # Feedback and Notes
    technical_feedback: Optional[str] = None
    soft_skills_feedback: Optional[str] = None
    overall_feedback: Optional[str] = None
    strengths: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None
    recommendations: Optional[str] = None
    
    # Next Steps
    next_round_required: bool = False
    next_stage: Optional[InterviewStage] = None
    follow_up_required: bool = False
    follow_up_date: Optional[datetime] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    conducted_by: Optional[str] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class InterviewCreate(BaseModel):
    candidate_id: str
    demand_id: str
    stage: InterviewStage
    scheduled_date: datetime
    interviewer_ids: List[str]
    interview_type: str = "technical"
    duration_minutes: int = 60
    interview_mode: str = "online"
    meeting_link: Optional[str] = None

class InterviewUpdate(BaseModel):
    scheduled_date: Optional[datetime] = None
    status: Optional[InterviewStatus] = None
    result: Optional[InterviewResult] = None
    score: Optional[float] = None
    technical_feedback: Optional[str] = None
    soft_skills_feedback: Optional[str] = None
    overall_feedback: Optional[str] = None
    next_round_required: Optional[bool] = None
    next_stage: Optional[InterviewStage] = None

class ExternalAllocation(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    allocation_id: str
    candidate_id: str
    demand_id: str
    
    # Client Information
    client_name: str
    project_name: Optional[str] = None
    allocation_type: str = "full_time"  # full_time, part_time, contract
    
    # Allocation Details
    status: AllocationStatus = AllocationStatus.PENDING
    allocated_date: Optional[date] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    duration_months: Optional[int] = None
    
    # Financial Details
    bill_rate: Optional[float] = None
    pay_rate: Optional[float] = None
    currency: str = "USD"
    markup_percentage: Optional[float] = None
    
    # Location and Work Details
    work_location: str
    remote_allowed: bool = False
    travel_required: bool = False
    shift_timings: Optional[str] = None
    
    # Status Updates from Client
    client_feedback: Optional[str] = None
    performance_rating: Optional[float] = None
    extension_possible: bool = False
    
    # Integration Details
    external_system_ref: Optional[str] = None
    integration_status: str = "pending"
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    created_by: str
    updated_by: Optional[str] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

class AllocationCreate(BaseModel):
    candidate_id: str
    demand_id: str
    client_name: str
    allocation_type: str = "full_time"
    work_location: str
    start_date: Optional[date] = None
    bill_rate: Optional[float] = None
    pay_rate: Optional[float] = None

class AllocationUpdate(BaseModel):
    status: Optional[AllocationStatus] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    bill_rate: Optional[float] = None
    client_feedback: Optional[str] = None
    performance_rating: Optional[float] = None

class CandidateSearchFilter(BaseModel):
    skills: Optional[List[str]] = None
    location: Optional[str] = None
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None
    status: Optional[CandidateStatus] = None
    availability_date: Optional[date] = None
    source: Optional[SourceType] = None
    current_stage: Optional[InterviewStage] = None

class CandidateMatch(BaseModel):
    candidate: ExternalCandidate
    demand_id: str
    match_score: float
    matching_skills: List[str]
    skill_gaps: List[str]
    availability_match: bool
    location_match: bool

class ExternalCandidateStats(BaseModel):
    total_candidates: int
    active_candidates: int
    in_interview: int
    allocated: int
    rejected: int
    source_distribution: Dict[str, int]
    skill_distribution: Dict[str, int]
    location_distribution: Dict[str, int]
    avg_experience: float
