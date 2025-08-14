"""
Approvals API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import structlog

from models.service_order import ServiceOrderApproval, ApprovalAction
from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()

@router.get("/pending", response_model=List[ServiceOrderApproval])
async def get_pending_approvals(
    current_user: User = Depends(get_current_user)
):
    """Get pending approvals for current user"""
    try:
        # Implementation would query database for pending approvals
        return []
        
    except Exception as e:
        logger.error("Failed to get pending approvals", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch pending approvals")

@router.post("/{approval_id}/action", status_code=status.HTTP_200_OK)
async def take_approval_action(
    approval_id: str,
    action: ApprovalAction,
    current_user: User = Depends(get_current_user)
):
    """Take action on an approval (approve/reject/delegate)"""
    try:
        # Implementation would update approval status
        logger.info("Approval action taken", 
                   approval_id=approval_id, 
                   action=action.action, 
                   user_id=current_user.id)
        
        return {"message": "Approval action processed successfully"}
        
    except Exception as e:
        logger.error("Failed to process approval action", 
                    approval_id=approval_id, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to process approval action")
