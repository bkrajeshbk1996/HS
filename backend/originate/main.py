"""
Originate API - Demand Creation and Service Order Management
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from contextlib import asynccontextmanager
import structlog
from typing import List, Optional
import uvicorn

from shared.core.config import settings
from shared.core.database import init_databases, close_databases
from shared.core.auth import get_current_user, require_permissions
from shared.core.tenant import TenantMiddleware
from api.v1 import service_orders, approvals, reports, integrations
from shared.models.user import User

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Originate API service")
    await init_databases()
    yield
    # Shutdown
    logger.info("Shutting down Originate API service")
    await close_databases()

app = FastAPI(
    title="Originate API",
    description="Demand Creation and Service Order Management System",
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
    service_orders.router,
    prefix="/api/v1/service-orders",
    tags=["service-orders"],
    dependencies=[Depends(require_permissions(["originate:read"]))]
)

app.include_router(
    approvals.router,
    prefix="/api/v1/approvals",
    tags=["approvals"],
    dependencies=[Depends(require_permissions(["originate:read"]))]
)

app.include_router(
    reports.router,
    prefix="/api/v1/reports",
    tags=["reports"],
    dependencies=[Depends(require_permissions(["originate:report"]))]
)

app.include_router(
    integrations.router,
    prefix="/api/v1/integrations",
    tags=["integrations"],
    dependencies=[Depends(require_permissions(["originate:integrate"]))]
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "originate-api"}

@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Originate API - Demand Creation and Service Order Management"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )
