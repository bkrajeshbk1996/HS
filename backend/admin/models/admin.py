"""
Admin models for user, role and permission management
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from enum import Enum

class UserStatus(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    LOCKED = "locked"
    PENDING_ACTIVATION = "pending_activation"

class RoleType(str, Enum):
    SYSTEM = "system"
    FUNCTIONAL = "functional"
    CUSTOM = "custom"

class PermissionType(str, Enum):
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    EXECUTE = "execute"
    APPROVE = "approve"
    ADMIN = "admin"

class AdminUser(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str = Field(..., description="Unique user identifier")
    employee_id: Optional[str] = None
    
    # Personal Information
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    
    # Employment Information
    department: str
    designation: str
    business_unit: str
    location: str
    reporting_manager: Optional[str] = None
    cost_center: Optional[str] = None
    
    # Account Information
    username: str
    status: UserStatus = UserStatus.ACTIVE
    account_type: str = "internal"  # internal, external, service
    
    # Role and Permissions
    assigned_roles: List[str] = []
    direct_permissions: Optional[List[str]] = None
    effective_permissions: Optional[List[str]] = None
    
    # Security
    last_login: Optional[datetime] = None
    password_last_changed: Optional[datetime] = None
    failed_login_attempts: int = 0
    account_locked_until: Optional[datetime] = None
    
    # Session Management
    active_sessions: int = 0
    max_sessions: int = 3
    session_timeout: int = 30  # minutes
    
    # Profile Information
    profile_picture_url: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None
    
    # Audit Information
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    updated_date: Optional[datetime] = None
    updated_by: Optional[str] = None
    last_accessed: Optional[datetime] = None
    
    # Approval Workflow
    requires_approval: bool = False
    approved_by: Optional[str] = None
    approved_date: Optional[datetime] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class AdminUserCreate(BaseModel):
    employee_id: Optional[str] = None
    first_name: str
    last_name: str
    email: EmailStr
    phone: Optional[str] = None
    department: str
    designation: str
    business_unit: str
    location: str
    username: str
    assigned_roles: List[str] = []
    reporting_manager: Optional[str] = None

class AdminUserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    business_unit: Optional[str] = None
    location: Optional[str] = None
    status: Optional[UserStatus] = None
    assigned_roles: Optional[List[str]] = None
    reporting_manager: Optional[str] = None

class Role(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    role_id: str = Field(..., description="Unique role identifier")
    role_name: str
    display_name: str
    description: str
    role_type: RoleType = RoleType.FUNCTIONAL
    
    # Role Hierarchy
    parent_role: Optional[str] = None
    child_roles: Optional[List[str]] = None
    role_level: int = 1
    
    # Permissions
    permissions: List[str] = []
    inherited_permissions: Optional[List[str]] = None
    
    # Module Access
    module_access: Dict[str, List[str]] = {}  # module -> [permissions]
    
    # Business Logic
    department_specific: bool = False
    allowed_departments: Optional[List[str]] = None
    location_specific: bool = False
    allowed_locations: Optional[List[str]] = None
    
    # Workflow
    approval_required: bool = False
    approver_roles: Optional[List[str]] = None
    delegation_allowed: bool = True
    max_delegation_levels: int = 2
    
    # Constraints
    max_users: Optional[int] = None
    active_users_count: int = 0
    session_timeout: Optional[int] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    updated_date: Optional[datetime] = None
    updated_by: Optional[str] = None
    active: bool = True
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RoleCreate(BaseModel):
    role_name: str
    display_name: str
    description: str
    role_type: RoleType = RoleType.FUNCTIONAL
    permissions: List[str] = []
    module_access: Dict[str, List[str]] = {}
    parent_role: Optional[str] = None
    department_specific: bool = False
    allowed_departments: Optional[List[str]] = None

class RoleUpdate(BaseModel):
    display_name: Optional[str] = None
    description: Optional[str] = None
    permissions: Optional[List[str]] = None
    module_access: Optional[Dict[str, List[str]]] = None
    active: Optional[bool] = None
    allowed_departments: Optional[List[str]] = None

class Permission(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    permission_id: str = Field(..., description="Unique permission identifier")
    permission_name: str
    display_name: str
    description: str
    permission_type: PermissionType
    
    # Module and Resource
    module: str
    resource: str
    action: str
    
    # Permission Hierarchy
    parent_permission: Optional[str] = None
    child_permissions: Optional[List[str]] = None
    
    # Business Logic
    conditions: Optional[Dict[str, Any]] = None
    constraints: Optional[Dict[str, Any]] = None
    
    # Metadata
    created_date: datetime = Field(default_factory=datetime.utcnow)
    created_by: str
    active: bool = True
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class UserRole(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    user_id: str
    role_id: str
    
    # Assignment Details
    assigned_by: str
    assigned_date: datetime = Field(default_factory=datetime.utcnow)
    effective_from: Optional[datetime] = None
    effective_to: Optional[datetime] = None
    
    # Context
    department_context: Optional[str] = None
    location_context: Optional[str] = None
    project_context: Optional[str] = None
    
    # Status
    active: bool = True
    reason: Optional[str] = None
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class BusinessUnit(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    bu_id: str
    bu_name: str
    bu_code: str
    description: Optional[str] = None
    
    # Hierarchy
    parent_bu: Optional[str] = None
    child_bus: Optional[List[str]] = None
    
    # Details
    head_of_bu: str
    cost_center: str
    location: str
    employee_count: int = 0
    
    # Financial
    budget_allocated: Optional[float] = None
    budget_utilized: Optional[float] = None
    
    # Status
    active: bool = True
    created_date: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True

class AuditLog(BaseModel):
    id: Optional[str] = Field(None, alias="_id")
    log_id: str
    
    # Action Information
    action: str
    resource_type: str
    resource_id: str
    
    # User Information
    user_id: str
    user_name: str
    user_role: str
    
    # Details
    old_values: Optional[Dict[str, Any]] = None
    new_values: Optional[Dict[str, Any]] = None
    changes: Optional[List[str]] = None
    
    # Context
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    session_id: Optional[str] = None
    
    # Metadata
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    module: str
    severity: str = "info"  # info, warning, error, critical
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class RoleAssignmentRequest(BaseModel):
    user_id: str
    role_ids: List[str]
    effective_from: Optional[datetime] = None
    effective_to: Optional[datetime] = None
    reason: str
    department_context: Optional[str] = None
    location_context: Optional[str] = None

class UserFilter(BaseModel):
    department: Optional[str] = None
    business_unit: Optional[str] = None
    location: Optional[str] = None
    status: Optional[UserStatus] = None
    role: Optional[str] = None
    created_from: Optional[datetime] = None
    created_to: Optional[datetime] = None

class UserStats(BaseModel):
    total_users: int
    active_users: int
    inactive_users: int
    suspended_users: int
    department_distribution: Dict[str, int]
    role_distribution: Dict[str, int]
    recent_logins: int
    pending_approvals: int

class RoleHierarchy(BaseModel):
    role_id: str
    role_name: str
    level: int
    parent: Optional[str] = None
    children: List['RoleHierarchy'] = []
    permissions_count: int
    users_count: int
