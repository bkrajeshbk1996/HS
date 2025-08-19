"""
AI-Powered Matching endpoints for Operate-I - REAL IMPLEMENTATION
Advanced candidate-job matching with comprehensive scoring algorithms
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Dict, Any, Optional
import structlog
from datetime import datetime

from shared.models.user import User
from shared.core.auth import get_current_user
from shared.core.database import get_async_db
from services.matching_service import MatchingService

logger = structlog.get_logger()
router = APIRouter()


@router.get("/demand/{demand_id}/candidates")
async def get_candidates_for_demand(
    demand_id: str,
    limit: int = Query(20, ge=1, le=100, description="Number of candidate matches to return"),
    min_score: float = Query(0.3, ge=0.0, le=1.0, description="Minimum match score threshold (0-1)"),
    include_details: bool = Query(True, description="Include detailed match breakdown"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """
    Find best matching candidates for a job demand using AI algorithms.
    
    Returns ranked candidates with comprehensive match scoring.
    """
    try:
        service = MatchingService(db)
        matches = await service.get_matches_for_demand(
            demand_id=demand_id,
            limit=limit,
            min_score_threshold=min_score,
            current_user=current_user
        )
        
        logger.info("Generated candidate matches",
                   demand_id=demand_id,
                   matches_found=len(matches),
                   requested_by=current_user.username)
        
        return {
            "demand_id": demand_id,
            "matches": matches,
            "total_matches": len(matches),
            "min_score_threshold": min_score,
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to get candidate matches",
                    demand_id=demand_id,
                    error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get candidate matches")


@router.get("/candidate/{candidate_id}/jobs")
async def get_jobs_for_candidate(
    candidate_id: str,
    limit: int = Query(20, ge=1, le=100, description="Number of job matches to return"),
    min_score: float = Query(0.3, ge=0.0, le=1.0, description="Minimum match score threshold"),
    include_growth_opportunities: bool = Query(True, description="Include career growth analysis"),
    db: AsyncSession = Depends(get_async_db),
    current_user: User = Depends(get_current_user)
):
    """
    Find best matching job opportunities for a candidate.
    
    Returns ranked jobs with career growth potential analysis.
    """
    try:
        service = MatchingService(db)
        matches = await service.get_matches_for_candidate(
            candidate_id=candidate_id,
            limit=limit,
            min_score_threshold=min_score,
            current_user=current_user
        )
        
        return {
            "candidate_id": candidate_id,
            "matches": matches,
            "total_matches": len(matches),
            "include_growth_analysis": include_growth_opportunities,
            "generated_at": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error("Failed to get job matches",
                    candidate_id=candidate_id,
                    error=str(e))
        raise HTTPException(status_code=500, detail="Failed to get job matches")