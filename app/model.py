"""Compatibilità con il vecchio nome del modulo.

Il codice nuovo deve importare i modelli da app.models.
"""

from app.models import Ticket, Utente

__all__ = ["Utente", "Ticket"]
