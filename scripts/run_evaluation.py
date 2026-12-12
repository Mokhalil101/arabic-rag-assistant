"""Run dense vs hybrid vs hybrid+rerank evaluation and write data/evaluation/results.json.
   python scripts/run_evaluation.py [--k 5] [--limit 100] [--with-generation]"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.core.config import get_settings  # noqa: E402
from app.services.evaluation_service import run_evaluation  # noqa: E402
from app.services.rag_service import RAGService  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--with-generation", action="store_true")
    a = ap.parse_args()
    res = asyncio.run(run_evaluation(RAGService(get_settings()), k=a.k, limit=a.limit, with_generation=a.with_generation))
    print(json.dumps(res, indent=2, ensure_ascii=False))
