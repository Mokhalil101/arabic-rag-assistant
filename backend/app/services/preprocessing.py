"""Arabic text preprocessing (pure python, no heavy deps)."""
import re
import unicodedata

_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED]")
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "0123456789" * 2)
_WS = re.compile(r"\s+")
_NON_WORD = re.compile(r"[^\w\s]", re.UNICODE)


def light_normalize(text: str) -> str:
    """Meaning-preserving cleanup: used for display-safe text and dense embeddings."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = _DIACRITICS.sub("", text)
    text = text.replace("\u0640", "")  # tatweel
    text = text.translate(_DIGITS)
    return _WS.sub(" ", text).strip()


def normalize(text: str) -> str:
    """Aggressive normalization for keyword matching (BM25) and de-duplication."""
    text = light_normalize(text).lower()
    for ch in "أإآٱ":
        text = text.replace(ch, "ا")
    text = text.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    text = _NON_WORD.sub(" ", text)
    return _WS.sub(" ", text).strip()


_STOP_RAW = """من في على الى إلى عن ان أن إن ما ماذا هل هو هي هم كان كانت هذا هذه ذلك تلك التي الذي
الذين و او أو ثم لا كيف متى اين أين لماذا مع بعد قبل كل قد لم لن به بها له لها فيه فيها عند بين حتى او
اي أي ايضا أيضا كما اذا إذا"""
STOPWORDS = {normalize(w) for w in _STOP_RAW.split()}
_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال")
_PREFIXES = tuple(normalize(p) for p in _PREFIXES)


def _strip_prefix(tok: str) -> str:
    for p in _PREFIXES:
        if tok.startswith(p) and len(tok) - len(p) >= 3:
            return tok[len(p):]
    return tok


def tokenize(text: str) -> list[str]:
    toks = [t for t in normalize(text).split() if t not in STOPWORDS]
    return [_strip_prefix(t) for t in toks]
