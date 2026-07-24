import pytest

from src.tools.terminal import PermissionLevel, TerminalTool


@pytest.mark.asyncio
async def test_classify_command():
    """Verifies that command classification assigns appropriate permission levels."""
    tool = TerminalTool()

    assert tool._classify_command("ls -la") == PermissionLevel.SAFE
    assert tool._classify_command("mkdir test_dir") == PermissionLevel.MODERATE
    assert tool._classify_command("rm -rf old_folder") == PermissionLevel.DANGEROUS
    assert tool._classify_command("shutdown now") == PermissionLevel.BLOCKED


@pytest.mark.asyncio
async def test_execute_safe_command():
    """Verifies execution of a safe read-only terminal command."""
    tool = TerminalTool()
    result = await tool.execute(command="echo 'test output'")

    assert result.success is True
    assert "test output" in result.output


@pytest.mark.asyncio
async def test_execute_blocked_command():
    """Verifies that blocked commands return an error without executing."""
    tool = TerminalTool()
    result = await tool.execute(command="format C:")

    assert result.success is False
    assert "blocked" in result.error.lower()
