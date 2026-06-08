import sqlite3
import logging
from pathlib import Path
from database.schema import SCHEMA_SQL

logger = logging.getLogger(__name__)


class DatabaseManager:
    def __init__(self, db_path: str = "stockflow.db"):
        self.db_path = db_path
        self._conn = None

    def connect(self) -> sqlite3.Connection:
        self._conn = sqlite3.connect(self.db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {self.db_path}")
        return self._conn

    @property
    def connection(self) -> sqlite3.Connection:
        if self._conn is None:
            raise RuntimeError("Database not connected. Call connect() first.")
        return self._conn

    def initialize_schema(self) -> None:
        cursor = self._conn.cursor()
        cursor.executescript(SCHEMA_SQL)
        self._conn.commit()
        logger.info("Database schema initialized.")

    def close(self) -> None:
        if self._conn:
            self._conn.close()
            self._conn = None
            logger.info("Database connection closed.")
