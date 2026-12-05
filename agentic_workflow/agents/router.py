from typing import Optional

from .classifier import TaskClassifier, TaskType
from .coding import CodingAgent
from .conversational import ConversationalAgent
from .prompts import get_task_instructions


class AgentRouter:
    """Routes user input to the right agent. The model decides the type of request - no keywords."""

    def __init__(self, project_root: Optional[str] = None):
        """
        Args:
            project_root: Optional project folder for the coding agent
        """
        self.classifier = TaskClassifier()
        self.conversational_agent = ConversationalAgent()
        self.coding_agent = CodingAgent(project_root) if project_root else None

    def route(self, user_input: str) -> str:
        """
        Classify the request and hand it to the right agent.

        chat               -> ConversationalAgent
        question/bug/feature -> CodingAgent with instructions for that type
        """
        task_type, _reason = self.classifier.classify(user_input, source="cli")
        print(f"[{_LABELS[task_type]}]\n", flush=True)

        if task_type is TaskType.CHAT:
            return self.conversational_agent.run(user_input)

        if not self.coding_agent:
            if task_type is TaskType.QUESTION:
                # no project to look at - answer from general knowledge
                return self.conversational_agent.run(user_input)
            return "Coding agent nije konfigurisan. Pokreni ponovo i unesi putanju do projekta."

        task = f"{user_input}\n\n{get_task_instructions(task_type)}"
        return self.coding_agent.run(task)


_LABELS = {
    TaskType.CHAT: "💬 ćaskanje",
    TaskType.QUESTION: "❓ pitanje o projektu",
    TaskType.BUG: "🐛 bug",
    TaskType.FEATURE: "✨ feature",
}
