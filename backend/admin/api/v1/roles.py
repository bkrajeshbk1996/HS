"""
Roles API endpoints for Admin module
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import structlog

from models.admin import Role, RoleCreate, RoleUpdate, RoleHierarchy
from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()

@router.post("/", response_model=Role, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new role"""
    try:
        role_id = f"ROLE-{role_data.role_name.upper().replace(' ', '_')}"
        
        role = Role(
            role_id=role_id,
            **role_data.model_dump(),
            created_by=current_user.id
        )
        
        # Implementation would save to PostgreSQL
        logger.info("Role created", role_id=role_id, created_by=current_user.id)
        return role
        
    except Exception as e:
        logger.error("Failed to create role", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create role")

@router.get("/", response_model=List[Role])
async def get_roles(
    active_only: bool = True,
    current_user: User = Depends(get_current_user)
):
    """Get all roles"""
    try:
        # Implementation would query PostgreSQL
        return []
        
    except Exception as e:
        logger.error("Failed to get roles", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch roles")

@router.get("/hierarchy", response_model=List[RoleHierarchy])
async def get_role_hierarchy(
    current_user: User = Depends(get_current_user)
):
    """Get role hierarchy"""
    try:
        # Implementation would build hierarchy from PostgreSQL
        return []
        
    except Exception as e:
        logger.error("Failed to get role hierarchy", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch role hierarchy")

@router.get("/{role_id}", response_model=Role)
async def get_role(
    role_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get role by ID"""
    try:
        # Implementation would query PostgreSQL
        raise HTTPException(status_code=404, detail="Role not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get role", role_id=role_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch role")

@router.put("/{role_id}", response_model=Role)
async def update_role(
    role_id: str,
    role_update: RoleUpdate,
    current_user: User = Depends(get_current_user)
):
    """Update role"""
    try:
        # Implementation would update PostgreSQL
        logger.info("Role updated", role_id=role_id, updated_by=current_user.id)
        raise HTTPException(status_code=404, detail="Role not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update role", role_id=role_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update role")

@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: str,
    current_user: User = Depends(get_current_user)
):
    """Delete role"""
    try:
        # Implementation would soft delete in PostgreSQL
        logger.info("Role deleted", role_id=role_id, deleted_by=current_user.id)
        
    except Exception as e:
        logger.error("Failed to delete role", role_id=role_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete role")
