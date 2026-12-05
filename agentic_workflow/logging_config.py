"""Logging setup shared by the CLI and the GitHub service.

Every module logs with `logging.getLogger(__name__)`. setup_logging() sends those records to:
  - the console: short lines, e.g. "[12:30:05] Task type: bug (...)"
  - logs/agentic_workflow.log: full lines with date, level and module (rotated at 5 MB, 5 backups)
"""
import logging
import sys
from logging.handlers import RotatingFileHandler

from . import config

_configured = False


def setup_logging() -> None:
    global _configured
    if _configured:
        return
    _configured = True

    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger("agentic_workflow")
    root.setLevel(logging.DEBUG)
    root.propagate = False

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(config.LOG_LEVEL)
    console.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", datefmt="%H:%M:%S"))
    root.addHandler(console)

    file_handler = RotatingFileHandler(
        config.LOG_DIR / "agentic_workflow.log", maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s %(levelname)-7s %(name)s: %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    ))
    root.addHandler(file_handler)

    # third-party libraries: only warnings and errors
    for noisy in ("LiteLLM", "litellm", "httpx", "httpcore", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
