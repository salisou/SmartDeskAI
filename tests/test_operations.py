"""Test per controlli allegati, health check e backup."""
import sqlite3
import zipfile
import pytest

from app.security import scan_attachment, validate_attachment_content
from scripts.backup import create_backup


def test_health_endpoint_risponde_ok(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_validazione_firma_file_txt(tmp_path):
    file_path = tmp_path / "nota.txt"
    file_path.write_text("Test allegato SmartDesk", encoding="utf-8")
    assert validate_attachment_content(file_path, "txt")


def test_validazione_rifiuta_estensione_immagine_con_contenuto_errato(tmp_path):
    file_path = tmp_path / "immagine.png"
    file_path.write_bytes(b"questo non e un PNG")
    assert not validate_attachment_content(file_path, "png")


def test_scansione_obbligatoria_senza_clamav_fallisce_in_sicurezza(tmp_path, monkeypatch):
    import app.security as security
    file_path = tmp_path / "documento.txt"
    file_path.write_text("contenuto", encoding="utf-8")
    monkeypatch.setattr(security.shutil, "which", lambda _name: None)
    assert scan_attachment(file_path, required=True) == "unavailable"


def test_backup_include_database_e_allegati(tmp_path):
    database = tmp_path / "smartdesk.db"
    connection = sqlite3.connect(database)
    connection.execute("CREATE TABLE esempio (id INTEGER PRIMARY KEY, valore TEXT)")
    connection.execute("INSERT INTO esempio (valore) VALUES ('backup verificato')")
    connection.commit()
    connection.close()
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    (uploads / "nota.txt").write_text("allegato", encoding="utf-8")
    backup = create_backup(database, uploads, tmp_path / "backups")
    assert backup.is_file()
    with zipfile.ZipFile(backup) as archive:
        assert "database/smartdesk.sqlite3" in archive.namelist()
        assert "uploads/nota.txt" in archive.namelist()
        with archive.open("database/smartdesk.sqlite3") as database_file:
            extracted = tmp_path / "restored.db"
            extracted.write_bytes(database_file.read())
    restored = sqlite3.connect(extracted)
    value = restored.execute("SELECT valore FROM esempio").fetchone()[0]
    restored.close()
    assert value == "backup verificato"


def test_produzione_non_accetta_rate_limit_in_memory(monkeypatch):
    from app import create_app

    monkeypatch.setenv("FLASK_ENV", "production")
    with pytest.raises(RuntimeError, match="Redis"):
        create_app({"SECRET_KEY": "production-test", "RATELIMIT_STORAGE_URI": "memory://"})
