"""
Admin API - Role and Permission Management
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
from api.v1 import users, roles, permissions, accounts
from shared.models.user import User

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Admin API service")
    await init_databases()
    yield
    # Shutdown
    logger.info("Shutting down Admin API service")
    await close_databases()

app = FastAPI(
    title="Admin API",
    description="Role and Permission Management System",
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
    users.router,
    prefix="/api/v1/users",
    tags=["users"],
    dependencies=[Depends(require_permissions(["admin:read"]))]
)

app.include_router(
    roles.router,
    prefix="/api/v1/roles",
    tags=["roles"],
    dependencies=[Depends(require_permissions(["admin:read"]))]
)

app.include_router(
    permissions.router,
    prefix="/api/v1/permissions",
    tags=["permissions"],
    dependencies=[Depends(require_permissions(["admin:read"]))]
)

app.include_router(
    accounts.router,
    prefix="/api/v1/accounts",
    tags=["accounts"],
    dependencies=[Depends(require_permissions(["admin:read"]))]
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "admin-api"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Admin API - Role and Permission Management System"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
