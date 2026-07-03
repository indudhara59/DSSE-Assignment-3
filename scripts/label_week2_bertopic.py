#!/usr/bin/env python3
"""Attach reviewed human-readable labels to the Week 2 BERTopic results."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


LABELS = {
    0: ("Queue configuration and scheduling", "Capacity/Fair Scheduler queues, hierarchy, capacity, fairness, and preemption."),
    1: ("Timeline service data and storage", "ATS/timeline entities, collectors, events, storage, history, and server scalability."),
    2: ("Client APIs and compatibility", "YARN clients, REST/web APIs, classes, Hadoop compatibility, and related code changes."),
    3: ("Container recovery and restart", "RM/NM coordination for container preservation, restart, relaunch, state, and cleanup."),
    4: ("Opportunistic container scheduling", "Allocation and scheduling of opportunistic containers using cluster CPU and memory."),
    5: ("Federation routing and subclusters", "Federation routers, policies, proxying, and routing requests across subclusters/RMs."),
    6: ("Node labels and placement constraints", "Node labels, attributes, tags, exclusivity, and placement expressions/constraints."),
    7: ("Docker execution and isolation", "Docker images, container executors, localization, networking, launch, and isolation."),
    8: ("Reservations and application priority", "Reservation plans, recurring reservations, placement, scheduler priority, and policies."),
    9: ("Log aggregation and files", "Aggregated log formats, files, directories, controllers, configuration, and querying."),
    10: ("YARN services and application catalog", "Native services, service APIs, auxiliary services, UI, and the application catalog."),
    11: ("Node health and resource information", "Node/container information, health reporters/checkers, memory, and pluggable checks."),
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=Path("reports/week2/bertopic/topic_info.csv")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/bertopic/topics_labeled.csv")
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    with args.input.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    output = []
    for row in rows:
        topic = int(row["topic"])
        if topic == -1:
            label, definition = "Outlier", "Issues not assigned confidently to a discovered BERTopic cluster."
        else:
            label, definition = LABELS[topic]
        output.append({**row, "label": label, "definition": definition})
    fields = ["topic", "label", "definition", "issue_count", "name", "representation", "is_outlier"]
    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output)
    print(f"Wrote {len(output)} topic rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
