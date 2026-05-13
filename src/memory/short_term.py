from src.config import MAX_SHORT_TERM


class ShortTermMemory:
    def __init__(self):
        self.messages = []

    def save(self, role: str, text: str):
        self.messages.append({"role": role, "text": text})
        self._enforce_limit()

    def get_all(self) -> list[dict]:
        return self.messages

    def get_formatted(self) -> str:
        if not self.messages:
            return ""
        formatted = []
        for msg in self.messages:
            role_label = "Felhasználó" if msg["role"] == "user" else "Asszisztens"
            formatted.append(f"{role_label}: {msg['text']}")
        return "\n".join(formatted)

    def get_last_n(self, n: int) -> list[dict]:
        return self.messages[-n:]

    def _enforce_limit(self):
        if len(self.messages) > MAX_SHORT_TERM:
            removed = len(self.messages) - MAX_SHORT_TERM
            self.messages = self.messages[-MAX_SHORT_TERM:]
            print(f"[ShortTerm] {removed} régi üzenet eltávolítva.")

    def clear(self):
        self.messages = []
        print("[ShortTerm] Memória törölve.")

    def count(self) -> int:
        return len(self.messages)
