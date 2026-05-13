import sys
import os
import warnings


class _SilentStream:
    """Mute console output"""
    def write(self, text):
        pass
    def flush(self):
        pass


class _ErrorStream:
    """
    Redirects error messages to the chat window. 
    Only active in PROD mode.
    """
    def __init__(self):
        self._callback = None
        self._buffer = ""

    def set_callback(self, callback):
        """Chat window callback setup"""
        self._callback = callback

    def write(self, text):
        if not text.strip():
            return
        self._buffer += text
        
        if "\n" in self._buffer:
            lines = self._buffer.split("\n")
            for line in lines[:-1]:
                if line.strip() and self._callback:
                    self._callback(line)
            self._buffer = lines[-1]

    def flush(self):
        if self._buffer.strip() and self._callback:
            self._callback(self._buffer)
            self._buffer = ""


# Global error stream
_error_stream = _ErrorStream()


def setup_console(dev_mode: bool):
    """
    Console settings based on dev_mode. 
    DEV_MODE = True → everything is visible
    DEV_MODE = False → console is disabled, errors go to chat window
    """
    if dev_mode:
        # Dev mode
        return

    # Mute warnings
    warnings.filterwarnings("ignore")
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

    # Mute stdout
    sys.stdout = _SilentStream()

    # Redirect stderr (errors will still be visible in chat window)
    sys.stderr = _error_stream


def set_error_callback(callback):
    """
    Chat window callback setup for error messages.
    Call it from app.py.
    """
    _error_stream.set_callback(callback)


def restore_console():
    """Console reset – e.g. when exiting"""
    sys.stdout = sys.__stdout__
    sys.stderr = sys.__stderr__