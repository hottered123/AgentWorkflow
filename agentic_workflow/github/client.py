from typing import Any, Dict, List, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API = "https://api.github.com"


class GitHubError(Exception):
    pass


class GitHubClient:
    """Minimal GitHub REST API client for the agent service."""

    def __init__(self, token: str):
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "coding-agent-service",
        })
        # GitHub sometimes drops idle keep-alive connections; retry reads automatically.
        # Only GET is retried, so a POST (comment, PR) is never sent twice.
        retry = Retry(total=3, backoff_factor=1, allowed_methods=["GET"],
                      status_forcelist=[502, 503, 504], raise_on_status=False)
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

        self.rate_remaining: Optional[int] = None
        self.rate_reset: Optional[int] = None

    def _request(self, method: str, path: str, **kwargs) -> Any:
        resp = self.session.request(method, f"{API}{path}", timeout=30, **kwargs)
        if "x-ratelimit-remaining" in resp.headers:
            self.rate_remaining = int(resp.headers["x-ratelimit-remaining"])
            self.rate_reset = int(resp.headers.get("x-ratelimit-reset", "0"))
        if resp.status_code >= 400:
            raise GitHubError(f"{method} {path} -> HTTP {resp.status_code}: {resp.text[:300]}")
        return resp.json() if resp.content else None

    def _paginate(self, path: str, params: Dict[str, Any]) -> List[Dict]:
        items, page = [], 1
        while True:
            batch = self._request("GET", path, params={**params, "per_page": 100, "page": page})
            items.extend(batch)
            if len(batch) < 100:
                return items
            page += 1

    # --- identity / repo ---
    def get_user(self) -> Dict:
        return self._request("GET", "/user")

    def get_repo(self, repo: str) -> Dict:
        return self._request("GET", f"/repos/{repo}")

    def list_owner_repos(self, owner: str) -> List[str]:
        """All active repos of `owner` that the user can push to and that have issues enabled."""
        repos = self._paginate("/user/repos", {"affiliation": "owner,collaborator,organization_member"})
        return sorted(
            r["full_name"] for r in repos
            if r["owner"]["login"].lower() == owner.lower()
            and not r.get("archived") and not r.get("disabled")
            and r.get("has_issues", True)
            and r.get("permissions", {}).get("push")
        )

    # --- issues & comments ---
    def list_issues_since(self, repo: str, since: str) -> List[Dict]:
        """Open issues (and PRs) updated since the given ISO timestamp."""
        return self._paginate(f"/repos/{repo}/issues", {
            "state": "open", "since": since, "sort": "updated", "direction": "asc",
        })

    def list_comments_since(self, repo: str, since: str) -> List[Dict]:
        """Issue and PR conversation comments updated since the given ISO timestamp."""
        return self._paginate(f"/repos/{repo}/issues/comments", {
            "since": since, "sort": "updated", "direction": "asc",
        })

    def get_issue(self, repo: str, number: int) -> Dict:
        return self._request("GET", f"/repos/{repo}/issues/{number}")

    def comment(self, repo: str, number: int, body: str) -> Dict:
        return self._request("POST", f"/repos/{repo}/issues/{number}/comments", json={"body": body})

    def react_to_issue(self, repo: str, number: int, content: str) -> None:
        self._request("POST", f"/repos/{repo}/issues/{number}/reactions", json={"content": content})

    def react_to_comment(self, repo: str, comment_id: int, content: str) -> None:
        self._request("POST", f"/repos/{repo}/issues/comments/{comment_id}/reactions", json={"content": content})

    def ensure_label(self, repo: str, name: str, color: str = "7057ff",
                     description: str = "Assign this issue to the coding agent") -> None:
        try:
            self._request("GET", f"/repos/{repo}/labels/{name}")
        except GitHubError:
            self._request("POST", f"/repos/{repo}/labels",
                          json={"name": name, "color": color, "description": description})

    # --- pull requests ---
    def get_pull(self, repo: str, number: int) -> Dict:
        return self._request("GET", f"/repos/{repo}/pulls/{number}")

    def create_pull(self, repo: str, head: str, base: str, title: str, body: str) -> Dict:
        return self._request("POST", f"/repos/{repo}/pulls",
                             json={"head": head, "base": base, "title": title, "body": body})

    def find_open_pull(self, repo: str, head_branch: str) -> Optional[Dict]:
        owner = repo.split("/")[0]
        pulls = self._request("GET", f"/repos/{repo}/pulls",
                              params={"head": f"{owner}:{head_branch}", "state": "open"})
        return pulls[0] if pulls else None
