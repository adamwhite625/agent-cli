"""
Tests for the WebSearchTool module.
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.tools.web_search import WebSearchTool


@pytest.fixture
def search_tool():
    """Creates a WebSearchTool instance for testing."""
    return WebSearchTool()


class TestWebSearchToolSchema:
    """Tests for tool metadata and schema validation."""

    def test_tool_name(self, search_tool):
        """Verifies the tool name."""
        assert search_tool.name == "web_search"

    def test_schema_has_required_query(self, search_tool):
        """Verifies that query is a required parameter in the schema."""
        schema = search_tool.get_schema()
        params = schema["function"]["parameters"]
        assert "query" in params["properties"]
        assert params["required"] == ["query"]

    def test_schema_has_domain_type_enum(self, search_tool):
        """Verifies that domain_type has the correct enum values."""
        schema = search_tool.get_schema()
        domain_type = schema["function"]["parameters"]["properties"]["domain_type"]
        assert domain_type["enum"] == ["web", "news", "research_paper"]

    def test_schema_structure(self, search_tool):
        """Verifies the overall schema structure."""
        schema = search_tool.get_schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "web_search"
        assert "location" in schema["function"]["parameters"]["properties"]
        assert "language" in schema["function"]["parameters"]["properties"]


class TestWebSearchToolExecution:
    """Tests for tool execution logic."""

    @pytest.mark.asyncio
    async def test_empty_query_returns_error(self, search_tool):
        """Verifies that an empty query returns an error."""
        result = await search_tool.execute(query="")
        assert result.success is False
        assert "No search query" in result.error

    @pytest.mark.asyncio
    async def test_missing_api_key_returns_error(self, search_tool):
        """Verifies that missing API key produces a clear error."""
        with patch("src.tools.web_search.config") as mock_config:
            mock_config.TINYFISH_API_KEY = ""
            result = await search_tool.execute(query="test query")
            assert result.success is False
            assert "TINYFISH_API_KEY" in result.error

    @pytest.mark.asyncio
    async def test_successful_search_formats_results(self, search_tool):
        """Verifies that API results are formatted correctly."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "query": "python async",
            "results": [
                {
                    "position": 1,
                    "title": "Async IO in Python",
                    "url": "https://example.com/async",
                    "snippet": "A guide to async programming in Python.",
                    "site_name": "example.com",
                },
                {
                    "position": 2,
                    "title": "Python Concurrency",
                    "url": "https://example.com/concurrency",
                    "snippet": "Understanding concurrency models.",
                    "site_name": "example.com",
                },
            ],
            "total_results": 2,
        }

        with patch("src.tools.web_search.config") as mock_config:
            mock_config.TINYFISH_API_KEY = "test-key"
            with patch("httpx.AsyncClient") as mock_client_cls:
                mock_client = AsyncMock()
                mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                mock_client.__aexit__ = AsyncMock(return_value=False)
                mock_client.get = AsyncMock(return_value=mock_response)
                mock_client_cls.return_value = mock_client

                result = await search_tool.execute(query="python async")

                assert result.success is True
                assert "Async IO in Python" in result.output
                assert "https://example.com/async" in result.output
                assert "Python Concurrency" in result.output

    @pytest.mark.asyncio
    async def test_no_results_returns_message(self, search_tool):
        """Verifies that empty results return an info message."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "query": "nonexistent topic xyz",
            "results": [],
            "total_results": 0,
        }

        with patch("src.tools.web_search.config") as mock_config:
            mock_config.TINYFISH_API_KEY = "test-key"
            with patch("httpx.AsyncClient") as mock_client_cls:
                mock_client = AsyncMock()
                mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                mock_client.__aexit__ = AsyncMock(return_value=False)
                mock_client.get = AsyncMock(return_value=mock_response)
                mock_client_cls.return_value = mock_client

                result = await search_tool.execute(query="nonexistent topic xyz")

                assert result.success is True
                assert "No results found" in result.output

    @pytest.mark.asyncio
    async def test_api_error_returns_failure(self, search_tool):
        """Verifies that HTTP errors are handled gracefully."""
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.json.return_value = {"message": "Invalid API key"}
        mock_response.text = "Unauthorized"

        with patch("src.tools.web_search.config") as mock_config:
            mock_config.TINYFISH_API_KEY = "bad-key"
            with patch("httpx.AsyncClient") as mock_client_cls:
                mock_client = AsyncMock()
                mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                mock_client.__aexit__ = AsyncMock(return_value=False)
                mock_client.get = AsyncMock(return_value=mock_response)
                mock_client_cls.return_value = mock_client

                result = await search_tool.execute(query="test")

                assert result.success is False
                assert "401" in result.error

    @pytest.mark.asyncio
    async def test_max_results_caps_output(self, search_tool):
        """Verifies that max_results limits the number of formatted results."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "query": "python",
            "results": [
                {
                    "position": i,
                    "title": f"Result {i}",
                    "url": f"https://example.com/{i}",
                    "snippet": f"Snippet {i}",
                    "site_name": "example.com",
                }
                for i in range(1, 11)
            ],
            "total_results": 10,
        }

        with patch("src.tools.web_search.config") as mock_config:
            mock_config.TINYFISH_API_KEY = "test-key"
            with patch("httpx.AsyncClient") as mock_client_cls:
                mock_client = AsyncMock()
                mock_client.__aenter__ = AsyncMock(return_value=mock_client)
                mock_client.__aexit__ = AsyncMock(return_value=False)
                mock_client.get = AsyncMock(return_value=mock_response)
                mock_client_cls.return_value = mock_client

                result = await search_tool.execute(query="python", max_results=3)

                assert result.success is True
                assert "Result 3" in result.output
                assert "Result 4" not in result.output


class TestWebSearchToolFormatting:
    """Tests for result formatting logic."""

    def test_format_news_results(self, search_tool):
        """Verifies that news results include publisher and date."""
        results = [
            {
                "position": 1,
                "title": "Breaking News",
                "url": "https://news.example.com",
                "snippet": "Something happened.",
                "site_name": "News Site",
                "publisher": "Reuters",
                "date": "2026-08-09",
            }
        ]
        output = search_tool._format_results(results)
        assert "Reuters" in output
        assert "2026-08-09" in output

    def test_format_research_results(self, search_tool):
        """Verifies that research results include authors and citations."""
        results = [
            {
                "position": 1,
                "title": "Attention Is All You Need",
                "url": "https://arxiv.org/paper",
                "snippet": "Transformer architecture paper.",
                "site_name": "arxiv.org",
                "authors": ["Vaswani", "Shazeer"],
                "venue": "NeurIPS 2017",
                "cited_by_count": 90000,
            }
        ]
        output = search_tool._format_results(results)
        assert "Vaswani" in output
        assert "NeurIPS 2017" in output
        assert "90000" in output
