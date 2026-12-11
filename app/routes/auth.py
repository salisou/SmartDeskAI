"""Registrazione, login e logout."""

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from app import limiter
from app.auth_utils import hash_password, verify_password
from app.exceptions import UserAlreadyExistsError, ValidationError
from app.models import Utente
from app.repository import create_user, get_user_by_email

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
@limiter.limit("3 per hour", methods=["POST"])
def register():
    """Registra un nuovo account standard."""
    if request.method == "POST":
        try:
            password = request.form.get("password", "")
            if len(password) < 10:
                raise ValidationError("La password deve contenere almeno 10 caratteri.")
            user = Utente(
                nome=request.form.get("nome", ""),
                email=request.form.get("email", ""),
                password_hash=hash_password(password),
            )
            user_id = create_user(user)
            session.clear()
            session["user_id"] = user_id
            session["user_name"] = user.nome
            session["role"] = user.ruolo
            flash("Registrazione completata.", "success")
            return redirect(url_for("main.dashboard"))
        except (ValidationError, UserAlreadyExistsError) as error:
            flash(str(error), "error")
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    """Autentica un utente tramite email e password."""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_user_by_email(email)
        if user is None or not verify_password(user.password_hash, password):
            flash("Email o password non corrette.", "error")
        else:
            session.clear()
            session["user_id"] = user.id
            session["user_name"] = user.nome
            session["role"] = user.ruolo
            return redirect(url_for("main.dashboard"))
    return render_template("login.html")


@auth_bp.post("/logout")
def logout():
    """Termina la sessione dell'utente."""
    session.clear()
    flash("Hai effettuato la disconnessione.", "success")
    return redirect(url_for("auth.login"))
