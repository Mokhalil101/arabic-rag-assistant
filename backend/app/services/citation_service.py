import re

_BRACKET = re.compile(r"\[([^\[\]]*)\]")
_LABEL = re.compile(r"S\d+")


def validate_citations(answer: str, label_map: dict[str, dict]) -> tuple[str, list[str]]:
    """Keep only citations whose label belongs to the retrieved context.
    Returns (clean_answer, ordered_valid_labels)."""
    used: list[str] = []

    def repl(m: re.Match) -> str:
        labels = _LABEL.findall(m.group(1))
        if not labels:
            return m.group(0)  # unrelated brackets: leave untouched
        good = [l for l in labels if l in label_map]
        for l in good:
            if l not in used:
                used.append(l)
        return "".join(f"[{l}]" for l in good)  # invalid ones are dropped

    clean = _BRACKET.sub(repl, answer)
    clean = re.sub(r"[ \t]{2,}", " ", clean).strip()
    return clean, used
