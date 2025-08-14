"""
Originate outbound to Operate-I and inbound from Originate
"""
from fastapi import APIRouter, Depends
from typing import List, Dict, Any
import structlog

from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.post("/to-operate-i/demands")
async def send_demands_to_operate_i(ids: List[str], current_user: User = Depends(get_current_user)):
    logger.info("Forwarding demands to Operate-I", count=len(ids))
    return {"forwarded": len(ids)}


@router.post("/from-operate-i/allocations")
async def receive_allocations_from_operate_i(updates: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("Received allocations from Operate-I", count=len(updates))
    return {"accepted": len(updates)}


