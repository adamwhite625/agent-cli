"""
Tests for the GitTool module.
"""

import pytest

from src.tools.git import GitTool


@pytest.fixture
def git_tool():
    """Creates a GitTool instance for testing."""
    return GitTool()


class TestGitTool:
    """Tests for GitTool action routing and schema."""

    def test_tool_name(self, git_tool):
        """Verifies the tool name."""
        assert git_tool.name == "git"

    def test_schema_has_actions(self, git_tool):
        """Verifies that the schema includes all git actions."""
        schema = git_tool.get_schema()
        actions = schema["function"]["parameters"]["properties"]["action"]["enum"]
        expected = [
            "status", "diff", "add", "commit",
            "push", "pull", "log", "auto_commit",
        ]
        assert actions == expected

    @pytest.mark.asyncio
    async def test_commit_requires_message(self, git_tool):
        """Verifies that commit without a message returns an error."""
        result = await git_tool.execute(action="commit", message="")
        assert result.success is False
        assert "required" in result.error.lower()

    @pytest.mark.asyncio
    async def test_unknown_action_returns_error(self, git_tool):
        """Verifies that an unknown action returns an error."""
        result = await git_tool.execute(action="rebase")
        assert result.success is False
        assert "Unknown git action" in result.error

    @pytest.mark.asyncio
    async def test_status_executes(self, git_tool):
        """Verifies that git status runs without crashing."""
        result = await git_tool.execute(action="status")
        # May fail if not in a git repo, but should not raise an exception
        assert isinstance(result.success, bool)

    @pytest.mark.asyncio
    async def test_log_with_count(self, git_tool):
        """Verifies that log action accepts a count parameter."""
        result = await git_tool.execute(action="log", count=5)
        assert isinstance(result.success, bool)
