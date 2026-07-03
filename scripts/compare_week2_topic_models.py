#!/usr/bin/env python3
"""Compare final LDA topics with BERTopic topics and issue assignments."""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


# BERTopic topic -> closest LDA topic based on reviewed keywords,
# representative issues, and definitions. None means no direct broad match.
SEMANTIC_MAPPING = {
    0: (3, "BERTopic isolates the queue/capacity part of LDA scheduling."),
    1: (4, "Timeline services appear inside LDA's broader services/API topic."),
    2: (4, "Client and REST/web API issues align with LDA services/APIs."),
    3: (1, "Container recovery/restart is a specific lifecycle/coordination cluster."),
    4: (6, "Opportunistic allocation is a specific resource-allocation cluster."),
    5: (None, "Federation routing emerges as a distinct BERTopic cluster but not a distinct LDA topic."),
    6: (6, "Labels and placement constraints specialize resource allocation."),
    7: (5, "Docker execution directly matches the LDA runtime/isolation topic."),
    8: (3, "Reservations and priority are scheduler policy mechanisms."),
    9: (2, "Log aggregation directly matches LDA logging/files."),
    10: (4, "Native YARN services and catalog issues match services/APIs."),
    11: (1, "Node health and resource information support lifecycle coordination."),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--lda-assignments",
        type=Path,
        default=Path("reports/week2/final_model_evaluation/k6_seed42/issue_topic_proportions.csv"),
    )
    parser.add_argument(
        "--lda-topics",
        type=Path,
        default=Path("reports/week2/final_lda_topics/final_lda_topics.csv"),
    )
    parser.add_argument(
        "--bertopic-assignments",
        type=Path,
        default=Path("reports/week2/bertopic/issue_topics.csv"),
    )
    parser.add_argument(
        "--bertopic-topics",
        type=Path,
        default=Path("reports/week2/bertopic/topics_labeled.csv"),
    )
    parser.add_argument(
        "--lda-representatives",
        type=Path,
        default=Path("reports/week2/final_lda_topics/representative_issues.csv"),
    )
    parser.add_argument(
        "--bertopic-representatives",
        type=Path,
        default=Path("reports/week2/bertopic/representative_issues.csv"),
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/model_comparison")
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    lda_assignments = read_csv(args.lda_assignments)
    bert_assignments = read_csv(args.bertopic_assignments)
    lda_topics = {int(row["topic"]): row for row in read_csv(args.lda_topics)}
    bert_topics = {int(row["topic"]): row for row in read_csv(args.bertopic_topics)}
    lda_representatives = read_csv(args.lda_representatives)
    bert_representatives = read_csv(args.bertopic_representatives)

    lda_by_key = {row["issue_key"]: int(row["dominant_topic"]) for row in lda_assignments}
    bert_by_key = {row["issue_key"]: int(row["topic"]) for row in bert_assignments}
    if set(lda_by_key) != set(bert_by_key):
        raise ValueError("LDA and BERTopic issue keys do not match")

    lda_ids = sorted(lda_topics)
    bert_ids = sorted(bert_topics)
    counts: Counter[tuple[int, int]] = Counter(
        (lda_by_key[key], bert_by_key[key]) for key in lda_by_key
    )
    lda_counts = Counter(lda_by_key.values())
    bert_counts = Counter(bert_by_key.values())

    cross_rows = []
    for lda_id in lda_ids:
        row: dict[str, Any] = {
            "lda_topic": lda_id,
            "lda_label": lda_topics[lda_id]["label"],
            "lda_issue_count": lda_counts[lda_id],
        }
        for bert_id in bert_ids:
            row[f"bertopic_{bert_id}"] = counts[(lda_id, bert_id)]
        cross_rows.append(row)
    write_csv(
        args.output / "assignment_crosstab.csv",
        cross_rows,
        ["lda_topic", "lda_label", "lda_issue_count", *[f"bertopic_{topic}" for topic in bert_ids]],
    )

    correspondence_rows = []
    for bert_id in sorted(topic for topic in bert_topics if topic != -1):
        lda_id, rationale = SEMANTIC_MAPPING[bert_id]
        intersection = counts[(lda_id, bert_id)] if lda_id is not None else 0
        union = (
            lda_counts[lda_id] + bert_counts[bert_id] - intersection
            if lda_id is not None
            else 0
        )
        correspondence_rows.append(
            {
                "bertopic_topic": bert_id,
                "bertopic_label": bert_topics[bert_id]["label"],
                "bertopic_issue_count": bert_counts[bert_id],
                "closest_lda_topic": "" if lda_id is None else lda_id,
                "closest_lda_label": "" if lda_id is None else lda_topics[lda_id]["label"],
                "issue_intersection": intersection,
                "issue_jaccard": "" if not union else intersection / union,
                "relationship": "BERTopic-specific" if lda_id is None else "shared/specialized",
                "rationale": rationale,
            }
        )
    write_csv(
        args.output / "topic_correspondence.csv",
        correspondence_rows,
        [
            "bertopic_topic", "bertopic_label", "bertopic_issue_count",
            "closest_lda_topic", "closest_lda_label", "issue_intersection",
            "issue_jaccard", "relationship", "rationale",
        ],
    )

    catalog_rows: list[dict[str, Any]] = []
    for lda_id in lda_ids:
        catalog_rows.append(
            {
                "model": "LDA",
                "topic": lda_id,
                "label": lda_topics[lda_id]["label"],
                "keywords": lda_topics[lda_id]["top_keywords"],
                "issue_count": lda_counts[lda_id],
                "representative_issues": "|".join(
                    row["issue_key"]
                    for row in lda_representatives
                    if int(row["topic"]) == lda_id
                ),
            }
        )
    for bert_id in bert_ids:
        catalog_rows.append(
            {
                "model": "BERTopic",
                "topic": bert_id,
                "label": bert_topics[bert_id]["label"],
                "keywords": bert_topics[bert_id]["representation"],
                "issue_count": bert_counts[bert_id],
                "representative_issues": "|".join(
                    row["issue_key"]
                    for row in bert_representatives
                    if int(row["topic"]) == bert_id
                ),
            }
        )
    write_csv(
        args.output / "model_topic_catalog.csv",
        catalog_rows,
        ["model", "topic", "label", "keywords", "issue_count", "representative_issues"],
    )

    matrix = np.array(
        [[counts[(lda_id, bert_id)] for bert_id in bert_ids] for lda_id in lda_ids]
    )
    figure, axis = plt.subplots(figsize=(15, 7))
    image = axis.imshow(matrix, cmap="Blues", aspect="auto")
    axis.set_xticks(range(len(bert_ids)), [str(topic) for topic in bert_ids])
    axis.set_yticks(range(len(lda_ids)), [str(topic) for topic in lda_ids])
    axis.set_xlabel("BERTopic topic (-1 = outlier)")
    axis.set_ylabel("Dominant LDA topic")
    axis.set_title("Issue-assignment overlap between LDA and BERTopic")
    for row_index in range(matrix.shape[0]):
        for column_index in range(matrix.shape[1]):
            value = int(matrix[row_index, column_index])
            if value:
                axis.text(column_index, row_index, str(value), ha="center", va="center", fontsize=8)
    figure.colorbar(image, ax=axis, label="Issue count")
    figure.tight_layout()
    args.output.mkdir(parents=True, exist_ok=True)
    figure.savefig(args.output / "assignment_overlap_heatmap.png", dpi=200)
    plt.close(figure)

    summary = {
        "issue_count": len(lda_by_key),
        "lda_topic_count": len(lda_ids),
        "bertopic_topic_count_excluding_outliers": len(bert_ids) - 1,
        "bertopic_clustered_issues": len(bert_by_key) - bert_counts[-1],
        "bertopic_outliers": bert_counts[-1],
        "bertopic_coverage_percent": (len(bert_by_key) - bert_counts[-1]) / len(bert_by_key) * 100,
        "semantic_shared_or_specialized_topics": sum(row["relationship"] == "shared/specialized" for row in correspondence_rows),
        "bertopic_specific_topics": [
            row["bertopic_topic"] for row in correspondence_rows if row["relationship"] == "BERTopic-specific"
        ],
    }
    (args.output / "comparison_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
