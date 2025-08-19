"""
User database model with SQLAlchemy ORM
Real implementation with relationships and validation
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey, Table, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime
from typing import List, Optional
import uuid
from passlib.context import CryptContext

from backend.shared.core.database import Base

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Association table for user roles (many-to-many)
user_roles = Table(
    'user_roles',
    Base.metadata,
    Column('user_id', UUID(as_uuid=True), ForeignKey('users.id'), primary_key=True),
    Column('role_id', UUID(as_uuid=True), ForeignKey('roles.id'), primary_key=True),
    Column('assigned_at', DateTime, default=func.now()),
    Column('assigned_by', UUID(as_uuid=True), ForeignKey('users.id')),
    Column('is_active', Boolean, default=True)
)

class User(Base):
    __tablename__ = "users"
    
    # Primary fields
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    
    # Personal information
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))
    phone: Mapped[Optional[str]] = mapped_column(String(20))
    department: Mapped[Optional[str]] = mapped_column(String(100))
    designation: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Status and metadata
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime)
    profile_picture_url: Mapped[Optional[str]] = mapped_column(Text)
    
    # JSON fields for flexible data
    profile_data: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    preferences: Mapped[Optional[dict]] = mapped_column(JSON, default=dict)
    
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    created_by: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    manager_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True), ForeignKey('users.id'))
    
    # Relationships
    roles: Mapped[List["Role"]] = relationship("Role", secondary=user_roles, back_populates="users")
    manager: Mapped[Optional["User"]] = relationship("User", remote_side=[id], foreign_keys=[manager_id])
    direct_reports: Mapped[List["User"]] = relationship("User", foreign_keys=[manager_id])
    created_by_user: Mapped[Optional["User"]] = relationship("User", remote_side=[id], foreign_keys=[created_by])
    
    # Hiring-related relationships
    managed_demands: Mapped[List["Demand"]] = relationship("Demand", foreign_keys="Demand.hiring_manager_id")
    created_candidates: Mapped[List["Candidate"]] = relationship("Candidate", foreign_keys="Candidate.created_by")
    interviews_as_interviewer: Mapped[List["Interview"]] = relationship("Interview", foreign_keys="Interview.interviewer_id")
    
    def __repr__(self):
        return f"<User {self.username} ({self.email})>"
    
    @property
    def full_name(self) -> str:
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    @classmethod
    def hash_password(cls, password: str) -> str:
        """Hash a password"""
        return pwd_context.hash(password)
    
    def verify_password(self, password: str) -> bool:
        """Verify password against hash"""
        return pwd_context.verify(password, self.hashed_password)
    
    def has_role(self, role_name: str) -> bool:
        """Check if user has a specific role"""
        return any(role.name.lower() == role_name.lower() for role in self.roles if role.is_active)
    
    def has_permission(self, permission: str) -> bool:
        """Check if user has a specific permission"""
        for role in self.roles:
            if role.is_active and permission in role.permissions:
                return True
        return self.is_superuser
    
    def to_dict(self, include_sensitive: bool = False) -> dict:
        """Convert user to dictionary"""
        data = {
            "id": str(self.id),
            "username": self.username,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "phone": self.phone,
            "department": self.department,
            "designation": self.designation,
            "is_active": self.is_active,
            "is_superuser": self.is_superuser,
            "is_verified": self.is_verified,
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "profile_picture_url": self.profile_picture_url,
            "roles": [role.name for role in self.roles if role.is_active],
            "manager_id": str(self.manager_id) if self.manager_id else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
        
        if include_sensitive:
            data.update({
                "profile_data": self.profile_data,
                "preferences": self.preferences
            })
            
        return data


class Role(Base):
    __tablename__ = "roles"
    
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    
    # Permissions stored as JSON array
    permissions: Mapped[List[str]] = mapped_column(JSON, default=list)
    
    # Status fields
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)  # System roles can't be deleted
    
    # Audit fields
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    users: Mapped[List["User"]] = relationship("User", secondary=user_roles, back_populates="roles")
    
    def __repr__(self):
        return f"<Role {self.name} ({self.code})>"
    
    def to_dict(self) -> dict:
        """Convert role to dictionary"""
        return {
            "id": str(self.id),
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "permissions": self.permissions,
            "is_active": self.is_active,
            "is_system": self.is_system,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "user_count": len([u for u in self.users if u.is_active])
        }


# Create default roles
DEFAULT_ROLES = [
    {
        "name": "System Administrator",
        "code": "admin",
        "description": "Full system access and management",
        "permissions": ["*"],  # Wildcard for all permissions
        "is_system": True
    },
    {
        "name": "HR Manager", 
        "code": "hr_manager",
        "description": "HR operations and candidate management",
        "permissions": [
            "candidates:create", "candidates:read", "candidates:update", "candidates:delete",
            "demands:create", "demands:read", "demands:update",
            "interviews:create", "interviews:read", "interviews:update",
            "reports:read", "users:read"
        ],
        "is_system": True
    },
    {
        "name": "Hiring Manager",
        "code": "hiring_manager", 
        "description": "Manage hiring for specific departments",
        "permissions": [
            "candidates:read", "demands:create", "demands:read", "demands:update",
            "interviews:create", "interviews:read", "interviews:update",
            "reports:read"
        ],
        "is_system": True
    },
    {
        "name": "Recruiter",
        "code": "recruiter",
        "description": "Candidate sourcing and initial screening",
        "permissions": [
            "candidates:create", "candidates:read", "candidates:update",
            "demands:read", "interviews:read", "interviews:create"
        ],
        "is_system": True
    },
    {
        "name": "Interviewer",
        "code": "interviewer",
        "description": "Conduct interviews and provide feedback",
        "permissions": [
            "candidates:read", "interviews:read", "interviews:update"
        ],
        "is_system": True
    }
]
