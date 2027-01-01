import sqlite3
import time
from contextlib import closing

from store import HERE, Database

(HERE / "backups").mkdir(exist_ok=True)
target = HERE / "backups" / f"briefready_{time.strftime('%Y%m%d_%H%M%S')}.db"
with closing(sqlite3.connect(Database().path)) as src, closing(sqlite3.connect(target)) as dst:
    src.backup(dst)
print("Backup OK:", target)
