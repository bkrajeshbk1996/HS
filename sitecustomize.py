"""Project bootstrap tweaks loaded automatically by Python at startup.

Ensures the repository's `backend` directory is on sys.path so services can
import `shared` and sibling modules without ad-hoc path hacks or env overrides.
"""
import os
import sys

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
BACKEND_DIR = os.path.join(REPO_ROOT, "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)


