"""Application factory e registrazione delle route."""
import os
from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_wtf.csrf import CSRFProtect
from app.database import init_app as init_database
from app.logging_config import configure_logging

csrf = CSRFProtect()
limiter = Limiter(key_func=get_remote_address, default_limits=[])

# Le route importano limiter: l'estensione deve esistere prima dei Blueprint.
from app.routes.admin import admin_bp
from app.routes.ai import ai_bp
from app.routes.auth import auth_bp
from app.routes.main import main_bp
from app.routes.tickets import tickets_bp

def create_app(test_config: dict | None = None) -> Flask:
    """Crea e configura un'istanza Flask."""
    app = Flask(__name__, instance_relative_config=False)
    environment = os.getenv("FLASK_ENV", "development").lower()
    config_name = "config.ProductionConfig" if environment == "production" else "config.DevelopmentConfig"
    app.config.from_object(config_name)
    if test_config:
        app.config.update(test_config)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY non configurata. Definirla nella variabile d'ambiente o nel file .env.")
    if environment == "production" and str(app.config.get("RATELIMIT_STORAGE_URI", "")).startswith("memory://"):
        raise RuntimeError(
            "In produzione il rate limiting richiede uno storage condiviso, ad esempio Redis. "
            "Configurare RATELIMIT_STORAGE_URI."
        )
    configure_logging(app)
    init_database(app)
    csrf.init_app(app)
    limiter.init_app(app)
    app.register_blueprint(admin_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(ai_bp)

    @app.after_request
    def add_security_headers(response):
        """Aggiunge intestazioni HTTP di sicurezza di base."""
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; style-src 'self'; img-src 'self' data:; "
            "form-action 'self'; frame-ancestors 'none'; base-uri 'self'",
        )
        return response
    return app
