#!/usr/bin/env python3
"""Build a separate ontology-adjusted corpus from reviewed Week 2 decisions."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from scipy.sparse import csr_matrix, save_npz

from create_ontology_candidates import load_ontology_terms


def ontology_token(class_name: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "_", class_name.lower()).strip("_")
    return f"ontology_{normalized}"


def load_decisions(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    decisions = {row["token"]: row for row in rows}
    if len(decisions) != len(rows):
        raise ValueError(f"Duplicate tokens in {path}")
    if any(row["decision"] not in {"remove", "replace", "keep"} for row in rows):
        raise ValueError(f"Unresolved decision in {path}")
    if any(row["decision"] == "replace" and not row["replacement_class"] for row in rows):
        raise ValueError(f"Replacement without a class in {path}")
    return decisions


def load_records(path: Path) -> list[dict[str, Any]]:
    records = []
    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            record = json.loads(line)
            if "key" not in record or not isinstance(record.get("tokens"), list):
                raise ValueError(f"Invalid token record at {path}:{line_number}")
            records.append(record)
    return records


def build_phrase_map(ontology_path: Path) -> dict[tuple[str, ...], str]:
    """Return only unambiguous, exact, multi-token ontology phrases."""
    term_to_classes = load_ontology_terms(ontology_path)
    phrases: dict[tuple[str, ...], str] = {}
    for term, classes in term_to_classes.items():
        parts = tuple(term.split())
        if len(parts) < 2 or len(classes) != 1:
            continue
        phrases[parts] = next(iter(classes))
    return phrases


def apply_to_tokens(
    tokens: list[str],
    decisions: dict[str, dict[str, str]],
    phrase_map: dict[tuple[str, ...], str],
    phrase_lengths: list[int],
    statistics: Counter[str],
) -> list[str]:
    adjusted: list[str] = []
    index = 0
    while index < len(tokens):
        phrase_match: tuple[tuple[str, ...], str] | None = None
        for length in phrase_lengths:
            phrase = tuple(tokens[index : index + length])
            if len(phrase) == length and phrase in phrase_map:
                phrase_match = (phrase, phrase_map[phrase])
                break

        if phrase_match is not None:
            phrase, class_name = phrase_match
            adjusted.append(ontology_token(class_name))
            statistics["phrase_replacements"] += 1
            statistics[f"phrase:{' '.join(phrase)}->{class_name}"] += 1
            index += len(phrase)
            continue

        token = tokens[index]
        decision = decisions.get(token)
        if decision is None or decision["decision"] == "keep":
            adjusted.append(token)
            statistics["kept_occurrences"] += 1
        elif decision["decision"] == "remove":
            statistics["removed_occurrences"] += 1
            statistics[f"removed:{token}"] += 1
        else:
            class_name = decision["replacement_class"]
            adjusted.append(ontology_token(class_name))
            statistics["single_token_replacements"] += 1
            statistics[f"replaced:{token}->{class_name}"] += 1
        index += 1
    return adjusted


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def create_matrix(records: list[dict[str, Any]]) -> tuple[csr_matrix, list[str], Counter[str], Counter[str]]:
    totals: Counter[str] = Counter()
    document_frequency: Counter[str] = Counter()
    for record in records:
        tokens = record["tokens"]
        totals.update(tokens)
        document_frequency.update(set(tokens))

    terms = sorted(totals)
    term_index = {term: index for index, term in enumerate(terms)}
    row_indices: list[int] = []
    column_indices: list[int] = []
    values: list[int] = []
    for row_index, record in enumerate(records):
        counts = Counter(record["tokens"])
        for term, count in counts.items():
            row_indices.append(row_index)
            column_indices.append(term_index[term])
            values.append(count)

    matrix = csr_matrix(
        (values, (row_indices, column_indices)),
        shape=(len(records), len(terms)),
        dtype="int32",
    )
    return matrix, terms, totals, document_frequency


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--tokens", type=Path, default=Path("data/processed/yarn_tokens.jsonl")
    )
    parser.add_argument(
        "--decisions",
        type=Path,
        default=Path("reports/week2/ontology_candidate_decisions.csv"),
    )
    parser.add_argument(
        "--ontology", type=Path, default=Path("data/input/ontology_sheet.xlsx")
    )
    parser.add_argument(
        "--output-dir", type=Path, default=Path("data/processed/week2_ontology")
    )
    parser.add_argument(
        "--text-dir", type=Path, default=Path("data/txtfiles_week2_ontology/Yarn")
    )
    parser.add_argument(
        "--summary",
        type=Path,
        default=Path("reports/week2/ontology_corpus_summary.json"),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_records = load_records(args.tokens)
    decisions = load_decisions(args.decisions)
    phrase_map = build_phrase_map(args.ontology)
    phrase_lengths = sorted({len(phrase) for phrase in phrase_map}, reverse=True)
    statistics: Counter[str] = Counter()

    adjusted_records = []
    for record in source_records:
        adjusted_tokens = apply_to_tokens(
            record["tokens"], decisions, phrase_map, phrase_lengths, statistics
        )
        adjusted_records.append(
            {
                **record,
                "tokens": adjusted_tokens,
                "token_count": len(adjusted_tokens),
                "source_token_count": len(record["tokens"]),
            }
        )

    matrix, terms, totals, document_frequency = create_matrix(adjusted_records)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_jsonl(args.output_dir / "yarn_tokens_ontology.jsonl", adjusted_records)
    save_npz(args.output_dir / "document_term_matrix_ontology.npz", matrix)
    (args.output_dir / "dtm_terms_ontology.json").write_text(
        json.dumps(terms, indent=2) + "\n", encoding="utf-8"
    )

    order_rows = [
        {"row_index": index, "key": record["key"], "token_count": record["token_count"]}
        for index, record in enumerate(adjusted_records)
    ]
    write_csv(
        args.output_dir / "dtm_issue_order_ontology.csv",
        order_rows,
        ["row_index", "key", "token_count"],
    )
    vocabulary_rows = [
        {
            "token": term,
            "total_count": totals[term],
            "document_frequency": document_frequency[term],
        }
        for term in sorted(terms, key=lambda item: (-totals[item], item))
    ]
    write_csv(
        args.output_dir / "vocabulary_ontology.csv",
        vocabulary_rows,
        ["token", "total_count", "document_frequency"],
    )

    args.text_dir.mkdir(parents=True, exist_ok=True)
    for record in adjusted_records:
        (args.text_dir / f"{record['key']}.txt").write_text(
            "\n".join(record["tokens"]) + ("\n" if record["tokens"] else ""),
            encoding="utf-8",
        )

    phrase_details = {
        key.removeprefix("phrase:"): count
        for key, count in statistics.items()
        if key.startswith("phrase:")
    }
    summary = {
        "source": str(args.tokens),
        "issue_count": len(adjusted_records),
        "matrix_shape": list(matrix.shape),
        "source_vocabulary_size": len({token for r in source_records for token in r["tokens"]}),
        "adjusted_vocabulary_size": len(terms),
        "source_token_count": sum(len(record["tokens"]) for record in source_records),
        "adjusted_token_count": sum(record["token_count"] for record in adjusted_records),
        "empty_documents": sum(not record["tokens"] for record in adjusted_records),
        "removed_occurrences": statistics["removed_occurrences"],
        "single_token_replacements": statistics["single_token_replacements"],
        "phrase_replacements": statistics["phrase_replacements"],
        "distinct_matched_phrases": len(phrase_details),
        "matched_phrases": dict(sorted(phrase_details.items())),
        "ontology_tokens": {
            term: totals[term] for term in terms if term.startswith("ontology_")
        },
        "baseline_files_modified": False,
    }
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
