"""Route per richiedere una proposta di risposta AI."""

from flask import Blueprint, abort, flash, redirect, session, url_for

from app.ai_service import generate_ticket_suggestion
from app.exceptions import AIServiceError, TicketNotFoundError
from app.repository import get_ticket, save_ai_response

ai_bp = Blueprint("ai", __name__, url_prefix="/ai")


@ai_bp.post("/tickets/<int:ticket_id>/suggestion")
def ticket_suggestion(ticket_id: int):
    """Genera e salva una bozza AI su richiesta di un operatore."""
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    if session.get("role") not in {"operatore", "admin"}:
        abort(403)
    try:
        ticket = get_ticket(ticket_id)
        suggestion = generate_ticket_suggestion(ticket.oggetto, ticket.descrizione)
        save_ai_response(ticket_id, suggestion)
        flash("Bozza AI generata. Verificarla prima di utilizzarla.", "success")
    except TicketNotFoundError:
        abort(404)
    except AIServiceError as error:
        flash(str(error), "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
