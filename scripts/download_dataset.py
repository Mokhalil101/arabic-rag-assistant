"""Download ArabicRAGB from Hugging Face into data/raw/*.jsonl.

  python scripts/download_dataset.py --inspect            # list configs + show columns (RUN THIS FIRST)
  python scripts/download_dataset.py                      # all configs, all splits
  python scripts/download_dataset.py --config <name>      # one config (repeatable)
"""
import argparse
import json
from pathlib import Path

from datasets import get_dataset_config_names, load_dataset

REPO = "HeshamHaroon/ArabicRAGB"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", action="append", help="dataset config name (repeatable)")
    ap.add_argument("--inspect", action="store_true")
    a = ap.parse_args()

    try:
        configs = get_dataset_config_names(REPO)
    except Exception:
        configs = [None]
    print("Configs:", configs)
    chosen = a.config or configs

    RAW.mkdir(parents=True, exist_ok=True)
    out_path = RAW / "arabicragb_raw.jsonl"
    n = 0
    out = None if a.inspect else out_path.open("w", encoding="utf-8")
    for cfg in chosen:
        ds = load_dataset(REPO, cfg) if cfg else load_dataset(REPO)
        for split, d in ds.items():
            print(f"[{cfg}] split={split} rows={len(d)} columns={d.column_names}")
            if a.inspect:
                print("  sample:", json.dumps(d[0], ensure_ascii=False, default=str)[:600])
                continue
            for row in d:
                row = dict(row)
                row["_config"], row["_split"] = cfg, split
                out.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
                n += 1
    if out:
        out.close()
        print(f"Saved {n} rows -> {out_path}")


if __name__ == "__main__":
    main()
