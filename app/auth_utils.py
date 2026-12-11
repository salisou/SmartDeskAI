"""Funzioni per la gestione sicura delle password."""

from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(password: str) -> str:
    """Genera un hash sicuro della password."""
    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verifica una password rispetto al suo hash."""
    return check_password_hash(password_hash, password)
