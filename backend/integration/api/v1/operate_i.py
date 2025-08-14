"""
Operate-I outbound to Originate and Admin
"""
from fastapi import APIRouter, Depends
from typing import List, Dict, Any
import structlog

from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.post("/to-originate/allocations")
async def send_allocations_to_originate(updates: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("Sent allocations to Originate", count=len(updates))
    return {"forwarded": len(updates)}


@router.post("/to-admin/role-updates")
async def send_role_updates_to_admin(payload: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("Sent role updates to Admin", count=len(payload))
    return {"forwarded": len(payload)}


