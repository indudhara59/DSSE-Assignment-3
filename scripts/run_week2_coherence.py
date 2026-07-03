#!/usr/bin/env python3
"""Calculate corrected c_v and u_mass coherence for Week 2 LDA models."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from gensim.corpora import Dictionary
from gensim.models import CoherenceModel
from scipy.sparse import load_npz
from sklearn.decomposition import LatentDirichletAllocation


def load_token_lists(path: Path) -> list[list[str]]:
    texts = []
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            tokens = record.get("tokens")
            if not isinstance(tokens, list):
                raise ValueError(f"Missing tokens at {path}:{line_number}")
            texts.append(tokens)
    return texts


def load_terms(path: Path) -> list[str]:
    terms = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(terms, list):
        raise ValueError(f"Expected a JSON list in {path}")
    return terms


def evaluate_corpus(
    label: str,
    token_path: Path,
    matrix_path: Path,
    terms_path: Path,
    topic_counts: list[int],
    alpha: float,
    eta: float,
    max_iterations: int,
    random_state: int,
    top_words: int,
) -> tuple[list[dict[str, Any]], dict[str, list[list[str]]]]:
    texts = load_token_lists(token_path)
    matrix = load_npz(matrix_path)
    terms = load_terms(terms_path)
    if matrix.shape != (len(texts), len(terms)):
        raise ValueError(
            f"{label}: matrix {matrix.shape} does not match "
            f"{len(texts)} documents and {len(terms)} terms"
        )

    dictionary = Dictionary(texts)
    corpus = [dictionary.doc2bow(text) for text in texts]
    results: list[dict[str, Any]] = []
    keywords: dict[str, list[list[str]]] = {}

    for topic_count in topic_counts:
        print(f"{label}: fitting {topic_count} topics", flush=True)
        model = LatentDirichletAllocation(
            n_components=topic_count,
            doc_topic_prior=alpha,
            topic_word_prior=eta,
            max_iter=max_iterations,
            learning_method="batch",
            random_state=random_state,
            n_jobs=-1,
        )
        model.fit(matrix)
        topic_words = [
            [terms[int(index)] for index in weights.argsort()[-top_words:][::-1]]
            for weights in model.components_
        ]
        keywords[str(topic_count)] = topic_words

        cv = CoherenceModel(
            topics=topic_words,
            texts=texts,
            dictionary=dictionary,
            coherence="c_v",
            processes=1,
        ).get_coherence()
        umass = CoherenceModel(
            topics=topic_words,
            corpus=corpus,
            dictionary=dictionary,
            coherence="u_mass",
        ).get_coherence()
        results.append(
            {
                "corpus": label,
                "topic_count": topic_count,
                "c_v": float(cv),
                "u_mass": float(umass),
                "perplexity": float(model.perplexity(matrix)),
            }
        )
        print(
            f"{label}: k={topic_count}, c_v={cv:.4f}, "
            f"u_mass={umass:.4f}",
            flush=True,
        )
    return results, keywords


def write_results(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file, fieldnames=["corpus", "topic_count", "c_v", "u_mass", "perplexity"]
        )
        writer.writeheader()
        writer.writerows(rows)


def plot_metric(path: Path, rows: list[dict[str, Any]], metric: str, title: str) -> None:
    figure, axis = plt.subplots(figsize=(9, 6))
    labels = sorted({row["corpus"] for row in rows})
    for label in labels:
        selected = sorted(
            (row for row in rows if row["corpus"] == label),
            key=lambda row: row["topic_count"],
        )
        axis.plot(
            [row["topic_count"] for row in selected],
            [row[metric] for row in selected],
            marker="o",
            label=label,
        )
    axis.set_xlabel("Number of topics")
    axis.set_ylabel(metric)
    axis.set_title(title)
    axis.set_xticks(sorted({row["topic_count"] for row in rows}))
    axis.grid(alpha=0.3)
    axis.legend()
    figure.tight_layout()
    figure.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(figure)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic-start", type=int, default=3)
    parser.add_argument("--topic-limit", type=int, default=10)
    parser.add_argument("--alpha", type=float, default=0.01)
    parser.add_argument("--eta", type=float, default=0.01)
    parser.add_argument("--max-iterations", type=int, default=100)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--top-words", type=int, default=20)
    parser.add_argument("--output", type=Path, default=Path("reports/week2/coherence"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    topic_counts = list(range(args.topic_start, args.topic_limit + 1))
    corpora = [
        (
            "baseline",
            Path("data/processed/yarn_tokens.jsonl"),
            Path("data/processed/document_term_matrix.npz"),
            Path("data/processed/dtm_terms.json"),
        ),
        (
            "ontology_adjusted",
            Path("data/processed/week2_ontology/yarn_tokens_ontology.jsonl"),
            Path("data/processed/week2_ontology/document_term_matrix_ontology.npz"),
            Path("data/processed/week2_ontology/dtm_terms_ontology.json"),
        ),
    ]

    all_results: list[dict[str, Any]] = []
    all_keywords: dict[str, dict[str, list[list[str]]]] = {}
    for label, tokens, matrix, terms in corpora:
        results, keywords = evaluate_corpus(
            label=label,
            token_path=tokens,
            matrix_path=matrix,
            terms_path=terms,
            topic_counts=topic_counts,
            alpha=args.alpha,
            eta=args.eta,
            max_iterations=args.max_iterations,
            random_state=args.random_state,
            top_words=args.top_words,
        )
        all_results.extend(results)
        all_keywords[label] = keywords

    args.output.mkdir(parents=True, exist_ok=True)
    write_results(args.output / "coherence_scores.csv", all_results)
    (args.output / "topic_keywords.json").write_text(
        json.dumps(all_keywords, indent=2) + "\n", encoding="utf-8"
    )
    plot_metric(
        args.output / "coherence_cv.png",
        all_results,
        "c_v",
        "c_v coherence by number of topics (higher is better)",
    )
    plot_metric(
        args.output / "coherence_umass.png",
        all_results,
        "u_mass",
        "u_mass coherence by number of topics (closer to zero is better)",
    )

    best = {}
    for label, *_ in corpora:
        selected = [row for row in all_results if row["corpus"] == label]
        best[label] = {
            "best_c_v": max(selected, key=lambda row: row["c_v"]),
            "best_u_mass": max(selected, key=lambda row: row["u_mass"]),
        }
    summary = {
        "topic_counts": topic_counts,
        "alpha": args.alpha,
        "eta": args.eta,
        "max_iterations": args.max_iterations,
        "random_state": args.random_state,
        "top_words_for_coherence": args.top_words,
        "best_models": best,
    }
    (args.output / "coherence_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(best, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
