#!/usr/bin/env python3
"""Evaluate PromptVault PV-36 semantic-search results using only Python's stdlib."""

import csv
from collections import defaultdict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
BENCHMARK_FILE = BASE_DIR / "benchmark.csv"
RESULTS_FILE = BASE_DIR / "results.csv"

CURRENT_THRESHOLD = 0.30
THRESHOLDS_TO_COMPARE = (0.25, 0.30, 0.35, 0.40)
K = 5

# Assumed mapping from the database IDs in results.csv to the 12 benchmark prompts.
# This assumes the six original prompts were created first (IDs 30-35), followed
# by P07-P12 in the order provided (IDs 36-41). Verify this mapping before running.
EXPECTED_PROMPT_IDS = {
    "Python debugging": "30",
    "Interview preparation": "31",
    "Beginner gym workout": "32",
    "Meal planning": "33",
    "Weekend travel itinerary": "34",
    "Academic essay writing": "35",
    "P07": "36",
    "P08": "37",
    "P09": "38",
    "P10": "39",
    "P11": "40",
    "P12": "41",
}


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_benchmark():
    rows = read_csv(BENCHMARK_FILE)
    benchmark = {}

    for row in rows:
        query_id = row["ID"].strip()
        expected_label = row["Expected prompt"].strip()

        if expected_label.lower() == "none":
            expected_id = None
        else:
            if expected_label not in EXPECTED_PROMPT_IDS:
                raise ValueError(
                    f"Unknown expected prompt {expected_label!r} for {query_id}. "
                    "Update EXPECTED_PROMPT_IDS to match your actual prompt IDs."
                )
            expected_id = EXPECTED_PROMPT_IDS[expected_label]

        benchmark[query_id] = {
            "query": row["Search query"].strip(),
            "expected_id": expected_id,
        }

    return benchmark


def load_results(benchmark):
    rows = read_csv(RESULTS_FILE)
    results = defaultdict(list)

    for row in rows:
        query_id = row["Query ID"].strip()
        if query_id not in benchmark:
            raise ValueError(f"Results contain unknown query ID: {query_id}")

        result = {
            "rank": int(row["Rank"]),
            "prompt_id": row["Prompt ID"].strip(),
            "similarity": float(row["Similarity"]),
        }
        results[query_id].append(result)

    for query_id in benchmark:
        results[query_id].sort(key=lambda item: item["rank"])

    return results


def query_metrics(expected_id, ranked_results):
    """Return P@5, R@5 and reciprocal rank for one answerable query."""
    top_k = ranked_results[:K]
    relevant_count = sum(
        result["prompt_id"] == expected_id for result in top_k
    )
    precision = relevant_count / K
    recall = relevant_count / 1  # Each answerable benchmark query has one target.

    first_relevant_rank = next(
        (
            index
            for index, result in enumerate(top_k, start=1)
            if result["prompt_id"] == expected_id
        ),
        None,
    )
    reciprocal_rank = 1 / first_relevant_rank if first_relevant_rank else 0.0

    return precision, recall, reciprocal_rank


def mean(values):
    return sum(values) / len(values) if values else 0.0


def main():
    benchmark = load_benchmark()
    results = load_results(benchmark)

    answerable_ids = [
        query_id
        for query_id, item in benchmark.items()
        if item["expected_id"] is not None
    ]
    unrelated_ids = [
        query_id
        for query_id, item in benchmark.items()
        if item["expected_id"] is None
    ]

    if not answerable_ids:
        raise ValueError("The benchmark has no answerable queries.")

    print("PV-36 Semantic Search Evaluation")
    print("=" * 40)
    print(f"Queries: {len(benchmark)}")
    print(f"Answerable queries: {len(answerable_ids)}")
    print(f"Unrelated queries: {len(unrelated_ids)}")
    print(f"Top-k: {K}")
    print()

    for label, threshold in (
        ("Raw API top-five", None),
        (f"User-facing candidates (threshold >= {CURRENT_THRESHOLD:.2f})",
         CURRENT_THRESHOLD),
    ):
        precisions, recalls, reciprocal_ranks = [], [], []

        for query_id in answerable_ids:
            expected_id = benchmark[query_id]["expected_id"]
            ranked = results[query_id][:K]

            if threshold is not None:
                ranked = [
                    item for item in ranked
                    if item["similarity"] >= threshold
                ]

            p, r, rr = query_metrics(expected_id, ranked)
            precisions.append(p)
            recalls.append(r)
            reciprocal_ranks.append(rr)

        print(label)
        print(f"  Mean Precision@{K}: {mean(precisions):.3f}")
        print(f"  Mean Recall@{K}:    {mean(recalls):.3f}")
        print(f"  MRR:                {mean(reciprocal_ranks):.3f}")
        print()

    print("Threshold comparison (captured API top-five only)")
    print("-" * 58)
    print("Threshold | Candidates kept | Target prompts kept | Unrelated rejected")
    for threshold in THRESHOLDS_TO_COMPARE:
        candidates_kept = 0
        target_prompts_kept = 0

        for query_id, item in benchmark.items():
            kept = [
                result
                for result in results[query_id][:K]
                if result["similarity"] >= threshold
            ]
            candidates_kept += len(kept)

            if item["expected_id"] is not None and any(
                result["prompt_id"] == item["expected_id"] for result in kept
            ):
                target_prompts_kept += 1

        unrelated_rejected = sum(
            not any(
                result["similarity"] >= threshold
                for result in results[query_id][:K]
            )
            for query_id in unrelated_ids
        )

        print(
            f"{threshold:>9.2f} |"
            f" {candidates_kept:>15} |"
            f" {target_prompts_kept:>19}/{len(answerable_ids)} |"
            f" {unrelated_rejected:>9}/{len(unrelated_ids)}"
        )

    print()
    print("Per-query results at the current threshold")
    print("-" * 58)
    for query_id, item in benchmark.items():
        kept = [
            result
            for result in results[query_id][:K]
            if result["similarity"] >= CURRENT_THRESHOLD
        ]
        if item["expected_id"] is None:
            status = "REJECTED" if not kept else "FALSE POSITIVE"
        else:
            status = (
                "TARGET RETAINED"
                if any(r["prompt_id"] == item["expected_id"] for r in kept)
                else "TARGET FILTERED/MISSED"
            )
        print(f"{query_id}: {status}; {len(kept)} of captured top-five candidates kept")

    print()
    print("Important: results.csv contains only the first five API results.")
    print(
        "The threshold comparison therefore describes those captured candidates, "
        "not necessarily the complete sidebar list if lower API ranks also exist."
    )


if __name__ == "__main__":
    main()
