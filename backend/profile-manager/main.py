"""
Profile Manager API - Career Velocity and Employee Profile Management
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import structlog
from typing import List, Optional
import uvicorn

from core.config import settings
from shared.core.database import init_databases, close_databases
from shared.core.auth import get_current_user, require_permissions
from shared.core.tenant import TenantMiddleware
from api.v1 import profiles, career_paths, skills, reports
from shared.models.user import User

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Profile Manager API service")
    await init_databases()
    yield
    # Shutdown
    logger.info("Shutting down Profile Manager API service")
    await close_databases()

app = FastAPI(
    title="Profile Manager API",
    description="Career Velocity and Employee Profile Management System",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Multi-tenancy
app.add_middleware(TenantMiddleware, header_name="X-Tenant-ID", required=False)

# Security
security = HTTPBearer()

# Include routers
app.include_router(
    profiles.router,
    prefix="/api/v1/profiles",
    tags=["profiles"],
    dependencies=[Depends(require_permissions(["profile:read"]))]
)

app.include_router(
    career_paths.router,
    prefix="/api/v1/career-paths",
    tags=["career-paths"],
    dependencies=[Depends(require_permissions(["profile:read"]))]
)

app.include_router(
    skills.router,
    prefix="/api/v1/skills",
    tags=["skills"],
    dependencies=[Depends(require_permissions(["profile:read"]))]
)

app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["reports"],
    dependencies=[Depends(require_permissions(["profile:report"]))]
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "profile-manager-api"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Profile Manager API - Career Velocity and Employee Profile Management"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
