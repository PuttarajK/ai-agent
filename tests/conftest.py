import os

# Use a fake key so tests never touch the real API
os.environ.setdefault("API_KEY", "test-key")

import pytest

import memory

@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    """Use a temporary database for one test."""
    monkeypatch.setattr(memory, "DB_PATH", tmp_path / "test.db")

    