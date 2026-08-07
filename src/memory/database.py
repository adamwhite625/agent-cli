"""
SQLite wrapper handling connection lifecycle and schema migrations.
"""

import sqlite3
from pathlib import Path

from src.infrastructure.logger import app_logger

DB_PATH = Path(".voice-cli-agent") / "memory.db"

# Schema definition for all memory tables
SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    session_id   TEXT PRIMARY KEY,
    created_at   TEXT NOT NULL,
    ended_at     TEXT,
    summary      TEXT
);

CREATE TABLE IF NOT EXISTS messages (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id   TEXT NOT NULL,
    role         TEXT NOT NULL,
    content      TEXT NOT NULL,
    name         TEXT,
    timestamp    TEXT NOT NULL,
    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
);

CREATE TABLE IF NOT EXISTS preferences (
    key          TEXT PRIMARY KEY,
    value        TEXT NOT NULL,
    updated_at   TEXT NOT NULL
);
"""


class Database:
    """
    SQLite connection manager with automatic schema initialization.
    The database file is stored at .voice-cli-agent/memory.db in the workspace.
    """

    def __init__(self, db_path: Path = DB_PATH):
        """Initializes database path and creates parent directories."""
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection: sqlite3.Connection | None = None

    def connect(self) -> None:
        """Opens a connection and ensures the schema exists."""
        self.connection = sqlite3.connect(str(self.db_path))
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(SCHEMA)
        app_logger.info(f"Database connected: {self.db_path}")

    def execute(self, query: str, params: tuple = ()) -> sqlite3.Cursor:
        """Executes a single SQL query with parameters."""
        if not self.connection:
            self.connect()
        return self.connection.execute(query, params)

    def executemany(self, query: str, params_list: list[tuple]) -> None:
        """Executes a query for each set of parameters in a batch."""
        if not self.connection:
            self.connect()
        self.connection.executemany(query, params_list)

    def commit(self) -> None:
        """Commits the current transaction."""
        if self.connection:
            self.connection.commit()

    def close(self) -> None:
        """Closes the database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None
            app_logger.debug("Database connection closed.")
