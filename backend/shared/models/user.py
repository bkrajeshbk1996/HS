"""
Shared User models
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "admin"
    HR_MANAGER = "hr_manager"
    HIRING_MANAGER = "hiring_manager"
    WORKFORCE_MANAGER = "workforce_manager"
    ACCOUNT_MANAGER = "account_manager"
    EMPLOYEE = "employee"
    GUEST = "guest"

class User(BaseModel):
    id: str
    username: str
    email: EmailStr
    full_name: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    
    # Status
    is_active: bool = True
    is_verified: bool = False
    is_superuser: bool = False
    
    # Profile
    phone: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    location: Optional[str] = None
    manager_id: Optional[str] = None
    
    # Authorization
    roles: List[str] = []
    permissions: List[str] = []
    
    # Session info
    last_login: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class TokenData(BaseModel):
    user_id: Optional[str] = None
    username: Optional[str] = None
    permissions: List[str] = []

class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str = "bearer"
    expires_in: Optional[int] = None

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    full_name: str
    password: str
    roles: List[str] = []
    department: Optional[str] = None
    designation: Optional[str] = None

class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    is_active: Optional[bool] = None
    roles: Optional[List[str]] = None

class UserLogin(BaseModel):
    username: str
    password: str

class PasswordReset(BaseModel):
    token: str
    new_password: str

class PasswordChange(BaseModel):
    current_password: str
    new_password: str
