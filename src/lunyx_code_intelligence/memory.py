"""Persistent, bounded conversation memory backed by SQLite."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from .models import ChatMessage


class MemoryStore:
    def __init__(self, database_path: str) -> None:
        self.path = Path(database_path).expanduser()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection, connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL CHECK(role IN ('system', 'user', 'assistant')),
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def add(self, role: str, content: str) -> None:
        if role not in {"system", "user", "assistant"}:
            raise ValueError(f"Unsupported message role: {role}")
        with closing(self._connect()) as connection, connection:
            connection.execute(
                "INSERT INTO messages(role, content, created_at) VALUES (?, ?, ?)",
                (role, content, datetime.now(UTC).isoformat()),
            )

    def recent(self, limit: int = 10) -> list[ChatMessage]:
        if limit < 0:
            raise ValueError("limit cannot be negative")
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                "SELECT role, content FROM messages ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
        return [ChatMessage(row["role"], row["content"]) for row in reversed(rows)]

    def search(self, query: str, limit: int = 5) -> list[ChatMessage]:
        """Simple keyword retrieval; full-text/code indexing is planned for 0.4."""
        terms = [term for term in query.split() if len(term) > 2]
        if not terms or limit <= 0:
            return []
        clauses = " OR ".join("content LIKE ?" for _ in terms)
        params = [f"%{term}%" for term in terms] + [limit]
        with closing(self._connect()) as connection, connection:
            rows = connection.execute(
                f"SELECT role, content FROM messages WHERE {clauses} "
                "ORDER BY id DESC LIMIT ?",
                params,
            ).fetchall()
        return [ChatMessage(row["role"], row["content"]) for row in reversed(rows)]
