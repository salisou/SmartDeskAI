# SmartDesk AI

Sistema Help Desk sviluppato con Python, Flask e SQLite. Consente agli utenti di aprire e consultare ticket e al personale di assistenza di gestirli. L'integrazione AI è opzionale e produce esclusivamente bozze da verificare.

## Funzionalità

- Registrazione, login e logout.
- Password memorizzate con hash Werkzeug.
- Ruoli applicativi: utente, operatore e admin.
- Creazione ticket con categoria, urgenza e stato.
- Separazione dei ticket per utente e accesso staff.
- Aggiornamento dello stato e assegnazione dei ticket riservati allo staff.
- Conversazione e cronologia messaggi per ogni ticket.
- Dashboard con statistiche per stato.
- Protezione CSRF dei form.
- Limitazione dei tentativi di registrazione e login.
- Intestazioni HTTP di sicurezza.
- Bozza di risposta AI opzionale.
- Database SQLite e test automatici.

## Requisiti

Python 3.12 o superiore, pip e ambiente virtuale.

## Installazione su Windows PowerShell

```powershell
git clone https://github.com/salisou/SmartDeskAI.git
cd SmartDeskAI
git checkout feature/helpdesk-core
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Aprire `.env` e impostare una chiave segreta casuale lunga:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Copiare il valore in `SECRET_KEY`. Non pubblicare mai il file `.env`.

## Avvio e test

```powershell
python run.py
pytest -v
```

Aprire http://127.0.0.1:8800.

## Configurazione AI (facoltativa)

Inserire in `.env`:

```dotenv
OPENAI_API_KEY=la-tua-chiave
OPENAI_MODEL=gpt-4.1-mini
```

Le funzioni AI sono riservate al personale di assistenza. La risposta generata è una bozza e deve essere verificata prima dell'invio. Non inserire password, token o dati personali non necessari nei ticket.

## Ruoli

- `utente`: crea ticket e consulta esclusivamente i propri.
- `operatore`: consulta tutti i ticket, aggiorna gli stati e genera bozze AI.
- `admin`: dispone dei permessi dello staff.

La registrazione pubblica assegna sempre il ruolo `utente`. Non modificare manualmente i ruoli su un ambiente esposto a Internet: la procedura amministrativa dedicata deve essere aggiunta prima di una gestione utenti in produzione.

## Sicurezza e produzione

- Impostare `FLASK_ENV=production`, `SECRET_KEY` e un percorso database persistente.
- Impostare `RATELIMIT_STORAGE_URI` su Redis o altro storage condiviso: lo storage in memoria è adatto solo allo sviluppo con un singolo processo.
- Servire l'applicazione dietro HTTPS con un server WSGI, ad esempio Waitress.
- Eseguire backup regolari del database.
- Configurare logging e monitoraggio centralizzati.
- Valutare un database server se aumentano utenti e richieste.
- Eseguire test e revisione di sicurezza prima della messa online.

## Struttura

```text
app/
  routes/       Blueprint Flask
  templates/    Pagine Jinja
  static/       CSS e risorse
  models.py     Modelli Utente e Ticket
  repository.py Accesso ai dati
  database.py   SQLite
  exceptions.py Eccezioni applicative
  ai_service.py Integrazione AI
tests/          Test pytest
config.py       Configurazioni
run.py          Avvio locale
```

## Stato del progetto

La branch `feature/helpdesk-core` contiene la base applicativa e le prime misure di sicurezza. La branch include assegnazione dei ticket, cronologia conversazioni e statistiche di base. Upload allegati e gestione completa degli utenti da pannello amministrativo restano da completare e verificare.
