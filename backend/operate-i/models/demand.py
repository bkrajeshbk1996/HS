"""
Demand models for Operate-I
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum
from bson import ObjectId

class DemandStatus(str, Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"

class DemandPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class Skill(BaseModel):
    name: str
    level: str  # beginner, intermediate, advanced, expert
    required: bool = True
    weight: float = 1.0

class DemandRequirement(BaseModel):
    min_experience: int = 0
    max_experience: Optional[int] = None
    education_level: Optional[str] = None
    location_preference: Optional[List[str]] = None
    skills: List[Skill] = []
    certifications: Optional[List[str]] = None
    languages: Optional[List[str]] = None

class Demand(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    demand_id: str = Field(..., description="Unique demand identifier")
    title: str
    description: str
    department: str
    hiring_manager: str
    status: DemandStatus = DemandStatus.OPEN
    priority: DemandPriority = DemandPriority.MEDIUM
    
    # Requirements
    requirements: DemandRequirement
    positions_required: int = 1
    positions_filled: int = 0
    
    # Timeline
    created_date: datetime = Field(default_factory=datetime.utcnow)
    target_date: Optional[datetime] = None
    closure_date: Optional[datetime] = None
    
    # Business details
    project_id: Optional[str] = None
    account_id: str
    budget_allocated: Optional[float] = None
    currency: str = "USD"
    
    # External vendor mapping
    external_vendors: Optional[List[str]] = None  # RippleHire, Beeline, etc.
    external_demand_ids: Optional[Dict[str, str]] = None
    
    # Metadata
    created_by: str
    updated_by: Optional[str] = None
    updated_date: Optional[datetime] = None
    tags: Optional[List[str]] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda v: v.isoformat()
        }

class DemandCreate(BaseModel):
    title: str
    description: str
    department: str
    hiring_manager: str
    priority: DemandPriority = DemandPriority.MEDIUM
    requirements: DemandRequirement
    positions_required: int = 1
    target_date: Optional[datetime] = None
    project_id: Optional[str] = None
    account_id: str
    budget_allocated: Optional[float] = None
    external_vendors: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class DemandUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    department: Optional[str] = None
    hiring_manager: Optional[str] = None
    status: Optional[DemandStatus] = None
    priority: Optional[DemandPriority] = None
    requirements: Optional[DemandRequirement] = None
    positions_required: Optional[int] = None
    target_date: Optional[datetime] = None
    budget_allocated: Optional[float] = None
    external_vendors: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class DemandSearchFilters(BaseModel):
    status: Optional[List[DemandStatus]] = None
    priority: Optional[List[DemandPriority]] = None
    department: Optional[List[str]] = None
    hiring_manager: Optional[List[str]] = None
    account_id: Optional[str] = None
    skills: Optional[List[str]] = None
    created_date_from: Optional[datetime] = None
    created_date_to: Optional[datetime] = None
    target_date_from: Optional[datetime] = None
    target_date_to: Optional[datetime] = None
    
class DemandResponse(BaseModel):
    demands: List[Demand]
    total: int
    page: int
    page_size: int
    total_pages: int
