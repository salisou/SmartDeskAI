# SmartDesk AI – Help Desk

Applicazione didattica realizzata con **Python, Flask, SQLite e OpenAI** per gestire richieste di assistenza informatica.

## Funzionalità

- Registrazione, accesso e uscita degli utenti.
- Password salvate con hash Werkzeug (mai in chiaro).
- Creazione e consultazione dei ticket.
- Categorie, priorità da 1 a 5 e stati del ticket.
- Chiusura e riapertura dei ticket.
- Generazione facoltativa di una proposta di risposta tramite OpenAI.
- Persistenza SQLite e test automatici con pytest.

> Il progetto è una base didattica. Prima di un utilizzo pubblico in produzione occorre aggiungere protezione CSRF, limitazione dei tentativi di accesso, logging strutturato, gestione delle migrazioni e una revisione di sicurezza.

## Requisiti

- Python 3.12 o superiore
- pip
- Una chiave API OpenAI solo se si desidera usare la funzione AI

## Installazione

### Windows PowerShell

```powershell
git clone https://github.com/salisou/SmartDeskAI.git
cd SmartDeskAI
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```

### Linux / macOS

```bash
git clone https://github.com/salisou/SmartDeskAI.git
cd SmartDeskAI
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python run.py
```

Aprire http://127.0.0.1:8800 nel browser.

## Configurazione

Modificare il file `.env`:

```dotenv
SECRET_KEY=una-stringa-lunga-casuale-e-segreta
DATABASE_PATH=data/smartdesk.db
FLASK_DEBUG=true
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4.1-mini
```

Per generare una chiave sicura:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Non pubblicare mai il file `.env` o la chiave API su GitHub. Se la chiave manca, l'applicazione continua a funzionare e la funzione AI mostra un messaggio esplicativo.

## Struttura del progetto

```text
SmartDeskAI/
├── app/
│   ├── routes/
│   │   ├── ai.py
│   │   ├── auth.py
│   │   ├── main.py
│   │   └── tickets.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── ticket_detail.html
│   │   └── ticket_new.html
│   ├── static/css/style.css
│   ├── ai_service.py
│   ├── auth_utils.py
│   ├── database.py
│   ├── exceptions.py
│   ├── models.py
│   └── repository.py
├── tests/
├── config.py
├── run.py
└── requirements.txt
```

## Concetti didattici

1. **Modelli**: classi `Utente` e `Ticket`, attributi, metodi, costruttori, validazione, type hints e docstring.
2. **Eccezioni**: errori applicativi personalizzati.
3. **Database**: SQLite, tabelle, chiavi primarie, chiavi esterne e query parametrizzate.
4. **Repository**: separazione tra logica applicativa e accesso ai dati.
5. **Flask**: application factory, configurazione e Blueprint.
6. **Autenticazione**: sessioni e password hash.
7. **AI**: servizio isolato che propone una risposta, lasciando all'operatore la decisione finale.
8. **Testing**: test unitari e test delle route.

## Database

Il database viene creato automaticamente al primo avvio. Le tabelle principali sono:

- `utenti`: account e ruolo.
- `tickets`: richieste di assistenza collegate all'utente che le ha aperte.

## Test

```bash
pytest -v
```

Controllo qualità:

```bash
ruff check .
black --check .
```

## Flusso di utilizzo

1. Registrare un account.
2. Accedere.
3. Aprire un ticket indicando oggetto, descrizione, categoria e urgenza.
4. Aprire il dettaglio del ticket.
5. Richiedere, se configurata, una proposta di risposta AI.
6. Chiudere il ticket quando l'intervento è terminato.

## Licenza

Progetto didattico. Aggiungere una licenza esplicita prima di consentire il riutilizzo o la distribuzione.
