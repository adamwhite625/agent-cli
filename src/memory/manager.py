"""
High-level interface for persistent memory operations.
"""

from datetime import datetime
from typing import Optional

from src.infrastructure.logger import app_logger
from src.memory.database import Database


class MemoryManager:
    """
    Wraps the SQLite database with domain-aware CRUD methods
    for sessions, messages, and user preferences.
    """

    def __init__(self):
        """Initializes database connection."""
        self.db = Database()
        self.db.connect()

    # --- Session Operations ---

    def create_session(self, session_id: str) -> None:
        """Records a new conversation session in the database."""
        self.db.execute(
            "INSERT INTO sessions (session_id, created_at) VALUES (?, ?)",
            (session_id, datetime.utcnow().isoformat()),
        )
        self.db.commit()
        app_logger.debug(f"Session created: {session_id}")

    def end_session(self, session_id: str, summary: str = "") -> None:
        """Marks a session as ended and optionally stores a summary."""
        self.db.execute(
            "UPDATE sessions SET ended_at = ?, summary = ? WHERE session_id = ?",
            (datetime.utcnow().isoformat(), summary, session_id),
        )
        self.db.commit()

    def get_recent_sessions(self, limit: int = 10) -> list[dict]:
        """Returns the most recent sessions, newest first."""
        cursor = self.db.execute(
            "SELECT * FROM sessions ORDER BY created_at DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in cursor.fetchall()]

    # --- Message Operations ---

    def save_message(
        self, session_id: str, role: str, content: str, name: str = None
    ) -> None:
        """Persists a single message to the database."""
        self.db.execute(
            "INSERT INTO messages (session_id, role, content, name, timestamp) "
            "VALUES (?, ?, ?, ?, ?)",
            (session_id, role, content, name, datetime.utcnow().isoformat()),
        )
        self.db.commit()

    def get_session_messages(self, session_id: str) -> list[dict]:
        """Retrieves all messages for a given session, in chronological order."""
        cursor = self.db.execute(
            "SELECT role, content, name FROM messages "
            "WHERE session_id = ? ORDER BY id ASC",
            (session_id,),
        )
        return [dict(row) for row in cursor.fetchall()]

    # --- Preference Operations ---

    def set_preference(self, key: str, value: str) -> None:
        """Stores or updates a user preference."""
        self.db.execute(
            "INSERT OR REPLACE INTO preferences (key, value, updated_at) "
            "VALUES (?, ?, ?)",
            (key, value, datetime.utcnow().isoformat()),
        )
        self.db.commit()

    def get_preference(self, key: str) -> Optional[str]:
        """Retrieves a user preference by key. Returns None if not found."""
        cursor = self.db.execute(
            "SELECT value FROM preferences WHERE key = ?",
            (key,),
        )
        row = cursor.fetchone()
        return row["value"] if row else None

    def close(self) -> None:
        """Closes the database connection."""
        self.db.close()
