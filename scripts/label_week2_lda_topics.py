#!/usr/bin/env python3
"""Create reviewed labels and representative issues for the final LDA topics."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any


TOPICS = {
    1: {
        "label": "Cluster coordination and container lifecycle",
        "definition": "RM, NM, and application coordination through heartbeats, container state, restart, allocation, and failure handling.",
        "representatives": ["YARN-3922", "YARN-3923", "YARN-7790"],
    },
    2: {
        "label": "Logging, files and operational data",
        "definition": "Log aggregation, file handling, stored entities, diagnostic data, device metadata, and related implementation changes.",
        "representatives": ["YARN-11188", "YARN-9098", "YARN-10444"],
    },
    3: {
        "label": "Queue scheduling and capacity policies",
        "definition": "Fair and Capacity Scheduler queues, resource shares, queue configuration, limits, fairness, and preemption.",
        "representatives": ["YARN-2026", "YARN-8468", "YARN-9116"],
    },
    4: {
        "label": "Service frameworks and APIs",
        "definition": "YARN services, clients, REST and web APIs, timeline services, registries, and extensible service frameworks.",
        "representatives": ["YARN-4793", "YARN-2948", "YARN-8571"],
    },
    5: {
        "label": "Container runtime and local execution",
        "definition": "Container types, Docker and isolation, jobs and tasks, local files and disks, launch behavior, and runtime implementation.",
        "representatives": ["YARN-1983", "YARN-10547", "YARN-8598"],
    },
    6: {
        "label": "Resource requests and hardware allocation",
        "definition": "Application resource requests and allocation involving containers, memory, CPU, cluster capacity, and usage constraints.",
        "representatives": ["YARN-789", "YARN-3870", "YARN-951"],
    },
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
        "--model-dir",
        type=Path,
        default=Path("reports/week2/final_model_evaluation/k6_seed42"),
    )
    parser.add_argument(
        "--raw-text", type=Path, default=Path("data/processed/yarn_text_raw.jsonl")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/final_lda_topics")
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    assignments = read_csv(args.model_dir / "issue_topic_proportions.csv")
    keywords = read_csv(args.model_dir / "topic_keywords.csv")
    raw_records = {
        record["key"]: record
        for record in (
            json.loads(line)
            for line in args.raw_text.read_text(encoding="utf-8").splitlines()
            if line.strip()
        )
    }
    assignment_by_key = {row["issue_key"]: row for row in assignments}

    topic_rows: list[dict[str, Any]] = []
    representative_rows: list[dict[str, Any]] = []
    for topic, metadata in TOPICS.items():
        dominant = [row for row in assignments if int(row["dominant_topic"]) == topic]
        topic_keywords = [
            row["term"] for row in keywords if int(row["topic"]) == topic
        ]
        topic_rows.append(
            {
                "topic": topic,
                "label": metadata["label"],
                "definition": metadata["definition"],
                "dominant_issue_count": len(dominant),
                "mean_dominant_probability": mean(
                    float(row["dominant_probability"]) for row in dominant
                ),
                "top_keywords": "|".join(topic_keywords),
            }
        )

        for rank, issue_key in enumerate(metadata["representatives"], start=1):
            if issue_key not in assignment_by_key or issue_key not in raw_records:
                raise ValueError(f"Unknown representative issue: {issue_key}")
            assignment = assignment_by_key[issue_key]
            if int(assignment["dominant_topic"]) != topic:
                raise ValueError(
                    f"{issue_key} is assigned to topic {assignment['dominant_topic']}, not {topic}"
                )
            raw = raw_records[issue_key]
            representative_rows.append(
                {
                    "topic": topic,
                    "topic_label": metadata["label"],
                    "representative_rank": rank,
                    "issue_key": issue_key,
                    "dominant_probability": float(assignment["dominant_probability"]),
                    "summary": raw.get("summary", ""),
                    "description": raw.get("description", ""),
                }
            )

    write_csv(
        args.output / "final_lda_topics.csv",
        topic_rows,
        [
            "topic", "label", "definition", "dominant_issue_count",
            "mean_dominant_probability", "top_keywords",
        ],
    )
    write_csv(
        args.output / "representative_issues.csv",
        representative_rows,
        [
            "topic", "topic_label", "representative_rank", "issue_key",
            "dominant_probability", "summary", "description",
        ],
    )
    print(json.dumps({"topics": len(topic_rows), "representative_issues": len(representative_rows)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
