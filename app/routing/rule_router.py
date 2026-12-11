
import re
from dataclasses import dataclass


@dataclass
class RoutingDecision:
    model_tier: str
    reason: str
    matched_rule: str
    complexity_score: int


GREETINGS = {
    "hi",
    "hello",
    "hey",
    "good morning",
    "good afternoon",
    "good evening",
    "how are you",
    "thanks",
    "thank you",
}

COMPLEX_SIGNALS = {
    "architecture": 3,
    "system design": 3,
    "distributed system": 3,
    "internally": 2,
    "persistence": 2,
    "replication": 2,
    "eviction": 2,
    "scalability": 3,
    "concurrency": 2,
    "failure recovery": 3,
    "trade-offs": 3,
    "tradeoffs": 3,
    "step by step": 2,
    "in depth": 2,
    "debug": 2,
    "optimize": 2,
    "compare": 2,
    "implement": 2,
}

MEDIUM_SIGNALS = {
    "explain": 1,
    "difference between": 1,
    "how does": 1,
    "how do": 1,
    "example": 1,
    "what is": 1,
}


def normalize_query(query: str) -> str:
    query = query.lower().strip()
    query = re.sub(r"[^\w\s-]", " ", query)
    return re.sub(r"\s+", " ", query)


def route_query(query: str) -> RoutingDecision:
    normalized = normalize_query(query)

    if normalized in GREETINGS:
        return RoutingDecision(
            model_tier="light",
            reason="Simple greeting",
            matched_rule="greeting",
            complexity_score=0,
        )

    score = 0
    matched_signals = []

    # Complex signals
    for signal, weight in COMPLEX_SIGNALS.items():
        if signal in normalized:
            score += weight
            matched_signals.append(signal)

    # Medium signals
    for signal, weight in MEDIUM_SIGNALS.items():
        if signal in normalized:
            score += weight
            matched_signals.append(signal)

    # Query length
    word_count = len(normalized.split())

    if word_count > 50:
        score += 2
        matched_signals.append("long_query")
    elif word_count > 25:
        score += 1
        matched_signals.append("medium_length_query")

    # Number of distinct technical signals
    technical_count = sum(
        1 for signal in COMPLEX_SIGNALS
        if signal in normalized
    )

    if technical_count >= 3:
        score += 2
        matched_signals.append("multiple_technical_concepts")

    # Routing decision
    if score >= 6:
        tier = "powerful"
    else:
        tier = "light"

    return RoutingDecision(
        model_tier=tier,
        reason=f"Complexity score: {score}",
        matched_rule=", ".join(matched_signals) or "default",
        complexity_score=score,
    )
