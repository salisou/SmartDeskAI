"""Connessioni e inizializzazione del database SQLite."""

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
    creato_il TEXT NOT NULL,
    aggiornato_il TEXT NOT NULL,
    FOREIGN KEY (utente_id) REFERENCES utenti (id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_tickets_utente_id ON tickets (utente_id);
CREATE INDEX IF NOT EXISTS idx_tickets_stato ON tickets (stato);
"""


def connect_db(database_path: str) -> sqlite3.Connection:
    """Apre una connessione SQLite con vincoli referenziali attivi."""
    if database_path != ":memory:":
        Path(database_path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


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
    """Registra la chiusura della connessione e crea le tabelle."""
    app.teardown_appcontext(close_db)
    database_path = app.config["DATABASE"]
    connection = connect_db(database_path)
    try:
        connection.executescript(SCHEMA)
        connection.commit()
    finally:
        connection.close()
