import httpx

from ..core.config import Settings


class LLMError(Exception):
    pass


class LLMService:
    """Configurable provider: 'openai' (any OpenAI-compatible endpoint) or 'anthropic'."""

    def __init__(self, s: Settings):
        self.s = s

    async def generate(self, system: str, user: str) -> str:
        if not self.s.llm_api_key:
            raise LLMError("LLM_API_KEY is not configured")
        try:
            async with httpx.AsyncClient(timeout=self.s.llm_timeout) as client:
                if self.s.llm_provider == "anthropic":
                    r = await client.post(
                        "https://api.anthropic.com/v1/messages",
                        headers={
                            "x-api-key": self.s.llm_api_key,
                            "anthropic-version": "2023-06-01",
                            "content-type": "application/json",
                        },
                        json={
                            "model": self.s.llm_model,
                            "max_tokens": 1000,
                            "temperature": 0.1,
                            "system": system,
                            "messages": [{"role": "user", "content": user}],
                        },
                    )
                    r.raise_for_status()
                    return "".join(b.get("text", "") for b in r.json()["content"]).strip()
                r = await client.post(
                    f"{self.s.llm_base_url.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {self.s.llm_api_key}"},
                    json={
                        "model": self.s.llm_model,
                        "temperature": 0.1,
                        "max_tokens": 1000,
                        "messages": [
                            {"role": "system", "content": system},
                            {"role": "user", "content": user},
                        ],
                    },
                )
                r.raise_for_status()
                return r.json()["choices"][0]["message"]["content"].strip()
        except httpx.TimeoutException as e:
            raise LLMError("LLM request timed out") from e
        except httpx.HTTPStatusError as e:
            raise LLMError(f"LLM provider returned HTTP {e.response.status_code}") from e
        except (httpx.HTTPError, KeyError, IndexError, ValueError) as e:
            raise LLMError("LLM provider error") from e
