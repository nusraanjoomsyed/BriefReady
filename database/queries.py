"""Prints how many rows each table holds."""
from store import Database

with Database()._connect() as conn:
    for (name,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"):
        print(f"{name:16}", conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0])
