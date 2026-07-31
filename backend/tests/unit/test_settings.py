from pathlib import Path

from app.core import settings


def test_backend_dir_is_absolute_path() -> None:
    assert isinstance(settings.BACKEND_DIR, Path)
    assert settings.BACKEND_DIR.is_absolute()


def test_storage_dir_is_inside_backend_directory() -> None:
    assert settings.STORAGE_DIR == settings.BACKEND_DIR / "storage"


def test_database_path_is_inside_database_directory() -> None:
    assert settings.DATABASE_DIR == settings.STORAGE_DIR / "database"
    assert settings.DATABASE_PATH == settings.DATABASE_DIR / "documents.db"


def test_vector_index_dir_is_inside_storage_directory() -> None:
    assert settings.VECTOR_INDEX_DIR == settings.STORAGE_DIR / "vector_indexes"
