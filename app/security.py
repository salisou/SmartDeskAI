"""Controlli di sicurezza per gli allegati caricati."""
import shutil
import subprocess
from pathlib import Path

def validate_attachment_content(path: Path, extension: str) -> bool:
    """Controlla la firma dei formati binari e rifiuta TXT con byte NUL."""
    try:
        with path.open("rb") as file:
            header = file.read(16)
            if extension == "pdf":
                return header.startswith(b"%PDF-")
            if extension == "png":
                return header.startswith(b"\x89PNG\r\n\x1a\n")
            if extension in {"jpg", "jpeg"}:
                return header.startswith(b"\xff\xd8\xff")
            if extension == "txt":
                file.seek(0)
                return b"\x00" not in file.read(1024 * 1024)
    except OSError:
        return False
    return False

def scan_attachment(path: Path, required: bool) -> str:
    """Scansiona con ClamAV; in modalità obbligatoria fallisce in modo sicuro."""
    if not required:
        return "disabled"
    executable = shutil.which("clamdscan")
    if executable is None:
        return "unavailable"
    try:
        result = subprocess.run(
            [executable, "--no-summary", str(path)],
            capture_output=True, text=True, timeout=30, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return "error"
    if result.returncode == 0:
        return "clean"
    if result.returncode == 1:
        return "infected"
    return "error"
