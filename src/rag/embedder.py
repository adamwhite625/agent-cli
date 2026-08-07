"""
Generates vector embeddings from text using a local sentence-transformer model.
"""

from sentence_transformers import SentenceTransformer

from src.infrastructure.logger import app_logger

MODEL_NAME = "all-MiniLM-L6-v2"


class Embedder:
    """
    Converts text into embedding vectors using a locally-loaded model.
    Runs entirely on CPU with no API calls or costs.
    """

    def __init__(self):
        """Loads the sentence-transformer model into memory."""
        app_logger.info(f"Loading embedding model: {MODEL_NAME}")
        self.model = SentenceTransformer(MODEL_NAME)
        app_logger.info("Embedding model loaded.")

    def embed(self, texts: list[str]) -> list[list[float]]:
        """
        Converts a list of text strings into embedding vectors.

        Args:
            texts: List of text chunks to embed.

        Returns:
            List of float vectors, one per input text.
        """
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def embed_single(self, text: str) -> list[float]:
        """Embeds a single text string and returns its vector."""
        return self.embed([text])[0]
