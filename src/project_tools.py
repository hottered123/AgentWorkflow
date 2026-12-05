import subprocess
from pathlib import Path
from typing import Dict, Any, List, Optional

# Characters that let one "allowed" command chain or redirect into another one
SHELL_METACHARACTERS = ["&", "|", ";", ">", "<", "`", "$(", "\n", "\r"]
MAX_OUTPUT_CHARS = 20_000
COMMAND_TIMEOUT_SECONDS = 300


class ProjectTools:
    """Handles file system and command execution tools for the LLM agent."""

    def __init__(
        self,
        project_root: Path,
        interactive: bool = True,
        allowed_commands: Optional[List[str]] = None,
    ):
        """
        Args:
            project_root: Folder the agent is allowed to work in
            interactive: True = ask the user (y/n) before each command.
                         False = run only commands from allowed_commands, never ask.
            allowed_commands: Command prefixes allowed in non-interactive mode
        """
        self.project_root = Path(project_root).resolve()
        self.interactive = interactive
        self.allowed_commands = allowed_commands or []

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
        """Return None if allowed, otherwise the reason it is rejected."""
        if any(ch in command for ch in SHELL_METACHARACTERS):
            return "Command chaining, pipes and redirects (&, |, ;, >, <, `, $()) are not allowed."
        cmd = command.strip()
        for prefix in self.allowed_commands:
            if cmd == prefix or cmd.startswith(prefix + " "):
                return None
        return f"Command not in allowed list. Allowed command prefixes: {', '.join(self.allowed_commands)}"

    def exec_command(self, command: str) -> Dict[str, Any]:
        """Execute a shell command and return results."""
        if self.interactive:
            if not self.confirm_command(command):
                return {"stdout": "", "stderr": "Command execution cancelled by user.", "returncode": -1}
        else:
            reason = self._is_command_allowed(command)
            if reason:
                print(f"  [blocked] {command} -> {reason}", flush=True)
                return {"stdout": "", "stderr": f"Command rejected: {reason}", "returncode": -1}
            print(f"  [exec] {command}", flush=True)

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                stdin=subprocess.DEVNULL,
                timeout=COMMAND_TIMEOUT_SECONDS,
                cwd=self.project_root,
            )
        except subprocess.TimeoutExpired:
            return {"stdout": "", "stderr": f"Command timed out after {COMMAND_TIMEOUT_SECONDS}s.", "returncode": -1}

        return {
            "stdout": result.stdout[-MAX_OUTPUT_CHARS:],
            "stderr": result.stderr[-MAX_OUTPUT_CHARS:],
            "returncode": result.returncode,
        }
