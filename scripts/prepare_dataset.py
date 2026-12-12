"""Clean + convert raw ArabicRAGB rows to the internal format:
   data/processed/passages.jsonl   (the searchable knowledge corpus)
   data/processed/questions.jsonl  (queries + reference answers + relevant passage ids + split)

Column names are auto-detected; override with --question-col / --passage-col / --answer-col /
--variant-col after running `download_dataset.py --inspect`.

Leakage policy: ONLY passages go into the corpus. Questions and reference answers are never indexed.
Held-out `eval` questions are chosen deterministically by hash so reruns are stable.
"""
import argparse
import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.services.preprocessing import light_normalize, normalize  # noqa: E402

Q_CANDS = ["question", "query", "questions", "q"]
P_CANDS = ["passage_text", "passage", "context", "text", "document", "positive", "positive_passage", "content", "passages"]
A_CANDS = ["answer", "answers", "reference_answer", "response", "gold_answer"]
V_CANDS = ["query_dialect", "dialect", "variety", "variant", "language_variant", "language", "_config"]


def pick(row: dict, cands: list[str], override: str | None):
    for c in ([override] if override else cands):
        if c and c in row and row[c] not in (None, "", []):
            return row[c]
    return None


def to_text(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, str):
        return v
    if isinstance(v, dict):
        for k in ("text", "content", "passage"):
            if k in v:
                return to_text(v[k])
        return None
    if isinstance(v, (list, tuple)):
        parts = [to_text(x) for x in v]
        parts = [p for p in parts if p]
        return parts[0] if parts else None
    return str(v)


def sha(s: str, n: int = 12) -> str:
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default=str(ROOT / "data/raw/arabicragb_raw.jsonl"))
    ap.add_argument("--max-pairs", type=int, default=1000)
    ap.add_argument("--eval-ratio", type=float, default=0.2)
    ap.add_argument("--min-chars", type=int, default=20)
    ap.add_argument("--question-col")
    ap.add_argument("--passage-col")
    ap.add_argument("--answer-col")
    ap.add_argument("--variant-col")
    ap.add_argument("--passage-id-col", dest="passage_id_col", default="passage_id")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--hash-split", action="store_true", help="ignore dataset split, choose eval by hash")
    a = ap.parse_args()

    # ---- 1) read + validate all rows ----
    stats = {"read": 0, "invalid": 0, "dup_passage": 0, "dup_question": 0}
    valid = []
    with open(a.raw, encoding="utf-8") as f:
        for line in f:
            stats["read"] += 1
            row = json.loads(line)
            q = to_text(pick(row, Q_CANDS, a.question_col))
            p = to_text(pick(row, P_CANDS, a.passage_col))
            if not q or not p:
                stats["invalid"] += 1
                continue
            q, p = light_normalize(q), light_normalize(p)
            if len(q) < 3 or len(p) < a.min_chars:
                stats["invalid"] += 1
                continue
            valid.append((row, q, p))

    # ---- 2) deterministic, dialect-balanced sample of at most --max-pairs ----
    rng = random.Random(a.seed)
    rng.shuffle(valid)
    groups: dict[str, list] = {}
    for item in valid:
        v = to_text(pick(item[0], V_CANDS, a.variant_col)) or "unknown"
        groups.setdefault(v, []).append(item)
    chosen = []
    while len(chosen) < a.max_pairs and any(groups.values()):
        for g in list(groups):
            if groups[g] and len(chosen) < a.max_pairs:
                chosen.append(groups[g].pop())

    # ---- 3) build corpus (passages only) + question records ----
    passages: dict[str, dict] = {}
    seen_norm: dict[str, str] = {}
    questions: dict[str, dict] = {}
    for row, q, p in chosen:
        ans = to_text(pick(row, A_CANDS, a.answer_col))
        key = normalize(p)
        src_pid = row.get(a.passage_id_col)
        if key in seen_norm:
            pid = seen_norm[key]
            stats["dup_passage"] += 1
        else:
            pid = str(src_pid) if src_pid else "p-" + sha(key)
            seen_norm[key] = pid
            passages[pid] = {
                "passage_id": pid,
                "document_id": row.get("passage_title") or "d-" + sha(key, 8),
                "content": p,
                "normalized_content": key,
                "language_variant": None,  # dialect belongs to the query, not the passage
                "source": "ArabicRAGB",
                "metadata": {
                    k: row.get(k)
                    for k in ("passage_title", "source_url", "source_category")
                    if row.get(k) is not None
                },
            }
        qid = str(row.get("id") or "q-" + sha(normalize(q) + pid))
        if qid in questions:
            stats["dup_question"] += 1
            continue
        ds_split = row.get("split") or row.get("_split")
        if a.hash_split or ds_split not in ("train", "test"):
            is_eval = int(sha(qid, 8), 16) % 100 < a.eval_ratio * 100
        else:
            is_eval = ds_split == "test"
        questions[qid] = {
            "question_id": qid,
            "query_text": q,
            "reference_answer": light_normalize(ans) if ans else None,
            "relevant_passage_ids": [pid],
            "evaluation_split": "eval" if is_eval else "dev",
            "query_dialect": to_text(pick(row, V_CANDS, a.variant_col)),
            "query_complexity": row.get("query_complexity"),
        }

    out = ROOT / "data/processed"
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in (("passages.jsonl", passages.values()), ("questions.jsonl", questions.values())):
        with (out / name).open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n_eval = sum(1 for q in questions.values() if q["evaluation_split"] == "eval")
    print(json.dumps({**stats, "passages": len(passages), "questions": len(questions), "eval_questions": n_eval, "dialects": {g: sum(1 for q in questions.values() if q["query_dialect"] == g) for g in {q["query_dialect"] for q in questions.values()}}}, indent=2))
    if not passages:
        print("No records produced. Run download_dataset.py --inspect and pass --question-col/--passage-col.")


if __name__ == "__main__":
    main()
