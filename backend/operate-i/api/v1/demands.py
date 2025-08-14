"""
Demand management endpoints for Operate-I
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, BackgroundTasks
from typing import List, Optional
import structlog
from datetime import datetime

from models.demand import (
    Demand, DemandCreate, DemandUpdate, DemandSearchFilters, 
    DemandResponse, DemandStatus
)
from shared.models.user import User
from shared.core.auth import get_current_user, require_permissions
# Minimal placeholder services so app runs without extra modules
class DemandService:
    async def get_demands(self, filters, page, page_size, search_text, user_context):
        return DemandResponse(demands=[], total=0, page=page, page_size=page_size, total_pages=0)
    async def get_demand_by_id(self, demand_id, user_context):
        return None
    async def create_demand(self, demand_data, user_context):
        return Demand(
            demand_id="DEMAND-0001",
            title=demand_data.title,
            description=demand_data.description,
            department=demand_data.department,
            hiring_manager=demand_data.hiring_manager,
            requirements=demand_data.requirements,
            account_id=demand_data.account_id,
            created_by=user_context.id,
        )
    async def update_demand(self, demand_id, demand_data, user_context):
        return Demand(
            demand_id=demand_id,
            title=demand_data.title or "",
            description=demand_data.description or "",
            department=demand_data.department or "",
            hiring_manager=demand_data.hiring_manager or "",
            requirements=demand_data.requirements or DemandRequirement(skills=[]),
            account_id="",
            created_by=user_context.id,
        )
    async def sync_to_external_vendor(self, demand_id, external_vendor, user_context):
        return True

class MatchingService:
    async def get_matches_for_demand(self, demand_id, limit, current_user):
        return []

class NotificationService:
    async def send_demand_created_notification(self, demand_id, user_id):
        return True
    async def send_demand_status_notification(self, demand_id, old_status, new_status, user_id):
        return True

logger = structlog.get_logger()
router = APIRouter()

@router.get("/", response_model=DemandResponse)
async def get_demands(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[List[DemandStatus]] = Query(None),
    department: Optional[str] = Query(None),
    hiring_manager: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends()
):
    """Get demands with filtering and pagination"""
    try:
        filters = DemandSearchFilters(
            status=status,
            department=[department] if department else None,
            hiring_manager=[hiring_manager] if hiring_manager else None
        )
        
        result = await demand_service.get_demands(
            filters=filters,
            page=page,
            page_size=page_size,
            search_text=search,
            user_context=current_user
        )
        
        logger.info("Retrieved demands", 
                   user_id=current_user.id, 
                   total=result.total)
        
        return result
        
    except Exception as e:
        logger.error("Error retrieving demands", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve demands"
        )

@router.get("/{demand_id}", response_model=Demand)
async def get_demand(
    demand_id: str,
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends()
):
    """Get a specific demand by ID"""
    try:
        demand = await demand_service.get_demand_by_id(demand_id, current_user)
        
        if not demand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Demand not found"
            )
        
        return demand
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error retrieving demand", 
                    demand_id=demand_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve demand"
        )

@router.post("/", response_model=Demand)
async def create_demand(
    demand_data: DemandCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends(),
    matching_service: MatchingService = Depends(),
    notification_service: NotificationService = Depends()
):
    """Create a new demand"""
    try:
        # Create demand
        demand = await demand_service.create_demand(demand_data, current_user)
        
        # Trigger background tasks
        background_tasks.add_task(
            matching_service.trigger_auto_matching, 
            demand.demand_id
        )
        
        background_tasks.add_task(
            notification_service.send_demand_created_notification,
            demand.demand_id,
            current_user.id
        )
        
        logger.info("Created new demand", 
                   demand_id=demand.demand_id,
                   created_by=current_user.id)
        
        return demand
        
    except Exception as e:
        logger.error("Error creating demand", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create demand"
        )

@router.put("/{demand_id}", response_model=Demand)
async def update_demand(
    demand_id: str,
    demand_data: DemandUpdate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends(),
    notification_service: NotificationService = Depends()
):
    """Update an existing demand"""
    try:
        # Check if demand exists
        existing_demand = await demand_service.get_demand_by_id(demand_id, current_user)
        if not existing_demand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Demand not found"
            )
        
        # Update demand
        updated_demand = await demand_service.update_demand(
            demand_id, demand_data, current_user
        )
        
        # Send notification if status changed
        if demand_data.status and demand_data.status != existing_demand.status:
            background_tasks.add_task(
                notification_service.send_demand_status_notification,
                demand_id,
                existing_demand.status,
                demand_data.status,
                current_user.id
            )
        
        logger.info("Updated demand", 
                   demand_id=demand_id,
                   updated_by=current_user.id)
        
        return updated_demand
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error updating demand", 
                    demand_id=demand_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update demand"
        )

@router.delete("/{demand_id}")
async def delete_demand(
    demand_id: str,
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends()
):
    """Delete a demand (soft delete by changing status to cancelled)"""
    try:
        # Check if demand exists
        existing_demand = await demand_service.get_demand_by_id(demand_id, current_user)
        if not existing_demand:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Demand not found"
            )
        
        # Soft delete by updating status
        await demand_service.update_demand(
            demand_id, 
            DemandUpdate(status=DemandStatus.CANCELLED),
            current_user
        )
        
        logger.info("Deleted demand", 
                   demand_id=demand_id,
                   deleted_by=current_user.id)
        
        return {"message": "Demand cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error deleting demand", 
                    demand_id=demand_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete demand"
        )

@router.get("/{demand_id}/matches")
async def get_demand_matches(
    demand_id: str,
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    matching_service: MatchingService = Depends()
):
    """Get matched candidates for a demand"""
    try:
        matches = await matching_service.get_matches_for_demand(
            demand_id, limit, current_user
        )
        
        return {
            "demand_id": demand_id,
            "matches": matches,
            "total": len(matches)
        }
        
    except Exception as e:
        logger.error("Error retrieving demand matches", 
                    demand_id=demand_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve demand matches"
        )

@router.post("/{demand_id}/external-sync")
async def sync_demand_to_external(
    demand_id: str,
    external_vendor: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    demand_service: DemandService = Depends()
):
    """Sync demand to external vendor (RippleHire/Beeline)"""
    try:
        # Validate external vendor
        if external_vendor not in ["ripplehire", "beeline"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid external vendor"
            )
        
        # Trigger sync in background
        background_tasks.add_task(
            demand_service.sync_to_external_vendor,
            demand_id,
            external_vendor,
            current_user
        )
        
        return {"message": f"Demand sync to {external_vendor} initiated"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error syncing demand to external vendor", 
                    demand_id=demand_id, 
                    external_vendor=external_vendor,
                    error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to sync demand to external vendor"
        )
