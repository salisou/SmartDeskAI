"""Operazioni di persistenza per utenti e ticket."""

from app.database import get_db
from app.exceptions import (
    TicketNotFoundError,
    UserAlreadyExistsError,
    UserNotFoundError,
)
from app.models import Ticket, Utente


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
        id=row["id"],
        nome=row["nome"],
        email=row["email"],
        password_hash=row["password_hash"],
        ruolo=row["ruolo"],
        creato_il=row["creato_il"],
    )


def get_user_by_id(user_id: int) -> Utente:
    """Recupera un utente tramite ID o solleva UserNotFoundError."""
    row = get_db().execute("SELECT * FROM utenti WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise UserNotFoundError("Utente non trovato.")
    return Utente(
        id=row["id"],
        nome=row["nome"],
        email=row["email"],
        password_hash=row["password_hash"],
        ruolo=row["ruolo"],
        creato_il=row["creato_il"],
    )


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
    return Ticket(
        id=row["id"],
        utente_id=row["utente_id"],
        oggetto=row["oggetto"],
        descrizione=row["descrizione"],
        categoria=row["categoria"],
        urgenza=row["urgenza"],
        stato=row["stato"],
        risposta_ai=row["risposta_ai"],
        creato_il=row["creato_il"],
        aggiornato_il=row["aggiornato_il"],
    )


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
        rows = db.execute("SELECT * FROM tickets ORDER BY creato_il DESC").fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM tickets WHERE utente_id = ? ORDER BY creato_il DESC",
            (user_id,),
        ).fetchall()
    return [_ticket_from_row(row) for row in rows]


def update_ticket_status(ticket_id: int, status: str) -> None:
    """Aggiorna lo stato di un ticket."""
    ticket = get_ticket(ticket_id)
    ticket.stato = Ticket.valida_stato(status)
    from datetime import datetime, timezone

    ticket.aggiornato_il = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db = get_db()
    db.execute(
        "UPDATE tickets SET stato = ?, aggiornato_il = ? WHERE id = ?",
        (ticket.stato, ticket.aggiornato_il, ticket_id),
    )
    db.commit()


def save_ai_response(ticket_id: int, response: str) -> None:
    """Memorizza la proposta AI associata al ticket."""
    get_ticket(ticket_id)
    db = get_db()
    db.execute(
        "UPDATE tickets SET risposta_ai = ? WHERE id = ?", (response, ticket_id)
    )
    db.commit()
