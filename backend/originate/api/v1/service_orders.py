"""
Service Orders API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime
import structlog

from models.service_order import (
    ServiceOrder, ServiceOrderCreate, ServiceOrderUpdate, 
    ServiceOrderFilter, ServiceOrderResponse, ServiceOrderStats
)
from shared.models.user import User
from shared.core.auth import get_current_user
from shared.core.database import get_postgres_db, get_mongodb

logger = structlog.get_logger()
router = APIRouter()

@router.post("/", response_model=ServiceOrder, status_code=status.HTTP_201_CREATED)
async def create_service_order(
    so_data: ServiceOrderCreate,
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Create a new service order"""
    try:
        # Generate SO number
        so_number = f"SO-{datetime.utcnow().strftime('%Y%m%d')}-{current_user.id[:8]}"
        
        service_order = ServiceOrder(
            so_number=so_number,
            **so_data.model_dump(),
            requester_id=current_user.id,
            requester_name=current_user.full_name,
            requester_email=current_user.email,
            requester_department=current_user.department,
            created_by=current_user.id
        )
        
        # Save to database (implementation depends on your DB layer)
        # saved_so = await save_service_order(db, service_order)
        
        logger.info("Service order created", so_number=so_number, user_id=current_user.id)
        return service_order
        
    except Exception as e:
        logger.error("Failed to create service order", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to create service order")

@router.get("/", response_model=ServiceOrderResponse)
async def get_service_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    filters: ServiceOrderFilter = Depends(),
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Get service orders with filtering and pagination"""
    try:
        # Implementation would query database with filters
        # results = await query_service_orders(db, filters, page, page_size, current_user)
        
        # Mock response for now
        return ServiceOrderResponse(
            service_orders=[],
            total=0,
            page=page,
            page_size=page_size,
            total_pages=0
        )
        
    except Exception as e:
        logger.error("Failed to get service orders", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch service orders")

@router.get("/{so_id}", response_model=ServiceOrder)
async def get_service_order(
    so_id: str,
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Get service order by ID"""
    try:
        # Implementation would query database
        # service_order = await get_service_order_by_id(db, so_id, current_user)
        
        # Mock response
        raise HTTPException(status_code=404, detail="Service order not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to get service order", so_id=so_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch service order")

@router.put("/{so_id}", response_model=ServiceOrder)
async def update_service_order(
    so_id: str,
    so_update: ServiceOrderUpdate,
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Update service order"""
    try:
        # Implementation would update database
        # updated_so = await update_service_order_by_id(db, so_id, so_update, current_user)
        
        logger.info("Service order updated", so_id=so_id, user_id=current_user.id)
        raise HTTPException(status_code=404, detail="Service order not found")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to update service order", so_id=so_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to update service order")

@router.delete("/{so_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_service_order(
    so_id: str,
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Delete service order"""
    try:
        # Implementation would delete from database
        # await delete_service_order_by_id(db, so_id, current_user)
        
        logger.info("Service order deleted", so_id=so_id, user_id=current_user.id)
        
    except Exception as e:
        logger.error("Failed to delete service order", so_id=so_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to delete service order")

@router.get("/stats/overview", response_model=ServiceOrderStats)
async def get_service_order_stats(
    current_user: User = Depends(get_current_user),
    db = Depends(get_postgres_db)
):
    """Get service order statistics"""
    try:
        # Implementation would calculate stats from database
        return ServiceOrderStats(
            total_orders=0,
            pending_approval=0,
            in_progress=0,
            completed=0,
            cancelled=0,
            avg_completion_days=0.0,
            budget_allocated=0,
            budget_utilized=0
        )
        
    except Exception as e:
        logger.error("Failed to get service order stats", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")
