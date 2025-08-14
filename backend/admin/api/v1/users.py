"""
Users API endpoints for Admin module
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
import structlog

from models.admin import (
    AdminUser, AdminUserCreate, AdminUserUpdate, 
    UserFilter, UserStats, RoleAssignmentRequest
)
from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()

@router.post("/", response_model=AdminUser, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: AdminUserCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new user"""
    try:
        user_id = f"USR-{datetime.utcnow().strftime('%Y%m%d')}-{current_user.id[:8]}"
        
        admin_user = AdminUser(
            user_id=user_id,
            **user_data.model_dump(),
            created_by=current_user.id
        )
        
        # Implementation would save to PostgreSQL
        logger.info("Admin user created", user_id=user_id, created_by=current_user.id)
        return admin_user
        
    except Exception as e:
        logger.error("Failed to create user", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create user")

@router.get("/", response_model=List[AdminUser])
async def get_users(
    filters: UserFilter = Depends(),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user)
):
    """Get users with filtering and pagination"""
    try:
        # Implementation would query PostgreSQL with filters
        return []
        
    except Exception as e:
        logger.error("Failed to get users", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch users")

@router.get("/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user)
):
    """Get user statistics"""
    try:
        # Implementation would calculate stats from PostgreSQL
        return UserStats(
            total_users=0,
            active_users=0,
            inactive_users=0,
            suspended_users=0,
            department_distribution={},
            role_distribution={},
            recent_logins=0,
            pending_approvals=0
        )
        
    except Exception as e:
        logger.error("Failed to get user stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")

@router.get("/{user_id}", response_model=AdminUser)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get user by ID"""
    try:
        # Implementation would query PostgreSQL
        raise HTTPException(status_code=404, detail="User not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get user", user_id=user_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch user")

@router.put("/{user_id}", response_model=AdminUser)
async def update_user(
    user_id: str,
    user_update: AdminUserUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update user"""
    try:
        # Implementation would update PostgreSQL
        logger.info("User updated", user_id=user_id, updated_by=current_user.id)
        raise HTTPException(status_code=404, detail="User not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update user", user_id=user_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update user")

@router.post("/{user_id}/roles", status_code=status.HTTP_200_OK)
async def assign_roles(
    user_id: str,
    role_assignment: RoleAssignmentRequest,
    current_user: User = Depends(get_current_user)
):
    """Assign roles to user"""
    try:
        # Implementation would assign roles in PostgreSQL
        logger.info("Roles assigned", 
                   user_id=user_id, 
                   roles=role_assignment.role_ids,
                   assigned_by=current_user.id)
        
        return {"message": "Roles assigned successfully"}
        
    except Exception as e:
        logger.error("Failed to assign roles", user_id=user_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to assign roles")

@router.delete("/{user_id}/roles/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_role(
    user_id: str,
    role_id: str,
    current_user: User = Depends(get_current_user)
):
    """Remove role from user"""
    try:
        # Implementation would remove role assignment
        logger.info("Role removed", 
                   user_id=user_id, 
                   role_id=role_id,
                   removed_by=current_user.id)
        
    except Exception as e:
        logger.error("Failed to remove role", 
                    user_id=user_id, role_id=role_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to remove role")
