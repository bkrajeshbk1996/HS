import os
import sys
import pytest
from httpx import AsyncClient


def _add_path(service_dir: str) -> None:
    """Allow importing service app by modifying sys.path at runtime."""
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "operate-i")
    if service_dir == "operate-i" and backend_dir not in sys.path:
        sys.path.insert(0, os.path.abspath(backend_dir))


@pytest.mark.asyncio
async def test_operate_i_health_and_root():
    _add_path("operate-i")
    from main import app  # type: ignore

    async with AsyncClient(app=app, base_url="http://test") as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json().get("service") == "operate-i-api"

        r2 = await client.get("/")
        assert r2.status_code == 200
        assert "Operate-I" in r2.json().get("message", "")

