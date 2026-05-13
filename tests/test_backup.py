import sys
import os
import pytest
import zipfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# FIXTURES
@pytest.fixture
def temp_chroma_db(tmp_path):
    """Create a temporary ChromaDB directory with sample files"""
    chroma_dir = tmp_path / "chroma_db"
    chroma_dir.mkdir()

    # create sample files
    (chroma_dir / "chroma.sqlite3").write_text("fake sqlite data")
    (chroma_dir / "data_level0.bin").write_bytes(b"\x00\x01\x02\x03")

    return str(chroma_dir)


@pytest.fixture
def temp_backup_dir(tmp_path):
    """Create a temporary backup directory"""
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    return str(backup_dir)


@pytest.fixture
def patched_backup(tmp_path, temp_chroma_db, temp_backup_dir):
    """Patch config paths for backup tests"""
    import src.utils.backup as backup_module
    original_chroma = backup_module.CHROMA_PATH
    original_backup = backup_module.BACKUP_DIR

    backup_module.CHROMA_PATH = temp_chroma_db
    backup_module.BACKUP_DIR = temp_backup_dir

    yield backup_module

    backup_module.CHROMA_PATH = original_chroma
    backup_module.BACKUP_DIR = original_backup


# CREATE BACKUP
def test_create_backup_returns_path(patched_backup):
    """create_backup() should return the backup file path"""
    result = patched_backup.create_backup()
    assert result is not None
    assert isinstance(result, str)


def test_create_backup_creates_zip(patched_backup):
    """create_backup() should create a zip file"""
    result = patched_backup.create_backup()
    assert os.path.exists(result)
    assert result.endswith(".zip")


def test_create_backup_valid_zip(patched_backup):
    """create_backup() should create a valid zip file"""
    result = patched_backup.create_backup()
    assert zipfile.is_zipfile(result)


def test_create_backup_contains_files(patched_backup):
    """Backup zip should contain the database files"""
    result = patched_backup.create_backup()
    with zipfile.ZipFile(result, "r") as z:
        names = z.namelist()
    assert "chroma.sqlite3" in names


def test_create_backup_filename_format(patched_backup):
    """Backup filename should follow expected format"""
    result = patched_backup.create_backup()
    filename = os.path.basename(result)
    assert filename.startswith("chroma_backup_")
    assert filename.endswith(".zip")


def test_create_backup_creates_dir_if_missing(tmp_path, temp_chroma_db):
    """create_backup() should create backup dir if it doesn't exist"""
    import src.utils.backup as backup_module
    original_chroma = backup_module.CHROMA_PATH
    original_backup = backup_module.BACKUP_DIR

    new_backup_dir = str(tmp_path / "new_backups")
    backup_module.CHROMA_PATH = temp_chroma_db
    backup_module.BACKUP_DIR = new_backup_dir

    result = backup_module.create_backup()

    backup_module.CHROMA_PATH = original_chroma
    backup_module.BACKUP_DIR = original_backup

    assert os.path.exists(new_backup_dir)
    assert result is not None


# CLEANUP OLD BACKUPS
def test_cleanup_keeps_max_backups(patched_backup):
    """Should keep only MAX_BACKUPS backups"""
    from src.config import MAX_BACKUPS

    # create MAX_BACKUPS + 3 backups
    for i in range(MAX_BACKUPS + 3):
        patched_backup.create_backup()
        time.sleep(0.01)  # ensure different timestamps

    backups = patched_backup.get_backup_list()
    assert len(backups) <= MAX_BACKUPS


def test_cleanup_keeps_newest(patched_backup):
    """Should keep the newest backups when cleaning up"""
    from src.config import MAX_BACKUPS

    created = []
    for i in range(MAX_BACKUPS + 2):
        result = patched_backup.create_backup()
        created.append(os.path.basename(result))
        time.sleep(0.01)

    remaining = patched_backup.get_backup_list()

    # newest backups should remain
    for backup in remaining:
        assert backup in created


# GET BACKUP LIST
def test_get_backup_list_empty(patched_backup):
    """get_backup_list() should return empty list when no backups exist"""
    result = patched_backup.get_backup_list()
    assert isinstance(result, list)
    assert len(result) == 0


def test_get_backup_list_returns_list(patched_backup):
    """get_backup_list() should return a list"""
    patched_backup.create_backup()
    result = patched_backup.get_backup_list()
    assert isinstance(result, list)


def test_get_backup_list_sorted_newest_first(patched_backup):
    """get_backup_list() should return backups sorted newest first"""
    for i in range(3):
        patched_backup.create_backup()
        time.sleep(0.01)

    backups = patched_backup.get_backup_list()
    assert backups == sorted(backups, reverse=True)


def test_get_backup_list_no_dir(tmp_path):
    """get_backup_list() should return empty list when backup dir doesn't exist"""
    import src.utils.backup as backup_module
    original = backup_module.BACKUP_DIR

    backup_module.BACKUP_DIR = str(tmp_path / "nonexistent")
    result = backup_module.get_backup_list()
    backup_module.BACKUP_DIR = original

    assert result == []


def test_get_backup_list_only_zip_files(patched_backup, temp_backup_dir):
    """get_backup_list() should only return zip files"""
    # create a non-zip file in backup dir
    open(os.path.join(temp_backup_dir, "other_file.txt"), "w").close()
    open(os.path.join(temp_backup_dir, "chroma_backup_fake.txt"), "w").close()

    patched_backup.create_backup()
    backups = patched_backup.get_backup_list()

    for backup in backups:
        assert backup.endswith(".zip")


# EDGE CASES
def test_create_multiple_backups(patched_backup):
    """Should create multiple unique backups"""
    from unittest.mock import patch
    from datetime import datetime

    results = []
    timestamps = [
        "2024-01-15_10-00-01",
        "2024-01-15_10-00-02",
        "2024-01-15_10-00-03",
    ]

    for ts in timestamps:
        with patch("src.utils.backup.datetime") as mock_dt:
            mock_dt.now.return_value.strftime.return_value = ts
            result = patched_backup.create_backup()
            results.append(result)

    # all backups should be unique
    assert len(set(results)) == 3


def test_backup_empty_chroma_dir(tmp_path, temp_backup_dir):
    """create_backup() should handle empty chroma directory"""
    import src.utils.backup as backup_module
    original_chroma = backup_module.CHROMA_PATH
    original_backup = backup_module.BACKUP_DIR

    empty_chroma = str(tmp_path / "empty_chroma")
    os.makedirs(empty_chroma)
    backup_module.CHROMA_PATH = empty_chroma
    backup_module.BACKUP_DIR = temp_backup_dir

    result = backup_module.create_backup()

    backup_module.CHROMA_PATH = original_chroma
    backup_module.BACKUP_DIR = original_backup

    assert result is not None
    assert os.path.exists(result)