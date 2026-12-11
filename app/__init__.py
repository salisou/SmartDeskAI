"""Application factory e registrazione delle route."""

from flask import Flask

from app.database import init_app as init_database
from app.routes.ai import ai_bp
from app.routes.auth import auth_bp
from app.routes.main import main_bp
from app.routes.tickets import tickets_bp


def create_app(test_config: dict | None = None) -> Flask:
    """Crea e configura un'istanza Flask.

    Args:
        test_config: configurazione opzionale, utile nei test.

    Returns:
        L'applicazione Flask pronta per essere avviata.
    """
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object("config.DevelopmentConfig")

    if test_config:
        app.config.update(test_config)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY non configurata.")

    init_database(app)

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tickets_bp)
    app.register_blueprint(ai_bp)

    return app
