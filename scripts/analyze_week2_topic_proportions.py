#!/usr/bin/env python3
"""Analyze per-issue topic proportions for the selected Week 2 LDA model."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from statistics import mean, median
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


PRIMARY_THRESHOLD = 0.20
SENSITIVITY_THRESHOLD = 0.10


def load_rows(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        raise ValueError(f"No issue-topic rows in {path}")
    probability_fields = sorted(
        (field for field in rows[0] if field.startswith("topic_") and field.endswith("_probability")),
        key=lambda field: int(field.split("_")[1]),
    )
    if not probability_fields:
        raise ValueError(f"No topic probability columns in {path}")
    return rows, probability_fields


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def confidence_band(value: float) -> str:
    if value >= 0.70:
        return "strong"
    if value >= 0.50:
        return "moderate"
    return "weak"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(
            "reports/week2/final_model_evaluation/k6_seed42/issue_topic_proportions.csv"
        ),
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/final_topic_analysis")
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    rows, probability_fields = load_rows(args.input)
    topic_count = len(probability_fields)
    uniform_probability = 1.0 / topic_count

    enriched_rows: list[dict[str, Any]] = []
    dominant_counts: Counter[int] = Counter()
    confidence_counts: Counter[str] = Counter()
    probability_columns: list[list[float]] = [[] for _ in range(topic_count)]
    dominant_probabilities: list[float] = []

    for row in rows:
        probabilities = [float(row[field]) for field in probability_fields]
        if abs(sum(probabilities) - 1.0) > 1e-8:
            raise ValueError(f"Topic probabilities do not sum to one for {row['issue_key']}")
        dominant_topic = int(row["dominant_topic"])
        dominant_probability = float(row["dominant_probability"])
        present_020 = [index + 1 for index, value in enumerate(probabilities) if value >= PRIMARY_THRESHOLD]
        present_010 = [index + 1 for index, value in enumerate(probabilities) if value >= SENSITIVITY_THRESHOLD]
        band = confidence_band(dominant_probability)

        dominant_counts[dominant_topic] += 1
        confidence_counts[band] += 1
        dominant_probabilities.append(dominant_probability)
        for index, value in enumerate(probabilities):
            probability_columns[index].append(value)

        enriched_rows.append(
            {
                **row,
                "topics_present_ge_0_20": "|".join(map(str, present_020)),
                "topic_count_ge_0_20": len(present_020),
                "is_mixed_ge_0_20": len(present_020) >= 2,
                "topics_present_ge_0_10": "|".join(map(str, present_010)),
                "topic_count_ge_0_10": len(present_010),
                "is_mixed_ge_0_10": len(present_010) >= 2,
                "confidence_band": band,
            }
        )

    enriched_fields = [
        *rows[0].keys(),
        "topics_present_ge_0_20",
        "topic_count_ge_0_20",
        "is_mixed_ge_0_20",
        "topics_present_ge_0_10",
        "topic_count_ge_0_10",
        "is_mixed_ge_0_10",
        "confidence_band",
    ]
    write_csv(args.output / "issue_topic_analysis.csv", enriched_rows, enriched_fields)

    prevalence_rows = []
    for index, values in enumerate(probability_columns, start=1):
        prevalence_rows.append(
            {
                "topic": index,
                "dominant_issue_count": dominant_counts[index],
                "dominant_issue_percent": round(dominant_counts[index] / len(rows) * 100, 2),
                "mean_topic_probability": mean(values),
                "issues_ge_0_20": sum(value >= PRIMARY_THRESHOLD for value in values),
                "issues_ge_0_10": sum(value >= SENSITIVITY_THRESHOLD for value in values),
            }
        )
    write_csv(
        args.output / "topic_prevalence.csv",
        prevalence_rows,
        [
            "topic",
            "dominant_issue_count",
            "dominant_issue_percent",
            "mean_topic_probability",
            "issues_ge_0_20",
            "issues_ge_0_10",
        ],
    )

    primary_distribution = Counter(int(row["topic_count_ge_0_20"]) for row in enriched_rows)
    sensitivity_distribution = Counter(int(row["topic_count_ge_0_10"]) for row in enriched_rows)
    summary = {
        "issue_count": len(rows),
        "topic_count": topic_count,
        "uniform_probability": uniform_probability,
        "primary_presence_threshold": PRIMARY_THRESHOLD,
        "primary_threshold_reason": "0.20 is above the uniform six-topic probability of 1/6",
        "sensitivity_presence_threshold": SENSITIVITY_THRESHOLD,
        "dominant_probability": {
            "mean": mean(dominant_probabilities),
            "median": median(dominant_probabilities),
            "minimum": min(dominant_probabilities),
            "maximum": max(dominant_probabilities),
        },
        "confidence_bands": {
            band: {
                "count": confidence_counts[band],
                "percent": confidence_counts[band] / len(rows) * 100,
            }
            for band in ("strong", "moderate", "weak")
        },
        "topic_count_distribution_ge_0_20": dict(sorted(primary_distribution.items())),
        "topic_count_distribution_ge_0_10": dict(sorted(sensitivity_distribution.items())),
        "mixed_issues_ge_0_20": sum(row["is_mixed_ge_0_20"] for row in enriched_rows),
        "mixed_issues_ge_0_10": sum(row["is_mixed_ge_0_10"] for row in enriched_rows),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "topic_proportion_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )

    figure, axis = plt.subplots(figsize=(9, 5.5))
    axis.hist(dominant_probabilities, bins=20, edgecolor="black", alpha=0.8)
    axis.axvline(0.50, color="orange", linestyle="--", label="Moderate threshold (0.50)")
    axis.axvline(0.70, color="green", linestyle="--", label="Strong threshold (0.70)")
    axis.set_xlabel("Dominant-topic probability")
    axis.set_ylabel("Number of issues")
    axis.set_title("Confidence of dominant LDA topic per issue")
    axis.legend()
    figure.tight_layout()
    figure.savefig(args.output / "dominant_probability_distribution.png", dpi=200)
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(9, 5.5))
    axis.bar(
        [row["topic"] for row in prevalence_rows],
        [row["dominant_issue_count"] for row in prevalence_rows],
    )
    axis.set_xlabel("Topic")
    axis.set_ylabel("Issues with topic as dominant")
    axis.set_title("Dominant issue count by final LDA topic")
    axis.set_xticks(range(1, topic_count + 1))
    figure.tight_layout()
    figure.savefig(args.output / "dominant_topic_counts.png", dpi=200)
    plt.close(figure)

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
