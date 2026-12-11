"""Fixture condivise per i test."""

import pytest

from app import create_app


@pytest.fixture()
def app(tmp_path):
    database = tmp_path / "test-smartdesk.db"
    application = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "test-secret",
            "DATABASE": str(database),
            "WTF_CSRF_ENABLED": False,
            "RATELIMIT_ENABLED": False,
        }
    )
    yield application


@pytest.fixture()
def client(app):
    return app.test_client()
