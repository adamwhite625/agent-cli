import asyncio
from enum import Enum

from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool, ToolResult


class PermissionLevel(str, Enum):
    """Defines risk levels for terminal command execution."""

    SAFE = "safe"
    MODERATE = "moderate"
    DANGEROUS = "dangerous"
    BLOCKED = "blocked"


PERMISSION_MAP = {
    "blocked": ["shutdown", "reboot", "format", "mkfs", "rm -rf /", "del /f /s /q c:"],
    "dangerous": [
        "rm",
        "rmdir",
        "git reset --hard",
        "git clean",
        "drop table",
        "truncate",
    ],
    "moderate": [
        "mkdir",
        "touch",
        "mv",
        "cp",
        "pip install",
        "npm install",
        "git push",
        "git commit",
    ],
}

MAX_OUTPUT_LENGTH = 10000
DEFAULT_TIMEOUT = 60


class TerminalTool(BaseTool):
    """Tool for executing shell commands with safety checks and timeout bounds."""

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "terminal"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Execute a shell command on the host operating system. "
            "Use this for running scripts, installing packages, or checking system status. "
            "Dangerous or modification commands require safety confirmation."
        )

    def get_schema(self) -> dict:
        """Generates OpenAI function calling schema for the terminal tool."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The shell command to execute.",
                        }
                    },
                    "required": ["command"],
                },
            },
        }

    def _classify_command(self, command: str) -> PermissionLevel:
        """Classifies a command string into a PermissionLevel based on keywords."""
        cmd_lower = command.lower().strip()

        for blocked_prefix in PERMISSION_MAP["blocked"]:
            if cmd_lower.startswith(blocked_prefix):
                return PermissionLevel.BLOCKED

        for dangerous_prefix in PERMISSION_MAP["dangerous"]:
            if cmd_lower.startswith(dangerous_prefix):
                return PermissionLevel.DANGEROUS

        for moderate_prefix in PERMISSION_MAP["moderate"]:
            if cmd_lower.startswith(moderate_prefix):
                return PermissionLevel.MODERATE

        return PermissionLevel.SAFE

    def _truncate_output(self, output: str) -> str:
        """Truncates long output by preserving the start and end of the string."""
        if len(output) <= MAX_OUTPUT_LENGTH:
            return output

        half = MAX_OUTPUT_LENGTH // 2
        return output[:half] + "\n\n[... truncated ...]\n\n" + output[-half:]

    async def _request_confirmation(self, command: str, level: PermissionLevel) -> bool:
        """Prompts user to confirm execution of moderate or dangerous commands."""
        print(f"\nCommand confirmation required [{level.value.upper()}]: {command}")
        loop = asyncio.get_running_loop()
        response = await loop.run_in_executor(None, input, "Execute command? (y/N): ")
        return response.strip().lower() == "y"

    async def execute(self, **kwargs) -> ToolResult:
        """Executes the given shell command after safety validation."""
        command = kwargs.get("command", "")
        if not command:
            return ToolResult(success=False, error="No command provided.")

        level = self._classify_command(command)
        app_logger.info(f"Classified command '{command}' as {level.value}")

        if level == PermissionLevel.BLOCKED:
            return ToolResult(
                success=False,
                error=f"Command '{command}' is blocked for security reasons.",
            )

        if level in (PermissionLevel.MODERATE, PermissionLevel.DANGEROUS):
            confirmed = await self._request_confirmation(command, level)
            if not confirmed:
                return ToolResult(success=False, error="Execution canceled by user.")

        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=DEFAULT_TIMEOUT
            )

            output = stdout.decode("utf-8", errors="replace")
            error_output = stderr.decode("utf-8", errors="replace")

            combined = output + ("\n" + error_output if error_output else "")
            combined = self._truncate_output(combined)

            if process.returncode == 0:
                return ToolResult(success=True, output=combined)
            else:
                return ToolResult(
                    success=False,
                    output=combined,
                    error=f"Command failed with exit code {process.returncode}",
                )

        except asyncio.TimeoutError:
            app_logger.warning(
                f"Command timed out after {DEFAULT_TIMEOUT} seconds: {command}"
            )
            return ToolResult(
                success=False,
                error=f"Command execution timed out after {DEFAULT_TIMEOUT} seconds.",
            )
        except Exception as e:
            app_logger.error(f"Error executing command '{command}': {str(e)}")
            return ToolResult(success=False, error=f"Execution error: {str(e)}")
