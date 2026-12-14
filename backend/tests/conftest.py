"""Test configuration: an isolated data dir, offline providers, small render sizes."""
import os
import sys
import tempfile
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

ROOT = Path(__file__).resolve().parents[2]
_tmp = Path(tempfile.mkdtemp(prefix="cos-test-"))
os.environ.update({
    "CREATOR_OS_DATA_DIR": str(_tmp),
    "CREATOR_OS_ENCRYPTION_KEY": Fernet.generate_key().decode(),
    "CREATOR_OS_LLM_CHAIN": "offline",
    "CREATOR_OS_TTS_CHAIN": "espeak",
    "CREATOR_OS_GEMINI_API_KEY": "",
    "CREATOR_OS_OWNER_TOKEN": "test-token",
    "CREATOR_OS_FPS": "24",
    "CREATOR_OS_LONG_WIDTH": "480", "CREATOR_OS_LONG_HEIGHT": "270",
    "CREATOR_OS_SHORT_WIDTH": "270", "CREATOR_OS_SHORT_HEIGHT": "480",
    "CREATOR_OS_YOUTUBE_CLIENT_SECRETS_FILE": str(_tmp / "no_client_secret.json"),
    # backend/.env is read too when tests run from backend/: blank the owner's CLI choices so tests see the defaults
    "CREATOR_OS_CLAUDE_CODE_MODEL_FAST": "", "CREATOR_OS_CLAUDE_CODE_MODEL_SMART": "", "CREATOR_OS_CLAUDE_CODE_EXTRA_ARGS": "",
    "CREATOR_OS_CODEX_MODEL_FAST": "", "CREATOR_OS_CODEX_MODEL_SMART": "", "CREATOR_OS_CODEX_EXTRA_ARGS": "",
})
sys.path.insert(0, str(ROOT / "backend"))

from creator_os.config import reset_settings  # noqa: E402
from creator_os.db import init_db  # noqa: E402


@pytest.fixture(autouse=True)
def fresh_db(tmp_path, monkeypatch):
    """Every test gets its own database and settings."""
    monkeypatch.setenv("CREATOR_OS_DATABASE_URL", f"sqlite:///{tmp_path / 'test.db'}")
    reset_settings()
    init_db()
    yield
    reset_settings()


@pytest.fixture
def data_dir():
    return _tmp
