
import chromadb

from dataclasses import dataclass
from collections import defaultdict
from typing import Optional

from app.schemas.chat import (
    ClassificationResult,
    Complexity,
    TaskType,
)


client = chromadb.PersistentClient(path="./chroma_data")

collection = client.get_or_create_collection(
    name="routing_examples",
    metadata={"hnsw:space": "cosine"}
)


# These thresholds are initial experimental values.
MIN_SIMILARITY = 0.60
MIN_VOTE_CONFIDENCE = 0.65
TOP_K = 5


@dataclass
class SemanticRoutingResult:
    classification: Optional[ClassificationResult]
    confidence: float
    top_similarity: float
    matched_examples: list[str]


def classify_semantically(query: str) -> SemanticRoutingResult:

    # Handle an empty vector database
    if collection.count() == 0:
        return SemanticRoutingResult(
            classification=None,
            confidence=0.0,
            top_similarity=0.0,
            matched_examples=[],
        )

    # Step 1: Find semantically similar examples
    results = collection.query(
        query_texts=[query],
        n_results=min(TOP_K, collection.count()),
        include=[
            "documents",
            "metadatas",
            "distances",
        ],
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    if not documents:
        return SemanticRoutingResult(
            classification=None,
            confidence=0.0,
            top_similarity=0.0,
            matched_examples=[],
        )

    # Step 2: Calculate similarities and weighted votes
    complexity_votes = defaultdict(float)
    task_votes = defaultdict(lambda: defaultdict(float))

    similarities = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances,
    ):

        # Chroma returns cosine distance.
        similarity = max(0.0, min(1.0, 1.0 - float(distance)))

        similarities.append(similarity)

        complexity_votes[metadata["complexity"]] += similarity
        task_votes[metadata["complexity"]][metadata["task_type"]] += similarity

    # Step 3: Find the strongest classification
    total_votes = sum(complexity_votes.values())

    if total_votes == 0:
        return SemanticRoutingResult(
            classification=None,
            confidence=0.0,
            top_similarity=0.0,
            matched_examples=documents,
        )

    best_complexity = max(
        complexity_votes,
        key=complexity_votes.get,
    )

    best_task = max(
        task_votes[best_complexity],
        key=task_votes[best_complexity].get,
    )

    # Step 4: Calculate confidence
    confidence = complexity_votes[best_complexity] / total_votes

    top_similarity = max(similarities)

    # Step 5: Reject uncertain classifications
    if (
        top_similarity < MIN_SIMILARITY
        or confidence < MIN_VOTE_CONFIDENCE
    ):
        return SemanticRoutingResult(
            classification=None,
            confidence=confidence,
            top_similarity=top_similarity,
            matched_examples=documents,
        )

    # Step 6: Return validated classification
    classification = ClassificationResult(
        complexity=Complexity(best_complexity),
        task_type=TaskType(best_task),
        reason=(
            f"Semantic match based on {len(documents)} "
            f"similar examples. Vote confidence: "
            f"{confidence:.2f}"
        ),
    )

    return SemanticRoutingResult(
        classification=classification,
        confidence=confidence,
        top_similarity=top_similarity,
        matched_examples=documents,
    )
