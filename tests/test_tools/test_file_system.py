import pytest

from src.tools.file_system import FileSystemTool


@pytest.mark.asyncio
async def test_file_write_and_read(tmp_path):
    """Verifies file writing and reading within workspace."""
    tool = FileSystemTool(workspace=tmp_path)
    file_rel = "sample.txt"

    write_result = await tool.execute(
        action="write_file", path=file_rel, content="Hello World"
    )
    assert write_result.success is True

    read_result = await tool.execute(action="read_file", path=file_rel)
    assert read_result.success is True
    assert read_result.output == "Hello World"


@pytest.mark.asyncio
async def test_file_edit(tmp_path):
    """Verifies patch editing of file content."""
    tool = FileSystemTool(workspace=tmp_path)
    file_rel = "code.py"

    await tool.execute(action="write_file", path=file_rel, content="def foo(): pass")
    edit_result = await tool.execute(
        action="edit_file", path=file_rel, old_content="pass", new_content="return 42"
    )

    assert edit_result.success is True
    read_result = await tool.execute(action="read_file", path=file_rel)
    assert read_result.output == "def foo(): return 42"


@pytest.mark.asyncio
async def test_path_traversal_blocked(tmp_path):
    """Verifies that paths resolving outside workspace are rejected."""
    tool = FileSystemTool(workspace=tmp_path)
    result = await tool.execute(action="read_file", path="../outside.txt")

    assert result.success is False
    assert "outside workspace" in result.error.lower()
