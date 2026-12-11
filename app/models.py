"""Modelli di dominio: Utente e Ticket."""

from dataclasses import dataclass
from datetime import datetime, timezone
import re

from app.exceptions import ValidationError


def _utc_now() -> str:
    """Restituisce la data e ora UTC in formato ISO."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@dataclass
class Utente:
    """Rappresenta una persona registrata a SmartDesk AI."""

    nome: str
    email: str
    password_hash: str = ""
    id: int | None = None
    ruolo: str = "utente"
    creato_il: str | None = None

    def __post_init__(self) -> None:
        """Normalizza e valida i dati dopo la costruzione dell'oggetto."""
        self.nome = self.nome.strip()
        self.email = self.valida_email(self.email)
        if not self.nome:
            raise ValidationError("Il nome è obbligatorio.")
        if self.ruolo not in {"utente", "operatore", "admin"}:
            raise ValidationError("Ruolo utente non valido.")
        if self.creato_il is None:
            self.creato_il = _utc_now()

    @staticmethod
    def valida_email(email: str) -> str:
        """Normalizza e controlla la forma essenziale di un indirizzo email."""
        valore = email.strip().lower()
        if len(valore) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", valore):
            raise ValidationError("Indirizzo email non valido.")
        return valore

    def mostra_informazioni(self) -> str:
        """Restituisce le informazioni pubbliche dell'utente."""
        return f"ID: {self.id} | Nome: {self.nome} | Email: {self.email}"


@dataclass
class Ticket:
    """Rappresenta una richiesta di assistenza tecnica."""

    utente_id: int
    oggetto: str
    descrizione: str
    categoria: str = "GENERALE"
    urgenza: int = 3
    stato: str = "APERTO"
    id: int | None = None
    risposta_ai: str | None = None
    creato_il: str | None = None
    aggiornato_il: str | None = None
    assegnato_a: int | None = None

    STATI_CONSENTITI = {"APERTO", "IN_LAVORAZIONE", "CHIUSO"}
    CATEGORIE_CONSENTITE = {
        "GENERALE", "HARDWARE", "SOFTWARE", "RETE", "ACCOUNT", "ALTRO"
    }

    def __post_init__(self) -> None:
        """Normalizza e valida i dati del ticket."""
        self.oggetto = self.oggetto.strip()
        self.descrizione = self.descrizione.strip()
        self.categoria = self.categoria.strip().upper()
        self.stato = self.stato.strip().upper()
        if self.utente_id <= 0:
            raise ValidationError("L'identificativo utente deve essere positivo.")
        if self.assegnato_a is not None and self.assegnato_a <= 0:
            raise ValidationError("L'identificativo dell'operatore deve essere positivo.")
        if not self.oggetto:
            raise ValidationError("L'oggetto del ticket è obbligatorio.")
        if len(self.oggetto) > 120:
            raise ValidationError("L'oggetto non può superare 120 caratteri.")
        if not self.descrizione:
            raise ValidationError("La descrizione del ticket è obbligatoria.")
        if self.categoria not in self.CATEGORIE_CONSENTITE:
            raise ValidationError("Categoria del ticket non valida.")
        self.valida_urgenza(self.urgenza)
        self.valida_stato(self.stato)
        if self.creato_il is None:
            self.creato_il = _utc_now()
        if self.aggiornato_il is None:
            self.aggiornato_il = self.creato_il

    @staticmethod
    def valida_urgenza(urgenza: int) -> int:
        """Controlla che l'urgenza sia un intero compreso tra 1 e 5."""
        if isinstance(urgenza, bool) or not isinstance(urgenza, int):
            raise ValidationError("L'urgenza deve essere un numero intero.")
        if not 1 <= urgenza <= 5:
            raise ValidationError("L'urgenza deve essere compresa tra 1 e 5.")
        return urgenza

    @classmethod
    def valida_stato(cls, stato: str) -> str:
        """Normalizza e valida lo stato del ticket."""
        valore = stato.strip().upper()
        if valore not in cls.STATI_CONSENTITI:
            raise ValidationError("Stato del ticket non valido.")
        return valore

    def chiudi(self) -> None:
        """Imposta il ticket come chiuso."""
        self.stato = "CHIUSO"
        self.aggiornato_il = _utc_now()

    def riapri(self) -> None:
        """Riapre un ticket precedentemente chiuso."""
        self.stato = "APERTO"
        self.aggiornato_il = _utc_now()

    def metti_in_lavorazione(self) -> None:
        """Imposta il ticket come in lavorazione."""
        self.stato = "IN_LAVORAZIONE"
        self.aggiornato_il = _utc_now()


__all__ = ["Utente", "Ticket"]
