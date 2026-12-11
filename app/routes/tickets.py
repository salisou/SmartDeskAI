"""Creazione e gestione dei ticket di assistenza."""

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app.exceptions import TicketNotFoundError, ValidationError
from app.models import Ticket
from app.repository import create_ticket, get_ticket, update_ticket_status

tickets_bp = Blueprint("tickets", __name__, url_prefix="/tickets")


def _require_login():
    """Blocca le richieste prive di sessione autenticata."""
    if not session.get("user_id"):
        abort(401)


def _require_staff():
    """Consente le operazioni riservate a operatori e amministratori."""
    _require_login()
    if session.get("role") not in {"operatore", "admin"}:
        abort(403)


def _can_view(ticket: Ticket) -> bool:
    """Verifica che il ticket appartenga all'utente o sia accessibile allo staff."""
    return (
        session.get("role") in {"operatore", "admin"}
        or ticket.utente_id == session.get("user_id")
    )


@tickets_bp.route("/new", methods=["GET", "POST"])
def new_ticket():
    """Crea un nuovo ticket associato all'utente autenticato."""
    _require_login()
    if request.method == "POST":
        try:
            ticket = Ticket(
                utente_id=session["user_id"],
                oggetto=request.form.get("oggetto", ""),
                descrizione=request.form.get("descrizione", ""),
                categoria=request.form.get("categoria", "GENERALE"),
                urgenza=int(request.form.get("urgenza", "3")),
            )
            ticket_id = create_ticket(ticket)
            flash("Ticket creato correttamente.", "success")
            return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
        except (ValueError, ValidationError) as error:
            flash(str(error) or "Valore di urgenza non valido.", "error")
    return render_template("ticket_new.html")


@tickets_bp.get("/<int:ticket_id>")
def ticket_detail(ticket_id: int):
    """Mostra il dettaglio di un ticket autorizzato."""
    _require_login()
    try:
        ticket = get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    if not _can_view(ticket):
        abort(403)
    is_staff = session.get("role") in {"operatore", "admin"}
    return render_template("ticket_detail.html", ticket=ticket, is_staff=is_staff)


@tickets_bp.post("/<int:ticket_id>/status")
def change_status(ticket_id: int):
    """Modifica lo stato del ticket solo per il personale di assistenza."""
    _require_staff()
    try:
        get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    status = request.form.get("stato", "")
    try:
        update_ticket_status(ticket_id, status)
        flash("Stato del ticket aggiornato.", "success")
    except ValidationError as error:
        flash(str(error), "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
