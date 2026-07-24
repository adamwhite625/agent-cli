from pathlib import Path

from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool, ToolResult


class FileSystemTool(BaseTool):
    """Tool for sandboxed workspace file operations including read, write, edit, list, and search."""

    def __init__(self, workspace: Path = None):
        """Initializes the tool with a workspace root directory."""
        self.workspace = (workspace or Path.cwd()).resolve()

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "file_system"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Perform sandboxed file operations within the workspace directory. "
            "Actions supported: read_file, write_file, edit_file, list_directory, search_files."
        )

    def get_schema(self) -> dict:
        """Generates OpenAI function calling schema for file system operations."""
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
                                "read_file",
                                "write_file",
                                "edit_file",
                                "list_directory",
                                "search_files",
                            ],
                            "description": "The file operation to perform.",
                        },
                        "path": {
                            "type": "string",
                            "description": "Target relative file or directory path.",
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write when action is write_file.",
                        },
                        "old_content": {
                            "type": "string",
                            "description": "Existing content block to replace when action is edit_file.",
                        },
                        "new_content": {
                            "type": "string",
                            "description": "Replacement content block when action is edit_file.",
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Glob search pattern when action is search_files.",
                        },
                    },
                    "required": ["action"],
                },
            },
        }

    def _validate_path(self, path_str: str) -> Path:
        """Ensures target path stays strictly inside the workspace boundary."""
        target = (self.workspace / (path_str or ".")).resolve()
        if not str(target).startswith(str(self.workspace)):
            raise ValueError(
                f"Access denied: path '{path_str}' resolves outside workspace boundary."
            )
        return target

    async def execute(self, **kwargs) -> ToolResult:
        """Routes execution to the specified file action."""
        action = kwargs.get("action", "")

        try:
            if action == "read_file":
                return await self._read_file(kwargs.get("path", ""))
            elif action == "write_file":
                return await self._write_file(
                    kwargs.get("path", ""), kwargs.get("content", "")
                )
            elif action == "edit_file":
                return await self._edit_file(
                    kwargs.get("path", ""),
                    kwargs.get("old_content", ""),
                    kwargs.get("new_content", ""),
                )
            elif action == "list_directory":
                return await self._list_directory(kwargs.get("path", "."))
            elif action == "search_files":
                return await self._search_files(
                    kwargs.get("pattern", "*"), kwargs.get("path", ".")
                )
            else:
                return ToolResult(
                    success=False, error=f"Unsupported action: '{action}'"
                )

        except ValueError as e:
            return ToolResult(success=False, error=str(e))
        except Exception as e:
            app_logger.error(f"FileSystemTool failure on action '{action}': {str(e)}")
            return ToolResult(success=False, error=f"File operation failed: {str(e)}")

    async def _read_file(self, path: str) -> ToolResult:
        """Reads contents of a text file."""
        target = self._validate_path(path)
        if not target.exists() or not target.is_file():
            return ToolResult(success=False, error=f"File not found: {path}")

        content = target.read_text(encoding="utf-8", errors="replace")
        return ToolResult(success=True, output=content)

    async def _write_file(self, path: str, content: str) -> ToolResult:
        """Writes content to a file, creating parent directories if needed."""
        target = self._validate_path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolResult(success=True, output=f"Successfully written to {path}")

    async def _edit_file(
        self, path: str, old_content: str, new_content: str
    ) -> ToolResult:
        """Replaces a specific substring in an existing file."""
        target = self._validate_path(path)
        if not target.exists() or not target.is_file():
            return ToolResult(success=False, error=f"File not found: {path}")

        original = target.read_text(encoding="utf-8", errors="replace")
        if old_content not in original:
            return ToolResult(
                success=False, error="Target content not found in file for editing."
            )

        modified = original.replace(old_content, new_content, 1)
        target.write_text(modified, encoding="utf-8")
        return ToolResult(success=True, output=f"Successfully updated {path}")

    async def _list_directory(self, path: str) -> ToolResult:
        """Lists files and folders within a target directory."""
        target = self._validate_path(path)
        if not target.exists() or not target.is_dir():
            return ToolResult(success=False, error=f"Directory not found: {path}")

        items = []
        for entry in sorted(target.iterdir()):
            item_type = "[DIR]" if entry.is_dir() else "[FILE]"
            relative_path = entry.relative_to(self.workspace)
            items.append(f"{item_type} {relative_path}")

        output = "\n".join(items) if items else "Directory is empty."
        return ToolResult(success=True, output=output)

    async def _search_files(self, pattern: str, path: str) -> ToolResult:
        """Searches for files matching a glob pattern relative to the workspace."""
        target = self._validate_path(path)
        if not target.exists():
            return ToolResult(success=False, error=f"Search path not found: {path}")

        matches = list(target.rglob(pattern)) if target.is_dir() else []
        results = [str(m.relative_to(self.workspace)) for m in matches[:50]]

        output = "\n".join(results) if results else "No matching files found."
        return ToolResult(success=True, output=output)
