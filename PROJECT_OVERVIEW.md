# What is inside of this project?

This document answers the question from issue #3 by describing, file by file, everything
that is inside this repository.

## In one sentence

**AgentWorkflow** is a Python multi-agent system: you give it a task in natural language and
an LLM-powered agent (Kimi model via LiteLLM) autonomously executes it on a project — reading
and writing files, running shell commands — either through an interactive CLI or automatically
from GitHub issues/comments (`/agent ...` → the agent makes the changes and opens a Pull Request).

## Top-level contents

| Item | What it is |
|---|---|
| `agentic_workflow/` | The Python package containing the entire system (agents, tools, GitHub service). |
| `README.md` | Serbian-language tutorial and full documentation of the multi-agent concept and this system. |
| `PROJECT_OVERVIEW.md` | This file — a concise, English, file-by-file answer to "what is inside". |
| `requirements.txt` | Dependencies: `litellm`, `python-dotenv`, `requests`. |
| `.example.env` | Template for the `.env` file (LLM API key, GitHub token, service settings). |
| `.gitignore` | Files excluded from git (`.env`, `state/`, caches, ...). |

## The `agentic_workflow` package

```
agentic_workflow/
├── __init__.py              # Package docstring
├── __main__.py              # `python -m agentic_workflow` → starts the interactive CLI
├── cli.py                   # CLI loop: read user input → route → print agent response
├── config.py                # Loads .env (Kimi LLM settings, GitHub token, service options)
├── utils.py                 # Helpers: prompt for a valid project root, render folder structure
│
├── agents/                  # The agents themselves
│   ├── __init__.py
│   ├── base.py              # BaseAgent: abstract base, LiteLLM calls, streaming support
│   ├── coding.py            # CodingAgent: LLM loop with tool calls (max 20 iterations)
│   ├── conversational.py    # ConversationalAgent: friendly chat in Serbian, no tools
│   ├── router.py            # AgentRouter: keyword-based routing (coding vs. conversational)
│   ├── prompts.py           # System prompt with the coding agent's rules
│   ├── schemas.py           # Pydantic models for streamed responses (StreamedMessage, ToolCall)
│   └── task_completion.py   # TaskCompletion: structured report shown when a task finishes
│
├── tools/                   # Tools the LLM may call while working
│   ├── __init__.py
│   ├── definitions.py       # JSON schemas of the tools sent to the LLM
│   └── project_tools.py     # Execution: write_file, read_file, exec_command (+ safety guards)
│
└── github/                  # GitHub integration (issue/comment → Pull Request)
    ├── __init__.py
    ├── __main__.py          # `python -m agentic_workflow.github` → starts the service
    ├── client.py            # Minimal GitHub REST API client (issues, comments, PRs, labels)
    ├── git_ops.py           # Git operations on a temp clone (branch, commit, push)
    └── service.py           # Polling loop: detect `/agent` triggers, run CodingAgent, open PR
```

## The two entry points

### 1. Interactive CLI — `python -m agentic_workflow`

1. Asks for a **project root** folder (the agent may only work inside it).
2. Starts a chat loop (`Ti:` prompt; `exit` / `quit` / `izlaz` to leave).
3. Every message goes through `AgentRouter`:
   - contains a coding keyword (`create`, `fix`, `implement`, ...) → **CodingAgent**
   - otherwise → **ConversationalAgent** (answers in Serbian)

**CodingAgent** loop: system prompt + project folder structure are sent to the LLM; the model
may call tools — `write_file`, `read_file`, `exec_command` (asks y/n before running commands) —
and must finish by calling `complete_task`, which produces a formatted **TaskCompletion** report
(summary, modified files, executed commands, next steps).

### 2. GitHub agent service — `python -m agentic_workflow.github`

A background service that polls the repositories listed in `AGENT_REPOS`. When an allowed user
writes the trigger (default `/agent`) in an issue or comment, or adds the `agent` label:

1. Reacts with 👀 to the issue/comment.
2. Clones the repo into a temp folder and creates a branch (`agent/issue-<N>`).
3. Runs `CodingAgent` (non-interactive: only commands from `AGENT_ALLOWED_COMMANDS` are allowed,
   no shell chaining/pipes/redirects).
4. Commits, pushes, and opens a Pull Request (`Closes #N`), then comments the result.
5. A `/agent ...` comment on an agent-made PR pushes further changes into the same PR.

Processed items are remembered in `state/github_state.json` so restarts never redo work, and the
service never reacts to its own comments (hidden `<!-- coding-agent -->` marker).

## Safety mechanisms inside

- File tools validate every path: nothing outside `project_root`, and no access to `.git/`.
- Commands in non-interactive mode must match an allowed prefix list and may not contain shell
  metacharacters (`& | ; > < \` $()`), run with a 5-minute timeout and truncated output.
- The GitHub token is passed to `git` via a per-command HTTP header — never written to
  `.git/config` or printed (it is redacted from error messages).
- GitHub API reads are retried on transient errors; writes are never retried, so a comment or PR
  is never posted twice; the service slows down when the rate limit is nearly exhausted.

## Configuration (`.env`, see `.example.env`)

| Variable | Purpose |
|---|---|
| `LLM_KIMI_API_URL`, `LLM_KIMI_API_KEY`, `LLM_MODEL` | Kimi (OpenAI-compatible) LLM endpoint used by all agents. |
| `GITHUB_TOKEN` | Fine-grained token: Contents, Issues, Pull requests = Read & write. |
| `AGENT_REPOS` | Repos to watch — `owner/*` or a comma-separated list. |
| `AGENT_TRIGGER` / `AGENT_LABEL` | Trigger keyword (default `/agent`) / trigger label (default `agent`). |
| `AGENT_ALLOWED_USERS` | GitHub logins allowed to trigger the agent. |
| `AGENT_POLL_SECONDS` | Polling interval (default 30s). |
| `AGENT_ALLOWED_COMMANDS` | Command prefixes the agent may run non-interactively. |

## Dependencies (`requirements.txt`)

- **litellm** — unified interface to the LLM (Kimi via its OpenAI-compatible API)
- **python-dotenv** — loads the `.env` configuration
- **requests** — GitHub REST API calls

Requires **Python 3.12+**.
