import json
from pathlib import Path


class PassageStore:
    """In-memory view of data/processed/passages.jsonl (source of truth for passage text)."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self._items: dict[str, dict] = {}
        self.load()

    def load(self) -> None:
        self._items = {}
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    rec = json.loads(line)
                    self._items[rec["passage_id"]] = rec

    def get(self, pid: str) -> dict | None:
        return self._items.get(pid)

    def all(self) -> list[dict]:
        return list(self._items.values())

    def __len__(self) -> int:
        return len(self._items)
