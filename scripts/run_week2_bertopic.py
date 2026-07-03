#!/usr/bin/env python3
"""Run reproducible BERTopic analysis on cleaned Yarn issue text."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from bertopic import BERTopic
from hdbscan import HDBSCAN
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import CountVectorizer
from umap import UMAP


def load_documents(path: Path) -> tuple[list[str], list[str]]:
    keys: list[str] = []
    documents: list[str] = []
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            key = record.get("key")
            text = (record.get("text_cleaned") or "").strip()
            if not key or not text:
                raise ValueError(f"Missing key/text at {path}:{line_number}")
            keys.append(key)
            documents.append(text)
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate issue keys")
    return keys, documents


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", type=Path, default=Path("data/processed/yarn_text_cleaned.jsonl")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("reports/week2/bertopic")
    )
    parser.add_argument(
        "--embedding-model", default="sentence-transformers/all-MiniLM-L6-v2"
    )
    parser.add_argument("--min-topic-size", type=int, default=30)
    parser.add_argument("--random-state", type=int, default=42)
    parser.add_argument("--top-words", type=int, default=15)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    issue_keys, documents = load_documents(args.input)
    args.output.mkdir(parents=True, exist_ok=True)

    embedding_model = SentenceTransformer(args.embedding_model)
    embeddings = embedding_model.encode(
        documents,
        show_progress_bar=True,
        batch_size=32,
        normalize_embeddings=True,
    )
    umap_model = UMAP(
        n_neighbors=15,
        n_components=5,
        min_dist=0.0,
        metric="cosine",
        random_state=args.random_state,
        low_memory=True,
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=args.min_topic_size,
        min_samples=10,
        metric="euclidean",
        cluster_selection_method="eom",
        prediction_data=True,
    )
    vectorizer_model = CountVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
    )
    topic_model = BERTopic(
        embedding_model=embedding_model,
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer_model,
        top_n_words=args.top_words,
        min_topic_size=args.min_topic_size,
        calculate_probabilities=True,
        verbose=True,
    )
    topics, _probabilities = topic_model.fit_transform(documents, embeddings)
    document_info = topic_model.get_document_info(documents)
    topic_info = topic_model.get_topic_info()

    topic_rows: list[dict[str, Any]] = []
    keyword_rows: list[dict[str, Any]] = []
    for row in topic_info.to_dict(orient="records"):
        topic_id = int(row["Topic"])
        topic_rows.append(
            {
                "topic": topic_id,
                "issue_count": int(row["Count"]),
                "name": row.get("Name", ""),
                "representation": "|".join(row.get("Representation", [])),
                "is_outlier": topic_id == -1,
            }
        )
        if topic_id == -1:
            continue
        for rank, (term, weight) in enumerate(topic_model.get_topic(topic_id) or [], start=1):
            keyword_rows.append(
                {"topic": topic_id, "rank": rank, "term": term, "weight": float(weight)}
            )

    issue_rows: list[dict[str, Any]] = []
    for index, (key, document, topic_id) in enumerate(zip(issue_keys, documents, topics)):
        info = document_info.iloc[index]
        issue_rows.append(
            {
                "issue_key": key,
                "topic": int(topic_id),
                "topic_name": info.get("Name", ""),
                "probability": float(info.get("Probability", 0.0)),
                "is_representative": bool(info.get("Representative_document", False)),
                "text": document,
            }
        )

    representative_rows: list[dict[str, Any]] = []
    valid_topic_ids = sorted({int(topic) for topic in topics if int(topic) != -1})
    for topic_id in valid_topic_ids:
        topic_candidates = [row for row in issue_rows if row["topic"] == topic_id]
        model_representatives = [row for row in topic_candidates if row["is_representative"]]
        candidates = sorted(
            model_representatives or topic_candidates,
            key=lambda row: row["probability"],
            reverse=True,
        )[:3]
        for rank, row in enumerate(candidates, start=1):
            representative_rows.append(
                {
                    "topic": topic_id,
                    "rank": rank,
                    "issue_key": row["issue_key"],
                    "probability": row["probability"],
                    "text": row["text"],
                }
            )

    write_csv(
        args.output / "topic_info.csv",
        topic_rows,
        ["topic", "issue_count", "name", "representation", "is_outlier"],
    )
    write_csv(
        args.output / "topic_keywords.csv",
        keyword_rows,
        ["topic", "rank", "term", "weight"],
    )
    write_csv(
        args.output / "issue_topics.csv",
        issue_rows,
        ["issue_key", "topic", "topic_name", "probability", "is_representative", "text"],
    )
    write_csv(
        args.output / "representative_issues.csv",
        representative_rows,
        ["topic", "rank", "issue_key", "probability", "text"],
    )

    non_outlier_rows = [row for row in topic_rows if row["topic"] != -1]
    outlier_count = sum(row["issue_count"] for row in topic_rows if row["topic"] == -1)
    summary = {
        "input": str(args.input),
        "issue_count": len(issue_keys),
        "embedding_model": args.embedding_model,
        "embedding_dimensions": int(embeddings.shape[1]),
        "random_state": args.random_state,
        "min_topic_size": args.min_topic_size,
        "min_samples": 10,
        "topic_count_excluding_outliers": len(non_outlier_rows),
        "outlier_count": outlier_count,
        "outlier_percent": outlier_count / len(issue_keys) * 100,
    }
    (args.output / "bertopic_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )

    figure, axis = plt.subplots(figsize=(11, 6))
    display_rows = sorted(non_outlier_rows, key=lambda row: row["issue_count"], reverse=True)
    axis.bar([str(row["topic"]) for row in display_rows], [row["issue_count"] for row in display_rows])
    axis.set_xlabel("BERTopic topic")
    axis.set_ylabel("Assigned issues")
    axis.set_title("BERTopic issue counts (outliers excluded)")
    figure.tight_layout()
    figure.savefig(args.output / "topic_issue_counts.png", dpi=200)
    plt.close(figure)

    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
