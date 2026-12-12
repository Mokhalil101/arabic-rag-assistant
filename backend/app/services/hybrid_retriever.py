"""Reciprocal Rank Fusion."""


def rrf_fuse(rankings: dict[str, list[str]], k: int = 60) -> list[tuple[str, float]]:
    """rankings: name -> ordered list of passage ids (best first).
    Returns [(passage_id, rrf_score)] sorted desc, duplicates merged."""
    scores: dict[str, float] = {}
    for ids in rankings.values():
        seen = set()
        for rank, pid in enumerate(ids, start=1):
            if pid in seen:
                continue
            seen.add(pid)
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)
