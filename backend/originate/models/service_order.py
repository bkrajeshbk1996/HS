"""
Service Order models for Originate
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum
from decimal import Decimal

class ServiceOrderType(str, Enum):
    NEW_HIRE = "new_hire"
    REPLACEMENT = "replacement"
    BACKFILL = "backfill"
    CONTRACT_EXTENSION = "contract_extension"
    ROLE_CHANGE = "role_change"

class ServiceOrderStatus(str, Enum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    DELEGATED = "delegated"

class ResourceRequirement(BaseModel):
    role_title: str
    department: str
    reporting_manager: str
    employment_type: str = "full_time"  # full_time, part_time, contract
    location: str
    start_date: date
    end_date: Optional[date] = None
    skills_required: List[str] = []
    experience_min: int = 0
    experience_max: Optional[int] = None
    education_requirements: Optional[str] = None
    certifications: Optional[List[str]] = None
    job_description: str
    responsibilities: List[str] = []

class BudgetDetails(BaseModel):
    annual_budget: Optional[Decimal] = None
    hourly_rate: Optional[Decimal] = None
    currency: str = "USD"
    cost_center: str
    budget_approval_required: bool = True
    budget_approver: Optional[str] = None

class ServiceOrder(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    so_number: str = Field(..., description="Unique service order number")
    title: str
    description: str
    type: ServiceOrderType
    status: ServiceOrderStatus = ServiceOrderStatus.DRAFT
    priority: Priority = Priority.MEDIUM
    
    # Requester information
    requester_id: str
    requester_name: str
    requester_email: str
    requester_department: str
    
    # Business details
    business_justification: str
    project_id: Optional[str] = None
    account_id: str
    client_name: Optional[str] = None
    
    # Resource requirements
    resource_requirements: ResourceRequirement
    positions_required: int = 1
    
    # Budget information
    budget_details: BudgetDetails
    
    # Timeline
    requested_start_date: date
    expected_completion_date: Optional[date] = None
    actual_completion_date: Optional[date] = None
    
    # Approval workflow
    approval_required: bool = True
    approval_workflow: List[str] = []  # List of approver IDs
    current_approval_level: int = 0
    
    # Integration details
    external_system_ref: Optional[str] = None
    ust_integration_status: str = "pending"
    operate_i_demand_id: Optional[str] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    created_by: str
    updated_by: Optional[str] = None
    tags: Optional[List[str]] = None
    attachments: Optional[List[str]] = None
    comments: Optional[List[Dict[str, Any]]] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat(),
            date: lambda v: v.isoformat(),
            Decimal: lambda v: float(v)
        }

class ServiceOrderCreate(BaseModel):
    title: str
    description: str
    type: ServiceOrderType
    priority: Priority = Priority.MEDIUM
    business_justification: str
    project_id: Optional[str] = None
    account_id: str
    client_name: Optional[str] = None
    resource_requirements: ResourceRequirement
    positions_required: int = 1
    budget_details: BudgetDetails
    requested_start_date: date
    expected_completion_date: Optional[date] = None
    approval_workflow: Optional[List[str]] = None
    tags: Optional[List[str]] = None

class ServiceOrderUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    type: Optional[ServiceOrderType] = None
    priority: Optional[Priority] = None
    status: Optional[ServiceOrderStatus] = None
    business_justification: Optional[str] = None
    resource_requirements: Optional[ResourceRequirement] = None
    positions_required: Optional[int] = None
    budget_details: Optional[BudgetDetails] = None
    requested_start_date: Optional[date] = None
    expected_completion_date: Optional[date] = None
    tags: Optional[List[str]] = None

class ServiceOrderApproval(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    service_order_id: str
    so_number: str
    approver_id: str
    approver_name: str
    approver_email: str
    approval_level: int
    status: ApprovalStatus = ApprovalStatus.PENDING
    
    # Approval details
    approved_date: Optional[datetime] = None
    rejected_date: Optional[datetime] = None
    comments: Optional[str] = None
    conditions: Optional[List[str]] = None
    
    # Delegation
    delegated_to: Optional[str] = None
    delegated_date: Optional[datetime] = None
    delegation_reason: Optional[str] = None
    
    # SLA tracking
    assigned_date: datetime = Field(default_factory=datetime.utcnow)
    due_date: Optional[datetime] = None
    escalated: bool = False
    escalation_date: Optional[datetime] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    updated_date: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class ApprovalAction(BaseModel):
    action: ApprovalStatus
    comments: Optional[str] = None
    conditions: Optional[List[str]] = None
    delegate_to: Optional[str] = None
    delegation_reason: Optional[str] = None

class ServiceOrderFilter(BaseModel):
    status: Optional[List[ServiceOrderStatus]] = None
    type: Optional[List[ServiceOrderType]] = None
    priority: Optional[List[Priority]] = None
    requester_id: Optional[str] = None
    department: Optional[str] = None
    account_id: Optional[str] = None
    created_date_from: Optional[datetime] = None
    created_date_to: Optional[datetime] = None
    approval_pending: Optional[bool] = None

class ServiceOrderResponse(BaseModel):
    service_orders: List[ServiceOrder]
    total: int
    page: int
    page_size: int
    total_pages: int

class ServiceOrderStats(BaseModel):
    total_orders: int
    pending_approval: int
    in_progress: int
    completed: int
    cancelled: int
    avg_completion_days: float
    budget_allocated: Decimal
    budget_utilized: Decimal

# Report models
class SOReport(BaseModel):
    id: str
    report_name: str
    report_type: str
    parameters: Dict[str, Any]
    generated_date: datetime
    file_url: Optional[str] = None
    status: str = "pending"

class HRCountryMaster(BaseModel):
    country_code: str
    country_name: str
    region: str
    currency: str
    locations: List[str]
    active: bool = True

class HRDepartment(BaseModel):
    department_code: str
    department_name: str
    parent_department: Optional[str] = None
    department_head: str
    cost_center: str
    budget_allocated: Decimal
    employee_count: int
    active: bool = True
