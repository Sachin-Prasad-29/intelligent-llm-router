
import re
from dataclasses import dataclass


@dataclass
class RoutingDecision:
    model_tier: str
    reason: str
    matched_rule: str


GREETINGS = {
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening",
    "how are you",
    "how are you doing",
    "thanks",
    "thank you",
}

COMPLEX_KEYWORDS = {
    "system design",
    "architecture",
    "distributed system",
    "scalability",
    "concurrency",
    "deadlock",
    "optimize",
    "debug",
    "refactor",
    "trade-offs",
    "tradeoffs",
    "design a",
    "implement a",
    "compare and analyze",
}


def normalize_query(query: str) -> str:
    query = query.lower().strip()
    query = re.sub(r"[^\w\s]", "", query)
    return re.sub(r"\s+", " ", query)


def route_query(query: str) -> RoutingDecision:
    normalized = normalize_query(query)

    # Rule 1: Exact greetings and common small talk
    if normalized in GREETINGS:
        return RoutingDecision(
            model_tier="light",
            reason="Simple greeting or conversational message",
            matched_rule="greeting"
        )

    # Rule 2: Explicitly complex requests
    for keyword in COMPLEX_KEYWORDS:
        if keyword in normalized:
            return RoutingDecision(
                model_tier="powerful",
                reason=f"Complex request detected: {keyword}",
                matched_rule="complex_keyword"
            )

    # Rule 3: Default route
    return RoutingDecision(
        model_tier="light",
        reason="No complex routing rule matched",
        matched_rule="default"
    )
