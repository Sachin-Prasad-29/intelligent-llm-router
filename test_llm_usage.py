
import asyncio

from app.core.config import settings
from app.services.llm_client import generate_response_with_usage


async def main():

    result = await generate_response_with_usage(
        model=settings.LIGHT_MODEL,
        user_message="What is Redis? Explain in two sentences.",
    )

    print("\n========== LLM RESPONSE ==========")
    print(result.answer)

    print("\n========== USAGE ==========")
    print(f"Model: {result.model}")
    print(f"Prompt tokens: {result.prompt_tokens}")
    print(f"Completion tokens: {result.completion_tokens}")
    print(f"Total tokens: {result.total_tokens}")
    print(f"Latency: {result.latency_ms:.2f} ms")
    print(f"Cost (USD): {result.cost_usd}")
    print(f"Generation ID: {result.generation_id}")


if __name__ == "__main__":
    asyncio.run(main())
