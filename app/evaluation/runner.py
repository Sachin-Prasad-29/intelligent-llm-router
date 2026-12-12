
import asyncio
import time

from app.evaluation.dataset import EVALUATION_DATASET
from app.routing.semantic_router import classify_semantically
from app.routing.classifier import classify_query

from app.evaluation.metrics import (
    calculate_metrics,
    print_metrics,
)

async def evaluate_single_query(item: dict) -> dict:
    query = item["query"]

    expected_complexity = item["expected_complexity"]
    expected_task_type = item["expected_task_type"]
    start_time = time.perf_counter()

    # Step 1: Try ChromaDB semantic classification
    semantic_result = classify_semantically(query)

    if semantic_result.classification is not None:
        classification = semantic_result.classification
        route_source = "chroma"
    else:
        # Step 2: Fall back to LLM classification
        classification = await classify_query(query)
        route_source = "llm_fallback"
    latency_ms = (time.perf_counter() - start_time) * 1000
    # Step 3: Compare predictions against expected labels
    predicted_complexity = classification.complexity.value
    predicted_task_type = classification.task_type.value

    complexity_correct = (
        predicted_complexity == expected_complexity
    )

    task_type_correct = (
        predicted_task_type == expected_task_type
    )

    return {
        "query": query,
        "expected_complexity": expected_complexity,
        "predicted_complexity": predicted_complexity,
        "complexity_correct": complexity_correct,
        "expected_task_type": expected_task_type,
        "predicted_task_type": predicted_task_type,
        "task_type_correct": task_type_correct,
        "route_source": route_source,
        "semantic_confidence": semantic_result.confidence,
        "top_similarity": semantic_result.top_similarity,
        "latency_ms": latency_ms,
    }


async def run_evaluation():
    results = []

    print(f"\nRunning evaluation on {len(EVALUATION_DATASET)} queries...\n")

    for index, item in enumerate(EVALUATION_DATASET, start=1):
        try:
            result = await evaluate_single_query(item)
            results.append(result)

            status = (
                "PASS"
                if result["complexity_correct"]
                and result["task_type_correct"]
                else "FAIL"
            )

            print(
                f"[{index}/{len(EVALUATION_DATASET)}] {status} | "
                f"Complexity: {result['predicted_complexity']} | "
                f"Task: {result['predicted_task_type']} | "
                f"Source: {result['route_source']}"
            )

        except Exception as exc:
            print(f"[{index}/{len(EVALUATION_DATASET)}] ERROR: {exc}")

    # Step 4: Calculate basic metrics
    total = len(EVALUATION_DATASET)
    successful = len(results)

    complexity_correct = sum(
        result["complexity_correct"]
        for result in results
    )

    task_type_correct = sum(
        result["task_type_correct"]
        for result in results
    )

    both_correct = sum(
        result["complexity_correct"]
        and result["task_type_correct"]
        for result in results
    )

    if successful == 0:
        print("\nNo queries were evaluated successfully.")
        return

    complexity_accuracy = complexity_correct / successful * 100
    task_accuracy = task_type_correct / successful * 100
    overall_accuracy = both_correct / successful * 100

    chroma_count = sum(
        result["route_source"] == "chroma"
        for result in results
    )

    fallback_count = sum(
        result["route_source"] == "llm_fallback"
        for result in results
    )

    print("\n========== EVALUATION SUMMARY ==========")

    print(f"Total dataset queries: {total}")
    print(f"Successfully evaluated: {successful}")
    print(f"Errors: {total - successful}")

    print(f"\nComplexity accuracy: {complexity_accuracy:.2f}%")
    print(f"Task type accuracy: {task_accuracy:.2f}%")
    print(f"Both labels correct: {overall_accuracy:.2f}%")

    print("\n========== ROUTING BREAKDOWN ==========")
    print(f"ChromaDB routes: {chroma_count}")
    print(f"LLM fallbacks: {fallback_count}")

    print("=======================================\n")
    metrics = calculate_metrics(results)
    print_metrics(metrics)

    latencies = [
        result["latency_ms"]
        for result in results
    ]

    average_latency = sum(latencies) / len(latencies)

    print("\n========== LATENCY METRICS ==========")
    print(f"Average classification latency: {average_latency:.2f} ms")
    print(f"Minimum latency: {min(latencies):.2f} ms")
    print(f"Maximum latency: {max(latencies):.2f} ms")

    for source in ["chroma", "llm_fallback"]:
        source_latencies = [
            result["latency_ms"]
            for result in results
            if result["route_source"] == source
        ]

        if source_latencies:
            average = sum(source_latencies) / len(source_latencies)

            print(
                f"{source} average latency: {average:.2f} ms "
                f"({len(source_latencies)} requests)"
            )


if __name__ == "__main__":
    asyncio.run(run_evaluation())
