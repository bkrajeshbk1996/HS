"""
Multi-tenancy utilities: middleware and dependency for tenant context.
Reads tenant from X-Tenant-ID header (fallback to 'default').
"""
from typing import Optional
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
import structlog

logger = structlog.get_logger()


class TenantContext:
    def __init__(self, tenant_id: str = "default"):
        self.tenant_id = tenant_id


class TenantMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, header_name: str = "X-Tenant-ID", required: bool = False):
        super().__init__(app)
        self.header_name = header_name
        self.required = required

    async def dispatch(self, request: Request, call_next):
        tenant_id = request.headers.get(self.header_name)
        if self.required and not tenant_id:
            raise HTTPException(status_code=400, detail="Missing X-Tenant-ID header")

        request.state.tenant = TenantContext(tenant_id or "default")
        response = await call_next(request)
        return response


def get_tenant(request: Request) -> TenantContext:
    ctx = getattr(request.state, "tenant", None)
    if not ctx:
        ctx = TenantContext()
    return ctx


