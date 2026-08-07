"""
Tests for the MemoryManager CRUD operations.
"""

import os
import tempfile
from pathlib import Path

import pytest

from src.memory.database import Database
from src.memory.manager import MemoryManager


@pytest.fixture
def temp_db():
    """Creates a temporary database for isolated testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_memory.db"
        db = Database(db_path)
        db.connect()
        yield db
        db.close()


@pytest.fixture
def memory_manager(temp_db):
    """Creates a MemoryManager backed by a temporary database."""
    manager = MemoryManager()
    manager.db = temp_db
    return manager


class TestMemoryManagerSessions:
    """Tests for session lifecycle operations."""

    def test_create_session(self, memory_manager):
        """Verifies that a new session can be created and retrieved."""
        memory_manager.create_session("test-session-1")
        sessions = memory_manager.get_recent_sessions(limit=10)
        assert len(sessions) >= 1
        assert any(s["session_id"] == "test-session-1" for s in sessions)

    def test_end_session(self, memory_manager):
        """Verifies that a session can be ended with a summary."""
        memory_manager.create_session("test-session-2")
        memory_manager.end_session("test-session-2", summary="Test completed")
        sessions = memory_manager.get_recent_sessions(limit=10)
        ended = [s for s in sessions if s["session_id"] == "test-session-2"]
        assert len(ended) == 1
        assert ended[0]["ended_at"] is not None
        assert ended[0]["summary"] == "Test completed"

    def test_recent_sessions_ordering(self, memory_manager):
        """Verifies that sessions are returned newest-first."""
        memory_manager.create_session("session-a")
        memory_manager.create_session("session-b")
        sessions = memory_manager.get_recent_sessions(limit=2)
        assert sessions[0]["session_id"] == "session-b"


class TestMemoryManagerMessages:
    """Tests for message persistence operations."""

    def test_save_and_retrieve_messages(self, memory_manager):
        """Verifies that messages can be saved and loaded for a session."""
        memory_manager.create_session("msg-session")
        memory_manager.save_message("msg-session", "user", "Hello")
        memory_manager.save_message("msg-session", "assistant", "Hi there")

        messages = memory_manager.get_session_messages("msg-session")
        assert len(messages) == 2
        assert messages[0]["role"] == "user"
        assert messages[0]["content"] == "Hello"
        assert messages[1]["role"] == "assistant"

    def test_empty_session_messages(self, memory_manager):
        """Verifies that an empty session returns no messages."""
        memory_manager.create_session("empty-session")
        messages = memory_manager.get_session_messages("empty-session")
        assert len(messages) == 0


class TestMemoryManagerPreferences:
    """Tests for user preference operations."""

    def test_set_and_get_preference(self, memory_manager):
        """Verifies that preferences can be stored and retrieved."""
        memory_manager.set_preference("theme", "dark")
        value = memory_manager.get_preference("theme")
        assert value == "dark"

    def test_update_preference(self, memory_manager):
        """Verifies that updating a preference overwrites the previous value."""
        memory_manager.set_preference("lang", "en")
        memory_manager.set_preference("lang", "vi")
        value = memory_manager.get_preference("lang")
        assert value == "vi"

    def test_missing_preference_returns_none(self, memory_manager):
        """Verifies that a non-existent preference returns None."""
        value = memory_manager.get_preference("nonexistent")
        assert value is None
