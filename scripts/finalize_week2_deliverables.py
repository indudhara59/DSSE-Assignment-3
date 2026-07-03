#!/usr/bin/env python3
"""Validate and checksum the key Week 2 submission artifacts."""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path


DELIVERABLES = {
    "report": [
        "WEEK2_REPORT.md",
        "requirements-week2.txt",
    ],
    "ontology": [
        "reports/week2/ontology_candidate_decisions.csv",
        "reports/week2/ontology_candidate_review.md",
        "reports/week2/ontology_corpus_summary.json",
        "reports/week2/ontology_lda/ontology_adjusted_comparison.md",
    ],
    "coherence": [
        "reports/week2/coherence/coherence_scores.csv",
        "reports/week2/coherence/coherence_cv.png",
        "reports/week2/coherence/coherence_umass.png",
        "reports/week2/coherence/coherence_results.md",
    ],
    "final_lda": [
        "reports/week2/final_model_evaluation/final_model.json",
        "reports/week2/final_model_evaluation/model_selection.md",
        "reports/week2/final_model_evaluation/k6_seed42/topic_keywords.csv",
        "reports/week2/final_model_evaluation/k6_seed42/issue_topic_proportions.csv",
        "reports/week2/final_model_evaluation/k6_seed42/topic_issue_counts.csv",
        "reports/week2/final_model_evaluation/k6_seed42/topic_keywords.png",
        "reports/week2/final_topic_analysis/issue_topic_analysis.csv",
        "reports/week2/final_topic_analysis/topic_prevalence.csv",
        "reports/week2/final_topic_analysis/topic_proportion_analysis.md",
        "reports/week2/final_topic_analysis/dominant_probability_distribution.png",
        "reports/week2/final_lda_topics/final_lda_topics.csv",
        "reports/week2/final_lda_topics/representative_issues.csv",
        "reports/week2/final_lda_topics/final_lda_topic_interpretation.md",
    ],
    "bertopic": [
        "reports/week2/bertopic/bertopic_summary.json",
        "reports/week2/bertopic/topics_labeled.csv",
        "reports/week2/bertopic/topic_keywords.csv",
        "reports/week2/bertopic/issue_topics.csv",
        "reports/week2/bertopic/representative_issues.csv",
        "reports/week2/bertopic/topic_issue_counts.png",
        "reports/week2/bertopic/bertopic_results.md",
    ],
    "comparison": [
        "reports/week2/model_comparison/model_topic_catalog.csv",
        "reports/week2/model_comparison/topic_correspondence.csv",
        "reports/week2/model_comparison/assignment_crosstab.csv",
        "reports/week2/model_comparison/assignment_overlap_heatmap.png",
        "reports/week2/model_comparison/comparison_summary.json",
        "reports/week2/model_comparison/lda_bertopic_comparison.md",
    ],
}


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main() -> int:
    manifest_rows = []
    missing = []
    for category, paths in DELIVERABLES.items():
        for relative in paths:
            path = Path(relative)
            if not path.is_file() or path.stat().st_size == 0:
                missing.append(relative)
                continue
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            manifest_rows.append(
                {
                    "category": category,
                    "path": path.as_posix(),
                    "size_bytes": path.stat().st_size,
                    "sha256": digest,
                }
            )

    lda_issues = csv_rows(
        Path("reports/week2/final_model_evaluation/k6_seed42/issue_topic_proportions.csv")
    )
    bert_issues = csv_rows(Path("reports/week2/bertopic/issue_topics.csv"))
    lda_topics = csv_rows(Path("reports/week2/final_lda_topics/final_lda_topics.csv"))
    bert_topics = csv_rows(Path("reports/week2/bertopic/topics_labeled.csv"))
    coherence = csv_rows(Path("reports/week2/coherence/coherence_scores.csv"))
    catalog = csv_rows(Path("reports/week2/model_comparison/model_topic_catalog.csv"))

    checks = {
        "no_missing_or_empty_deliverables": not missing,
        "lda_issue_rows_1545": len(lda_issues) == 1545,
        "bertopic_issue_rows_1545": len(bert_issues) == 1545,
        "issue_keys_match": {row["issue_key"] for row in lda_issues}
        == {row["issue_key"] for row in bert_issues},
        "lda_topics_6": len(lda_topics) == 6,
        "bertopic_topics_12_plus_outlier": len(bert_topics) == 13,
        "coherence_score_rows_16": len(coherence) == 16,
        "combined_catalog_rows_19": len(catalog) == 19,
    }

    output = Path("reports/week2")
    output.mkdir(parents=True, exist_ok=True)
    with (output / "deliverable_manifest.csv").open(
        "w", encoding="utf-8", newline=""
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=["category", "path", "size_bytes", "sha256"]
        )
        writer.writeheader()
        writer.writerows(manifest_rows)

    audit = {
        "deliverables_checked": sum(len(paths) for paths in DELIVERABLES.values()),
        "deliverables_present": len(manifest_rows),
        "missing": missing,
        "checks": checks,
        "all_checks_passed": all(checks.values()),
    }
    (output / "week2_completion_audit.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(audit, indent=2))
    return 0 if audit["all_checks_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
