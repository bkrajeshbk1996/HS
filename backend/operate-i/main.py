"""
Operate-I API - Internal Talent Matching and Interview Management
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
from api.v1 import demands, candidates, interviews, reports, matching
from shared.models.user import User

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Operate-I API service")
    await init_databases()
    yield
    # Shutdown
    logger.info("Shutting down Operate-I API service")
    await close_databases()

app = FastAPI(
    title="Operate-I API",
    description="Internal Talent Matching and Interview Management System",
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
    demands.router,
    prefix="/api/v1/demands",
    tags=["demands"],
    dependencies=[Depends(require_permissions(["operate_i:read"]))]
)

app.include_router(
    candidates.router,
    prefix="/api/v1/candidates",
    tags=["candidates"],
    dependencies=[Depends(require_permissions(["operate_i:read"]))]
)

app.include_router(
    interviews.router,
    prefix="/api/v1/interviews",
    tags=["interviews"],
    dependencies=[Depends(require_permissions(["operate_i:read"]))]
)

app.include_router(
    matching.router,
    prefix="/api/v1/matching",
    tags=["matching"],
    dependencies=[Depends(require_permissions(["operate_i:read"]))]
)

app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["reports"],
    dependencies=[Depends(require_permissions(["operate_i:report"]))]
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "operate-i-api"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Operate-I API - Internal Talent Matching System"}

@app.get("/api/v1/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
