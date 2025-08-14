"""
UST inbound/outbound connectors (bulk demands, status updates)
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
import structlog

from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.post("/bulk-demands")
async def bulk_demands(payload: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("UST bulk demands received", count=len(payload))
    return {"accepted": len(payload)}


@router.post("/demand-status")
async def demand_status(updates: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("UST demand status updates", count=len(updates))
    return {"accepted": len(updates)}


