class RerankerService:
    """Cross-Encoder reranker (pretrained, no fine-tuning). Lazy loaded."""

    def __init__(self, model_name: str):
        self.model_name = model_name
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import CrossEncoder

            self._model = CrossEncoder(self.model_name, max_length=512)
        return self._model

    def rerank(self, query: str, passages: list[dict]) -> list[dict]:
        if not passages:
            return []
        pairs = [(query, p["content"]) for p in passages]
        scores = self.model.predict(pairs)
        out = []
        for p, sc in zip(passages, scores):
            q = dict(p)
            q["reranker_score"] = float(sc)  # raw relevance score, NOT a calibrated probability
            out.append(q)
        out.sort(key=lambda x: x["reranker_score"], reverse=True)
        return out
