from PySide6.QtWidgets import (
    QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout, QProgressBar,
    QTextEdit, QLineEdit, QPushButton, QLabel
)
from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QFont

from src.utils.theme import apply_dark_theme
from src.utils.chat_display import (
    append_message,
    append_system_message,
    append_init_message,
    append_error_message,
    append_debug_message,
    clear_chat
)
from src.utils.exporter import export_chat
from src.utils.init_worker import InitWorker
from src.utils.console import set_error_callback
from src.utils.backup import create_backup
from src.config import DEV_MODE


# Gemini worker thread
class WorkerThread(QThread):
    response_ready = Signal(str)
    error_occurred = Signal(str)
    debug_info = Signal(str)

    def __init__(self, user_input, embedder, long_term,
                 short_term, retriever, gemini, session_id, debug=False):
        super().__init__()
        self.user_input = user_input
        self.embedder = embedder
        self.long_term = long_term
        self.short_term = short_term
        self.retriever = retriever
        self.gemini = gemini
        self.session_id = session_id
        self.debug = debug

    def run(self):
        try:
            # lazy import
            from src.processing import process_message

            # debug: context search
            if self.debug:
                context, raw_results = self.retriever.get_context_with_meta(
                    self.user_input
                )
                debug_text = "Debug – találatok:\n"
                if raw_results:
                    for r in raw_results:
                        debug_text += (
                            f"  score={r['score']} | "
                            f"{r['role']} | "
                            f"{r['text'][:60]}...\n"
                        )
                else:
                    debug_text += "  Nincs találat\n"
                self.debug_info.emit(debug_text)

            response = process_message(
                user_input=self.user_input,
                embedder=self.embedder,
                long_term=self.long_term,
                short_term=self.short_term,
                retriever=self.retriever,
                gemini=self.gemini,
                session_id=self.session_id,
                debug=self.debug
            )
            self.response_ready.emit(response)

        except Exception as e:
            self.error_occurred.emit(str(e))


# Main window
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RAG Chat - developed by rozsit")
        self.setMinimumSize(700, 500)

        # initialize components
        self.embedder = None
        self.long_term = None
        self.short_term = None
        self.retriever = None
        self.gemini = None
        self.session_id = None
        self.worker = None
        self.debug_mode = False

        # UI
        self._init_ui()
        apply_dark_theme(self)

        # input diasble while loading
        self._set_input_enabled(False)
        self._set_status("Betöltés...")

        # inicializing in background
        self._start_init()


    # UI
    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(8)
        main_layout.setContentsMargins(12, 12, 12, 12)

        # chat
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Arial", 11))
        main_layout.addWidget(self.chat_display)

        # input line
        input_layout = QHBoxLayout()

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText(
            "Írj üzenetet... (parancsok: /help)"
        )
        self.input_field.setFont(QFont("Arial", 11))
        self.input_field.returnPressed.connect(self._on_send)
        input_layout.addWidget(self.input_field)

        self.send_button = QPushButton("Küldés")
        self.send_button.setFixedWidth(80)
        self.send_button.clicked.connect(self._on_send)
        input_layout.addWidget(self.send_button)

        self.export_button = QPushButton("Export")
        self.export_button.setFixedWidth(80)
        self.export_button.clicked.connect(self._on_export)
        input_layout.addWidget(self.export_button)

        self.clear_chat_button = QPushButton("Chat törlése")
        self.clear_chat_button.setFixedWidth(100)
        self.clear_chat_button.clicked.connect(self._on_clear_chat)
        input_layout.addWidget(self.clear_chat_button)

        # status line
        self.status_label = QLabel("")
        self.status_label.setFont(QFont("Arial", 9))
        main_layout.addWidget(self.status_label)

        # progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 5)  # 5 lépés
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("Betöltés... %v/5")
        main_layout.addWidget(self.progress_bar)

        main_layout.addLayout(input_layout)


    # Initialization
    def _start_init(self):
        self.init_worker = InitWorker()
        self.init_worker.status_update.connect(self._on_init_status)
        self.init_worker.step_update.connect(self._on_init_step)
        self.init_worker.finished.connect(self._on_init_finished)
        self.init_worker.error.connect(self._on_init_error)
        self.init_worker.start()

    def _on_init_status(self, message: str):
        append_init_message(self.chat_display, message)

    def _on_init_step(self, step: int, message: str):
        self.progress_bar.setValue(step)
        self.progress_bar.setFormat(f"{message} ({step}/5)")

    def _on_init_finished(self, embedder, long_term,
                      short_term, retriever, gemini, session_id):
        self.embedder = embedder
        self.long_term = long_term
        self.short_term = short_term
        self.retriever = retriever
        self.gemini = gemini
        self.session_id = session_id

        self.progress_bar.hide()

        # DEV mode check
        if not DEV_MODE:
            set_error_callback(
                lambda msg: append_error_message(self.chat_display, msg)
            )

        self._set_input_enabled(True)
        self._set_status(
            f"Kész | Session: {session_id} "
            f"| Memória: {long_term.count()} bejegyzés"
        )
        self.input_field.setFocus()

    def _on_init_error(self, error: str):
        append_error_message(self.chat_display, error)
        self._set_status("Inicializálási hiba!")


    # Send message
    def _on_send(self):
        user_input = self.input_field.text().strip()
        if not user_input:
            return
        self.input_field.clear()

        # Handle command
        if user_input.startswith("/"):
            self._handle_command(user_input)
            return

        # Print
        append_message(self.chat_display, "Te", user_input, "#2196F3")
        self._set_status("Gondolkodik...")
        self._set_input_enabled(False)

        # Start thread in background
        self.worker = WorkerThread(
            user_input=user_input,
            embedder=self.embedder,
            long_term=self.long_term,
            short_term=self.short_term,
            retriever=self.retriever,
            gemini=self.gemini,
            session_id=self.session_id,
            debug=self.debug_mode
        )
        self.worker.response_ready.connect(self._on_response)
        self.worker.error_occurred.connect(self._on_error)
        self.worker.debug_info.connect(self._on_debug)
        self.worker.start()


    # Response management
    def _on_response(self, response: str):
        append_message(self.chat_display, "Asszisztens", response, "#4CAF50")
        self._set_status(
            f"Kész | Memória: {self.long_term.count()} bejegyzés"
        )
        self._set_input_enabled(True)
        self.input_field.setFocus()

    def _on_error(self, error: str):
        append_error_message(self.chat_display, error)
        self._set_status("Hiba történt.")
        self._set_input_enabled(True)

    def _on_debug(self, debug_text: str):
        append_debug_message(self.chat_display, debug_text)

    def closeEvent(self, event):
        """Create backup before exit"""
        if self.long_term is not None:
            append_system_message(
                self.chat_display,
                "Backup készítése..."
            )
            backup_path = create_backup()
            if backup_path:
                print(f"[Backup] Mentés kész: {backup_path}")
        event.accept()


    # Export 
    def _on_export(self):
        try:
            filepath = export_chat(self, self.session_id)
            if filepath:
                append_system_message(
                    self.chat_display,
                    f"Exportálva: {filepath}"
                )
                self._set_status(f"Export kész: {filepath}")
        except Exception as e:
            append_error_message(self.chat_display, str(e))

    def _on_clear_chat(self):
        clear_chat(self.chat_display)
        append_system_message(self.chat_display, "Chat ablak törölve.")


    # Command management
    def _handle_command(self, command: str):
        match command.lower():
            case "/clear":
                self.short_term.clear()
                append_system_message(
                    self.chat_display,
                    "Rövid távú memória törölve."
                )

            case "/delete_session":
                self.long_term.delete_session(self.session_id)
                self.short_term.clear()
                append_system_message(
                    self.chat_display,
                    f"Session törölve: {self.session_id}"
                )

            case "/stats":
                from src.utils.backup import get_backup_list
                backups = get_backup_list()
                backup_info = backups[0] if backups else "nincs"
                append_system_message(
                    self.chat_display,
                    f"Hosszú távú memória: {self.long_term.count()} bejegyzés\n"
                    f"Rövid távú memória: {self.short_term.count()} üzenet\n"
                    f"Session ID: {self.session_id}\n"
                    f"Backupok száma: {len(backups)}\n"
                    f"Utolsó backup: {backup_info}"
                )

            case "/debug":
                self.debug_mode = True
                append_system_message(
                    self.chat_display,
                    "Debug mód bekapcsolva."
                )

            case "/nodebug":
                self.debug_mode = False
                append_system_message(
                    self.chat_display,
                    "Debug mód kikapcsolva."
                )

            case "/help":
                append_system_message(
                    self.chat_display,
                    "Elérhető parancsok:\n"
                    "  /clear          - rövid távú memória törlése\n"
                    "  /delete_session - jelenlegi session törlése\n"
                    "  /stats          - memória statisztikák\n"
                    "  /debug          - debug mód bekapcsolása\n"
                    "  /nodebug        - debug mód kikapcsolása\n"
                    "  /help           - parancsok listája"
                )

            case _:
                append_system_message(
                    self.chat_display,
                    f"Ismeretlen parancs: {command}"
                )

        self._set_status(
            f"Kész | Memória: {self.long_term.count()} bejegyzés"
        )


    def _set_status(self, text: str):
        self.status_label.setText(text)

    def _set_input_enabled(self, enabled: bool):
        self.input_field.setEnabled(enabled)
        self.send_button.setEnabled(enabled)