"""Route principali e dashboard."""

from flask import Blueprint, redirect, render_template, session, url_for

from app.repository import list_tickets

main_bp = Blueprint("main", __name__)


@main_bp.get("/")
def home():
    """Mostra la pagina iniziale o reindirizza alla dashboard."""
    if session.get("user_id"):
        return redirect(url_for("main.dashboard"))
    return render_template("base.html", landing=True)


@main_bp.get("/dashboard")
def dashboard():
    """Mostra i ticket accessibili all'utente autenticato."""
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    user_id = session["user_id"]
    tickets = list_tickets(None if session.get("role") == "admin" else user_id)
    return render_template("dashboard.html", tickets=tickets)
