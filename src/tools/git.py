"""
Tool for Git version control operations.
"""

import asyncio

from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool, ToolResult


class GitTool(BaseTool):
    """
    Provides Git operations: status, diff, add, commit, push, pull, log.
    Includes an auto_commit action that returns the diff for LLM-generated commit messages.
    """

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "git"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Perform Git version control operations. Supports: status, diff, add, "
            "commit, push, pull, log. Use action='auto_commit' to let the AI "
            "generate a conventional commit message from the current diff."
        )

    def get_schema(self) -> dict:
        """Returns the OpenAI function-calling schema for this tool."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": [
                                "status", "diff", "add", "commit",
                                "push", "pull", "log", "auto_commit",
                            ],
                            "description": "The git operation to perform.",
                        },
                        "files": {
                            "type": "string",
                            "description": (
                                "Space-separated file paths (for 'add' action). "
                                "Use '.' for all files."
                            ),
                        },
                        "message": {
                            "type": "string",
                            "description": "Commit message (for 'commit' action).",
                        },
                        "count": {
                            "type": "integer",
                            "description": "Number of log entries to show (default: 10).",
                            "default": 10,
                        },
                    },
                    "required": ["action"],
                },
            },
        }

    async def _run_git(self, args: str) -> ToolResult:
        """Executes a git command and returns the result."""
        try:
            process = await asyncio.create_subprocess_shell(
                f"git {args}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await process.communicate()
            output = stdout.decode("utf-8", errors="replace")
            error = stderr.decode("utf-8", errors="replace")

            if process.returncode == 0:
                return ToolResult(success=True, output=output or "Done.")
            else:
                return ToolResult(success=False, output=output, error=error)

        except Exception as e:
            app_logger.error(f"Git command failed: {str(e)}")
            return ToolResult(success=False, error=str(e))

    async def execute(self, **kwargs) -> ToolResult:
        """Routes to the appropriate git operation based on action parameter."""
        action = kwargs.get("action", "")

        if action == "status":
            return await self._run_git("status --short")

        elif action == "diff":
            return await self._run_git("diff")

        elif action == "add":
            files = kwargs.get("files", ".")
            return await self._run_git(f"add {files}")

        elif action == "commit":
            message = kwargs.get("message", "")
            if not message:
                return ToolResult(success=False, error="Commit message is required.")
            safe_msg = message.replace('"', '\\"')
            return await self._run_git(f'commit -m "{safe_msg}"')

        elif action == "push":
            return await self._run_git("push")

        elif action == "pull":
            return await self._run_git("pull")

        elif action == "log":
            count = kwargs.get("count", 10)
            return await self._run_git(f"log --oneline -n {count}")

        elif action == "auto_commit":
            return await self._auto_commit()

        else:
            return ToolResult(success=False, error=f"Unknown git action: {action}")

    async def _auto_commit(self) -> ToolResult:
        """Returns the current diff so the LLM can generate a commit message."""
        # Try staged diff first, fall back to unstaged
        diff_result = await self._run_git("diff --staged")
        if not diff_result.success or not diff_result.output.strip():
            diff_result = await self._run_git("diff")
            if not diff_result.output.strip():
                return ToolResult(
                    success=False, error="No changes detected to commit."
                )

        return ToolResult(
            success=True,
            output=(
                f"Here is the current diff:\n\n{diff_result.output}\n\n"
                "Please generate a Conventional Commits message (e.g., "
                "'feat: add user authentication module') and call git with "
                "action='add' then action='commit'."
            ),
        )
