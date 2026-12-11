"""Crea il primo account amministratore da terminale.

Eseguire dopo aver configurato SECRET_KEY nel file .env:
    python scripts/create_admin.py
"""

from getpass import getpass

from app import create_app
from app.auth_utils import hash_password
from app.exceptions import UserAlreadyExistsError, ValidationError
from app.models import Utente
from app.repository import create_user, get_user_by_email

app = create_app()

with app.app_context():
    nome = input("Nome amministratore: ").strip()
    email = input("Email amministratore: ").strip()
    password = getpass("Password (minimo 12 caratteri): ")
    conferma = getpass("Ripeti password: ")

    if password != conferma:
        raise SystemExit("Le password non coincidono.")
    if len(password) < 12:
        raise SystemExit("La password deve contenere almeno 12 caratteri.")
    if get_user_by_email(email):
        raise SystemExit("Esiste già un account con questa email.")

    try:
        admin = Utente(
            nome=nome,
            email=email,
            password_hash=hash_password(password),
            ruolo="admin",
        )
        create_user(admin)
    except (ValidationError, UserAlreadyExistsError) as error:
        raise SystemExit(str(error)) from error

    print("Account amministratore creato.")
