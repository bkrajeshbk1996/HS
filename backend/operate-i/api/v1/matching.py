"""
Matching endpoints for Operate-I
"""
from fastapi import APIRouter, Depends, HTTPException, Query
import structlog

from shared.models.user import User
from shared.core.auth import get_current_user
# Placeholder service for matching; replace with actual implementation
class MatchingService:
    async def get_matches_for_demand(self, demand_id: str, limit: int, current_user):
        return []
    async def get_matches_for_candidate(self, employee_id: str, limit: int, current_user):
        return []

logger = structlog.get_logger()
router = APIRouter()


@router.get("/demand/{demand_id}")
async def matches_for_demand(demand_id: str, limit: int = Query(10, ge=1, le=50), current_user: User = Depends(get_current_user), svc: MatchingService = Depends()):
    return {"demand_id": demand_id, "matches": await svc.get_matches_for_demand(demand_id, limit, current_user)}


@router.get("/candidate/{employee_id}")
async def matches_for_candidate(employee_id: str, limit: int = Query(10, ge=1, le=50), current_user: User = Depends(get_current_user), svc: MatchingService = Depends()):
    return {"employee_id": employee_id, "matches": await svc.get_matches_for_candidate(employee_id, limit, current_user)}


