"""Configurazioni dell'applicazione SmartDesk AI."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

class DevelopmentConfig:
    """Configurazione per lo sviluppo locale."""
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    DATABASE = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "smartdesk.db"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = False
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    ATTACHMENT_SCAN_REQUIRED = os.getenv("ATTACHMENT_SCAN_REQUIRED", "false").lower() == "true"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

class TestingConfig:
    """Configurazione isolata per i test automatici."""
    TESTING = True
    SECRET_KEY = "testing-secret"
    DATABASE = ":memory:"
    WTF_CSRF_ENABLED = False
    RATELIMIT_ENABLED = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    ATTACHMENT_SCAN_REQUIRED = False
    RATELIMIT_STORAGE_URI = "memory://"

class ProductionConfig:
    """Configurazione per ambienti di produzione."""
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = False
    DATABASE = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "smartdesk.db"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Lax"
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "redis://127.0.0.1:6379/0")
    ATTACHMENT_SCAN_REQUIRED = os.getenv("ATTACHMENT_SCAN_REQUIRED", "true").lower() == "true"
