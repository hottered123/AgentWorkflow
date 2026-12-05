import os
from pathlib import Path
from typing import List
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent

# Load .env from the repository root (one level above src/)
load_dotenv(REPO_ROOT / ".env")


def _list(name: str, default: str = "") -> List[str]:
    """Read a comma-separated env variable as a list of non-empty strings."""
    return [item.strip() for item in os.getenv(name, default).split(",") if item.strip()]


# --- LLM (Kimi, OpenAI-compatible) ---
LLM_API_BASE = os.getenv("LLM_KIMI_API_URL", "https://api.kimi.com/coding/v1/")
LLM_API_KEY = os.getenv("LLM_KIMI_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "kimi-for-coding")

if not LLM_API_KEY:
    raise RuntimeError("LLM_KIMI_API_KEY is not set. Add it to the .env file (see .example.env).")

# --- GitHub service (used only by github_service.py) ---
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
AGENT_REPOS = _list("AGENT_REPOS")                      # e.g. "owner/repo,owner/other" or "owner/*"
AGENT_REPO_REFRESH_SECONDS = int(os.getenv("AGENT_REPO_REFRESH_SECONDS", "600"))  # re-scan "owner/*" for new repos
AGENT_TRIGGER = os.getenv("AGENT_TRIGGER", "/agent")    # keyword in issue/comment text
AGENT_LABEL = os.getenv("AGENT_LABEL", "agent")         # label that also triggers the agent
AGENT_ALLOWED_USERS = _list("AGENT_ALLOWED_USERS")      # who may trigger the agent
AGENT_POLL_SECONDS = int(os.getenv("AGENT_POLL_SECONDS", "30"))
# Optional allowlist of command prefixes. Empty (default) = the agent may run any command.
AGENT_ALLOWED_COMMANDS = _list("AGENT_ALLOWED_COMMANDS")
AGENT_STATE_FILE = REPO_ROOT / "state" / "github_state.json"

# --- Logging ---
LOG_DIR = REPO_ROOT / "logs"                            # logs/agentic_workflow.log
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()      # console level; the file always gets DEBUG
