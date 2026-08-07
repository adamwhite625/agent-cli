"""
Tests for the DockerTool module.
"""

import pytest

from src.tools.docker import DockerTool


@pytest.fixture
def docker_tool():
    """Creates a DockerTool instance for testing."""
    return DockerTool()


class TestDockerTool:
    """Tests for DockerTool action routing and schema."""

    def test_tool_name(self, docker_tool):
        """Verifies the tool name."""
        assert docker_tool.name == "docker"

    def test_schema_has_actions(self, docker_tool):
        """Verifies that the schema includes all docker actions."""
        schema = docker_tool.get_schema()
        actions = schema["function"]["parameters"]["properties"]["action"]["enum"]
        expected = [
            "list_containers", "get_logs", "build",
            "run", "stop", "compose_up", "compose_down",
        ]
        assert actions == expected

    @pytest.mark.asyncio
    async def test_get_logs_requires_container(self, docker_tool):
        """Verifies that get_logs without a container returns an error."""
        result = await docker_tool.execute(action="get_logs")
        assert result.success is False
        assert "Container name is required" in result.error

    @pytest.mark.asyncio
    async def test_run_requires_image(self, docker_tool):
        """Verifies that run without an image returns an error."""
        result = await docker_tool.execute(action="run")
        assert result.success is False
        assert "Image name is required" in result.error

    @pytest.mark.asyncio
    async def test_stop_requires_container(self, docker_tool):
        """Verifies that stop without a container returns an error."""
        result = await docker_tool.execute(action="stop")
        assert result.success is False
        assert "Container name is required" in result.error

    @pytest.mark.asyncio
    async def test_unknown_action_returns_error(self, docker_tool):
        """Verifies that an unknown action returns an error."""
        result = await docker_tool.execute(action="prune")
        assert result.success is False
        assert "Unknown docker action" in result.error

    def test_schema_structure(self, docker_tool):
        """Verifies the overall schema structure."""
        schema = docker_tool.get_schema()
        assert schema["type"] == "function"
        assert schema["function"]["name"] == "docker"
        assert "action" in schema["function"]["parameters"]["properties"]
        assert "container" in schema["function"]["parameters"]["properties"]
