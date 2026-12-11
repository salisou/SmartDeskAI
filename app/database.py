"""Connessioni, schema e migrazioni SQLite."""

import sqlite3
from pathlib import Path

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS utenti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    ruolo TEXT NOT NULL DEFAULT 'utente',
    creato_il TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utente_id INTEGER NOT NULL,
    oggetto TEXT NOT NULL,
    descrizione TEXT NOT NULL,
    categoria TEXT NOT NULL DEFAULT 'GENERALE',
    urgenza INTEGER NOT NULL DEFAULT 3 CHECK (urgenza BETWEEN 1 AND 5),
    stato TEXT NOT NULL DEFAULT 'APERTO'
        CHECK (stato IN ('APERTO', 'IN_LAVORAZIONE', 'CHIUSO')),
    risposta_ai TEXT,
    assegnato_a INTEGER,
    creato_il TEXT NOT NULL,
    aggiornato_il TEXT NOT NULL,
    FOREIGN KEY (utente_id) REFERENCES utenti (id) ON DELETE CASCADE,
    FOREIGN KEY (assegnato_a) REFERENCES utenti (id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS ticket_messaggi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL,
    autore_id INTEGER NOT NULL,
    messaggio TEXT NOT NULL,
    creato_il TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES tickets (id) ON DELETE CASCADE,
    FOREIGN KEY (autore_id) REFERENCES utenti (id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS ticket_allegati (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL,
    autore_id INTEGER NOT NULL,
    nome_originale TEXT NOT NULL,
    nome_archivio TEXT NOT NULL,
    creato_il TEXT NOT NULL,
    FOREIGN KEY (ticket_id) REFERENCES tickets (id) ON DELETE CASCADE,
    FOREIGN KEY (autore_id) REFERENCES utenti (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_tickets_utente_id ON tickets (utente_id);
CREATE INDEX IF NOT EXISTS idx_tickets_stato ON tickets (stato);
CREATE INDEX IF NOT EXISTS idx_messaggi_ticket ON ticket_messaggi (ticket_id, creato_il);
CREATE INDEX IF NOT EXISTS idx_allegati_ticket ON ticket_allegati (ticket_id);
"""


def connect_db(database_path: str) -> sqlite3.Connection:
    """Apre una connessione SQLite con vincoli referenziali attivi."""
    is_uri = database_path.startswith("file:")
    if not is_uri and database_path != ":memory:":
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path, uri=is_uri)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def _initialize_schema(connection: sqlite3.Connection) -> None:
    """Crea le tabelle e aggiunge colonne mancanti alle installazioni esistenti."""
    connection.executescript(SCHEMA)
    columns = {
        row["name"] for row in connection.execute("PRAGMA table_info(tickets)")
    }
    if "assegnato_a" not in columns:
        connection.execute(
            "ALTER TABLE tickets ADD COLUMN assegnato_a INTEGER "
            "REFERENCES utenti(id) ON DELETE SET NULL"
        )
    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_tickets_assegnato_a ON tickets (assegnato_a)"
    )
    connection.commit()


def get_db() -> sqlite3.Connection:
    """Restituisce la connessione associata alla richiesta corrente."""
    if "db" not in g:
        g.db = connect_db(current_app.config["DATABASE"])
    return g.db


def close_db(_error: Exception | None = None) -> None:
    """Chiude la connessione al termine della richiesta."""
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_app(app) -> None:
    """Registra la chiusura e mantiene viva la connessione SQLite in-memory."""
    app.teardown_appcontext(close_db)
    database_path = app.config["DATABASE"]
    if database_path == ":memory:":
        database_path = f"file:smartdesk_{id(app)}?mode=memory&cache=shared"
        app.config["DATABASE"] = database_path
        anchor = connect_db(database_path)
        app.extensions["smartdesk_db_anchor"] = anchor
        _initialize_schema(anchor)
        return

    connection = connect_db(database_path)
    try:
        _initialize_schema(connection)
    finally:
        connection.close()
