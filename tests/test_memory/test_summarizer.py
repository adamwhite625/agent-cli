"""
Tests for the ContextSummarizer module.
"""

import pytest

from src.memory.summarizer import (
    KEEP_RECENT_COUNT,
    SUMMARIZE_THRESHOLD,
    ContextSummarizer,
)


class MockLLMProvider:
    """Fake LLM provider that returns a fixed summary for testing."""

    async def chat_stream(self, messages):
        """Yields a fixed summary string."""
        yield "Summary: user asked about Python, agent explained lists and dicts."


@pytest.fixture
def summarizer():
    """Creates a ContextSummarizer with a mock LLM provider."""
    return ContextSummarizer(MockLLMProvider())


class TestContextSummarizer:
    """Tests for context summarization logic."""

    @pytest.mark.asyncio
    async def test_should_not_summarize_short_history(self, summarizer):
        """Verifies that short histories do not trigger summarization."""
        messages = [{"role": "user", "content": f"msg {i}"} for i in range(10)]
        assert await summarizer.should_summarize(messages) is False

    @pytest.mark.asyncio
    async def test_should_summarize_long_history(self, summarizer):
        """Verifies that long histories trigger summarization."""
        messages = [
            {"role": "user", "content": f"msg {i}"}
            for i in range(SUMMARIZE_THRESHOLD + 1)
        ]
        assert await summarizer.should_summarize(messages) is True

    @pytest.mark.asyncio
    async def test_summarize_preserves_recent_messages(self, summarizer):
        """Verifies that recent messages are kept intact after summarization."""
        total = SUMMARIZE_THRESHOLD + 20
        messages = [
            {"role": "user", "content": f"message {i}"} for i in range(total)
        ]

        result = await summarizer.summarize(messages)

        # Should have: 1 summary message + KEEP_RECENT_COUNT recent messages
        assert len(result) == 1 + KEEP_RECENT_COUNT

        # First message should be the summary
        assert "[Previous conversation summary]" in result[0]["content"]

        # Last messages should be preserved from original
        expected_last = messages[-KEEP_RECENT_COUNT:]
        actual_recent = result[1:]
        for expected, actual in zip(expected_last, actual_recent):
            assert expected["content"] == actual["content"]

    @pytest.mark.asyncio
    async def test_summarize_noop_for_short_history(self, summarizer):
        """Verifies that short histories pass through unchanged."""
        messages = [{"role": "user", "content": f"msg {i}"} for i in range(5)]
        result = await summarizer.summarize(messages)
        assert result == messages
