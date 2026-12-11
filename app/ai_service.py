"""Integrazione opzionale con il servizio OpenAI."""

import os

from app.exceptions import AIServiceError


def generate_ticket_suggestion(subject: str, description: str) -> str:
    """Genera una bozza di risposta; non invia autonomamente messaggi all'utente."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise AIServiceError(
            "La funzione AI non è configurata. Inserire OPENAI_API_KEY nel file .env."
        )

    try:
        from openai import OpenAI

        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            instructions=(
                "Sei un assistente di supporto IT. Rispondi in italiano, "
                "in modo chiaro e professionale. Proponi verifiche sicure e "
                "non chiedere password, codici MFA o dati personali sensibili. "
                "La risposta è una bozza da far verificare a un operatore."
            ),
            input=f"Oggetto del ticket: {subject}\nDescrizione: {description}",
        )
        answer = response.output_text.strip()
        if not answer:
            raise AIServiceError("Il servizio AI non ha restituito una risposta.")
        return answer
    except AIServiceError:
        raise
    except Exception as error:
        raise AIServiceError("Errore durante la comunicazione con il servizio AI.") from error
