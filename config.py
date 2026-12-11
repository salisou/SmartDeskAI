"""Configurazioni dell'applicazione SmartDesk AI."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class DevelopmentConfig:
    """Configurazione per lo sviluppo locale."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-this-secret")
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    DATABASE = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "smartdesk.db"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class TestingConfig:
    """Configurazione isolata per i test automatici."""

    TESTING = True
    SECRET_KEY = "testing-secret"
    DATABASE = ":memory:"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"


class ProductionConfig:
    """Configurazione per ambienti di produzione."""

    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = False
    DATABASE = os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "smartdesk.db"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SAMESITE = "Lax"
