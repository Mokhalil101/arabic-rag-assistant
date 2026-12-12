import hmac
import time
from collections import defaultdict, deque

from fastapi import Depends, Header, HTTPException, Request

from ..core.config import Settings, get_settings

_hits: dict[str, deque] = defaultdict(deque)


async def rate_limit(request: Request, s: Settings = Depends(get_settings)) -> None:
    """Simple in-memory sliding window per client IP (use Redis/gateway limits when scaling out)."""
    ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0].strip()
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= s.rate_limit_per_minute:
        raise HTTPException(status_code=429, detail="تم تجاوز الحد المسموح من الطلبات، حاول بعد قليل.")
    q.append(now)


async def internal_auth(x_internal_token: str = Header(default=""), s: Settings = Depends(get_settings)) -> None:
    if not s.internal_token or not hmac.compare_digest(x_internal_token, s.internal_token):
        raise HTTPException(status_code=403, detail="Forbidden")
