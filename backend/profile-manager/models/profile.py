"""
Employee Profile models for Profile Manager
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

class EmployeeStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    ON_LEAVE = "on_leave"
    TERMINATED = "terminated"
    RETIRED = "retired"

class SkillLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

class SkillCategory(str, Enum):
    TECHNICAL = "technical"
    SOFT_SKILLS = "soft_skills"
    DOMAIN = "domain"
    CERTIFICATION = "certification"
    LANGUAGE = "language"

class EducationLevel(str, Enum):
    HIGH_SCHOOL = "high_school"
    DIPLOMA = "diploma"
    BACHELORS = "bachelors"
    MASTERS = "masters"
    PHD = "phd"
    CERTIFICATION = "certification"

class Skill(BaseModel):
    skill_id: str
    skill_name: str
    category: SkillCategory
    level: SkillLevel
    years_of_experience: Optional[int] = None
    certified: bool = False
    certification_date: Optional[date] = None
    certification_body: Optional[str] = None
    last_used: Optional[date] = None
    endorsed_by: Optional[List[str]] = None
    self_assessed: bool = True

class Education(BaseModel):
    institution: str
    degree: str
    level: EducationLevel
    field_of_study: str
    start_date: date
    end_date: Optional[date] = None
    grade: Optional[str] = None
    gpa: Optional[float] = None
    achievements: Optional[List[str]] = None

class WorkExperience(BaseModel):
    company: str
    title: str
    department: str
    start_date: date
    end_date: Optional[date] = None
    description: str
    responsibilities: List[str]
    achievements: Optional[List[str]] = None
    technologies_used: Optional[List[str]] = None
    reporting_manager: Optional[str] = None
    team_size: Optional[int] = None

class CareerGoal(BaseModel):
    goal_type: str  # short_term, long_term, skill_based, role_based
    description: str
    target_date: Optional[date] = None
    priority: str = "medium"  # low, medium, high
    status: str = "active"  # active, achieved, paused, cancelled
    milestones: Optional[List[Dict[str, Any]]] = None

class PerformanceRating(BaseModel):
    review_period: str
    overall_rating: float
    technical_rating: Optional[float] = None
    soft_skills_rating: Optional[float] = None
    leadership_rating: Optional[float] = None
    innovation_rating: Optional[float] = None
    feedback: Optional[str] = None
    reviewer: str
    review_date: date
    goals_achieved: Optional[List[str]] = None
    areas_for_improvement: Optional[List[str]] = None

class EmployeeProfile(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    employee_id: str = Field(..., description="Unique employee identifier")
    
    # Personal Information
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    date_of_birth: Optional[date] = None
    nationality: Optional[str] = None
    location: str
    
    # Employment Details
    status: EmployeeStatus = EmployeeStatus.ACTIVE
    job_title: str
    department: str
    team: Optional[str] = None
    reporting_manager: str
    employee_type: str = "full_time"  # full_time, part_time, contract, intern
    join_date: date
    termination_date: Optional[date] = None
    
    # Role Information
    role_family: str
    role_name: str
    career_stream: str
    level: str
    grade: Optional[str] = None
    
    # Skills and Competencies
    skills: List[Skill] = []
    primary_skills: List[str] = []
    secondary_skills: List[str] = []
    
    # Education and Certifications
    education: List[Education] = []
    certifications: List[str] = []
    
    # Work Experience
    work_experience: List[WorkExperience] = []
    total_experience_years: Optional[float] = None
    domain_experience: Optional[Dict[str, float]] = None
    
    # Career Development
    career_goals: List[CareerGoal] = []
    development_plan: Optional[Dict[str, Any]] = None
    mentors: Optional[List[str]] = None
    mentees: Optional[List[str]] = None
    
    # Performance
    performance_ratings: List[PerformanceRating] = []
    current_rating: Optional[float] = None
    
    # Documents and Assets
    resume_url: Optional[str] = None
    profile_picture_url: Optional[str] = None
    documents: Optional[List[str]] = None
    
    # Preferences and Interests
    career_interests: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    remote_work_preference: bool = False
    travel_willingness: Optional[str] = None
    
    # Availability and Status
    current_allocation: Optional[str] = None
    availability_date: Optional[date] = None
    bench_status: bool = False
    notice_period: Optional[int] = None  # in days
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    last_login: Optional[datetime] = None
    profile_completeness: Optional[float] = None
    visibility: str = "internal"  # internal, public, restricted
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat()
        }

class EmployeeProfileCreate(BaseModel):
    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    location: str
    job_title: str
    department: str
    reporting_manager: str
    role_family: str
    role_name: str
    career_stream: str
    level: str
    join_date: date
    employee_type: str = "full_time"

class EmployeeProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    team: Optional[str] = None
    reporting_manager: Optional[str] = None
    status: Optional[EmployeeStatus] = None
    skills: Optional[List[Skill]] = None
    career_goals: Optional[List[CareerGoal]] = None
    preferred_locations: Optional[List[str]] = None
    remote_work_preference: Optional[bool] = None
    travel_willingness: Optional[str] = None

class ProfileSearchFilter(BaseModel):
    skills: Optional[List[str]] = None
    department: Optional[str] = None
    location: Optional[str] = None
    role_family: Optional[str] = None
    career_stream: Optional[str] = None
    level: Optional[str] = None
    status: Optional[EmployeeStatus] = None
    availability: Optional[bool] = None
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None

class ProfileMatch(BaseModel):
    profile: EmployeeProfile
    match_score: float
    matching_skills: List[str]
    skill_gaps: List[str]
    recommendations: Optional[List[str]] = None

class ProfileAnalytics(BaseModel):
    total_profiles: int
    active_employees: int
    bench_strength: int
    skill_distribution: Dict[str, int]
    department_distribution: Dict[str, int]
    location_distribution: Dict[str, int]
    average_experience: float
    top_skills: List[str]

# Career Path Models
class CareerPathStep(BaseModel):
    step_number: int
    role_name: str
    level: str
    required_skills: List[str]
    recommended_experience: int
    typical_duration: int  # in months
    development_activities: List[str]
    prerequisites: Optional[List[str]] = None

class CareerPath(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    path_name: str
    career_stream: str
    role_family: str
    description: str
    steps: List[CareerPathStep]
    total_duration: int  # in months
    success_metrics: Optional[List[str]] = None
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    active: bool = True
    
    class Config:
        populate_by_name = True

class CareerRecommendation(BaseModel):
    employee_id: str
    recommended_paths: List[CareerPath]
    current_position: Dict[str, Any]
    next_recommended_step: Optional[CareerPathStep] = None
    skill_gaps: List[str]
    development_recommendations: List[str]
    timeline: Optional[str] = None

# Skill Master Models
class SkillMaster(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    skill_name: str
    category: SkillCategory
    subcategory: Optional[str] = None
    description: Optional[str] = None
    related_skills: Optional[List[str]] = None
    certifications_available: Optional[List[str]] = None
    market_demand: Optional[str] = None  # high, medium, low
    learning_resources: Optional[List[str]] = None
    created_date: datetime = Field(default_factory=datetime.utcnow)
    active: bool = True
    
    class Config:
        populate_by_name = True

class SkillGapAnalysis(BaseModel):
    employee_id: str
    role_requirements: List[str]
    current_skills: List[str]
    skill_gaps: List[str]
    development_plan: List[Dict[str, Any]]
    priority_skills: List[str]
    estimated_development_time: Dict[str, int]  # skill -> months
