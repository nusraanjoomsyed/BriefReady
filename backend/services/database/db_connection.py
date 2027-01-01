"""Connects the backend to the database folder (database/store.py)."""
import os
import sys
from pathlib import Path

import config  # noqa: F401  (loads backend/.env)

folder = Path(os.getenv("DATABASE_DIR") or Path(__file__).resolve().parents[3] / "database")
if not (folder / "store.py").exists():
    raise RuntimeError(f"Database folder not found: {folder}")
sys.path.append(str(folder))

from store import Database  # noqa: E402

db = Database()
