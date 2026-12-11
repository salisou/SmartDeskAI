"""Test essenziali del flusso web."""

from app.auth_utils import hash_password, verify_password
from app.models import Utente
from app.repository import create_user


def test_registrazione_e_login(client):
    response = client.post(
        "/auth/register",
        data={
            "nome": "Ada Lovelace",
            "email": "ada@example.com",
            "password": "password-sicura",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Dashboard" in response.data


def test_password_viene_salvata_con_hash(app):
    with app.app_context():
        from app.database import get_db

        hashed = hash_password("password-sicura")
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
        assert verify_password(hashed, "password-sicura")
        assert not verify_password(hashed, "password-errata")


def test_un_utente_puo_creare_un_ticket(client):
    client.post(
        "/auth/register",
        data={
            "nome": "Grace Hopper",
            "email": "grace@example.com",
            "password": "password-sicura",
        },
    )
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
