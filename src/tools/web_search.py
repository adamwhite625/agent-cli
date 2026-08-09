"""
Tool for searching the web using the TinyFish Search API.
"""

import httpx

from src.infrastructure.config import config
from src.infrastructure.logger import app_logger
from src.tools.base import BaseTool, ToolResult

TINYFISH_SEARCH_URL = "https://api.search.tinyfish.ai"


class WebSearchTool(BaseTool):
    """
    Searches the web via TinyFish Search API.
    Returns structured results with titles, snippets, and URLs
    optimized for LLM consumption.
    """

    @property
    def name(self) -> str:
        """Returns tool name."""
        return "web_search"

    @property
    def description(self) -> str:
        """Returns tool description."""
        return (
            "Search the web for real-time information using TinyFish. "
            "Use this when the user asks about current events, recent news, "
            "documentation, or topics beyond your training data. "
            "Supports web, news, and research paper searches."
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
                            "description": "The search query string.",
                        },
                        "domain_type": {
                            "type": "string",
                            "enum": ["web", "news", "research_paper"],
                            "description": (
                                "Type of search: 'web' for general, 'news' for "
                                "recent articles, 'research_paper' for academic papers. "
                                "Default: 'web'."
                            ),
                        },
                        "location": {
                            "type": "string",
                            "description": (
                                "Country code for geo-targeted results "
                                "(e.g. 'US', 'VN', 'GB'). Default: 'US'."
                            ),
                        },
                        "language": {
                            "type": "string",
                            "description": (
                                "Language code for results "
                                "(e.g. 'en', 'vi', 'fr'). Default: 'en'."
                            ),
                        },
                        "max_results": {
                            "type": "integer",
                            "description": "Number of results to return (1-10, default: 5).",
                            "default": 5,
                        },
                    },
                    "required": ["query"],
                },
            },
        }

    async def execute(self, **kwargs) -> ToolResult:
        """Calls TinyFish Search API and formats results for the LLM."""
        query = kwargs.get("query", "")
        if not query:
            return ToolResult(success=False, error="No search query provided.")

        api_key = config.TINYFISH_API_KEY
        if not api_key:
            return ToolResult(
                success=False,
                error="TINYFISH_API_KEY is not configured. Add it to your .env file.",
            )

        # Build query parameters
        params = {"query": query}
        domain_type = kwargs.get("domain_type")
        if domain_type:
            params["domain_type"] = domain_type
        location = kwargs.get("location")
        if location:
            params["location"] = location
        language = kwargs.get("language")
        if language:
            params["language"] = language

        max_results = min(kwargs.get("max_results", 5), 10)

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                response = await client.get(
                    TINYFISH_SEARCH_URL,
                    params=params,
                    headers={"X-API-Key": api_key},
                )

            if response.status_code != 200:
                error_msg = f"TinyFish API error (HTTP {response.status_code})"
                try:
                    error_body = response.json()
                    if "message" in error_body:
                        error_msg += f": {error_body['message']}"
                except Exception:
                    error_msg += f": {response.text[:200]}"
                app_logger.warning(error_msg)
                return ToolResult(success=False, error=error_msg)

            data = response.json()
            results = data.get("results", [])[:max_results]

            if not results:
                return ToolResult(
                    success=True, output=f"No results found for: {query}"
                )

            return ToolResult(success=True, output=self._format_results(results))

        except httpx.TimeoutException:
            app_logger.warning(f"TinyFish search timed out for query: {query}")
            return ToolResult(success=False, error="Search request timed out.")
        except Exception as e:
            app_logger.error(f"Web search failed: {str(e)}")
            return ToolResult(success=False, error=f"Search failed: {str(e)}")

    def _format_results(self, results: list) -> str:
        """Formats API results into clean text for the LLM to read."""
        formatted = []
        for item in results:
            position = item.get("position", "")
            title = item.get("title", "No title")
            url = item.get("url", "")
            snippet = item.get("snippet", "No description")
            site_name = item.get("site_name", "")

            entry = f"[{position}] {title}\n    URL: {url}\n    Source: {site_name}\n    {snippet}"

            # Include extra fields for news results
            publisher = item.get("publisher")
            date = item.get("date")
            if publisher or date:
                entry += f"\n    Published: {publisher or 'N/A'} ({date or 'N/A'})"

            # Include extra fields for research paper results
            authors = item.get("authors")
            venue = item.get("venue")
            cited_by = item.get("cited_by_count")
            if authors:
                entry += f"\n    Authors: {', '.join(authors)}"
            if venue:
                entry += f"\n    Venue: {venue}"
            if cited_by is not None:
                entry += f"\n    Citations: {cited_by}"

            formatted.append(entry)

        return "\n\n".join(formatted)
