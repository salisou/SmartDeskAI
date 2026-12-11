"""Creazione e gestione dei ticket di assistenza."""
from pathlib import Path
from uuid import uuid4
from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template, request,
    send_from_directory, session, url_for,
)
from werkzeug.utils import secure_filename
from app.exceptions import TicketNotFoundError, ValidationError
from app.models import Ticket
from app.repository import (
    add_ticket_attachment, add_ticket_message, assign_ticket, create_ticket,
    get_ticket, get_ticket_attachment, list_staff_users, list_ticket_attachments,
    list_ticket_messages, update_ticket_status,
)
from app.security import scan_attachment, validate_attachment_content

tickets_bp = Blueprint("tickets", __name__, url_prefix="/tickets")
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "txt"}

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
    return session.get("role") in {"operatore", "admin"} or ticket.utente_id == session.get("user_id")

def _get_authorized_ticket(ticket_id: int) -> Ticket:
    """Recupera un ticket e applica il controllo di accesso."""
    _require_login()
    try:
        ticket = get_ticket(ticket_id)
    except TicketNotFoundError:
        abort(404)
    if not _can_view(ticket):
        abort(403)
    return ticket

@tickets_bp.route("/new", methods=["GET", "POST"])
def new_ticket():
    """Crea un nuovo ticket associato all'utente autenticato."""
    _require_login()
    if request.method == "POST":
        try:
            ticket = Ticket(
                utente_id=session["user_id"], oggetto=request.form.get("oggetto", ""),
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
    """Mostra il dettaglio, la conversazione, gli allegati e gli strumenti staff."""
    ticket = _get_authorized_ticket(ticket_id)
    is_staff = session.get("role") in {"operatore", "admin"}
    return render_template(
        "ticket_detail.html", ticket=ticket, is_staff=is_staff,
        messages=list_ticket_messages(ticket_id),
        attachments=list_ticket_attachments(ticket_id),
        staff_users=list_staff_users() if is_staff else [],
    )

@tickets_bp.post("/<int:ticket_id>/messages")
def add_message(ticket_id: int):
    """Aggiunge una risposta alla conversazione del ticket."""
    _get_authorized_ticket(ticket_id)
    try:
        add_ticket_message(ticket_id, session["user_id"], request.form.get("messaggio", ""))
        flash("Messaggio aggiunto alla conversazione.", "success")
    except ValueError as error:
        flash(str(error), "error")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))

@tickets_bp.post("/<int:ticket_id>/attachments")
def upload_attachment(ticket_id: int):
    """Valida, scansiona e salva un allegato nell'area privata."""
    _get_authorized_ticket(ticket_id)
    uploaded = request.files.get("allegato")
    if uploaded is None or not uploaded.filename:
        flash("Seleziona un file da caricare.", "error")
        return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
    original_name = secure_filename(uploaded.filename)
    if not original_name or "." not in original_name:
        flash("Nome file non valido.", "error")
        return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
    extension = original_name.rsplit(".", 1)[1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        flash("Formato non consentito. Usa PDF, PNG, JPG o TXT.", "error")
        return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))

    upload_dir = Path(current_app.instance_path) / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}.{extension}"
    stored_path = upload_dir / stored_name
    uploaded.save(stored_path)

    if not validate_attachment_content(stored_path, extension):
        stored_path.unlink(missing_ok=True)
        flash("Il contenuto del file non corrisponde al formato dichiarato.", "error")
        return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))

    scan_status = scan_attachment(stored_path, current_app.config.get("ATTACHMENT_SCAN_REQUIRED", False))
    if scan_status not in {"clean", "disabled"}:
        stored_path.unlink(missing_ok=True)
        if scan_status == "infected":
            message = "L'allegato è stato bloccato perché rilevato come minaccia."
        else:
            message = "Scansione antimalware non disponibile: allegato non accettato."
        flash(message, "error")
        current_app.logger.warning(
            "Allegato rifiutato: ticket_id=%s esito_scansione=%s", ticket_id, scan_status
        )
        return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))
    try:
        add_ticket_attachment(ticket_id, session["user_id"], original_name, stored_name)
    except Exception:
        stored_path.unlink(missing_ok=True)
        raise
    flash("Allegato caricato e verificato correttamente.", "success")
    return redirect(url_for("tickets.ticket_detail", ticket_id=ticket_id))

@tickets_bp.get("/attachments/<int:attachment_id>")
def download_attachment(attachment_id: int):
    """Scarica un allegato solo se l'utente può vedere il ticket collegato."""
    _require_login()
    attachment = get_ticket_attachment(attachment_id)
    if attachment is None:
        abort(404)
    _get_authorized_ticket(attachment["ticket_id"])
    return send_from_directory(
        Path(current_app.instance_path) / "uploads", attachment["nome_archivio"],
        as_attachment=True, download_name=attachment["nome_originale"],
    )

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
