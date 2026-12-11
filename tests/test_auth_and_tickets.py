"""Test dei flussi web e dei controlli di autorizzazione."""

from app.auth_utils import hash_password, verify_password
from app.models import Utente
from app.repository import create_user


def register(client, name, email):
    return client.post(
        "/auth/register",
        data={"nome": name, "email": email, "password": "password-sicura-2026"},
        follow_redirects=True,
    )


def test_registrazione_e_login(client):
    response = register(client, "Ada Lovelace", "ada@example.com")
    assert response.status_code == 200
    assert b"Dashboard" in response.data


def test_password_viene_salvata_con_hash(app):
    with app.app_context():
        from app.database import get_db

        hashed = hash_password("password-sicura-2026")
        user = Utente(
            nome="Alan Turing",
            email="alan@example.com",
            password_hash=hashed,
        )
        user_id = create_user(user)
        row = get_db().execute(
            "SELECT password_hash FROM utenti WHERE id = ?", (user_id,)
        ).fetchone()
        assert row["password_hash"] == hashed
        assert verify_password(hashed, "password-sicura-2026")
        assert not verify_password(hashed, "password-errata")


def test_un_utente_puo_creare_un_ticket(client):
    register(client, "Grace Hopper", "grace@example.com")
    response = client.post(
        "/tickets/new",
        data={
            "oggetto": "Stampante non funzionante",
            "descrizione": "La stampante dell'ufficio non stampa.",
            "categoria": "HARDWARE",
            "urgenza": "3",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Stampante non funzionante" in response.data


def test_utente_non_autenticato_non_puo_creare_ticket(client):
    response = client.get("/tickets/new")
    assert response.status_code == 401


def test_utente_non_puo_modificare_lo_stato_del_ticket(client):
    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Problema rete",
            "descrizione": "Connessione assente.",
            "categoria": "RETE",
            "urgenza": "2",
        },
    )
    response = client.post("/tickets/1/status", data={"stato": "CHIUSO"})
    assert response.status_code == 403


def test_utente_non_puo_vedere_ticket_di_un_altro_utente(client):
    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Ticket privato",
            "descrizione": "Descrizione privata.",
            "categoria": "GENERALE",
            "urgenza": "3",
        },
    )
    client.post("/auth/logout")
    register(client, "Ada Lovelace", "ada@example.com")
    response = client.get("/tickets/1")
    assert response.status_code == 403


def test_header_di_sicurezza_presenti(client):
    response = client.get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in response.headers


def test_conversazione_ticket_e_visibile_al_proprietario(client):
    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Errore applicazione",
            "descrizione": "L'applicazione si chiude.",
            "categoria": "SOFTWARE",
            "urgenza": "3",
        },
    )
    response = client.post(
        "/tickets/1/messages",
        data={"messaggio": "Ho riavviato il programma, il problema persiste."},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"il problema persiste" in response.data


def test_statistiche_ticket_dashboard(client):
    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Problema stampante",
            "descrizione": "La stampante non risponde.",
            "categoria": "HARDWARE",
            "urgenza": "2",
        },
    )
    response = client.get("/dashboard")
    assert b"Totale" in response.data
    assert b">1<" in response.data


def test_upload_allegato_e_download_solo_con_permessi(client):
    from io import BytesIO

    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Ticket con allegato",
            "descrizione": "Verificare il documento.",
            "categoria": "GENERALE",
            "urgenza": "2",
        },
    )
    response = client.post(
        "/tickets/1/attachments",
        data={"allegato": (BytesIO(b"documento di prova"), "diagnosi.txt")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"diagnosi.txt" in response.data
    download = client.get("/tickets/attachments/1")
    assert download.status_code == 200
    assert download.data == b"documento di prova"


def test_upload_rifiuta_estensioni_non_consentite(client):
    from io import BytesIO

    register(client, "Grace Hopper", "grace@example.com")
    client.post(
        "/tickets/new",
        data={
            "oggetto": "Ticket con file",
            "descrizione": "Descrizione di test.",
            "categoria": "GENERALE",
            "urgenza": "3",
        },
    )
    response = client.post(
        "/tickets/1/attachments",
        data={"allegato": (BytesIO(b"script"), "payload.exe")},
        content_type="multipart/form-data",
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Formato non consentito" in response.data


def test_utente_non_puo_accedere_alla_gestione_amministrativa(client):
    register(client, "Grace Hopper", "grace@example.com")
    response = client.get("/admin/users")
    assert response.status_code == 403


def test_admin_puo_creare_un_account_operatore(app, client):
    from app.auth_utils import hash_password
    from app.models import Utente
    from app.repository import create_user, get_user_by_email

    with app.app_context():
        admin_id = create_user(
            Utente(
                nome="Amministratore",
                email="admin@example.com",
                password_hash=hash_password("password-admin-sicura"),
                ruolo="admin",
            )
        )

    with client.session_transaction() as session:
        session["user_id"] = admin_id
        session["user_name"] = "Amministratore"
        session["role"] = "admin"

    response = client.post(
        "/admin/users",
        data={
            "nome": "Operatore Uno",
            "email": "operatore@example.com",
            "password": "password-operatore-sicura",
            "ruolo": "operatore",
        },
    )
    assert response.status_code == 302

    with app.app_context():
        operator = get_user_by_email("operatore@example.com")
        assert operator is not None
        assert operator.ruolo == "operatore"


def test_database_in_memory_resta_disponibile_tra_le_richieste():
    from app import create_app
    from app.database import get_db

    memory_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "memory-test-secret",
            "DATABASE": ":memory:",
            "WTF_CSRF_ENABLED": False,
            "RATELIMIT_ENABLED": False,
        }
    )
    with memory_app.app_context():
        row = get_db().execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'tickets'"
        ).fetchone()
        assert row is not None
    response = memory_app.test_client().get("/")
    assert response.status_code == 200


def test_migrazione_database_esistente_aggiunge_colonna_assegnazione(tmp_path):
    import sqlite3

    from app import create_app
    from app.database import get_db

    database = tmp_path / "legacy.db"
    connection = sqlite3.connect(database)
    connection.executescript(
        """
        CREATE TABLE utenti (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            ruolo TEXT NOT NULL DEFAULT 'utente',
            creato_il TEXT NOT NULL
        );
        CREATE TABLE tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            utente_id INTEGER NOT NULL,
            oggetto TEXT NOT NULL,
            descrizione TEXT NOT NULL,
            categoria TEXT NOT NULL DEFAULT 'GENERALE',
            urgenza INTEGER NOT NULL DEFAULT 3,
            stato TEXT NOT NULL DEFAULT 'APERTO',
            risposta_ai TEXT,
            creato_il TEXT NOT NULL,
            aggiornato_il TEXT NOT NULL
        );
        """
    )
    connection.close()

    migrated_app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": "migration-test-secret",
            "DATABASE": str(database),
            "WTF_CSRF_ENABLED": False,
            "RATELIMIT_ENABLED": False,
        }
    )
    with migrated_app.app_context():
        columns = {
            row["name"] for row in get_db().execute("PRAGMA table_info(tickets)")
        }
        assert "assegnato_a" in columns


def test_ticket_puo_essere_assegnato_a_un_operatore(app):
    from app.models import Ticket, Utente
    from app.repository import assign_ticket, create_ticket, create_user, get_ticket

    with app.app_context():
        owner_id = create_user(
            Utente(nome="Proprietario", email="owner@example.com")
        )
        operator_id = create_user(
            Utente(
                nome="Operatore",
                email="operator@example.com",
                ruolo="operatore",
            )
        )
        ticket_id = create_ticket(
            Ticket(
                utente_id=owner_id,
                oggetto="Richiesta di test",
                descrizione="Verificare assegnazione ticket.",
            )
        )
        assign_ticket(ticket_id, operator_id)
        ticket = get_ticket(ticket_id)
        assert ticket.assegnato_a == operator_id


def test_formatter_log_produce_json():
    import json
    import logging

    from app.logging_config import JsonFormatter

    record = logging.LogRecord(
        name="smartdesk.test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="Avvio test",
        args=(),
        exc_info=None,
    )
    payload = json.loads(JsonFormatter().format(record))
    assert payload["level"] == "INFO"
    assert payload["logger"] == "smartdesk.test"
    assert payload["message"] == "Avvio test"
    assert "timestamp" in payload
