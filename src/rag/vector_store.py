"""
ChromaDB wrapper for storing and querying code embeddings.
"""

from pathlib import Path

import chromadb

from src.infrastructure.logger import app_logger
from src.rag.embedder import Embedder
from src.rag.indexer import CodeChunk

COLLECTION_NAME = "codebase"
VECTOR_DB_PATH = Path(".voice-cli-agent") / "vector_db"


class VectorStore:
    """
    Persists code chunk embeddings to disk using ChromaDB.
    Data lives at .voice-cli-agent/vector_db/ inside the workspace.
    """

    def __init__(self):
        """Initializes ChromaDB client and embedding model."""
        VECTOR_DB_PATH.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(VECTOR_DB_PATH))
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        self.embedder = Embedder()
        app_logger.info(
            f"VectorStore initialized. Collection '{COLLECTION_NAME}' "
            f"has {self.collection.count()} items."
        )

    def add_chunks(self, chunks: list[CodeChunk]) -> None:
        """
        Embeds and stores a batch of code chunks.
        Uses content_hash as document ID for deduplication.
        """
        if not chunks:
            return

        texts = [chunk.content for chunk in chunks]
        ids = [chunk.content_hash for chunk in chunks]
        metadatas = [chunk.to_metadata() for chunk in chunks]

        embeddings = self.embedder.embed(texts)

        self.collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

        app_logger.info(
            f"Stored {len(chunks)} chunks. Total: {self.collection.count()}"
        )

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """
        Performs semantic search against stored code embeddings.

        Args:
            query: Natural language search query.
            top_k: Number of most relevant chunks to return.

        Returns:
            List of dicts with keys: content, file_path, line_start, line_end, distance.
        """
        query_embedding = self.embedder.embed_single(query)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        matches = []
        for i in range(len(results["ids"][0])):
            matches.append(
                {
                    "content": results["documents"][0][i],
                    "file_path": results["metadatas"][0][i]["file_path"],
                    "line_start": results["metadatas"][0][i]["line_start"],
                    "line_end": results["metadatas"][0][i]["line_end"],
                    "distance": results["distances"][0][i],
                }
            )

        return matches

    def clear(self) -> None:
        """Deletes all stored embeddings and recreates the collection."""
        self.client.delete_collection(COLLECTION_NAME)
        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
        app_logger.info("VectorStore cleared.")
