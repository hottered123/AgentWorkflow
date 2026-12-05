import json
import logging
from .base import BaseAgent
from .task_completion import TaskCompletion
from ..tools.definitions import TOOL_DEFINITIONS
from ..tools.project_tools import ProjectTools
from .prompts import get_coding_system_prompt
from ..utils import get_folder_structure
from typing import Any, Dict, List, Optional
from ..config import LLM_MODEL

class CodingAgent(BaseAgent):
    """AI coding agent that executes tasks on a project."""

    def __init__(
        self,
        project_root: str,
        model: str = LLM_MODEL,
        interactive: bool = True,
        allowed_commands: Optional[List[str]] = None,
        venv_dir: Optional[str] = None,
    ):
        """
        Initialize the coding agent.

        Args:
            project_root: Root directory of the project
            model: LLM model to use
            interactive: Ask the user before running commands (False = use allowed_commands)
            allowed_commands: Optional command prefixes (empty = any command allowed)
            venv_dir: Python virtualenv for commands (default: the project's .venv)
        """
        super().__init__(model)
        self.project_root = project_root
        self.project_tools = ProjectTools(project_root, interactive, allowed_commands, venv_dir)
        self.task_completion: Optional[TaskCompletion] = None

    def _get_system_prompt(self) -> str:
        """Get system prompt for coding agent."""
        base_prompt = get_coding_system_prompt(project_root=self.project_root)
        
        completion_instruction = """
IMPORTANT: When you completely finish the task, you MUST call the 'complete_task' tool with a detailed summary:
- State exactly what you did
- List all files you created or modified
- List all commands you executed
- Whether the task was completed successfully
- Any recommendations for next steps

Do NOT finish the task without calling the 'complete_task' tool.
"""
        
        return base_prompt + completion_instruction

    def _initialize_messages(self, task: str) -> None:
        """
        Initialize conversation messages.

        Args:
            task: User task description
        """
        project_structure = get_folder_structure(self.project_root)
        self.messages = [
            {
                "role": "system",
                "content": self._get_system_prompt()
            },
            {
                "role": "user",
                "content": f"""
TASK:
{task}

PROJECT STRUCTURE:
{project_structure}
"""
            }
        ]

    def _handle_complete_task(self, args: Dict[str, Any]) -> str:
        """
        Handle task completion.

        Args:
            args: Task completion arguments

        Returns:
            Confirmation message
        """
        self.task_completion = TaskCompletion(
            summary=args.get("summary", ""),
            files_modified=args.get("files_modified", []),
            commands_executed=args.get("commands_executed", []),
            success=args.get("success", True),
            next_steps=args.get("next_steps")
        )
        
        return "Task completion recorded. Summary will be displayed to user."

    def _execute_tool(self, name: str, args: Dict[str, Any]) -> Any:
        """
        Execute a tool function.

        Args:
            name: Tool name
            args: Tool arguments

        Returns:
            Tool execution result
        """
        if name == "complete_task":
            return self._handle_complete_task(args)
        
        tool_map = {
            "write_file": self.project_tools.write_file,
            "exec_command": self.project_tools.exec_command,
            "read_file": self.project_tools.read_file,
        }

        if name not in tool_map:
            raise ValueError(f"Unknown tool: {name}")

        return tool_map[name](**args)

    def _process_tool_calls(self, tool_calls: List[Any]) -> None:
        """
        Process all tool calls from the assistant.

        Args:
            tool_calls: List of tool calls to execute
        """
        for call in tool_calls:
            
            name = call.function.name
            tool_call_id = call.id

            try:
                args = json.loads(call.function.arguments or "{}")
                result = self._execute_tool(name, args)
            except Exception as e:
                # Report the error to the model so it can recover instead of crashing the run
                result = f"Error executing tool '{name}': {e}"

            self.messages.append({
                "role": "tool",
                "tool_call_id": tool_call_id,
                "content": str(result)
            })

    def _is_task_complete(self, content: str) -> bool:
        """
        Check if task is complete.

        Args:
            content: Message content to check

        Returns:
            True if task is complete, False otherwise
        """
        return content and "DONE" in content

    def run(self, task: str, stream: bool = True) -> str: 
        """
        Run the coding agent with the given task.

        Args:
            task: Task description
            stream: Whether to stream the response

        Returns:
            Final agent response with task completion summary
        """
        try:
            self._initialize_messages(task)
            self.task_completion = None
            self.set_stream_mode(stream)
            max_iterations = 20
            iteration = 0

            while iteration < max_iterations:
                iteration += 1
                
                try:
                    message = self._get_completion(tools=TOOL_DEFINITIONS)
                except Exception as e:
                    return f"Error getting completion: {str(e)}"

                assistant_msg = {
                    "role": "assistant",
                    "content": message.content or "",
                }
                if message.tool_calls:
                    assistant_msg["tool_calls"] = [
                        tc.model_dump() if hasattr(tc, "model_dump") else tc
                        for tc in message.tool_calls
                    ]
                # Kimi is a reasoning model: it expects reasoning_content to be
                # sent back with assistant messages that contain tool calls.
                reasoning = getattr(message, "reasoning_content", None)
                if reasoning:
                    assistant_msg["reasoning_content"] = reasoning
                self.messages.append(assistant_msg)

                if message.tool_calls:
                    self._process_tool_calls(message.tool_calls)
                    
                    if self.task_completion:
                        return str(self.task_completion)
                else:
                    self.messages.append({
                        "role": "user",
                        "content": "Please call the 'complete_task' tool with a summary of everything you did."
                    })

            return "Task reached maximum iterations. No completion summary received."
            
        except Exception as e:
            error_msg = f"Error in coding agent: {str(e)}"
            logging.getLogger(__name__).exception(error_msg)
            return error_msg