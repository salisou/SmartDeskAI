"""Test dei modelli e delle validazioni."""

import pytest

from app.exceptions import ValidationError
from app.models import Ticket, Utente


def test_utente_normalizza_email():
    user = Utente(nome=" Mario Rossi ", email=" MARIO@EXAMPLE.IT ")
    assert user.nome == "Mario Rossi"
    assert user.email == "mario@example.it"


def test_email_non_valida():
    with pytest.raises(ValidationError):
        Utente(nome="Mario", email="indirizzo-non-valido")


def test_ticket_validazione_e_chiusura():
    ticket = Ticket(utente_id=1, oggetto=" Stampante ", descrizione="Non stampa")
    assert ticket.oggetto == "Stampante"
    ticket.chiudi()
    assert ticket.stato == "CHIUSO"
    ticket.riapri()
    assert ticket.stato == "APERTO"


def test_urgenza_fuori_intervallo():
    with pytest.raises(ValidationError):
        Ticket(utente_id=1, oggetto="Errore", descrizione="Test", urgenza=8)
