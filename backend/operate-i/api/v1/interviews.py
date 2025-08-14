"""
Interview endpoints for Operate-I
"""
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import structlog

from models.interview import Interview, InterviewCreate, InterviewUpdate
from shared.models.user import User
from shared.core.auth import get_current_user

logger = structlog.get_logger()
router = APIRouter()


@router.post("/", response_model=Interview, status_code=status.HTTP_201_CREATED)
async def schedule_interview(data: InterviewCreate, current_user: User = Depends(get_current_user)):
    return Interview(interview_id="INT-0001", **data.model_dump())


@router.get("/{interview_id}", response_model=Interview)
async def get_interview(interview_id: str, current_user: User = Depends(get_current_user)):
    raise HTTPException(status_code=404, detail="Interview not found")


@router.put("/{interview_id}", response_model=Interview)
async def update_interview(interview_id: str, data: InterviewUpdate, current_user: User = Depends(get_current_user)):
    raise HTTPException(status_code=404, detail="Interview not found")


