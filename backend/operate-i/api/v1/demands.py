"""
Demand management endpoints for Operate-I - REAL IMPLEMENTATION
Complete job posting management with approval workflows and analytics
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from typing import List, Optional
import structlog
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from models.demand import (
    Demand, DemandCreate, DemandUpdate, DemandSearchFilters, 
    DemandResponse, DemandStatus
)
from shared.models.user import User
from shared.core.auth import get_current_user, require_permissions
from shared.core.database import get_async_db
from services.demand_service import DemandService

logger = structlog.get_logger()
router = APIRouter()


@router.get("/", response_model=DemandResponse)
async def list_demands(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search job titles and descriptions"),
    status: Optional[List[str]] = Query(None, description="Filter by status"),
    department: Optional[List[str]] = Query(None, description="Filter by department"),
    priority: Optional[List[str]] = Query(None, description="Filter by priority"),
    skills: Optional[List[str]] = Query(None, description="Filter by required skills"),
    location: Optional[str] = Query(None, description="Filter by location"),
    hiring_manager_id: Optional[str] = Query(None, description="Filter by hiring manager"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get job demands with advanced filtering and search.
    
    Features:
    - Role-based access control
    - Full-text search across job details
    - Multi-criteria filtering
    - Application statistics included
    - Urgency scoring and prioritization
    """
    try:
        filters = DemandSearchFilters(
            status=status,
            department=department,
            priority=priority,
            skills=skills,
            location=location,
            hiring_manager_id=hiring_manager_id
        )
        
        service = DemandService(db)
        result = await service.get_demands(
            filters=filters,
            page=page,
            page_size=page_size,
            search_text=search,
            user_context=current_user
        )
        
        logger.info("Retrieved demands", 
                   count=len(result.demands),
                   total=result.total,
                   user_id=current_user.id)
        
        return result
        
    except Exception as e:
        logger.error("Failed to get demands", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve job demands")


@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_demand(
    demand_data: DemandCreate,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """
    Create new job posting with approval workflow.
    
    Features:
    - Business rule validation
    - Automatic approval workflow
    - Job board distribution scheduling
    - Stakeholder notifications
    """
    try:
        service = DemandService(db)
        demand = await service.create_demand(demand_data, current_user)
        
        # Schedule background tasks
        if demand.status == DemandStatus.OPEN:
        background_tasks.add_task(
                send_job_posting_notifications,
            demand.demand_id,
            current_user.id
        )
        
        logger.info("Created demand",
                   demand_id=demand.demand_id,
                   title=demand.title,
                   created_by=current_user.username)
        
        return {
            "message": "Job demand created successfully",
            "demand_id": demand.demand_id,
            "id": str(demand.id),
            "status": demand.status,
            "requires_approval": demand.approval_required
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error("Failed to create demand", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create job demand")


@router.get("/{demand_id}", response_model=dict)
async def get_demand(
    demand_id: str,
    include_applications: bool = Query(False, description="Include candidate applications"),
    include_analytics: bool = Query(False, description="Include demand analytics"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed job demand information.
    
    Returns:
    - Complete job posting details
    - Application statistics
    - Performance analytics
    - Match quality metrics
    """
    try:
        service = DemandService(db)
        demand = await service.get_demand_by_id(demand_id, current_user)
        
        if not demand:
            raise HTTPException(status_code=404, detail="Job demand not found")
        
        # Build response
        result = demand.to_dict(include_sensitive=current_user.has_permission('demands:view_sensitive'))
        
        # Add applications if requested
        if include_applications:
            applications = await service.get_demand_applications(demand_id, current_user)
            result['applications'] = applications
        
        # Add analytics if requested
        if include_analytics:
            analytics = await service.get_demand_analytics(demand_id, current_user)
            result['analytics'] = analytics
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get demand", demand_id=demand_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to retrieve job demand")


@router.put("/{demand_id}", response_model=dict)
async def update_demand(
    demand_id: str,
    demand_data: DemandUpdate,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """Update job demand with business rule validation."""
    try:
        service = DemandService(db)
        demand = await service.update_demand(demand_id, demand_data, current_user)
        
        if not demand:
            raise HTTPException(status_code=404, detail="Job demand not found")
        
        return {
            "message": "Job demand updated successfully",
            "demand_id": demand.demand_id,
            "updated_at": demand.updated_at.isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error("Failed to update demand", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update job demand")


@router.post("/{demand_id}/approve")
async def approve_demand(
    demand_id: str,
    approval_notes: Optional[str] = None,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(require_permissions(["demands:approve"]))
):
    """Approve job demand for posting."""
    try:
        service = DemandService(db)
        success = await service.approve_demand(demand_id, current_user, approval_notes)
        
        if not success:
            raise HTTPException(status_code=404, detail="Job demand not found")
        
        return {
            "message": "Job demand approved successfully",
            "approved_by": current_user.username,
            "approved_at": datetime.utcnow().isoformat()
        }
        
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        logger.error("Failed to approve demand", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to approve job demand")


@router.get("/{demand_id}/applications")
async def get_demand_applications(
    demand_id: str,
    include_match_details: bool = Query(True, description="Include detailed match analysis"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """Get all applications for a job demand with match scores."""
    try:
        service = DemandService(db)
        applications = await service.get_demand_applications(
            demand_id, 
            current_user, 
            include_matches=include_match_details
        )
        
        return {
            "demand_id": demand_id,
            "applications": applications,
            "total_applications": len(applications),
            "qualified_applications": len([app for app in applications if app.get('match_score', 0) > 70])
        }
        
    except Exception as e:
        logger.error("Failed to get applications", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get applications")


@router.get("/{demand_id}/analytics")
async def get_demand_analytics(
    demand_id: str,
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """Get comprehensive analytics for a job demand."""
    try:
        service = DemandService(db)
        analytics = await service.get_demand_analytics(demand_id, current_user)
        
        if not analytics:
            raise HTTPException(status_code=404, detail="Job demand not found")
        
        return analytics
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get demand analytics", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get analytics")


# Background task functions
async def send_job_posting_notifications(demand_id: str, user_id: str):
    """Background task to send job posting notifications"""
    # In production, send emails to hiring team, post to Slack, etc.
    logger.info("Sending job posting notifications", demand_id=demand_id)