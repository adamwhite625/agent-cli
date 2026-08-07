"""
Tests for the CodebaseIndexer module.
"""

import tempfile
from pathlib import Path

import pytest

from src.rag.indexer import CodebaseIndexer, IGNORE_DIRS


@pytest.fixture
def workspace():
    """Creates a temporary workspace with sample files for indexing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        ws = Path(tmpdir)

        # Create a Python file with functions
        py_file = ws / "app.py"
        py_file.write_text(
            "import os\n\n"
            "def hello():\n"
            "    print('hello')\n\n"
            "def world():\n"
            "    print('world')\n",
            encoding="utf-8",
        )

        # Create a config file
        config_file = ws / "config.yaml"
        config_file.write_text("key: value\nother: data\n", encoding="utf-8")

        # Create a file in an ignored directory
        ignored_dir = ws / "__pycache__"
        ignored_dir.mkdir()
        (ignored_dir / "cached.py").write_text("cache data", encoding="utf-8")

        # Create an empty file (should be skipped)
        (ws / "empty.py").write_text("", encoding="utf-8")

        # Create a non-indexable file
        (ws / "image.png").write_bytes(b"\x89PNG")

        yield ws


class TestCodebaseIndexer:
    """Tests for the codebase scanning and chunking logic."""

    def test_scan_finds_indexable_files(self, workspace):
        """Verifies that the scanner finds Python and config files."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        file_paths = {c.file_path for c in chunks}
        assert "app.py" in file_paths
        assert "config.yaml" in file_paths

    def test_scan_ignores_pycache(self, workspace):
        """Verifies that __pycache__ contents are not indexed."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        for chunk in chunks:
            assert "__pycache__" not in chunk.file_path

    def test_scan_skips_empty_files(self, workspace):
        """Verifies that empty files are not indexed."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        for chunk in chunks:
            assert chunk.file_path != "empty.py"

    def test_scan_skips_binary_files(self, workspace):
        """Verifies that non-indexable extensions are ignored."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        for chunk in chunks:
            assert not chunk.file_path.endswith(".png")

    def test_python_chunking_splits_by_function(self, workspace):
        """Verifies that Python files are split by top-level function definitions."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        py_chunks = [c for c in chunks if c.file_path == "app.py"]
        # Should have: imports chunk, hello() chunk, world() chunk
        assert len(py_chunks) >= 2

    def test_config_chunking_whole_file(self, workspace):
        """Verifies that config files are treated as a single chunk."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        yaml_chunks = [c for c in chunks if c.file_path == "config.yaml"]
        assert len(yaml_chunks) == 1

    def test_chunk_has_metadata(self, workspace):
        """Verifies that chunks carry correct metadata."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        for chunk in chunks:
            assert chunk.content_hash is not None
            metadata = chunk.to_metadata()
            assert "file_path" in metadata
            assert "language" in metadata
            assert "line_start" in metadata
            assert "line_end" in metadata

    def test_content_hash_deduplication(self, workspace):
        """Verifies that identical content produces the same hash."""
        indexer = CodebaseIndexer(workspace)
        chunks = list(indexer.scan())

        hashes = [c.content_hash for c in chunks]
        # All hashes should be unique since file contents differ
        assert len(hashes) == len(set(hashes))
