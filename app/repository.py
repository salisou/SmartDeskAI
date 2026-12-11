"""Operazioni di persistenza per utenti, ticket e conversazioni."""

from datetime import datetime, timezone

from app.database import get_db
from app.exceptions import (
    TicketNotFoundError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.models import Ticket, Utente


def _now() -> str:
    """Restituisce data e ora UTC in formato ISO."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def create_user(user: Utente) -> int:
    """Salva un utente e restituisce il suo ID."""
    db = get_db()
    try:
        cursor = db.execute(
            """INSERT INTO utenti (nome, email, password_hash, ruolo, creato_il)
               VALUES (?, ?, ?, ?, ?)""",
            (user.nome, user.email, user.password_hash, user.ruolo, user.creato_il),
        )
        db.commit()
        return int(cursor.lastrowid)
    except Exception as error:
        db.rollback()
        if "UNIQUE constraint failed" in str(error):
            raise UserAlreadyExistsError("Email già registrata.") from error
        raise


def get_user_by_email(email: str) -> Utente | None:
    """Cerca un utente tramite email."""
    row = get_db().execute(
        "SELECT * FROM utenti WHERE email = ? COLLATE NOCASE", (email.strip(),)
    ).fetchone()
    if row is None:
        return None
    return Utente(
        id=row["id"], nome=row["nome"], email=row["email"],
        password_hash=row["password_hash"], ruolo=row["ruolo"],
        creato_il=row["creato_il"],
    )


def get_user_by_id(user_id: int) -> Utente:
    """Recupera un utente tramite ID o solleva UserNotFoundError."""
    row = get_db().execute("SELECT * FROM utenti WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise UserNotFoundError("Utente non trovato.")
    return Utente(
        id=row["id"], nome=row["nome"], email=row["email"],
        password_hash=row["password_hash"], ruolo=row["ruolo"],
        creato_il=row["creato_il"],
    )


def list_staff_users() -> list[Utente]:
    """Restituisce gli account operatore e amministratore."""
    rows = get_db().execute(
        "SELECT * FROM utenti WHERE ruolo IN ('operatore', 'admin') ORDER BY nome"
    ).fetchall()
    return [
        Utente(
            id=row["id"], nome=row["nome"], email=row["email"],
            password_hash=row["password_hash"], ruolo=row["ruolo"],
            creato_il=row["creato_il"],
        )
        for row in rows
    ]


def create_ticket(ticket: Ticket) -> int:
    """Salva un ticket e restituisce il suo ID."""
    db = get_db()
    cursor = db.execute(
        """INSERT INTO tickets
           (utente_id, oggetto, descrizione, categoria, urgenza, stato,
            risposta_ai, creato_il, aggiornato_il)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            ticket.utente_id, ticket.oggetto, ticket.descrizione,
            ticket.categoria, ticket.urgenza, ticket.stato, ticket.risposta_ai,
            ticket.creato_il, ticket.aggiornato_il,
        ),
    )
    db.commit()
    return int(cursor.lastrowid)


def _ticket_from_row(row) -> Ticket:
    """Converte una riga SQLite in un oggetto Ticket."""
    ticket = Ticket(
        id=row["id"], utente_id=row["utente_id"], oggetto=row["oggetto"],
        descrizione=row["descrizione"], categoria=row["categoria"],
        urgenza=row["urgenza"], stato=row["stato"],
        risposta_ai=row["risposta_ai"], creato_il=row["creato_il"],
        aggiornato_il=row["aggiornato_il"],
    )
    ticket.assegnato_a = row["assegnato_a"]
    return ticket


def get_ticket(ticket_id: int) -> Ticket:
    """Recupera un ticket tramite ID."""
    row = get_db().execute(
        "SELECT * FROM tickets WHERE id = ?", (ticket_id,)
    ).fetchone()
    if row is None:
        raise TicketNotFoundError("Ticket non trovato.")
    return _ticket_from_row(row)


def list_tickets(user_id: int | None = None) -> list[Ticket]:
    """Elenca i ticket; se indicato, limita la ricerca a un utente."""
    db = get_db()
    if user_id is None:
        rows = db.execute(
            "SELECT * FROM tickets ORDER BY creato_il DESC"
        ).fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM tickets WHERE utente_id = ? ORDER BY creato_il DESC",
            (user_id,),
        ).fetchall()
    return [_ticket_from_row(row) for row in rows]


def update_ticket_status(ticket_id: int, status: str) -> None:
    """Aggiorna lo stato di un ticket."""
    get_ticket(ticket_id)
    valid_status = Ticket.valida_stato(status)
    db = get_db()
    db.execute(
        "UPDATE tickets SET stato = ?, aggiornato_il = ? WHERE id = ?",
        (valid_status, _now(), ticket_id),
    )
    db.commit()


def assign_ticket(ticket_id: int, operator_id: int | None) -> None:
    """Assegna il ticket a un operatore o lo rende non assegnato."""
    get_ticket(ticket_id)
    if operator_id is not None:
        operator = get_user_by_id(operator_id)
        if operator.ruolo not in {"operatore", "admin"}:
            raise ValueError("Il ticket può essere assegnato solo a un operatore o admin.")
    db = get_db()
    db.execute(
        "UPDATE tickets SET assegnato_a = ?, aggiornato_il = ? WHERE id = ?",
        (operator_id, _now(), ticket_id),
    )
    db.commit()


def add_ticket_message(ticket_id: int, author_id: int, message: str) -> int:
    """Aggiunge un messaggio alla conversazione del ticket."""
    get_ticket(ticket_id)
    clean_message = message.strip()
    if not clean_message or len(clean_message) > 5000:
        raise ValueError("Il messaggio deve contenere da 1 a 5000 caratteri.")
    cursor = get_db().execute(
        """INSERT INTO ticket_messaggi (ticket_id, autore_id, messaggio, creato_il)
           VALUES (?, ?, ?, ?)""",
        (ticket_id, author_id, clean_message, _now()),
    )
    get_db().execute(
        "UPDATE tickets SET aggiornato_il = ? WHERE id = ?", (_now(), ticket_id)
    )
    get_db().commit()
    return int(cursor.lastrowid)


def list_ticket_messages(ticket_id: int) -> list[dict]:
    """Restituisce la cronologia con il nome e il ruolo dell'autore."""
    rows = get_db().execute(
        """SELECT m.id, m.ticket_id, m.autore_id, m.messaggio, m.creato_il,
                  u.nome AS autore_nome, u.ruolo AS autore_ruolo
           FROM ticket_messaggi m JOIN utenti u ON u.id = m.autore_id
           WHERE m.ticket_id = ? ORDER BY m.creato_il, m.id""",
        (ticket_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def save_ai_response(ticket_id: int, response: str) -> None:
    """Memorizza la proposta AI associata al ticket."""
    get_ticket(ticket_id)
    db = get_db()
    db.execute(
        "UPDATE tickets SET risposta_ai = ? WHERE id = ?", (response, ticket_id)
    )
    db.commit()




def add_ticket_attachment(
    ticket_id: int, author_id: int, original_name: str, stored_name: str
) -> int:
    """Registra i metadati di un allegato già salvato in area privata."""
    get_ticket(ticket_id)
    cursor = get_db().execute(
        """INSERT INTO ticket_allegati
           (ticket_id, autore_id, nome_originale, nome_archivio, creato_il)
           VALUES (?, ?, ?, ?, ?)""",
        (ticket_id, author_id, original_name, stored_name, _now()),
    )
    get_db().commit()
    return int(cursor.lastrowid)


def list_ticket_attachments(ticket_id: int) -> list[dict]:
    """Elenca gli allegati associati a un ticket."""
    rows = get_db().execute(
        """SELECT id, ticket_id, autore_id, nome_originale, creato_il
           FROM ticket_allegati WHERE ticket_id = ? ORDER BY id""",
        (ticket_id,),
    ).fetchall()
    return [dict(row) for row in rows]


def get_ticket_attachment(attachment_id: int) -> dict | None:
    """Recupera i metadati di un allegato tramite ID."""
    row = get_db().execute(
        "SELECT * FROM ticket_allegati WHERE id = ?", (attachment_id,)
    ).fetchone()
    return dict(row) if row else None


def list_users() -> list[Utente]:
    """Restituisce gli account senza esporre gli hash delle password."""
    rows = get_db().execute(
        "SELECT id, nome, email, ruolo, creato_il FROM utenti ORDER BY creato_il DESC"
    ).fetchall()
    return [
        Utente(
            id=row["id"], nome=row["nome"], email=row["email"],
            ruolo=row["ruolo"], creato_il=row["creato_il"],
        )
        for row in rows
    ]


def get_ticket_stats(user_id: int | None = None) -> dict[str, int]:

    """Calcola le statistiche dei ticket, globali o di un singolo utente."""
    db = get_db()
    if user_id is None:
        rows = db.execute(
            "SELECT stato, COUNT(*) AS totale FROM tickets GROUP BY stato"
        )
    else:
        rows = db.execute(
            """SELECT stato, COUNT(*) AS totale FROM tickets
               WHERE utente_id = ? GROUP BY stato""",
            (user_id,),
        )
    stats = {"totale": 0, "APERTO": 0, "IN_LAVORAZIONE": 0, "CHIUSO": 0}
    for row in rows:
        stats[row["stato"]] = row["totale"]
        stats["totale"] += row["totale"]
    return stats
