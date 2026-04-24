"""Setup logger -- writes to both console and a timestamped log file."""

from __future__ import annotations

import datetime
import os

from stxh_setup.config import LOG_DIR


class SetupLogger:
    """Dual-output logger: console + rotating log file."""

    def __init__(self) -> None:
        os.makedirs(LOG_DIR, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = os.path.join(LOG_DIR, f"stxh_setup_{ts}.log")
        self._fh = open(self.log_path, "w")  # noqa: SIM115

    def log(self, msg: str, *, also_print: bool = True) -> None:
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        self._fh.write(line + "\n")
        self._fh.flush()
        if also_print:
            print(line)

    def close(self) -> None:
        self._fh.close()


# Module-level singleton; initialised by cli.main().
logger: SetupLogger | None = None


def get_logger() -> SetupLogger:
    """Return the active logger (raises if called before init)."""
    if logger is None:
        raise RuntimeError("Logger not initialised -- call init_logger() first")
    return logger


def init_logger() -> SetupLogger:
    """Create the global logger singleton."""
    global logger
    logger = SetupLogger()
    return logger
