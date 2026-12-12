import math


def recall_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    return len(set(ranked[:k]) & relevant) / len(relevant) if relevant else 0.0


def precision_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    return len([p for p in ranked[:k] if p in relevant]) / k if k else 0.0


def mrr(ranked: list[str], relevant: set[str]) -> float:
    for i, p in enumerate(ranked, start=1):
        if p in relevant:
            return 1.0 / i
    return 0.0


def ndcg_at_k(ranked: list[str], relevant: set[str], k: int) -> float:
    dcg = sum(1.0 / math.log2(i + 1) for i, p in enumerate(ranked[:k], start=1) if p in relevant)
    ideal = sum(1.0 / math.log2(i + 1) for i in range(1, min(len(relevant), k) + 1))
    return dcg / ideal if ideal else 0.0


def context_precision(ranked: list[str], relevant: set[str]) -> float:
    """Rank-aware precision over the supplied context (average precision style)."""
    hits, total = 0, 0.0
    for i, p in enumerate(ranked, start=1):
        if p in relevant:
            hits += 1
            total += hits / i
    return total / hits if hits else 0.0


def context_recall(ranked: list[str], relevant: set[str]) -> float:
    return len(set(ranked) & relevant) / len(relevant) if relevant else 0.0
