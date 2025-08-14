import os
import sys
import pytest
from httpx import AsyncClient


def _add_path():
    service_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "profile-manager")
    if service_dir not in sys.path:
        sys.path.insert(0, os.path.abspath(service_dir))


@pytest.mark.asyncio
async def test_profile_manager_health_and_root():
    _add_path()
    from main import app  # type: ignore

    async with AsyncClient(app=app, base_url="http://test") as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json().get("service") == "profile-manager-api"

        r2 = await client.get("/")
        assert r2.status_code == 200
        assert "Profile Manager" in r2.json().get("message", "")

