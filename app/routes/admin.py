"""Gestione account riservata agli amministratori."""

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from app.auth_utils import hash_password
from app.exceptions import UserAlreadyExistsError, ValidationError
from app.models import Utente
from app.repository import create_user, list_users

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def _require_admin():
    """Verifica il ruolo amministrativo della sessione."""
    if not session.get("user_id"):
        return redirect(url_for("auth.login"))
    if session.get("role") != "admin":
        abort(403)
    return None


@admin_bp.route("/users", methods=["GET", "POST"])
def users():
    """Elenca gli utenti e permette all'admin di creare account staff."""
    redirect_response = _require_admin()
    if redirect_response:
        return redirect_response

    if request.method == "POST":
        password = request.form.get("password", "")
        try:
            if len(password) < 12:
                raise ValidationError("La password deve contenere almeno 12 caratteri.")
            role = request.form.get("ruolo", "operatore")
            if role not in {"operatore", "admin"}:
                raise ValidationError("Ruolo non consentito.")
            user = Utente(
                nome=request.form.get("nome", ""),
                email=request.form.get("email", ""),
                password_hash=hash_password(password),
                ruolo=role,
            )
            create_user(user)
            flash("Account staff creato correttamente.", "success")
            return redirect(url_for("admin.users"))
        except (ValidationError, UserAlreadyExistsError) as error:
            flash(str(error), "error")

    return render_template("admin_users.html", users=list_users())
