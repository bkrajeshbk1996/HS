import os
import sys
import pytest
from typing import Generator


@pytest.fixture(scope="session", autouse=True)
def add_backend_to_syspath() -> Generator[None, None, None]:
    """Ensure `backend` is importable when executing tests from repo root."""
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    backend_dir = os.path.join(repo_root)
    # tests live in backend/tests; add parent 'backend' to sys.path
    parent_backend = os.path.dirname(os.path.abspath(__file__))
    parent_backend = os.path.dirname(parent_backend)
    if parent_backend not in sys.path:
        sys.path.insert(0, parent_backend)
    yield

