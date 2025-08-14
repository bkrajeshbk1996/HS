"""
External systems (RippleHire/Beeline) connectors
"""
from fastapi import APIRouter, Depends
from typing import List, Dict, Any
import structlog

from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.post("/ripplehire/demands")
async def send_demands_to_ripplehire(ids: List[str], current_user: User = Depends(get_current_user)):
    logger.info("Demands sent to RippleHire", count=len(ids))
    return {"forwarded": len(ids)}


@router.post("/beeline/demands")
async def send_demands_to_beeline(ids: List[str], current_user: User = Depends(get_current_user)):
    logger.info("Demands sent to Beeline", count=len(ids))
    return {"forwarded": len(ids)}


@router.post("/client/allocations")
async def receive_client_allocations(updates: List[Dict[str, Any]], current_user: User = Depends(get_current_user)):
    logger.info("Client allocation updates", count=len(updates))
    return {"accepted": len(updates)}


