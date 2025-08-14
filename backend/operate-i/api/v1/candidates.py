"""
Candidate endpoints for Operate-I
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
import structlog

from models.candidate import (
    CandidateProfile, CandidateCreate, CandidateUpdate, CandidateSearchFilters, CandidateResponse
)
from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.get("/", response_model=CandidateResponse)
async def list_candidates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    skills: Optional[List[str]] = Query(None),
    department: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user)
):
    filters = CandidateSearchFilters(
        skills=skills,
        department=[department] if department else None,
        location=[location] if location else None,
    )
    return CandidateResponse(candidates=[], total=0, page=page, page_size=page_size)


@router.post("/", response_model=CandidateProfile, status_code=status.HTTP_201_CREATED)
async def create_candidate(profile: CandidateCreate, current_user: User = Depends(get_current_user)):
    return CandidateProfile(**profile.model_dump())


@router.get("/{employee_id}", response_model=CandidateProfile)
async def get_candidate(employee_id: str, current_user: User = Depends(get_current_user)):
    raise HTTPException(status_code=404, detail="Candidate not found")


@router.put("/{employee_id}", response_model=CandidateProfile)
async def update_candidate(employee_id: str, update: CandidateUpdate, current_user: User = Depends(get_current_user)):
    raise HTTPException(status_code=404, detail="Candidate not found")


