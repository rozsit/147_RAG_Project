import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import shutil
import zipfile
from src.config import CHROMA_PATH, BACKUP_DIR


def list_backups():
    """List available backups"""
    if not os.path.exists(BACKUP_DIR):
        print("[Restore] Nincs backup mappa.")
        return []

    backups = sorted([
        f for f in os.listdir(BACKUP_DIR)
        if f.startswith("chroma_backup_") and f.endswith(".zip")
    ], reverse=True)

    if not backups:
        print("[Restore] Nincs elérhető backup.")
        return []

    print("\nElérhető backupok:")
    print("-" * 40)
    for i, backup in enumerate(backups, 1):
        path = os.path.join(BACKUP_DIR, backup)
        size = os.path.getsize(path) / 1024
        print(f"  [{i}] {backup} ({size:.1f} KB)")
    print("-" * 40)

    return backups


def restore_backup(backup_filename: str):
    """Restore backup"""
    backup_path = os.path.join(BACKUP_DIR, backup_filename)

    if not os.path.exists(backup_path):
        print(f"[Restore] Fájl nem található: {backup_path}")
        return False

    # Save current database temporarily
    temp_path = CHROMA_PATH + "_temp"
    if os.path.exists(CHROMA_PATH):
        print(f"[Restore] Jelenlegi adatbázis mentése: {temp_path}")
        shutil.copytree(CHROMA_PATH, temp_path)
        shutil.rmtree(CHROMA_PATH)

    try:
        # Unpacking backup
        print(f"[Restore] Visszaállítás: {backup_filename}")
        os.makedirs(CHROMA_PATH, exist_ok=True)
        with zipfile.ZipFile(backup_path, "r") as zipf:
            zipf.extractall(CHROMA_PATH)

        # Delete temp if successful
        if os.path.exists(temp_path):
            shutil.rmtree(temp_path)

        print(f"[Restore] Visszaállítás kész!")
        return True

    except Exception as e:
        print(f"[Restore] Hiba: {e}")

        # Restore to original state
        if os.path.exists(temp_path):
            if os.path.exists(CHROMA_PATH):
                shutil.rmtree(CHROMA_PATH)
            shutil.copytree(temp_path, CHROMA_PATH)
            shutil.rmtree(temp_path)
            print("[Restore] Eredeti adatbázis visszaállítva.")

        return False


def main():
    backups = list_backups()
    if not backups:
        return

    # If given as an argument
    if len(sys.argv) > 1:
        backup_filename = sys.argv[1]

    # Interactive choice
    else:
        print("\nMelyik backupot állítsam vissza?")
        print("(Enter = legújabb, szám = lista alapján, q = kilépés)")
        choice = input("Választás: ").strip()

        if choice.lower() == "q":
            return
        elif choice == "":
            backup_filename = backups[0]
        elif choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(backups):
                backup_filename = backups[idx]
            else:
                print("[Restore] Érvénytelen szám.")
                return
        else:
            print("[Restore] Érvénytelen választás.")
            return

    # Confrim
    print(f"\nVisszaállítandó: {backup_filename}")
    confirm = input("Biztos vagy benne? (i/n): ").strip().lower()
    if confirm != "i":
        print("[Restore] Megszakítva.")
        return

    restore_backup(backup_filename)


if __name__ == "__main__":
    main()