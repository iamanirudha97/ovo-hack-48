import argparse
import json
import logging
import time

from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal
from pathlib import Path

import numpy as np

from pydantic import TypeAdapter

from ovo_hack_48.config import get_settings
from ovo_hack_48.generation.models import SyntheticReply
from ovo_hack_48.models import CreatorReply, ReplyIntent
from ovo_hack_48.prompt_loader import load_prompt
from ovo_hack_48.reply_interpreter import interpret_reply


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

EVAL_DIR = Path("evals")

LABELS = [intent.value for intent in ReplyIntent]


def save_json(path: Path, data) -> None:
    """Save evaluation results atomically."""

    temporary_path = path.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )

    temporary_path.replace(path)


def evaluate_reply(reply: SyntheticReply) -> dict:
    """Run inference using only the creator's message."""

    start = time.perf_counter()

    prediction = interpret_reply(reply.message)

    elapsed = time.perf_counter() - start

    return {
        "reply_id": reply.reply_id,
        "message": reply.message,
        "predicted": prediction.model_dump(mode="json"),
        "latency_seconds": round(elapsed, 3),
    }


def score_prediction(
    reply: SyntheticReply,
    prediction_record: dict,
) -> dict:
    """Compare a prediction against its expected labels."""

    prediction = CreatorReply.model_validate(
        prediction_record["predicted"]
    )

    intent_match = (
        prediction.intent == reply.expected_intent
    )

    rate_match = (
        prediction.proposed_rate
        == reply.expected_proposed_rate
    )

    currency_match = (
        prediction.currency == reply.expected_currency
    )

    return {
        "reply_id": reply.reply_id,
        "campaign_id": reply.campaign_id,
        "message": reply.message,

        "expected": {
            "intent": reply.expected_intent.value,
            "proposed_rate": (
                str(reply.expected_proposed_rate)
                if reply.expected_proposed_rate is not None
                else None
            ),
            "currency": reply.expected_currency,
        },

        "predicted": prediction_record["predicted"],

        "intent_match": intent_match,
        "rate_match": rate_match,
        "currency_match": currency_match,

        "exact_match": (
            intent_match
            and rate_match
            and currency_match
        ),

        "latency_seconds": prediction_record[
            "latency_seconds"
        ],
    }


def calculate_metrics(
    results: list[dict],
    total_samples: int,
) -> dict:
    """Calculate classification and extraction metrics."""

    matrix = {
        actual: {
            predicted: 0
            for predicted in LABELS
        }
        for actual in LABELS
    }

    for result in results:

        actual = result["expected"]["intent"]
        predicted = result["predicted"]["intent"]

        matrix[actual][predicted] += 1

    classification_report = {}

    for label in LABELS:

        true_positive = matrix[label][label]

        false_positive = sum(
            matrix[actual][label]
            for actual in LABELS
            if actual != label
        )

        false_negative = sum(
            matrix[label][predicted]
            for predicted in LABELS
            if predicted != label
        )

        precision = (
            true_positive
            / (true_positive + false_positive)
            if true_positive + false_positive
            else 0.0
        )

        recall = (
            true_positive
            / (true_positive + false_negative)
            if true_positive + false_negative
            else 0.0
        )

        f1 = (
            2 * precision * recall / (precision + recall)
            if precision + recall
            else 0.0
        )

        classification_report[label] = {
            "precision": precision,
            "recall": recall,
            "f1": f1,
            "support": sum(matrix[label].values()),
        }

    macro_f1 = float(
        np.mean([
            row["f1"]
            for row in classification_report.values()
        ])
    )

    monetary = [
        result
        for result in results
        if result["expected"]["proposed_rate"] is not None
    ]

    non_monetary = [
        result
        for result in results
        if (
            result["expected"]["intent"] == "counteroffer"
            and result["expected"]["proposed_rate"] is None
        )
    ]

    latencies = [
        result["latency_seconds"]
        for result in results
    ]

    def accuracy(rows, field):
        return (
            sum(row[field] for row in rows) / len(rows)
            if rows
            else None
        )

    return {
        "total_samples": total_samples,
        "successful_predictions": len(results),
        "failed_predictions": total_samples - len(results),

        "intent_accuracy": accuracy(
            results, "intent_match"
        ),

        "rate_field_accuracy": accuracy(
            results, "rate_match"
        ),

        "currency_accuracy": accuracy(
            results, "currency_match"
        ),

        "exact_match": accuracy(
            results, "exact_match"
        ),

        "monetary_extraction_accuracy": accuracy(
            monetary, "rate_match"
        ),

        "non_monetary_counteroffer_exact_match": accuracy(
            non_monetary, "exact_match"
        ),

        "macro_f1": macro_f1,

        "classification_report": classification_report,
        "confusion_matrix": matrix,

        "latency": {
            "mean": float(np.mean(latencies)),
            "median": float(np.median(latencies)),
            "p95": float(np.percentile(latencies, 95)),
            "minimum": min(latencies),
            "maximum": max(latencies),
        },
    }


def run_evaluation(
    dataset: str,
    version: str,
    workers: int = 3,
    dry_run: bool = False,
) -> None:
    """Execute an evaluation with prediction recovery."""

    settings = get_settings()

    dataset_path = EVAL_DIR / f"{dataset}.json"

    replies = TypeAdapter(
        list[SyntheticReply]
    ).validate_json(
        dataset_path.read_bytes()
    )

    reply_lookup = {
        reply.reply_id: reply
        for reply in replies
    }

    if len(reply_lookup) != len(replies):
        raise ValueError("Duplicate evaluation reply IDs")

    output_dir = EVAL_DIR / version / dataset

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    cache_path = output_dir / "predictions.json"

    metadata_path = output_dir / "metadata.json"

    prompt = load_prompt("interpret_reply.txt")

    metadata = {
        "version": version,
        "dataset": dataset,
        "model": settings.adaption_model,
        "prompt": prompt,
    }

    if metadata_path.exists():

        previous_metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )

        if previous_metadata != metadata:
            raise ValueError(
                "Prompt or model changed. "
                "Use a new evaluation version."
            )

    elif not dry_run:

        save_json(metadata_path, metadata)

    predictions = {}

    # Recover predictions from previous runs.

    if cache_path.exists():

        predictions = json.loads(
            cache_path.read_text(encoding="utf-8")
        )

    # Reuse the original eight V1 smoke predictions.

    baseline_path = EVAL_DIR / "baseline_smoke.json"

    if (
        version == "v1"
        and dataset == "development"
        and baseline_path.exists()
    ):

        baseline = json.loads(
            baseline_path.read_text(encoding="utf-8")
        )

        for record in baseline["results"]:

            reply_id = record["reply_id"]

            if reply_id not in reply_lookup:
                continue

            if record["message"] != reply_lookup[reply_id].message:
                raise ValueError("Baseline message mismatch")

            predictions.setdefault(
                reply_id,
                {
                    "reply_id": reply_id,
                    "message": record["message"],
                    "predicted": record["predicted"],
                    "latency_seconds": record["latency_seconds"],
                },
            )

    # Validate cached predictions.

    for reply_id, record in predictions.items():

        if reply_id not in reply_lookup:
            raise ValueError(
                f"Unexpected cached reply: {reply_id}"
            )

        if record["message"] != reply_lookup[reply_id].message:
            raise ValueError(
                f"Cached message mismatch: {reply_id}"
            )

        CreatorReply.model_validate(record["predicted"])

    pending = [
        reply
        for reply in replies
        if reply.reply_id not in predictions
    ]

    print("\nEVALUATION CONFIGURATION")
    print("Dataset:", dataset)
    print("Version:", version)
    print("Model:", settings.adaption_model)
    print("Total samples:", len(replies))
    print("Cached predictions:", len(predictions))
    print("Pending predictions:", len(pending))
    print("Concurrent workers:", workers)

    if dry_run:

        print("\nDry run completed.")
        print("API requests: 0")

        return

    start = time.perf_counter()

    failures = []

    with ThreadPoolExecutor(
        max_workers=workers
    ) as executor:

        futures = {
            executor.submit(
                evaluate_reply,
                reply,
            ): reply.reply_id
            for reply in pending
        }

        for future in as_completed(futures):

            reply_id = futures[future]

            try:
                prediction = future.result()

            except Exception as error:

                failures.append(reply_id)

                logger.error(
                    "Evaluation failed | reply=%s | error=%s",
                    reply_id,
                    error,
                )

                continue

            predictions[reply_id] = prediction

            save_json(cache_path, predictions)

            logger.info(
                "Evaluated %s | progress=%d/%d",
                reply_id,
                len(predictions),
                len(replies),
            )

    elapsed = time.perf_counter() - start

    save_json(cache_path, predictions)

    if failures:
        raise RuntimeError(
            f"Failed predictions: {failures}. "
            "Rerun the same command to resume."
        )

    results = [
        score_prediction(
            reply,
            predictions[reply.reply_id],
        )
        for reply in replies
    ]

    metrics = calculate_metrics(
        results,
        len(replies),
    )

    incorrect = [
        result
        for result in results
        if not result["exact_match"]
    ]

    save_json(
        output_dir / "results.json",
        results,
    )

    save_json(
        output_dir / "metrics.json",
        metrics,
    )

    save_json(
        output_dir / "errors.json",
        incorrect,
    )

    print("\nEVALUATION METRICS")

    for key in [
        "intent_accuracy",
        "rate_field_accuracy",
        "currency_accuracy",
        "monetary_extraction_accuracy",
        "non_monetary_counteroffer_exact_match",
        "exact_match",
        "macro_f1",
    ]:

        value = metrics[key]

        if value is not None:
            print(f"{key}: {value:.2%}")

    print("\nCLASSIFICATION REPORT")

    print(
        f"{'Intent':<16}"
        f"{'Precision':>12}"
        f"{'Recall':>12}"
        f"{'F1':>12}"
        f"{'Support':>10}"
    )

    for label, row in metrics[
        "classification_report"
    ].items():

        print(
            f"{label:<16}"
            f"{row['precision']:>12.2%}"
            f"{row['recall']:>12.2%}"
            f"{row['f1']:>12.2%}"
            f"{row['support']:>10}"
        )

    print("\nCONFUSION MATRIX")
    print("Rows = actual, columns = predicted")

    print(
        f"{'Intent':<16}"
        + "".join(
            f"{label:>15}"
            for label in LABELS
        )
    )

    for actual, row in metrics[
        "confusion_matrix"
    ].items():

        print(
            f"{actual:<16}"
            + "".join(
                f"{row[label]:>15}"
                for label in LABELS
            )
        )

    print("\nLATENCY")

    for name, value in metrics["latency"].items():
        print(f"{name}: {value:.2f}s")

    print("\nSUMMARY")
    print("Total samples:", len(replies))
    print("Incorrect predictions:", len(incorrect))
    print("Failed requests:", len(failures))
    print(f"Current run duration: {elapsed:.2f}s")
    print("Results directory:", output_dir)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Evaluate creator reply interpretation"
    )

    parser.add_argument(
        "--dataset",
        choices=["development", "test"],
        required=True,
    )

    parser.add_argument(
        "--version",
        required=True,
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=3,
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
    )

    args = parser.parse_args()

    run_evaluation(
        dataset=args.dataset,
        version=args.version,
        workers=args.workers,
        dry_run=args.dry_run,
    )