"""Backup coerente del database SQLite e degli allegati SmartDesk AI."""
import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sqlite3
import tempfile
import zipfile

BASE_DIR = Path(__file__).resolve().parents[1]

def create_backup(database_path: Path, uploads_path: Path, output_dir: Path, retention_days: int = 30) -> Path:
    """Crea un archivio ZIP consistente e applica la retention locale."""
    database_path, uploads_path, output_dir = Path(database_path), Path(uploads_path), Path(output_dir)
    if not database_path.is_file():
        raise FileNotFoundError(f"Database non trovato: {database_path}")
    if str(database_path) == ":memory:" or str(database_path).startswith("file:"):
        raise ValueError("Il backup richiede un database SQLite su file.")
    output_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    archive_path = output_dir / f"smartdesk-backup-{now.strftime('%Y%m%dT%H%M%SZ')}.zip"
    with tempfile.TemporaryDirectory(prefix=".smartdesk-backup-", dir=output_dir) as temp:
        staging = Path(temp)
        snapshot = staging / "smartdesk.sqlite3"
        source = sqlite3.connect(str(database_path))
        destination = sqlite3.connect(str(snapshot))
        try:
            source.backup(destination)
            integrity = destination.execute("PRAGMA integrity_check").fetchone()[0]
            if integrity != "ok":
                raise RuntimeError(f"Controllo integrità SQLite fallito: {integrity}")
        finally:
            destination.close()
            source.close()
        metadata = {
            "created_at": now.isoformat(),
            "database": "database/smartdesk.sqlite3",
            "uploads_included": uploads_path.is_dir(),
        }
        (staging / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary_archive = staging / "backup.zip"
        with zipfile.ZipFile(temporary_archive, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.write(snapshot, "database/smartdesk.sqlite3")
            archive.write(staging / "metadata.json", "metadata.json")
            if uploads_path.is_dir():
                for item in uploads_path.rglob("*"):
                    if item.is_file() and not item.is_symlink():
                        archive.write(item, Path("uploads") / item.relative_to(uploads_path))
        os.replace(temporary_archive, archive_path)
    try:
        archive_path.chmod(0o600)
    except OSError:
        pass
    cutoff = now - timedelta(days=max(0, retention_days))
    for old_backup in output_dir.glob("smartdesk-backup-*.zip"):
        if old_backup != archive_path and datetime.fromtimestamp(old_backup.stat().st_mtime, timezone.utc) < cutoff:
            old_backup.unlink(missing_ok=True)
    return archive_path

def main() -> None:
    """Interfaccia CLI per esecuzione manuale o pianificata."""
    parser = argparse.ArgumentParser(description="Backup SmartDesk AI")
    parser.add_argument("--database", default=os.getenv("DATABASE_PATH", str(BASE_DIR / "data" / "smartdesk.db")))
    parser.add_argument("--uploads", default=str(BASE_DIR / "instance" / "uploads"))
    parser.add_argument("--output-dir", default=str(BASE_DIR / "backups"))
    parser.add_argument("--retention-days", type=int, default=30)
    args = parser.parse_args()
    result = create_backup(Path(args.database), Path(args.uploads), Path(args.output_dir), args.retention_days)
    print(f"Backup creato: {result}")

if __name__ == "__main__":
    main()
