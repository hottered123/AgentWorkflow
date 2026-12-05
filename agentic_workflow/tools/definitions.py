TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file. Creates files and folders if they do not exist",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read content from a file. Only allowed inside the project root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string"}
                },
                "required": ["path"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "exec_command",
            "description": (
                "Run a shell command in the project folder and get back its stdout, stderr and returncode. "
                "Use it to run, test and inspect the application (python app.py, pytest, npm test, ...). "
                "Commands run inside the project's Python virtual environment, so 'pip install X' installs "
                "into that venv, never into the system Python. Do not use this tool to write files - use write_file."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "The shell command to run"},
                    "input": {
                        "type": "string",
                        "description": "Optional text sent to the program's stdin, e.g. '2\\n3\\n' to answer two input() prompts"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Optional timeout in seconds (default 300, max 1800). Use a short timeout for servers or programs that never exit."
                    }
                },
                "required": ["command"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "complete_task",
            "description": "Call this function when the task is completely finished. Provide a detailed summary of all actions taken.",
            "parameters": {
                "type": "object",
                "properties": {
                    "summary": {
                        "type": "string",
                        "description": "Detailed summary of all completed actions, changes made, files created/modified, and any important notes"
                    },
                    "files_modified": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of all files that were created or modified"
                    },
                    "commands_executed": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "List of all commands that were executed"
                    },
                    "success": {
                        "type": "boolean",
                        "description": "Whether the task was completed successfully"
                    },
                    "next_steps": {
                        "type": "string",
                        "description": "Optional suggestions for next steps or follow-up actions"
                    }
                },
                "required": ["summary", "files_modified", "success"]
            }
        }
    }
]