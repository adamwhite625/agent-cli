"""
Tests for the CodeSearchTool output formatting.
"""

import pytest

from src.tools.base import ToolResult
from src.tools.code_search import CodeSearchTool


class MockVectorStore:
    """Fake VectorStore returning predetermined search results."""

    def __init__(self, results=None):
        self._results = results or []

    def search(self, query, top_k=5):
        """Returns the pre-configured results."""
        return self._results[:top_k]


@pytest.fixture
def empty_store():
    """Creates a CodeSearchTool with no indexed data."""
    return CodeSearchTool(MockVectorStore())


@pytest.fixture
def populated_store():
    """Creates a CodeSearchTool with sample search results."""
    results = [
        {
            "content": "def connect():\n    db = sqlite3.connect('db.sqlite')",
            "file_path": "src/db.py",
            "line_start": 10,
            "line_end": 12,
            "distance": 0.15,
        },
        {
            "content": "class Database:\n    pass",
            "file_path": "src/models.py",
            "line_start": 1,
            "line_end": 2,
            "distance": 0.35,
        },
    ]
    return CodeSearchTool(MockVectorStore(results))


class TestCodeSearchTool:
    """Tests for CodeSearchTool execution and formatting."""

    @pytest.mark.asyncio
    async def test_empty_query_returns_error(self, empty_store):
        """Verifies that an empty query returns an error."""
        result = await empty_store.execute(query="")
        assert result.success is False
        assert "No search query" in result.error

    @pytest.mark.asyncio
    async def test_no_results_returns_message(self, empty_store):
        """Verifies that no matching results returns an info message."""
        result = await empty_store.execute(query="nonexistent function")
        assert result.success is True
        assert "No matching code found" in result.output

    @pytest.mark.asyncio
    async def test_results_formatted_correctly(self, populated_store):
        """Verifies that search results include file paths and relevance scores."""
        result = await populated_store.execute(query="database connection")
        assert result.success is True
        assert "src/db.py" in result.output
        assert "Result 1" in result.output
        assert "Result 2" in result.output

    @pytest.mark.asyncio
    async def test_top_k_limits_results(self, populated_store):
        """Verifies that top_k parameter controls result count."""
        result = await populated_store.execute(query="database", top_k=1)
        assert result.success is True
        assert "Result 1" in result.output
        assert "Result 2" not in result.output

    def test_schema_is_valid(self, empty_store):
        """Verifies that the tool schema has required fields."""
        schema = empty_store.get_schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "code_search"
        assert "query" in schema["function"]["parameters"]["properties"]
