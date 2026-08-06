"""Create a deterministic, stratified development/test split without copying answers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path


TARGETS = {"aggregation": 8, "date_period": 7, "ranking": 7, "advanced_multi_hop": 7, "status_failure": 7}
DATASETS = ("retail", "logistics", "university")


def _rank(rows: list[dict], seed: str) -> list[dict]:
    return sorted(rows, key=lambda row: hashlib.sha256(f"{seed}:{row['id']}".encode()).hexdigest())


def create_split(rows: list[dict], seed: str = "logical-planning-dev-v1") -> dict:
    answerable = [row for row in rows if row.get("answerable")]
    by_group: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in answerable:
        by_group[(row["dataset"], row["category"])].append(row)

    selected: list[dict] = []
    for category in TARGETS:
        for dataset in DATASETS:
            ranked = _rank(by_group[(dataset, category)], seed)
            if len(ranked) < 2:
                raise ValueError(f"Not enough answerable questions for {dataset}/{category}.")
            selected.extend(ranked[:2])

    selected_ids = {row["id"] for row in selected}
    # Six additions make 36 questions while preserving 12 questions per dataset.
    for category in ["aggregation", "aggregation", "date_period", "ranking", "advanced_multi_hop", "status_failure"]:
        dataset_counts = Counter(row["dataset"] for row in selected)
        eligible = [dataset for dataset in DATASETS if any(row["id"] not in selected_ids for row in by_group[(dataset, category)])]
        dataset = min(eligible, key=lambda item: (dataset_counts[item], hashlib.sha256(f"{seed}:{category}:{item}".encode()).hexdigest()))
        candidate = next(row for row in _rank(by_group[(dataset, category)], seed) if row["id"] not in selected_ids)
        selected.append(candidate)
        selected_ids.add(candidate["id"])

    if len(selected) != 36 or Counter(row["dataset"] for row in selected) != Counter({dataset: 12 for dataset in DATASETS}):
        raise AssertionError("Split is not balanced as intended.")
    all_ids = [row["id"] for row in rows]
    return {
        "name": "logical-planning-dev-v1",
        "seed": seed,
        "policy": "36 answerable development questions; all remaining questions, including all unanswerable questions, are held out.",
        "development_ids": [row["id"] for row in sorted(selected, key=lambda row: all_ids.index(row["id"]))],
        "test_ids": [row_id for row_id in all_ids if row_id not in selected_ids],
        "development_distribution": {
            "dataset": dict(sorted(Counter(row["dataset"] for row in selected).items())),
            "category": dict(sorted(Counter(row["category"] for row in selected).items())),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a protected stratified planning benchmark split")
    parser.add_argument("reference_answers", type=Path)
    parser.add_argument("--output", type=Path, default=Path("evaluation/benchmark_split.json"))
    args = parser.parse_args()
    rows = json.loads(args.reference_answers.read_text(encoding="utf-8"))
    split = create_split(rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"development": len(split["development_ids"]), "test": len(split["test_ids"]), "distribution": split["development_distribution"]}, indent=2))


if __name__ == "__main__":
    main()
