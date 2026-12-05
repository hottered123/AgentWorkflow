import logging
import os
import subprocess
import venv
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

MAX_OUTPUT_CHARS = 20_000
DEFAULT_TIMEOUT_SECONDS = 300
MAX_TIMEOUT_SECONDS = 1800


class ProjectTools:
    """Handles file system and command execution tools for the LLM agent."""

    def __init__(
        self,
        project_root: Path,
        interactive: bool = True,
        allowed_commands: Optional[List[str]] = None,
        venv_dir: Optional[Path] = None,
    ):
        """
        Args:
            project_root: Folder the agent works in (commands run here)
            interactive: True = ask the user (y/n) before each command
            allowed_commands: Optional command prefixes; if empty, any command may run
            venv_dir: Python virtual environment used for every command. Default: an existing
                      .venv/ or venv/ in the project, otherwise .venv/ is created on first use.
        """
        self.project_root = Path(project_root).resolve()
        self.interactive = interactive
        self.allowed_commands = allowed_commands or []
        self.venv_dir = Path(venv_dir).resolve() if venv_dir else self._find_project_venv()

    # ------------------------------------------------------------------ files
    def _validate_path(self, path: str) -> Path:
        """Ensures path is within project root."""
        file_path = (self.project_root / path).resolve()
        if not file_path.is_relative_to(self.project_root):
            raise ValueError(f"Attempted to access outside project root: {file_path}")
        if ".git" in file_path.relative_to(self.project_root).parts:
            raise ValueError("Access to the .git folder is not allowed.")
        return file_path

    def write_file(self, path: str, content: str) -> str:
        """Write content to a file within project root."""
        file_path = self._validate_path(path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"File written to {file_path.relative_to(self.project_root)}"

    def read_file(self, path: str) -> str:
        """Read content from a file within project root."""
        file_path = self._validate_path(path)

        if not file_path.is_file():
            raise FileNotFoundError(f"File does not exist: {path}")

        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()

    # ------------------------------------------------------------------ virtualenv
    def _find_project_venv(self) -> Path:
        for name in (".venv", "venv"):
            candidate = self.project_root / name
            if (candidate / "pyvenv.cfg").exists():
                return candidate
        return self.project_root / ".venv"

    def _ensure_venv(self) -> None:
        if not (self.venv_dir / "pyvenv.cfg").exists():
            logger.info("  [venv] creating %s", self.venv_dir)
            venv.create(self.venv_dir, with_pip=True)

    def _command_env(self) -> Dict[str, str]:
        """Environment where `python`, `pip`, `pytest`... resolve to the virtualenv."""
        bin_dir = self.venv_dir / ("Scripts" if os.name == "nt" else "bin")
        env = os.environ.copy()
        env.pop("PYTHONHOME", None)
        env["VIRTUAL_ENV"] = str(self.venv_dir)
        env["PATH"] = str(bin_dir) + os.pathsep + env.get("PATH", "")
        env["PYTHONIOENCODING"] = "utf-8"
        env["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
        return env

    # ------------------------------------------------------------------ commands
    @staticmethod
    def confirm_command(command: str) -> bool:
        """Ask the user to confirm before running a shell command."""
        while True:
            answer = input(f"\nAre you sure you want to run `{command}`? (y/n): ").strip().lower()
            if answer == "y":
                return True
            elif answer == "n":
                print("Command skipped.")
                return False
            else:
                print("Please enter 'y' or 'n'.")

    def _is_command_allowed(self, command: str) -> Optional[str]:
        """Optional allowlist (AGENT_ALLOWED_COMMANDS). Returns None if allowed, else the reason."""
        if not self.allowed_commands:
            return None
        cmd = command.strip()
        for prefix in self.allowed_commands:
            if cmd == prefix or cmd.startswith(prefix + " "):
                return None
        return f"Command not in allowed list. Allowed command prefixes: {', '.join(self.allowed_commands)}"

    def exec_command(self, command: str, input: Optional[str] = None,
                     timeout: Optional[int] = None) -> Dict[str, Any]:
        """
        Run a shell command in the project folder, inside the project's virtualenv.

        Args:
            command: Shell command (python, pip, pytest, node, npm, dir, ...)
            input: Text sent to the program's stdin (e.g. answers to input() prompts)
            timeout: Seconds before the command is killed (default 300, max 1800)
        """
        if self.interactive:
            if not self.confirm_command(command):
                return {"stdout": "", "stderr": "Command execution cancelled by user.", "returncode": -1}
        else:
            reason = self._is_command_allowed(command)
            if reason:
                logger.warning("  [blocked] %s -> %s", command, reason)
                return {"stdout": "", "stderr": f"Command rejected: {reason}", "returncode": -1}
            logger.info("  [exec] %s", command)

        self._ensure_venv()
        timeout = min(int(timeout or DEFAULT_TIMEOUT_SECONDS), MAX_TIMEOUT_SECONDS)

        proc = subprocess.Popen(
            command,
            shell=True,
            stdin=subprocess.PIPE if input is not None else subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            cwd=self.project_root,
            env=self._command_env(),
            # own process group, so on timeout the whole tree (shell + children) can be killed
            start_new_session=(os.name != "nt"),
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0,
        )
        try:
            stdout, stderr = proc.communicate(input=input, timeout=timeout)
        except subprocess.TimeoutExpired:
            logger.warning("  [timeout] %s killed after %ss", command, timeout)
            _kill_process_tree(proc)
            stdout, stderr = proc.communicate()
            return {
                "stdout": (stdout or "")[-MAX_OUTPUT_CHARS:],
                "stderr": (stderr or "")[-MAX_OUTPUT_CHARS:] + f"\n[Command killed after {timeout}s timeout]",
                "returncode": -1,
                "timed_out": True,
            }

        logger.debug("  [exit %s] %s", proc.returncode, command)
        return {
            "stdout": stdout[-MAX_OUTPUT_CHARS:],
            "stderr": stderr[-MAX_OUTPUT_CHARS:],
            "returncode": proc.returncode,
        }


def _kill_process_tree(proc: subprocess.Popen) -> None:
    """Kill a shell process together with everything it started."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        import signal
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.kill()
