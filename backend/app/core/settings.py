from pathlib import Path

# Backend application root
BACKEND_DIR = Path(__file__).resolve().parents[2]

# Storage
STORAGE_DIR = BACKEND_DIR / "storage"

DATABASE_DIR = STORAGE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "documents.db"

VECTOR_INDEX_DIR = STORAGE_DIR / "vector_indexes"
