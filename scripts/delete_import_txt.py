# delete_session.py
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src. memory.long_term import LongTermMemory

lt = LongTermMemory()
print(f"Bejegyzések törlés előtt: {lt.count()}")

lt.delete_session("import_'Szurkolás'")  # Write here Session ID

print(f"Bejegyzések törlés után: {lt.count()}")