"""Test configuration helpers."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///./devkit-test.db")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("REDIS_URL", "redis://localhost:6379/0")
os.environ.setdefault("OAUTH_GOOGLE_CLIENT_ID", "test-google-client-id")
os.environ.setdefault("OAUTH_GOOGLE_CLIENT_SECRET", "test-google-client-secret")
os.environ.setdefault("OAUTH_GOOGLE_CALLBACK_URL", "http://localhost:8000/auth/google/callback")
os.environ.setdefault("TEST_DATABASE_URL", "sqlite+aiosqlite:///./devkit-test.db")


