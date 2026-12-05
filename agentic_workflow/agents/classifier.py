import json
import logging
import re
from enum import Enum
from typing import Iterable, Optional, Tuple

from .base import BaseAgent

logger = logging.getLogger(__name__)


class TaskType(str, Enum):
    CHAT = "chat"           # small talk / general question not about the project
    QUESTION = "question"   # question about the project's code: read it and answer, no changes
    BUG = "bug"             # find and fix a defect -> fix/ branch + PR
    FEATURE = "feature"     # build or change something -> feature/ branch + PR


# GitHub labels that decide the type without asking the model
LABEL_TO_TYPE = {
    "question": TaskType.QUESTION,
    "bug": TaskType.BUG,
    "enhancement": TaskType.FEATURE,
    "feature": TaskType.FEATURE,
}

# Used when the model's answer cannot be understood: the only type that never changes the repo
FALLBACK_TYPE = TaskType.QUESTION


class TaskClassifier(BaseAgent):
    """Decides on its own (no keywords) what kind of request the user sent."""

    def _get_system_prompt(self) -> str:
        return """You classify requests sent to an autonomous coding agent that works on a software project.
Understand what the user actually wants - do not rely on single keywords.

Return exactly one type:
- "chat": greetings, thanks, small talk, or general questions that do not need the project's code
  (e.g. "hi", "thanks!", "what is recursion?", "how are you?").
- "question": the user wants information about THIS project - an explanation, opinion, review or advice
  that requires reading its code (e.g. "what does X do?", "how does Y work?", "why is Z slow?", "is this code OK?").
  Nothing in the repository should be changed.
- "bug": something that already exists is broken or behaves incorrectly and must be fixed
  (e.g. "X crashes when...", "wrong result for...", "error when...", "fix the bug in...").
- "feature": something new must be built, added, changed, refactored or documented
  (e.g. "create...", "add...", "implement...", "refactor...", "write tests for...").

The request may be in any language (often Serbian). If it asks to both explain and change code,
it is "bug" or "feature", not "question".

Answer ONLY with JSON: {"type": "chat" | "question" | "bug" | "feature", "reason": "<short reason>"}"""

    def _initialize_messages(self, user_input: str) -> None:
        self.messages = [
            {"role": "system", "content": self._get_system_prompt()},
            {"role": "user", "content": user_input},
        ]

    def run(self, user_input: str) -> str:
        self.set_stream_mode(False)
        self._initialize_messages(user_input)
        return self._get_completion().content or ""

    def classify(self, request: str, labels: Iterable[str] = (), source: str = "") -> Tuple[TaskType, str]:
        """Return (type, reason) and log the decision. Labels win over the model.

        Args:
            request: the user's request text
            labels: GitHub labels of the issue (optional)
            source: where the request came from, for the log (e.g. "cli", "owner/repo#issue-5")
        """
        task_type, reason, decided_by = self._decide(request, labels)
        preview = " ".join(request.split())[:150]
        logger.info("Task type: %s (by %s: %s) | source=%s | request=%r",
                    task_type.value, decided_by, reason, source or "-", preview)
        return task_type, reason

    def _decide(self, request: str, labels: Iterable[str]) -> Tuple[TaskType, str, str]:
        for label in labels:
            task_type = LABEL_TO_TYPE.get(label.lower())
            if task_type:
                return task_type, f"label '{label}'", "label"
        try:
            answer = self.run(request)
        except Exception as e:
            logger.warning("Classification call failed: %s", e)
            return FALLBACK_TYPE, f"classification failed; defaulting to {FALLBACK_TYPE.value}", "fallback"
        logger.debug("Classifier raw answer: %r", answer)
        parsed = _parse(answer)
        if parsed is None:
            return FALLBACK_TYPE, f"unclear answer; defaulting to {FALLBACK_TYPE.value}", "fallback"
        return parsed[0], parsed[1], "model"


def _parse(answer: str) -> Optional[Tuple[TaskType, str]]:
    match = re.search(r"\{.*\}", answer, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group(0))
            return TaskType(str(data.get("type", "")).lower()), str(data.get("reason", ""))
        except (ValueError, json.JSONDecodeError):
            pass
    for task_type in TaskType:  # model answered with a bare word
        if re.search(rf"\b{task_type.value}\b", answer, re.IGNORECASE):
            return task_type, "keyword in answer"
    return None
