import numpy as np


class EmbeddingService:
    """Pretrained multilingual embedding model (lazy loaded). Handles E5 prefixes."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None
        self.is_e5 = "e5" in model_name.lower()

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    @property
    def dim(self) -> int:
        return int(self.model.get_sentence_embedding_dimension())

    def embed_query(self, text: str) -> list[float]:
        text = f"query: {text}" if self.is_e5 else text
        return self.model.encode(text, normalize_embeddings=True).tolist()

    def embed_passages(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        if self.is_e5:
            texts = [f"passage: {t}" for t in texts]
        return self.model.encode(texts, batch_size=batch_size, normalize_embeddings=True, show_progress_bar=False)
