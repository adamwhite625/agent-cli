"""
Tool for Docker container and image management.
"""

import asyncio

from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool, ToolResult


class DockerTool(BaseTool):
    """
    Manages Docker containers and images via CLI commands:
    list, logs, build, run, stop, compose up/down.
    """

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "docker"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Manage Docker containers and images. Supports: list_containers, "
            "get_logs, build, run, stop, compose_up, compose_down."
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
                                "list_containers", "get_logs", "build",
                                "run", "stop", "compose_up", "compose_down",
                            ],
                            "description": "The Docker operation to perform.",
                        },
                        "container": {
                            "type": "string",
                            "description": "Container name or ID (for get_logs, stop).",
                        },
                        "image": {
                            "type": "string",
                            "description": "Image name (for build, run).",
                        },
                        "tail": {
                            "type": "integer",
                            "description": "Number of log lines to show (default: 50).",
                            "default": 50,
                        },
                        "tag": {
                            "type": "string",
                            "description": "Image tag (for build action).",
                        },
                    },
                    "required": ["action"],
                },
            },
        }

    async def _run_docker(self, args: str, timeout: int = 120) -> ToolResult:
        """Executes a docker command with timeout and returns the result."""
        try:
            process = await asyncio.create_subprocess_shell(
                f"docker {args}",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                process.communicate(), timeout=timeout
            )
            output = stdout.decode("utf-8", errors="replace")
            error = stderr.decode("utf-8", errors="replace")

            if process.returncode == 0:
                return ToolResult(success=True, output=output or "Done.")
            else:
                return ToolResult(success=False, output=output, error=error)

        except asyncio.TimeoutError:
            app_logger.warning(f"Docker command timed out after {timeout}s: {args}")
            return ToolResult(
                success=False,
                error=f"Docker command timed out after {timeout} seconds.",
            )
        except Exception as e:
            app_logger.error(f"Docker command failed: {str(e)}")
            return ToolResult(success=False, error=str(e))

    async def execute(self, **kwargs) -> ToolResult:
        """Routes to the appropriate Docker operation based on action parameter."""
        action = kwargs.get("action", "")

        if action == "list_containers":
            return await self._run_docker(
                "ps --format \"table {{.Names}}\\t{{.Status}}\\t{{.Ports}}\""
            )

        elif action == "get_logs":
            container = kwargs.get("container", "")
            tail = kwargs.get("tail", 50)
            if not container:
                return ToolResult(success=False, error="Container name is required.")
            return await self._run_docker(f"logs --tail {tail} {container}")

        elif action == "build":
            tag = kwargs.get("tag", "latest")
            image = kwargs.get("image", ".")
            return await self._run_docker(f"build -t {tag} {image}")

        elif action == "run":
            image = kwargs.get("image", "")
            if not image:
                return ToolResult(success=False, error="Image name is required.")
            return await self._run_docker(f"run -d {image}")

        elif action == "stop":
            container = kwargs.get("container", "")
            if not container:
                return ToolResult(success=False, error="Container name is required.")
            return await self._run_docker(f"stop {container}")

        elif action == "compose_up":
            return await self._run_docker("compose up -d")

        elif action == "compose_down":
            return await self._run_docker("compose down")

        else:
            return ToolResult(success=False, error=f"Unknown docker action: {action}")
