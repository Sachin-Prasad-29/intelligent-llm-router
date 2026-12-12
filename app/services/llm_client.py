
import time
from dataclasses import dataclass

import httpx

from app.core.config import settings


@dataclass
class LLMResponse:
    answer: str
    model: str
    prompt_tokens: int | None
    completion_tokens: int | None
    total_tokens: int | None
    latency_ms: float
    cost_usd: float | None
    generation_id: str | None

@dataclass
class LLMUsageTracker:
    total_prompt_tokens: int = 0
    total_completion_tokens: int = 0
    total_tokens: int = 0
    total_cost_usd: float = 0.0
    total_latency_ms: float = 0.0
    llm_calls: int = 0
    cost_data_complete: bool = True

    def add(self, response: LLMResponse):
        self.total_prompt_tokens += response.prompt_tokens or 0
        self.total_completion_tokens += response.completion_tokens or 0
        self.total_tokens += response.total_tokens or 0
        self.total_latency_ms += response.latency_ms
        self.llm_calls += 1

        if response.cost_usd is not None:
            self.total_cost_usd += response.cost_usd
        else:
            self.cost_data_complete = False

@property
def reported_cost_usd(self) -> float | None:
    if not self.cost_data_complete:
        return None
    return self.total_cost_usd


async def generate_response_with_usage(
    model: str,
    user_message: str,
    temperature: float = 0.2,
) -> LLMResponse:

    url = f"{settings.OPENROUTER_BASE_URL}/chat/completions"

    headers = {
        "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": user_message,
            }
        ],
        "temperature": temperature,
        "usage": {
            "include": True
        },
    }

    start_time = time.perf_counter()

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            url,
            headers=headers,
            json=payload,
        )

        response.raise_for_status()

        data = response.json()

    latency_ms = (time.perf_counter() - start_time) * 1000

    answer = data["choices"][0]["message"]["content"]

    usage = data.get("usage") or {}

    return LLMResponse(
        answer=answer or "",
        model=data.get("model", model),
        prompt_tokens=usage.get("prompt_tokens"),
        completion_tokens=usage.get("completion_tokens"),
        total_tokens=usage.get("total_tokens"),
        latency_ms=latency_ms,
        cost_usd=usage.get("cost"),
        generation_id=data.get("id"),
    )


async def generate_response(
    model: str,
    user_message: str,
    temperature: float = 0.2,
) -> str:

    result = await generate_response_with_usage(
        model=model,
        user_message=user_message,
        temperature=temperature,
    )

    return result.answer
