"""
Reports endpoints for Operate-I
"""
from fastapi import APIRouter, Depends
from typing import Dict, Any
from datetime import datetime
from shared.models.user import User
from shared.core.auth import get_current_user

router = APIRouter()


@router.post("/rr")
async def rr_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "RR Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/rr-fulfilment")
async def rr_fulfilment_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "RR Fulfilment Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/supply-activity")
async def supply_activity_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "Supply Activity Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/talent-pool")
async def talent_pool_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "Talent Pool Supply Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/all-supplies")
async def all_supplies_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "All Supplies Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/rr-mapping")
async def rr_mapping_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "RR Mapping Report", "generated": datetime.utcnow().isoformat(), "params": params}


@router.post("/matching-rrs")
async def matching_rrs_report(params: Dict[str, Any], current_user: User = Depends(get_current_user)):
    return {"name": "Matching RRs Report", "generated": datetime.utcnow().isoformat(), "params": params}


