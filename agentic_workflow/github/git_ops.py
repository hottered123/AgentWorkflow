import base64
import os
import shutil
import stat
import subprocess
from pathlib import Path
from typing import List

# Files the agent may generate while running code/tests that should never be committed
DEFAULT_EXCLUDES = [
    "__pycache__/", "*.pyc", ".pytest_cache/", "node_modules/", "venv/", ".venv/", ".env", ".agent_tmp/",
]


class GitError(Exception):
    pass


class GitRepo:
    """Git operations on a local clone. The token is passed as an HTTP header per command,
    so it is never written to .git/config or printed."""

    def __init__(self, path: Path, token: str):
        self.path = Path(path)
        self._token = token
        basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        self._auth = ["-c", f"http.https://github.com/.extraheader=AUTHORIZATION: basic {basic}"]

    def _redact(self, text: str) -> str:
        return text.replace(self._token, "***") if self._token else text

    def run(self, *args: str, auth: bool = False, cwd: Path = None) -> str:
        cmd = ["git", *(self._auth if auth else []), *args]
        result = subprocess.run(
            cmd, cwd=cwd or self.path, capture_output=True, text=True,
            encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL,
            env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        )
        if result.returncode != 0:
            raise GitError(self._redact(f"git {args[0]} failed: {result.stderr.strip() or result.stdout.strip()}"))
        return result.stdout.strip()

    # --- setup ---
    def clone(self, repo: str) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.run("clone", f"https://github.com/{repo}.git", str(self.path), auth=True, cwd=self.path.parent)
        exclude = self.path / ".git" / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        with open(exclude, "a", encoding="utf-8") as f:
            f.write("\n" + "\n".join(DEFAULT_EXCLUDES) + "\n")

    def set_identity(self, name: str, email: str) -> None:
        self.run("config", "user.name", name)
        self.run("config", "user.email", email)

    def is_empty(self) -> bool:
        try:
            self.run("rev-parse", "--verify", "HEAD")
            return False
        except GitError:
            return True

    # --- branches ---
    def remote_branch_exists(self, branch: str) -> bool:
        return bool(self.run("ls-remote", "--heads", "origin", branch, auth=True))

    def checkout_new(self, branch: str) -> None:
        self.run("checkout", "-b", branch)

    def checkout_remote(self, branch: str) -> None:
        self.run("fetch", "origin", branch, auth=True)
        self.run("checkout", "-B", branch, f"origin/{branch}")

    def unique_branch(self, base_name: str) -> str:
        name, i = base_name, 2
        while self.remote_branch_exists(name):
            name, i = f"{base_name}-{i}", i + 1
        return name

    # --- changes ---
    def has_changes(self) -> bool:
        return bool(self.run("status", "--porcelain"))

    def changed_files(self) -> List[str]:
        return [line[3:] for line in self.run("status", "--porcelain").splitlines()]

    def commit_all(self, message: str) -> None:
        self.run("add", "-A")
        self.run("commit", "-m", message)

    def push(self, branch: str) -> None:
        self.run("push", "-u", "origin", branch, auth=True)


def remove_dir(path: Path) -> None:
    """Delete a folder; on Windows .git files are read-only, so clear that flag first."""
    def on_error(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onexc=on_error)
