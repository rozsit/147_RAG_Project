from PySide6.QtCore import QThread, Signal
from datetime import datetime


class InitWorker(QThread):
    """
    Initializes components in a background thread. 
    The window appears immediately, loading occurs in the background.
    """

    # Signals
    status_update = Signal(str)
    step_update = Signal(int, str)
    finished = Signal(object, object, object, object, object, str)
    # embedder, long_term, short_term, retriever, gemini, session_id
    error = Signal(str)           # hiba esetén


    def run(self):
        try:
            self.step_update.emit(1, "Embedding modell betöltése...")
            self.status_update.emit("Embedding modell betöltése...")
            from src.rag.embedder import Embedder
            embedder = Embedder()
            self.status_update.emit("Embedding modell betöltve.")

            self.step_update.emit(2, "Hosszú távú memória inicializálása...")
            self.status_update.emit("Hosszú távú memória inicializálása...")
            from src.memory.long_term import LongTermMemory
            long_term = LongTermMemory()
            self.status_update.emit(
                f"Hosszú távú memória kész. "
                f"Bejegyzések: {long_term.count()}"
            )

            self.step_update.emit(3, "Rövid távú memória inicializálása...")
            self.status_update.emit("Rövid távú memória inicializálása...")
            from src.memory.short_term import ShortTermMemory
            short_term = ShortTermMemory()
            self.status_update.emit("Rövid távú memória kész.")

            self.step_update.emit(4, "Retriever inicializálása...")
            self.status_update.emit("Retriever inicializálása...")
            from src.rag.retriever import Retriever
            retriever = Retriever(
                embedder=embedder,
                long_term=long_term
            )
            self.status_update.emit("Retriever kész.")

            self.step_update.emit(5, "Gemini kapcsolat felépítése...")
            self.status_update.emit("Gemini kapcsolat felépítése...")
            
            from src.llm.gemini import GeminiClient
            gemini = GeminiClient()
            self.status_update.emit("Gemini kapcsolat kész.")

            session_id = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            self.status_update.emit(f"Session ID: {session_id}")
            self.status_update.emit("=" * 40)
            self.status_update.emit("Rendszer kész! Írj valamit.")

            self.finished.emit(
                embedder, long_term, short_term,
                retriever, gemini, session_id
            )

        except Exception as e:
            self.error.emit(f"Inicializálási hiba: {str(e)}")