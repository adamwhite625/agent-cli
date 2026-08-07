"""
Scans a project directory, reads source files, and splits them into
chunks suitable for embedding and vector storage.
"""

import hashlib
import os
from pathlib import Path
from typing import Generator

from src.infrastructure.logger import app_logger

# Directories and patterns to always skip during indexing
IGNORE_DIRS = {
    "node_modules", "venv", ".venv", ".git", "__pycache__",
    "dist", "build", ".tox", ".pytest_cache", ".mypy_cache",
    ".voice-cli-agent", "eggs", ".ruff_cache",
}

# File extensions to index
INDEXABLE_EXTENSIONS = {
    ".py", ".ts", ".js", ".jsx", ".tsx", ".java", ".go", ".rs",
    ".md", ".txt", ".rst", ".yaml", ".yml", ".json", ".toml",
    ".html", ".css", ".sql", ".sh", ".bash", ".dockerfile",
}


class CodeChunk:
    """Represents a single indexed unit of source code or documentation."""

    def __init__(
        self,
        content: str,
        file_path: str,
        language: str,
        line_start: int,
        line_end: int,
    ):
        self.content = content
        self.file_path = file_path
        self.language = language
        self.line_start = line_start
        self.line_end = line_end
        self.content_hash = hashlib.md5(content.encode()).hexdigest()

    def to_metadata(self) -> dict:
        """Returns metadata dict for storage alongside the embedding vector."""
        return {
            "file_path": self.file_path,
            "language": self.language,
            "line_start": self.line_start,
            "line_end": self.line_end,
            "content_hash": self.content_hash,
        }


class CodebaseIndexer:
    """
    Walks a project directory tree, reads source files, and yields
    CodeChunks using file-type-aware chunking strategies.
    """

    def __init__(self, workspace: Path = None):
        """Initializes with a workspace root directory."""
        self.workspace = workspace or Path.cwd()

    def _should_ignore(self, path: Path) -> bool:
        """Checks if a path should be skipped based on ignore rules."""
        parts = path.parts
        for part in parts:
            if part in IGNORE_DIRS or part.startswith("."):
                return True
        return False

    def _get_language(self, path: Path) -> str:
        """Maps file extension to language name."""
        ext_map = {
            ".py": "python", ".ts": "typescript", ".js": "javascript",
            ".jsx": "javascript", ".tsx": "typescript",
            ".java": "java", ".go": "go", ".rs": "rust",
            ".md": "markdown", ".txt": "text", ".rst": "restructuredtext",
            ".yaml": "yaml", ".yml": "yaml", ".json": "json", ".toml": "toml",
            ".html": "html", ".css": "css", ".sql": "sql",
            ".sh": "shell", ".bash": "shell",
        }
        return ext_map.get(path.suffix, "unknown")

    def _chunk_by_functions(
        self, content: str, file_path: str, language: str
    ) -> list[CodeChunk]:
        """
        Splits Python source code by top-level function and class definitions.
        Each def/class block becomes one chunk.
        """
        lines = content.split("\n")
        chunks = []
        current_chunk_lines = []
        current_start = 1

        for i, line in enumerate(lines, start=1):
            # Detect top-level function or class boundary
            is_boundary = (
                line.startswith("def ")
                or line.startswith("class ")
                or line.startswith("async def ")
            )
            if is_boundary and current_chunk_lines:
                chunk_content = "\n".join(current_chunk_lines)
                if chunk_content.strip():
                    chunks.append(
                        CodeChunk(
                            content=chunk_content,
                            file_path=file_path,
                            language=language,
                            line_start=current_start,
                            line_end=i - 1,
                        )
                    )
                current_chunk_lines = [line]
                current_start = i
            else:
                current_chunk_lines.append(line)

        # Save the last chunk
        if current_chunk_lines:
            chunk_content = "\n".join(current_chunk_lines)
            if chunk_content.strip():
                chunks.append(
                    CodeChunk(
                        content=chunk_content,
                        file_path=file_path,
                        language=language,
                        line_start=current_start,
                        line_end=len(lines),
                    )
                )

        return chunks

    def _chunk_whole_file(
        self, content: str, file_path: str, language: str
    ) -> list[CodeChunk]:
        """Treats the entire file as a single chunk (for config or small files)."""
        line_count = content.count("\n") + 1
        return [
            CodeChunk(
                content=content,
                file_path=file_path,
                language=language,
                line_start=1,
                line_end=line_count,
            )
        ]

    def scan(self) -> Generator[CodeChunk, None, None]:
        """
        Walks the workspace directory tree and yields CodeChunks.
        Respects ignore rules and applies appropriate chunking per file type.
        """
        indexed_count = 0

        for root, dirs, files in os.walk(self.workspace):
            root_path = Path(root)
            rel_root = root_path.relative_to(self.workspace)

            if self._should_ignore(rel_root):
                dirs.clear()
                continue

            # Filter out ignored subdirectories in-place
            dirs[:] = [
                d for d in dirs
                if d not in IGNORE_DIRS and not d.startswith(".")
            ]

            for filename in files:
                file_path = root_path / filename
                if file_path.suffix not in INDEXABLE_EXTENSIONS:
                    continue

                try:
                    content = file_path.read_text(encoding="utf-8", errors="ignore")
                    if not content.strip():
                        continue

                    rel_path = str(file_path.relative_to(self.workspace))
                    language = self._get_language(file_path)

                    # Choose chunking strategy based on file type
                    if language == "python":
                        chunks = self._chunk_by_functions(content, rel_path, language)
                    else:
                        chunks = self._chunk_whole_file(content, rel_path, language)

                    for chunk in chunks:
                        yield chunk
                        indexed_count += 1

                except Exception as e:
                    app_logger.warning(f"Failed to index {file_path}: {e}")

        app_logger.info(f"Indexing complete: {indexed_count} chunks generated.")
