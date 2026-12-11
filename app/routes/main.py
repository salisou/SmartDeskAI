"""Route principali, dashboard e controllo di disponibilità."""
import sqlite3
from flask import Blueprint, current_app, jsonify, redirect, render_template, session, url_for
from app.database import get_db
from app.repository import get_ticket_stats, list_tickets

main_bp = Blueprint("main", __name__)

@main_bp.get("/")
def home():
    """Mostra la pagina iniziale o reindirizza alla dashboard."""
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    return render_template("base.html", landing=True)

@main_bp.get("/healthz")
def health():
    """Controlla che l'applicazione risponda e che il database sia raggiungibile."""
    try:
        get_db().execute("SELECT 1").fetchone()
    except sqlite3.Error:
        current_app.logger.exception("Controllo disponibilità database non riuscito")
        return jsonify({"status": "unhealthy"}), 503
    return jsonify({"status": "ok"}), 200

@main_bp.get("/dashboard")
def dashboard():
    """Mostra ticket e statistiche accessibili all'utente autenticato."""
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    is_staff = session.get("role") in {"operatore", "admin"}
    user_id = None if is_staff else session["user_id"]
    tickets = list_tickets(user_id)
    stats = get_ticket_stats(user_id)
    return render_template("dashboard.html", tickets=tickets, is_staff=is_staff, stats=stats)
