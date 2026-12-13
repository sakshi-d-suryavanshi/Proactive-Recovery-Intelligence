from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.storage.db import Database
from backend.config import settings
Database(settings.database_path)
print(f"SQLite initialized at {settings.database_path}")
