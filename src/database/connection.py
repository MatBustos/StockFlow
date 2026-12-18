import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from src.database.schema import SCHEMA_SQL, SCHEMA_VERSION


class Database:
    """Conexión a SQLite con PRAGMAs y transacciones por caso de uso.

    El archivo vive en AppData (no junto al .exe), para que al empaquetar la
    app no se pierdan los datos ni se pisen entre versiones.
    """

    def __init__(self, path=None):
        self._path = str(path or self.default_path())

    @staticmethod
    def default_path():
        base = os.environ.get("APPDATA") or str(Path.home())
        folder = Path(base) / "StockFlow"
        folder.mkdir(parents=True, exist_ok=True)
        return folder / "stockflow.db"

    @property
    def path(self):
        return self._path

    def connect(self):
        conn = sqlite3.connect(self._path)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):
        """Crea las tablas si no existen y controla la versión del esquema."""
        with self.transaction() as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version > SCHEMA_VERSION:
                raise RuntimeError(
                    "La base fue creada por una versión más nueva de la app."
                )
            conn.executescript(SCHEMA_SQL)
            conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @contextmanager
    def transaction(self):
        """Todo o nada: BEGIN IMMEDIATE ... COMMIT / ROLLBACK.

        Una operación de negocio (guardar un pedido y descontar el stock)
        entra entera acá: si se corta en el medio, no queda nada a medias.
        """
        conn = self.connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def is_empty(self):
        with self.transaction() as conn:
            row = conn.execute("SELECT COUNT(*) FROM supplies").fetchone()
            return row[0] == 0
