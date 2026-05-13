import os
import zipfile
from datetime import datetime
from src.config import CHROMA_PATH, BACKUP_DIR, MAX_BACKUPS

def create_backup():
    """Creating a ChromaDB backup in zip format"""

    # Create backup folder if it's not exist
    os.makedirs(BACKUP_DIR, exist_ok=True)

    # Backuo filename
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    backup_path = os.path.join(BACKUP_DIR, f"chroma_backup_{timestamp}.zip")

    try:
        # Create zip
        with zipfile.ZipFile(backup_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(CHROMA_PATH):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, CHROMA_PATH)
                    zipf.write(file_path, arcname)

        print(f"[Backup] Mentés kész: {backup_path}")

        _cleanup_old_backups()

        return backup_path

    except Exception as e:
        print(f"[Backup] Hiba: {e}")
        return None


def _cleanup_old_backups():
    """Delete old backups – only MAX_BACKUPS remain"""
    backups = sorted([
        os.path.join(BACKUP_DIR, f)
        for f in os.listdir(BACKUP_DIR)
        if f.startswith("chroma_backup_") and f.endswith(".zip")
    ])

    while len(backups) > MAX_BACKUPS:
        oldest = backups.pop(0)
        os.remove(oldest)
        print(f"[Backup] Régi backup törölve: {oldest}")


def get_backup_list() -> list[str]:
    """List of available backups"""
    if not os.path.exists(BACKUP_DIR):
        return []
    return sorted([
        f for f in os.listdir(BACKUP_DIR)
        if f.startswith("chroma_backup_") and f.endswith(".zip")
    ], reverse=True)