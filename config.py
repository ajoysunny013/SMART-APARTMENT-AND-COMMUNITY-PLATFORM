import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def build_database_uri() -> tuple[str, str]:
    """Build SQLAlchemy database URI from environment configuration.

    Supports MySQL via PyMySQL when DB_TYPE=mysql (or DATABASE_URL is set),
    and falls back cleanly to local SQLite when MySQL is not configured.
    Returns (uri, engine_label).
    """
    explicit_url = os.environ.get("DATABASE_URL", "").strip()
    if explicit_url:
        label = "MySQL" if "mysql" in explicit_url.lower() else "Custom SQL"
        return explicit_url, label

    db_type = os.environ.get("DB_TYPE", "sqlite").strip().lower()
    if db_type == "mysql":
        host = os.environ.get("MYSQL_HOST", "127.0.0.1")
        port = os.environ.get("MYSQL_PORT", "3306")
        user = os.environ.get("MYSQL_USER", "root")
        password = os.environ.get("MYSQL_PASSWORD", "")
        database = os.environ.get("MYSQL_DATABASE", "smart_apartment_db")
        uri = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4"
        return uri, f"MySQL ({host}:{port}/{database})"

    sqlite_rel = os.environ.get("SQLITE_DB_PATH", "instance/apartment_community.db")
    sqlite_path = Path(sqlite_rel)
    if not sqlite_path.is_absolute():
        sqlite_path = BASE_DIR / sqlite_path
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    return f"sqlite:///{sqlite_path.as_posix()}", f"SQLite Local Fallback ({sqlite_rel})"


class Config:
    """Flask application configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "smart-apartment-demo-secret-key")
    SQLALCHEMY_DATABASE_URI, DB_ENGINE_LABEL = build_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
    }
    DEMO_MODE = True
