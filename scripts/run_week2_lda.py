#!/usr/bin/env python3
"""Run reproducible Week 2 LDA experiments on the Week 1 Yarn matrix.

This adapts the assignment's linked LDA example to the artifacts produced by
this repository. It deliberately loads the existing document-term matrix so
that Week 2 does not silently create a different vocabulary or issue order.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.sparse import load_npz
from sklearn.decomposition import LatentDirichletAllocation


DEFAULT_TOPICS = (8, 10)


def load_terms(path: Path) -> list[str]:
    terms = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(terms, list) or not all(isinstance(term, str) for term in terms):
        raise ValueError(f"Expected a JSON list of terms in {path}")
    return terms


def load_issue_order(path: Path) -> list[str]:
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    if not rows or not {"row_index", "key"}.issubset(rows[0]):
        raise ValueError(f"Expected 'row_index' and 'key' columns in {path}")

    row_indices = [int(row["row_index"]) for row in rows]
    if row_indices != list(range(len(rows))):
        raise ValueError(f"Non-sequential matrix row indices found in {path}")

    keys = [row["key"] for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError(f"Duplicate issue keys found in {path}")
    return keys


def validate_inputs(matrix: Any, terms: list[str], issue_keys: list[str]) -> None:
    if matrix.shape[0] != len(issue_keys):
        raise ValueError(
            f"Matrix has {matrix.shape[0]} rows but issue order has {len(issue_keys)} rows"
        )
    if matrix.shape[1] != len(terms):
        raise ValueError(
            f"Matrix has {matrix.shape[1]} columns but vocabulary has {len(terms)} terms"
        )


def topic_rows(model: LatentDirichletAllocation, terms: list[str], top_words: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for topic_index, weights in enumerate(model.components_):
        top_indices = weights.argsort()[-top_words:][::-1]
        for rank, term_index in enumerate(top_indices, start=1):
            rows.append(
                {
                    "topic": topic_index + 1,
                    "rank": rank,
                    "term": terms[int(term_index)],
                    "weight": float(weights[int(term_index)]),
                }
            )
    return rows


def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def plot_topics(
    path: Path,
    model: LatentDirichletAllocation,
    terms: list[str],
    top_words: int,
    corpus_label: str,
) -> None:
    topic_count = len(model.components_)
    columns = 2
    rows = int(np.ceil(topic_count / columns))
    figure, axes = plt.subplots(rows, columns, figsize=(16, 4.5 * rows), squeeze=False)

    for topic_index, weights in enumerate(model.components_):
        axis = axes.flat[topic_index]
        top_indices = weights.argsort()[-top_words:]
        labels = [terms[int(index)] for index in top_indices]
        axis.barh(labels, weights[top_indices])
        axis.set_title(f"Topic {topic_index + 1}")

    for unused_axis in axes.flat[topic_count:]:
        unused_axis.set_visible(False)

    figure.suptitle(f"{corpus_label}: {topic_count} topics")
    figure.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(figure)


def run_experiment(
    matrix: Any,
    terms: list[str],
    issue_keys: list[str],
    output_root: Path,
    topic_count: int,
    alpha: float,
    eta: float,
    max_iterations: int,
    random_state: int,
    top_words: int,
    corpus_label: str,
) -> None:
    # Include the seed in the directory name so stability runs never overwrite
    # one another.
    experiment_dir = output_root / f"k{topic_count}_seed{random_state}"
    experiment_dir.mkdir(parents=True, exist_ok=True)

    model = LatentDirichletAllocation(
        n_components=topic_count,
        doc_topic_prior=alpha,
        topic_word_prior=eta,
        max_iter=max_iterations,
        learning_method="batch",
        random_state=random_state,
        n_jobs=-1,
    )
    distributions = model.fit_transform(matrix)

    keywords = topic_rows(model, terms, top_words)
    write_csv(
        experiment_dir / "topic_keywords.csv",
        keywords,
        ["topic", "rank", "term", "weight"],
    )

    assignment_rows: list[dict[str, Any]] = []
    for issue_key, probabilities in zip(issue_keys, distributions):
        dominant_index = int(np.argmax(probabilities))
        row: dict[str, Any] = {
            "issue_key": issue_key,
            "dominant_topic": dominant_index + 1,
            "dominant_probability": float(probabilities[dominant_index]),
        }
        row.update(
            {f"topic_{index + 1}_probability": float(value) for index, value in enumerate(probabilities)}
        )
        assignment_rows.append(row)

    probability_fields = [f"topic_{index + 1}_probability" for index in range(topic_count)]
    write_csv(
        experiment_dir / "issue_topic_proportions.csv",
        assignment_rows,
        ["issue_key", "dominant_topic", "dominant_probability", *probability_fields],
    )

    dominant_counts = np.bincount(np.argmax(distributions, axis=1), minlength=topic_count)
    count_rows = [
        {"topic": index + 1, "issue_count": int(count)}
        for index, count in enumerate(dominant_counts)
    ]
    write_csv(experiment_dir / "topic_issue_counts.csv", count_rows, ["topic", "issue_count"])

    metadata = {
        "corpus": corpus_label,
        "matrix_shape": list(matrix.shape),
        "topic_count": topic_count,
        "alpha": alpha,
        "eta": eta,
        "max_iterations": max_iterations,
        "random_state": random_state,
        "top_words": top_words,
        "perplexity": float(model.perplexity(matrix)),
    }
    (experiment_dir / "experiment.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    plot_topics(
        experiment_dir / "topic_keywords.png", model, terms, top_words, corpus_label
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--matrix",
        type=Path,
        default=Path("data/processed/document_term_matrix.npz"),
    )
    parser.add_argument(
        "--terms", type=Path, default=Path("data/processed/dtm_terms.json")
    )
    parser.add_argument(
        "--issue-order",
        type=Path,
        default=Path("data/processed/dtm_issue_order.csv"),
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/baseline_lda")
    )
    parser.add_argument("--corpus-label", default="week1_baseline")
    parser.add_argument("--topics", type=int, nargs="+", default=list(DEFAULT_TOPICS))
    parser.add_argument("--alpha", type=float, default=0.01)
    parser.add_argument("--eta", type=float, default=0.01)
    parser.add_argument("--max-iterations", type=int, default=100)
    parser.add_argument(
        "--random-states",
        type=int,
        nargs="+",
        default=[42],
        help="One or more seeds. Results are stored separately for stability checks.",
    )
    parser.add_argument("--top-words", type=int, default=20)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    matrix = load_npz(args.matrix)
    terms = load_terms(args.terms)
    issue_keys = load_issue_order(args.issue_order)
    validate_inputs(matrix, terms, issue_keys)

    for topic_count in args.topics:
        for random_state in args.random_states:
            run_experiment(
                matrix=matrix,
                terms=terms,
                issue_keys=issue_keys,
                output_root=args.output,
                topic_count=topic_count,
                alpha=args.alpha,
                eta=args.eta,
                max_iterations=args.max_iterations,
                random_state=random_state,
                top_words=args.top_words,
                corpus_label=args.corpus_label,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
