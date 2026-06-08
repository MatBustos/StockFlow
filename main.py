import sys
import os
import logging
from pathlib import Path


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(os.path.dirname(sys.executable))
    return Path(os.path.dirname(os.path.abspath(__file__)))


def setup_logging(base_dir: Path):
    log_dir = base_dir / "logs"
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "stockflow.log"),
            logging.StreamHandler(),
        ],
    )


def main():
    base_dir = get_base_dir()

    if getattr(sys, "frozen", False):
        sys.path.insert(0, sys._MEIPASS)
    else:
        sys.path.insert(0, str(base_dir))

    os.chdir(base_dir)

    setup_logging(base_dir)
    logger = logging.getLogger(__name__)
    logger.info("Starting StockFlow application")

    from gui.app import StockFlowApp
    from database.db_manager import DatabaseManager
    from data.sample_data import populate_sample_data

    db_path = str(base_dir / "stockflow.db")
    db = DatabaseManager(db_path)
    conn = db.connect()
    db.initialize_schema()
    populate_sample_data(conn)
    db.close()

    app = StockFlowApp(db_path)
    app.run()

    logger.info("StockFlow application closed")


if __name__ == "__main__":
    main()
