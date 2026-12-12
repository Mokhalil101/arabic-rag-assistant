from .passage_store import PassageStore
from .preprocessing import tokenize


class BM25Retriever:
    def __init__(self, store: PassageStore):
        from rank_bm25 import BM25Okapi

        self.ids: list[str] = []
        corpus = []
        for p in store.all():
            self.ids.append(p["passage_id"])
            corpus.append(tokenize(p.get("content", "")))
        self.index = BM25Okapi(corpus) if corpus else None

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        if not self.index:
            return []
        toks = tokenize(query)
        if not toks:
            return []
        scores = self.index.get_scores(toks)
        top = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [(self.ids[i], float(scores[i])) for i in top if scores[i] > 0]
