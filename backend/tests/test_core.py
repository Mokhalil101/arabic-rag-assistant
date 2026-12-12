from app.services.citation_service import validate_citations
from app.services.hybrid_retriever import rrf_fuse
from app.services.metrics import mrr, ndcg_at_k, recall_at_k
from app.services.preprocessing import light_normalize, normalize, tokenize


def test_light_normalize_keeps_letters_removes_diacritics():
    assert light_normalize("اَلْعَرَبِيَّةُ ـــ ١٢٣") == "العربية 123"


def test_normalize_unifies_forms():
    assert normalize("أحمد إلى المدرسة") == normalize("احمد الى المدرسه")


def test_tokenize_drops_stopwords():
    assert "في" not in tokenize("القاهرة في مصر")


def test_rrf_merges_and_dedups():
    fused = rrf_fuse({"a": ["p1", "p2", "p1"], "b": ["p2", "p3"]}, k=60)
    ids = [i for i, _ in fused]
    assert ids[0] == "p2" and sorted(ids) == ["p1", "p2", "p3"]


def test_citation_validation_drops_invented_ids():
    ctx = {"S1": {}, "S2": {}}
    ans, used = validate_citations("نص [S1] ونص آخر [S9] و[S2, S7]", ctx)
    assert used == ["S1", "S2"] and "S9" not in ans and "S7" not in ans


def test_metrics():
    ranked, rel = ["a", "b", "c"], {"b"}
    assert recall_at_k(ranked, rel, 2) == 1.0 and mrr(ranked, rel) == 0.5
    assert 0 < ndcg_at_k(ranked, rel, 3) < 1
