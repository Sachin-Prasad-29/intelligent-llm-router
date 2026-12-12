
from collections import defaultdict


CLASSES = ["SIMPLE", "MEDIUM", "COMPLEX"]


def calculate_metrics(results: list[dict]) -> dict:

    confusion_matrix = {
        actual: {predicted: 0 for predicted in CLASSES}
        for actual in CLASSES
    }

    for result in results:
        actual = result["expected_complexity"]
        predicted = result["predicted_complexity"]

        confusion_matrix[actual][predicted] += 1

    class_metrics = {}

    for label in CLASSES:

        true_positive = confusion_matrix[label][label]

        false_positive = sum(
            confusion_matrix[actual][label]
            for actual in CLASSES
            if actual != label
        )

        false_negative = sum(
            confusion_matrix[label][predicted]
            for predicted in CLASSES
            if predicted != label
        )

        precision = (
            true_positive / (true_positive + false_positive)
            if true_positive + false_positive > 0
            else 0.0
        )

        recall = (
            true_positive / (true_positive + false_negative)
            if true_positive + false_negative > 0
            else 0.0
        )

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall > 0
            else 0.0
        )

        class_metrics[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

    total = len(results)

    accuracy = (
        sum(
            confusion_matrix[label][label]
            for label in CLASSES
        ) / total
        if total else 0.0
    )

    macro_f1 = (
        sum(metrics["f1"] for metrics in class_metrics.values())
        / len(CLASSES)
    )

    return {
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "confusion_matrix": confusion_matrix,
        "class_metrics": class_metrics,
    }


def print_metrics(metrics: dict):

    print("\n========== CONFUSION MATRIX ==========")
    print("Rows = Actual | Columns = Predicted\n")

    header = f"{'Actual':<12}" + "".join(
        f"{label:<12}" for label in CLASSES
    )
    print(header)

    for actual in CLASSES:
        row = f"{actual:<12}"

        for predicted in CLASSES:
            count = metrics["confusion_matrix"][actual][predicted]
            row += f"{count:<12}"

        print(row)

    print("\n========== CLASSIFICATION METRICS ==========")

    for label, values in metrics["class_metrics"].items():
        print(f"\n{label}")
        print(f"  Precision: {values['precision']:.2%}")
        print(f"  Recall:    {values['recall']:.2%}")
        print(f"  F1 Score:  {values['f1']:.2%}")

    print(f"\nAccuracy: {metrics['accuracy']:.2%}")
    print(f"Macro F1: {metrics['macro_f1']:.2%}")
