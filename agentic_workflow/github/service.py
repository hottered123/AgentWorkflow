"""
GitHub agent service.

Polls the configured repositories. When an allowed user writes the trigger (default "/agent")
in a new issue or comment, or adds the "agent" label to an issue, the service:
  1. reacts with 👀
  2. clones the repo into a temp folder and creates a branch
  3. classifies the request: chat / question / bug / feature (GitHub labels win over the model)
  4. chat     -> a short conversational reply as a comment (no clone)
     question -> the agent reads the code and answers with a comment (no branch, no PR)
     bug      -> fix/issue-N-<title> branch, "fix: ..." commit, PR
     feature  -> feature/issue-N-<title> branch, "feat: ..." commit, PR
     (a comment on an existing PR pushes to that PR's branch instead)
  5. comments the result back on the issue

Run:  python -m agentic_workflow.github
"""
import json
import re
import sys
import tempfile
import unicodedata
import time
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from .. import config
from ..logging_config import setup_logging
from ..agents.classifier import TaskClassifier, TaskType
from ..agents.coding import CodingAgent
from ..agents.conversational import ConversationalAgent
from ..agents.prompts import get_task_instructions
from .git_ops import GitRepo, remove_dir
from .client import GitHubClient, GitHubError

# Hidden marker in everything the agent posts, so it never reacts to its own comments
MARKER = "<!-- coding-agent -->"


logger = logging.getLogger(__name__)


def log(msg: str, level: int = logging.INFO) -> None:
    logger.log(level, msg)


def _slug(text: str, max_len: int = 40) -> str:
    """'Dodaj čuvanje u bazu!' -> 'dodaj-cuvanje-u-bazu' (safe for branch names)."""
    text = unicodedata.normalize("NFKD", text.replace("đ", "dj").replace("Đ", "Dj"))
    text = text.encode("ascii", "ignore").decode().lower()
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text[:max_len].rstrip("-") or "task"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Task:
    repo: str
    number: int                 # issue or PR number
    is_pull: bool               # True if the trigger was on a pull request
    title: str
    body: str
    comment: Optional[Dict]     # the triggering comment, None if triggered by the issue itself
    author: str
    key: str                    # unique id for de-duplication
    labels: List[str] = field(default_factory=list)


class State:
    """Remembers what was already processed, so restarts don't redo work."""

    def __init__(self, path: Path):
        self.path = path
        if path.exists():
            self.data = json.loads(path.read_text(encoding="utf-8"))
        else:
            # First run: ignore everything that happened before the service was started
            self.data = {"started_at": now_iso(), "last_poll": {}, "processed": []}
            self.save()

    @property
    def started_at(self) -> str:
        return self.data["started_at"]

    def since(self, repo: str) -> str:
        return self.data["last_poll"].get(repo, self.started_at)

    def set_since(self, repo: str, ts: str) -> None:
        self.data["last_poll"][repo] = ts

    def is_processed(self, key: str) -> bool:
        return key in self.data["processed"]

    def mark_processed(self, key: str) -> None:
        self.data["processed"].append(key)
        self.data["processed"] = self.data["processed"][-2000:]
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")


class AgentService:
    def __init__(self):
        if not config.GITHUB_TOKEN:
            sys.exit("GITHUB_TOKEN is not set in .env")
        if not config.AGENT_REPOS:
            sys.exit('AGENT_REPOS is not set in .env (e.g. AGENT_REPOS="owner/repo")')

        self.gh = GitHubClient(config.GITHUB_TOKEN)
        self.me = self.gh.get_user()
        self.allowed_users = {u.lower() for u in (config.AGENT_ALLOWED_USERS or [self.me["login"]])}
        self.trigger_re = re.compile(rf"(^|\s){re.escape(config.AGENT_TRIGGER)}\b", re.IGNORECASE)
        self.state = State(config.AGENT_STATE_FILE)
        # Commits are authored by the token owner, using their private GitHub noreply email
        self.git_name = self.me["login"]
        self.git_email = f"{self.me['id']}+{self.me['login']}@users.noreply.github.com"

    # ------------------------------------------------------------------ detection
    def _has_trigger(self, text: Optional[str]) -> bool:
        return bool(text) and MARKER not in text and bool(self.trigger_re.search(text))

    def _allowed(self, login: str) -> bool:
        return login.lower() in self.allowed_users

    def find_tasks(self, repo: str) -> List[Task]:
        since = self.state.since(repo)
        poll_started = now_iso()
        tasks: List[Task] = []

        # 1) New issues with the trigger in title/body, or issues that got the agent label
        for issue in self.gh.list_issues_since(repo, since):
            if "pull_request" in issue:
                continue
            key = f"{repo}#issue-{issue['number']}"
            if self.state.is_processed(key):
                continue
            labels = {l["name"].lower() for l in issue.get("labels", [])}
            by_text = issue["created_at"] >= self.state.started_at and (
                self._has_trigger(issue["title"]) or self._has_trigger(issue.get("body")))
            by_label = config.AGENT_LABEL.lower() in labels and issue["updated_at"] >= self.state.started_at
            if not (by_text or by_label):
                continue
            author = issue["user"]["login"]
            if not self._allowed(author):
                log(f"Ignoring {key}: user '{author}' is not allowed")
                self.state.mark_processed(key)
                continue
            tasks.append(Task(repo, issue["number"], False, issue["title"], issue.get("body") or "",
                              None, author, key, [l["name"] for l in issue.get("labels", [])]))

        # 2) New comments with the trigger (on issues or pull requests)
        for c in self.gh.list_comments_since(repo, since):
            key = f"{repo}#comment-{c['id']}"
            if self.state.is_processed(key) or c["created_at"] < self.state.started_at:
                continue
            if not self._has_trigger(c.get("body")):
                continue
            author = c["user"]["login"]
            if not self._allowed(author):
                log(f"Ignoring {key}: user '{author}' is not allowed")
                self.state.mark_processed(key)
                continue
            number = int(c["issue_url"].rstrip("/").split("/")[-1])
            issue = self.gh.get_issue(repo, number)
            tasks.append(Task(repo, number, "pull_request" in issue, issue["title"], issue.get("body") or "",
                              c, author, key, [l["name"] for l in issue.get("labels", [])]))

        self.state.set_since(repo, poll_started)
        self.state.save()
        return tasks

    # ------------------------------------------------------------------ execution
    def _request_text(self, task: Task) -> str:
        """The request as the user wrote it (used for classification and as the task)."""
        parts = [f"Title: {task.title}",
                 f"Description:\n{task.body.replace(MARKER, '').strip() or '(empty)'}"]
        if task.comment:
            parts.append(f"Comment by @{task.author} (this is the current request):\n{task.comment['body']}")
        return "\n\n".join(parts)

    def _task_prompt(self, task: Task, task_type: TaskType) -> str:
        where = "pull request" if task.is_pull else "issue"
        parts = [
            f"You are working on the GitHub repository {task.repo}, {where} #{task.number}.",
            self._request_text(task),
            get_task_instructions(task_type),
        ]
        if task_type is TaskType.QUESTION:
            parts.append("Nothing will be committed.")
        else:
            parts.append(
                "Do NOT run git commands - committing, pushing and opening the pull request is done automatically "
                "after you finish. Every file left in the project folder will be committed, so delete any "
                "temporary helper files (use the .agent_tmp/ folder for them). "
                "When finished, call complete_task with a summary."
            )
        return "\n\n".join(parts)

    def _react(self, task: Task, content: str) -> None:
        try:
            if task.comment:
                self.gh.react_to_comment(task.repo, task.comment["id"], content)
            else:
                self.gh.react_to_issue(task.repo, task.number, content)
        except GitHubError as e:
            log(f"  (reaction failed: {e})", logging.WARNING)

    def _post(self, task: Task, text: str) -> None:
        self.gh.comment(task.repo, task.number, f"{MARKER}\n🤖 **Agent:** {text}")

    @staticmethod
    def _completion_md(agent: CodingAgent, changed: List[str]) -> str:
        tc = agent.task_completion
        lines = []
        if tc:
            lines += ["### Rezime", tc.summary or "-", ""]
        files = changed or (tc.files_modified if tc else [])
        if files:
            lines += ["### Fajlovi"] + [f"- `{f}`" for f in files] + [""]
        if tc and tc.commands_executed:
            lines += ["### Komande"] + [f"- `{c}`" for c in tc.commands_executed] + [""]
        if tc and tc.next_steps:
            lines += ["### Sledeći koraci", tc.next_steps]
        return "\n".join(lines).strip()

    def handle(self, task: Task) -> None:
        log(f"Task {task.key}: '{task.title}' (by {task.author})")
        self.state.mark_processed(task.key)  # mark first, so a crash never loops on the same task
        self._react(task, "eyes")

        task_type, _reason = TaskClassifier().classify(self._request_text(task), task.labels, source=task.key)

        if task_type is TaskType.CHAT:
            try:
                reply = ConversationalAgent().run(self._request_text(task))
                self._post(task, reply)
                self._react(task, "heart")
            except Exception as e:
                logger.exception("  FAILED: %s", e)
                self._post(task, f"Nisam uspeo da odgovorim.\n\n```\n{str(e)[:1500]}\n```")
            return

        workdir = Path(tempfile.mkdtemp(prefix="agent-"))
        try:
            git = GitRepo(workdir / "repo", config.GITHUB_TOKEN)
            git.clone(task.repo)
            git.set_identity(self.git_name, self.git_email)

            agent = CodingAgent(
                str(git.path),
                interactive=False,
                allowed_commands=config.AGENT_ALLOWED_COMMANDS,
                venv_dir=workdir / ".venv",  # outside the clone, deleted with the temp folder
            )

            if task_type is TaskType.QUESTION:
                self._answer_question(task, agent, git)
            else:
                self._change_code(task, task_type, agent, git)

        except Exception as e:
            logger.exception("  FAILED: %s", e)
            try:
                self._post(task, f"Nisam uspeo da završim zadatak.\n\n```\n{str(e)[:1500]}\n```")
                self._react(task, "confused")
            except Exception:
                pass
        finally:
            try:
                remove_dir(workdir)
            except Exception as e:
                log(f"  (could not delete temp folder {workdir}: {e})", logging.WARNING)

    def _answer_question(self, task: Task, agent: CodingAgent, git: GitRepo) -> None:
        """Read the code, answer with a comment. Nothing is committed."""
        if task.is_pull:
            pr = self.gh.get_pull(task.repo, task.number)
            if pr["head"]["repo"] and pr["head"]["repo"]["full_name"] == task.repo and not git.is_empty():
                git.checkout_remote(pr["head"]["ref"])  # answer about the PR's code
        result = agent.run(self._task_prompt(task, TaskType.QUESTION), stream=False)
        log("  Agent finished (question)")
        if not git.is_empty() and git.has_changes():
            log("  Note: the agent changed files while answering a question - changes are discarded")
        answer = (agent.task_completion.summary if agent.task_completion else "") or result
        self._post(task, f"❓ **Odgovor**\n\n{answer}")
        self._react(task, "+1")

    def _change_code(self, task: Task, task_type: TaskType, agent: CodingAgent, git: GitRepo) -> None:
        """Bug fix or feature: branch, agent, commit, push, PR."""
        repo_info = self.gh.get_repo(task.repo)
        base = repo_info["default_branch"]
        prefix, icon, label = (("fix", "🐛", "Popravka buga") if task_type is TaskType.BUG
                               else ("feat", "✨", "Nova funkcionalnost"))

        if git.is_empty():
            log(f"  Repository is empty - creating initial commit on '{base}'")
            git.run("checkout", "-b", base)
            (git.path / "README.md").write_text(f"# {repo_info['name']}\n", encoding="utf-8")
            git.commit_all("Initial commit")
            git.push(base)

        # Decide which branch to work on
        existing_pr = None
        if task.is_pull:
            pr = self.gh.get_pull(task.repo, task.number)
            if pr["head"]["repo"] and pr["head"]["repo"]["full_name"] == task.repo:
                branch = pr["head"]["ref"]
                git.checkout_remote(branch)
                existing_pr = pr
            else:
                raise RuntimeError("This PR comes from a fork; the agent can only push to branches in this repository.")
        else:
            branch_type = "fix" if task_type is TaskType.BUG else "feature"
            branch = git.unique_branch(f"{branch_type}/issue-{task.number}-{_slug(task.title)}")
            git.checkout_new(branch)
        log(f"  Working in {git.path} on branch '{branch}'")

        result = agent.run(self._task_prompt(task, task_type), stream=False)
        log("  Agent finished")

        if not git.has_changes():
            summary = self._completion_md(agent, []) or result
            self._post(task, f"Završio sam, ali nisam napravio nikakve izmene u fajlovima.\n\n{summary}")
            self._react(task, "confused")
            return

        changed = git.changed_files()
        git.commit_all(f"{prefix}: {task.title} (#{task.number})")
        git.push(branch)
        details = self._completion_md(agent, changed)

        if existing_pr:
            self._post(task, f"{icon} Dodao sam izmene u ovaj PR (grana `{branch}`).\n\n{details}")
        else:
            pr = self.gh.create_pull(
                task.repo, head=branch, base=base,
                title=f"{icon} {prefix}: {task.title}",
                body=f"{MARKER}\nCloses #{task.number}\n\n**Tip:** {label}\n\n{details}",
            )
            self._post(task, f"{icon} **{label}** - otvorio sam PR #{pr['number']}: {pr['html_url']}\n\n{details}")
            log(f"  Opened PR #{pr['number']}: {pr['html_url']}")
        self._react(task, "rocket")

    # ------------------------------------------------------------------ main loop
    def _resolve_repos(self) -> List[str]:
        """Expand entries like "owner/*" into all of that owner's repos."""
        repos: List[str] = []
        for entry in config.AGENT_REPOS:
            if entry.endswith("/*"):
                repos += self.gh.list_owner_repos(entry[:-2])
            else:
                repos.append(entry)
        return sorted(set(repos))

    def _refresh_repos(self) -> None:
        try:
            found = self._resolve_repos()
        except GitHubError as e:
            log(f"Could not list repositories: {e}", logging.ERROR)
            return
        for repo in found:
            if repo in self.repos or repo in self.no_access:
                continue
            try:
                # Creating the label doubles as a check that the token can write to the repo
                self.gh.ensure_label(repo, config.AGENT_LABEL)
                self.repos.append(repo)
                log(f"Watching {repo}")
            except GitHubError as e:
                self.no_access.add(repo)
                log(f"Skipping {repo}: token has no write access "
                    f"(add it under the token's Repository access). [{str(e)[:80]}]")
        self.repos = [r for r in self.repos if r in found]
        self.last_refresh = time.time()

    def _respect_rate_limit(self) -> None:
        remaining, reset = self.gh.rate_remaining, self.gh.rate_reset
        if remaining is not None and remaining < 100 and reset:
            wait = max(0, reset - time.time()) + 5
            log(f"GitHub API limit almost used up ({remaining} left) - pausing {int(wait)}s", logging.WARNING)
            time.sleep(wait)

    def run_forever(self) -> None:
        log(f"Logged in as {self.me['login']}. Repo config: {', '.join(config.AGENT_REPOS)}")
        log(f"Trigger: '{config.AGENT_TRIGGER}' in issue/comment or label '{config.AGENT_LABEL}'. "
            f"Allowed users: {', '.join(sorted(self.allowed_users))}")
        log(f"Ignoring everything before {self.state.started_at}. Polling every {config.AGENT_POLL_SECONDS}s. Ctrl+C to stop.")

        self.repos: List[str] = []
        self.no_access: set = set()
        self._refresh_repos()
        if len(self.repos) > 20 and config.AGENT_POLL_SECONDS < 60:
            log(f"Note: {len(self.repos)} repos - consider AGENT_POLL_SECONDS=60 to stay within GitHub's API limit.")

        while True:
            if time.time() - self.last_refresh > config.AGENT_REPO_REFRESH_SECONDS:
                self._refresh_repos()
            for repo in list(self.repos):
                try:
                    for task in self.find_tasks(repo):
                        self.handle(task)
                except Exception as e:
                    log(f"Error while polling {repo}: {e}", logging.ERROR)
                self._respect_rate_limit()
            time.sleep(config.AGENT_POLL_SECONDS)


def _acquire_single_instance_lock():
    """Allow only one running service. Returns the open lock file (keep it open while running),
    or None if another instance already holds the lock. The OS releases the lock when the process
    exits, even after a crash, so a stale lock never blocks a restart."""
    state_dir = config.AGENT_STATE_FILE.parent
    state_dir.mkdir(parents=True, exist_ok=True)
    lock_path, pid_path = state_dir / "service.lock", state_dir / "service.pid"
    handle = open(lock_path, "a+")
    try:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        try:
            other_pid = pid_path.read_text().strip() or "?"
        except OSError:
            other_pid = "?"
        return None, other_pid
    pid_path.write_text(str(os.getpid()))
    return handle, None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    setup_logging()
    lock, other_pid = _acquire_single_instance_lock()
    if lock is None:
        log(f"Servis već radi (PID {other_pid}). Zaustavi taj proces pre pokretanja novog.", logging.ERROR)
        sys.exit(1)
    try:
        AgentService().run_forever()
    except KeyboardInterrupt:
        log("Stopped.")
    finally:
        lock.close()


if __name__ == "__main__":
    main()
