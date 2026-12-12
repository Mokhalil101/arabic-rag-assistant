"""Embed passages and upsert them into Qdrant (idempotent).   python scripts/build_index.py [--recreate]"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from app.core.config import get_settings  # noqa: E402
from app.services.indexing import build_index  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recreate", action="store_true")
    a = ap.parse_args()
    print(json.dumps(build_index(get_settings(), recreate=a.recreate), indent=2, ensure_ascii=False))
