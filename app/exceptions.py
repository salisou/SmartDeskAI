"""Eccezioni personalizzate del dominio SmartDesk AI."""


class SmartDeskError(Exception):
    """Eccezione base dell'applicazione."""


class ValidationError(SmartDeskError):
    """Dati inseriti non validi."""


class UserAlreadyExistsError(SmartDeskError):
    """Esiste già un account con l'indirizzo email indicato."""


class UserNotFoundError(SmartDeskError):
    """Utente non trovato."""


class TicketNotFoundError(SmartDeskError):
    """Ticket non trovato."""


class AuthenticationError(SmartDeskError):
    """Credenziali di accesso non valide."""


class AIServiceError(SmartDeskError):
    """Servizio di intelligenza artificiale non disponibile o non riuscito."""
