"""Creazione e gestione dei ticket di assistenza."""

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app.exceptions import TicketNotFoundError, ValidationError
from app.models import Ticket
from app.repository import (
    add_ticket_message,
    assign_ticket,
    create_ticket,
    get_ticket,
    list_staff_users,
    list_ticket_messages,
    update_ticket_status,
)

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
    """Mostra il dettaglio, la conversazione e gli strumenti staff."""
    _require_login()
    try:
        ticket = get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    if not _can_view(ticket):
        abort(403)
    is_staff = session.get("role") in {"operatore", "admin"}
    return render_template(
        "ticket_detail.html",
        ticket=ticket,
        is_staff=is_staff,
        messages=list_ticket_messages(ticket_id),
        staff_users=list_staff_users() if is_staff else [],
    )


@tickets_bp.post("/<int:ticket_id>/messages")
def add_message(ticket_id: int):
    """Aggiunge una risposta alla conversazione del ticket."""
    _require_login()
    try:
        ticket = get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    if not _can_view(ticket):
        abort(403)
    try:
        add_ticket_message(ticket_id, session["user_id"], request.form.get("messaggio", ""))
        flash("Messaggio aggiunto alla conversazione.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))


@tickets_bp.post("/<int:ticket_id>/assign")
def change_assignment(ticket_id: int):
    """Assegna il ticket a un operatore; azione riservata allo staff."""
    _require_staff()
    try:
        get_ticket(ticket_id)
        raw_operator_id = request.form.get("operatore_id", "").strip()
        operator_id = int(raw_operator_id) if raw_operator_id else None
        assign_ticket(ticket_id, operator_id)
        flash("Assegnazione del ticket aggiornata.", "success")
    except TicketNotFoundError:
        abort(404)
    except (ValueError, TypeError) as error:
        flash(str(error) or "Operatore non valido.", "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))


@tickets_bp.post("/<int:ticket_id>/status")
def change_status(ticket_id: int):
    """Modifica lo stato del ticket solo per il personale di assistenza."""
    _require_staff()
    try:
        get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    try:
        update_ticket_status(ticket_id, request.form.get("stato", ""))
        flash("Stato del ticket aggiornato.", "success")
    except ValidationError as error:
        flash(str(error), "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
