"""
Candidate models for Operate-I (internal employees)
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import date
from enum import Enum


class EmployeeAvailability(str, Enum):
    AVAILABLE = "available"
    ALLOCATED = "allocated"
    PARTIALLY_ALLOCATED = "partially_allocated"
    NOTICE_PERIOD = "notice_period"


class CandidateProfile(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    location: str
    job_title: str
    department: str
    skills: List[str]
    experience_years: float
    availability: EmployeeAvailability = EmployeeAvailability.AVAILABLE
    availability_date: Optional[date] = None
    manager_id: Optional[str] = None
    resume_url: Optional[str] = None
    current_allocation: Optional[str] = None
    tags: Optional[List[str]] = None


class CandidateCreate(BaseModel):
    employee_id: str
    full_name: str
    email: EmailStr
    location: str
    job_title: str
    department: str
    skills: List[str]
    experience_years: float


class CandidateUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    job_title: Optional[str] = None
    department: Optional[str] = None
    skills: Optional[List[str]] = None
    availability: Optional[EmployeeAvailability] = None
    availability_date: Optional[date] = None
    resume_url: Optional[str] = None


class CandidateSearchFilters(BaseModel):
    skills: Optional[List[str]] = None
    department: Optional[List[str]] = None
    location: Optional[List[str]] = None
    availability: Optional[List[EmployeeAvailability]] = None
    experience_min: Optional[int] = None
    experience_max: Optional[int] = None


class CandidateResponse(BaseModel):
    candidates: List[CandidateProfile]
    total: int
    page: int
    page_size: int


