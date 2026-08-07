"""
Orchestrates the full indexing and search pipeline.
"""

from pathlib import Path

from src.infrastructure.logger import app_logger
from src.rag.indexer import CodebaseIndexer
from src.rag.vector_store import VectorStore


class SearchOrchestrator:
    """
    Coordinates the indexer and vector store to provide
    a high-level interface for indexing and searching.
    """

    def __init__(self, workspace: Path = None):
        """Initializes indexer and vector store for the given workspace."""
        self.workspace = workspace or Path.cwd()
        self.indexer = CodebaseIndexer(self.workspace)
        self.vector_store = VectorStore()

    def index_workspace(self) -> int:
        """
        Scans the workspace, chunks source files, and stores embeddings.
        Returns the total number of chunks indexed.
        """
        chunks = list(self.indexer.scan())
        if chunks:
            self.vector_store.add_chunks(chunks)
        app_logger.info(f"Workspace indexed: {len(chunks)} chunks.")
        return len(chunks)

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Performs semantic search against the indexed codebase.

        Args:
            query: Natural language query about the code.
            top_k: Number of results to return.

        Returns:
            List of matching code chunk dicts.
        """
        return self.vector_store.search(query, top_k=top_k)

    def clear_index(self) -> None:
        """Removes all indexed data from the vector store."""
        self.vector_store.clear()
        app_logger.info("Search index cleared.")
