"""
Tool for semantic code search across the indexed codebase.
"""

from src.infrastructure.logger import app_logger
from src.rag.vector_store import VectorStore
from src.tools.base import BaseTool, ToolResult


class CodeSearchTool(BaseTool):
    """
    Searches the indexed codebase using semantic similarity.
    The agent calls this when users ask about code structure or function locations.
    """

    def __init__(self, vector_store: VectorStore):
        """Initializes with a VectorStore instance for querying embeddings."""
        self.vector_store = vector_store

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "code_search"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Search the project's source code using natural language. "
            "Returns the most relevant code snippets with file paths and line numbers. "
            "Use this when the user asks about code structure, function locations, "
            "or bug sources."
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
                        "query": {
                            "type": "string",
                            "description": "Natural language search query about the codebase.",
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of results to return (default: 5).",
                            "default": 5,
                        },
                    },
                    "required": ["query"],
                },
            },
        }

    async def execute(self, **kwargs) -> ToolResult:
        """Performs semantic search and formats results for the LLM."""
        query = kwargs.get("query", "")
        top_k = kwargs.get("top_k", 5)

        if not query:
            return ToolResult(success=False, error="No search query provided.")

        try:
            results = self.vector_store.search(query, top_k=top_k)

            if not results:
                return ToolResult(success=True, output="No matching code found.")

            # Format results for the LLM to read
            formatted = []
            for i, match in enumerate(results, 1):
                relevance = 1 - match["distance"]
                formatted.append(
                    f"--- Result {i} ---\n"
                    f"File: {match['file_path']} "
                    f"(lines {match['line_start']}-{match['line_end']})\n"
                    f"Relevance: {relevance:.2%}\n"
                    f"```\n{match['content']}\n```"
                )

            return ToolResult(success=True, output="\n\n".join(formatted))

        except Exception as e:
            app_logger.error(f"Code search failed: {str(e)}")
            return ToolResult(success=False, error=f"Search failed: {str(e)}")
