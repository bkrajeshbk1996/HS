"""
Integration API - Inbound/Outbound connectors and event routing
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import structlog
import uvicorn

from shared.core.database import init_databases, close_databases
from shared.core.config import settings
from api.v1 import ust, originate, operate_i, external, health

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Integration API service")
    await init_databases()
    yield
    logger.info("Shutting down Integration API service")
    await close_databases()


app = FastAPI(
    title="Integration API",
    description="Inbound/Outbound integration endpoints and event routing",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(health.router, prefix="/api/v1", tags=["health"]) 
app.include_router(ust.router, prefix="/api/v1/ust", tags=["ust"]) 
app.include_router(originate.router, prefix="/api/v1/originate", tags=["originate"]) 
app.include_router(operate_i.router, prefix="/api/v1/operate-i", tags=["operate-i"]) 
app.include_router(external.router, prefix="/api/v1/external", tags=["external"]) 


@app.get("/")
async def root():
    return {"message": "Integration API running"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=settings.DEBUG)


