#!/usr/bin/env python3
"""Record conservative Week 2 decisions for every ontology candidate.

This script reviews candidates only. It does not modify tokenized documents or
rebuild the document-term matrix; those operations belong to Week 2 Step 6.
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


# Conversational, modal, connective, or reporting words that obscured the
# baseline topics and do not identify a software-design subject.
GENERIC_REMOVALS = {
    "use", "need", "would", "one", "make", "currently", "provide", "could",
    "like", "also", "may", "current", "example", "issue", "way", "per",
    "well", "propose", "want", "able", "without", "etc", "many", "via",
    "first", "however", "possible", "specific", "include", "since", "today",
    "option", "still", "even", "every", "already", "let", "try", "see",
    "might", "detail", "back", "find", "help", "within", "across", "point",
    "easy", "know", "think", "go", "useful", "come", "look", "wait", "ie",
    "another", "mean", "either", "certain",
}


# High-confidence project abbreviations/terms absent from the ontology sheet.
MANUAL_REPLACEMENTS = {
    "container": "Component",
    "rm": "Component",
    "scheduler": "Component",
    "cluster": "Component",
    "nm": "Component",
    "nodemanager": "Component",
}


# Multi-class workbook matches resolved only where Yarn contexts were clear.
AMBIGUOUS_REPLACEMENTS = {
    "api": "Technology",
    "client": "Component",
    "rest": "Technology",
    "call": "Connector",
    "server": "Component",
    "endpoint": "Component",
    "rpc": "Technology",
    "platform": "Technology",
    "database": "Technology",
}


AMBIGUOUS_KEEP_REASONS = {
    "queue": "Yarn usage can denote both a scheduler structure and a scheduling pattern",
    "store": "Yarn usage can denote both a state-store component and the action of storing",
    "stream": "Contexts mix streaming data, APIs, and ordinary stream actions",
}


def decide(row: dict[str, str]) -> tuple[str, str, str]:
    token = row["token"]
    candidate_class = row["candidate_class"]
    source = row["source"]

    if source == "rust_marker":
        return "remove", "", "Rust cleaner marker; demonstrated topic noise"
    if token in {"yarn", "jira"}:
        return "remove", "", "Project/tracker term; demonstrated topic noise"
    if token in GENERIC_REMOVALS:
        return "remove", "", "Generic discourse term; demonstrated topic noise"
    if token in MANUAL_REPLACEMENTS:
        return (
            "replace",
            MANUAL_REPLACEMENTS[token],
            "High-confidence Yarn-specific component term",
        )
    if token in AMBIGUOUS_REPLACEMENTS:
        return (
            "replace",
            AMBIGUOUS_REPLACEMENTS[token],
            "Multi-class ontology match resolved from sampled Yarn contexts",
        )
    if token in AMBIGUOUS_KEEP_REASONS:
        return "keep", "", AMBIGUOUS_KEEP_REASONS[token]
    if source == "ontology_exact_match" and candidate_class and "|" not in candidate_class:
        return "replace", candidate_class, "Single-class exact ontology match"
    if "|" in candidate_class:
        return "keep", "", "Ambiguous multi-class ontology match; no safe automatic replacement"
    return "keep", "", "No sufficiently certain ontology replacement or removal rule"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("reports/week1/ontology_replacement_candidates.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/week2/ontology_candidate_decisions.csv"),
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("reports/week2/ontology_candidate_decisions_summary.json"),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    with args.input.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    reviewed = []
    for row in rows:
        decision, replacement_class, rationale = decide(row)
        reviewed.append(
            {
                **row,
                "original_decision": row["decision"],
                "decision": decision,
                "replacement_class": replacement_class,
                "review_rationale": rationale,
            }
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "rank", "token", "total_count", "document_frequency", "percent_documents",
        "candidate_class", "decision", "replacement_class", "source", "reason",
        "original_decision", "review_rationale",
    ]
    with args.output.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(reviewed)

    decisions = Counter(row["decision"] for row in reviewed)
    replacement_classes = Counter(
        row["replacement_class"] for row in reviewed if row["decision"] == "replace"
    )
    summary = {
        "candidate_count": len(reviewed),
        "decision_counts": dict(sorted(decisions.items())),
        "replacement_class_counts": dict(sorted(replacement_classes.items())),
        "all_candidates_decided": all(row["decision"] in {"remove", "replace", "keep"} for row in reviewed),
        "unresolved_review_decisions": sum(row["decision"] == "review" for row in reviewed),
        "note": "These decisions are reviewed but not yet applied to the corpus.",
    }
    args.summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
