import sqlite3
import os
import threading

from database.schema import SCHEMA_SQL


class DatabaseManager:
    _lock = threading.Lock()

    def __init__(self, db_path: str = "stockflow.db"):
        self._db_path = db_path

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        if self._db_path != ":memory:":
            conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize_schema(self):
        with DatabaseManager._lock:
            conn = self.connect()
            try:
                conn.executescript(SCHEMA_SQL)
                conn.commit()
            finally:
                conn.close()

    @property
    def db_path(self) -> str:
        return self._db_path

    def close(self):
        pass
