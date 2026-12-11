# SmartDesk AI

Sistema Help Desk sviluppato con Python, Flask e SQLite. Gli utenti possono aprire richieste di assistenza, seguire la conversazione e allegare documenti. Gli operatori gestiscono i ticket, mentre gli amministratori gestiscono gli account del personale. L'integrazione AI è opzionale e produce bozze da verificare.

## Funzionalità

- Registrazione, login e logout con password hash.
- Ruoli: utente, operatore e admin.
- Creazione ticket con categoria, urgenza e stato.
- Accesso ai ticket controllato in base al proprietario e al ruolo.
- Assegnazione ticket a operatori.
- Aggiornamento dello stato riservato allo staff.
- Conversazione e cronologia messaggi per ticket.
- Allegati PDF, PNG, JPG/JPEG e TXT, massimo 5 MB.
- Download degli allegati solo per utenti autorizzati sul ticket.
- Dashboard con statistiche per stato.
- Pannello admin per creare account operatore e admin.
- Protezione CSRF, rate limiting e intestazioni HTTP di sicurezza.
- Bozza di risposta AI opzionale.
- Database SQLite, migrazioni additive e test pytest.
- Pipeline GitHub Actions per test automatici.

## Requisiti

- Python 3.12 o superiore.
- pip e ambiente virtuale.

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

Aprire `.env` e impostare `SECRET_KEY` con un valore casuale. Per generarlo:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Non pubblicare mai il file `.env`.

## Creazione del primo amministratore

Dopo aver configurato `.env`, eseguire una sola volta:

```powershell
python -m scripts.create_admin
```

Il programma chiede nome, email e password. La password deve contenere almeno 12 caratteri. Dopo il primo accesso, l'amministratore può creare account operatore e altri amministratori da **Amministrazione**.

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

La funzione AI è riservata allo staff. La risposta generata è una bozza e deve essere verificata prima dell'invio. Non inserire password, token o dati personali non necessari nei ticket.

## Ruoli

- `utente`: crea ticket, invia messaggi e consulta i propri ticket.
- `operatore`: consulta i ticket, assegna/gestisce lo stato e genera bozze AI.
- `admin`: dispone dei permessi dello staff e gestisce gli account interni.

La registrazione pubblica assegna sempre il ruolo `utente`.

## Sicurezza e produzione

- Impostare `FLASK_ENV=production`, `SECRET_KEY` e un percorso database persistente.
- Impostare `RATELIMIT_STORAGE_URI` su Redis o altro storage condiviso: `memory://` è adatto solo allo sviluppo con un singolo processo.
- Servire l'applicazione dietro HTTPS e usare Waitress (già usato da `python run.py` quando il debug è disattivato).
- I file caricati sono conservati in `instance/uploads`, fuori dalle cartelle pubbliche statiche. Sono ammessi solo PDF, PNG, JPG/JPEG e TXT e il limite HTTP è 5 MB.
- Prima della produzione, aggiungere scansione antimalware degli allegati, monitoraggio centralizzato, backup verificati e test di sicurezza.
- Valutare un database server se aumentano utenti e richieste.

## Struttura

```text
app/
  routes/       Blueprint Flask (auth, admin, tickets, AI)
  templates/    Pagine Jinja
  static/       CSS e risorse
  models.py     Modelli Utente e Ticket
  repository.py Accesso ai dati
  database.py   SQLite e migrazioni
  exceptions.py Eccezioni applicative
  ai_service.py Integrazione AI
scripts/        Utility amministrative
tests/          Test pytest
config.py       Configurazioni
run.py          Avvio locale
```

## Stato del progetto

La branch `feature/helpdesk-core` contiene le funzionalità Help Desk elencate sopra. La pipeline automatica ha verificato una prima versione con 13 test superati; dopo gli ultimi interventi su allegati e amministrazione è necessario attendere una nuova esecuzione CI prima del merge.
