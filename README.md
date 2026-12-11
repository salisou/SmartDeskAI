# SmartDesk AI

Sistema Help Desk realizzato con Python 3.12+, Flask e SQLite. Gli utenti aprono richieste di assistenza e seguono la conversazione; operatori e amministratori gestiscono assegnazioni, stati e account. L'integrazione OpenAI è opzionale e produce esclusivamente bozze da verificare.

## Funzionalità

- Registrazione, login e logout con password hash.
- Ruoli utente, operatore e amministratore.
- Creazione, assegnazione e aggiornamento dei ticket.
- Conversazione e cronologia dei messaggi.
- Allegati privati PDF, PNG, JPG/JPEG e TXT fino a 5 MB.
- Controllo della firma dei file e scansione ClamAV in modalità obbligatoria.
- Download degli allegati solo per utenti autorizzati.
- Dashboard e statistiche per stato.
- Protezione CSRF, rate limiting, intestazioni HTTP di sicurezza e sessioni protette.
- Rate limiting condiviso con Redis in produzione.
- Endpoint di monitoraggio `/healthz`.
- Logging JSON strutturato.
- Backup coerente SQLite + allegati con controllo integrità e retention.
- Integrazione AI facoltativa, riservata allo staff.
- Test pytest e pipeline GitHub Actions.

## Requisiti

- Python 3.12 o superiore.
- pip e ambiente virtuale.
- Redis in produzione.
- ClamAV in produzione per accettare allegati.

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

Generare una chiave segreta:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Inserire il valore in `.env`. Non pubblicare mai il file `.env`.

## Primo amministratore

Dopo aver configurato `.env`, eseguire:

```powershell
python -m scripts.create_admin
```

Il programma chiede nome, email e password. L'amministratore può creare account operatore e altri amministratori dalla sezione **Amministrazione**.

## Avvio e test

```powershell
python run.py
pytest -v
```

Aprire http://127.0.0.1:8800. Il controllo di disponibilità è esposto su http://127.0.0.1:8800/healthz.

## Redis per il rate limiting condiviso

La configurazione di sviluppo usa `memory://`, adatta soltanto a test e singolo processo. In produzione usare Redis, così i contatori sono condivisi tra i processi Flask.

Avviare Redis locale con Docker:

```powershell
docker compose -f compose.redis.yml up -d
```

Configurare in `.env`:

```dotenv
FLASK_ENV=production
RATELIMIT_STORAGE_URI=redis://127.0.0.1:6379/0
```

Il file Compose limita la porta Redis a localhost. Per un server esposto o multi-host configurare autenticazione Redis, rete privata e firewall; non pubblicare Redis su Internet. L'applicazione rifiuta l'avvio in produzione se viene configurato `memory://`.

## Scansione antimalware degli allegati

In produzione la scansione è obbligatoria per impostazione predefinita. Se ClamAV non è disponibile, il caricamento viene rifiutato (fail closed).

Su Ubuntu/Debian installare e avviare ClamAV:

```bash
sudo apt update
sudo apt install clamav clamav-daemon
sudo systemctl enable --now clamav-daemon
sudo freshclam
command -v clamdscan
```

Verificare che l'utente che esegue Waitress possa utilizzare `clamdscan`. In sviluppo è possibile lasciare `ATTACHMENT_SCAN_REQUIRED=false`; in produzione mantenere `ATTACHMENT_SCAN_REQUIRED=true`. Il controllo della firma del formato viene eseguito anche quando la scansione antivirus è disattivata.

## Configurazione AI (facoltativa)

Inserire in `.env`:

```dotenv
OPENAI_API_KEY=la-tua-chiave
OPENAI_MODEL=gpt-4.1-mini
```

La funzione AI è riservata allo staff. La risposta generata è una bozza e deve essere verificata prima dell'invio. Non inserire password, token o dati personali non necessari nei ticket.

## Backup e ripristino

Creare un backup manuale di database e allegati:

```powershell
python -m scripts.backup
```

Il comando crea un archivio ZIP in `backups/`, esegue il backup SQLite tramite l'API online, verifica l'integrità e mantiene gli ultimi 30 giorni. È possibile personalizzare i percorsi:

```powershell
python -m scripts.backup --database data/smartdesk.db --uploads instance/uploads --output-dir backups --retention-days 30
```

Per ripristinare: fermare l'applicazione, estrarre l'archivio in una directory temporanea, sostituire il database con `database/smartdesk.sqlite3` e ripristinare la cartella `uploads/` in `instance/uploads/`; verificare permessi e integrità prima di riavviare.

**Importante:** gli archivi contengono dati degli utenti e allegati. Il backup locale non sostituisce una copia esterna: trasferire gli archivi in uno storage separato, cifrarli a riposo e provare periodicamente il ripristino. Proteggere la directory `backups/` e non inserirla nel repository.

## Monitoraggio e produzione

- Monitorare `/healthz` con un servizio esterno: restituisce HTTP 200 quando il database risponde e HTTP 503 in caso di errore.
- I log sono JSON su standard error; raccoglierli con il sistema di logging dell'ambiente.
- Usare HTTPS dietro un reverse proxy correttamente configurato e Waitress per servire Flask.
- Impostare una `SECRET_KEY` casuale e persistente, un database persistente e Redis.
- Abilitare ClamAV e verificare gli aggiornamenti delle definizioni.
- Eseguire backup esterni cifrati e test di ripristino.
- Non usare il server di sviluppo Flask in produzione.

## Ruoli

- `utente`: crea ticket, invia messaggi e consulta i propri ticket.
- `operatore`: consulta i ticket, aggiorna assegnazione/stato e genera bozze AI.
- `admin`: dispone dei permessi dello staff e gestisce gli account interni.

La registrazione pubblica assegna sempre il ruolo `utente`.

## Struttura

```text
app/
  routes/       Blueprint Flask (auth, admin, tickets, AI, health)
  templates/    Pagine Jinja
  static/       CSS e risorse
  models.py     Modelli Utente e Ticket
  repository.py Accesso ai dati
  database.py   SQLite e migrazioni
  security.py   Validazione file e scansione ClamAV
  exceptions.py Eccezioni applicative
  ai_service.py Integrazione AI
scripts/
  create_admin.py
  backup.py
tests/
config.py
run.py
compose.redis.yml
```

## Verifiche prima del rilascio

Eseguire `pytest -v` e controllare il workflow GitHub Actions. Prima di un utilizzo con dati reali, completare una revisione indipendente della configurazione HTTPS/reverse proxy, dei permessi del filesystem, della gestione dei segreti, del backup esterno e del ripristino. Il superamento dei test automatici non equivale a una certificazione di sicurezza.
