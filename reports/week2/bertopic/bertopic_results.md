# Step 12: BERTopic results

BERTopic was run on cleaned `summary + description` text for all 1,545 Yarn
issues. It used semantic sentence embeddings rather than the sparse LDA matrix.

## Configuration

| Setting | Value |
|---|---|
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding dimensions | 384 |
| UMAP neighbors/components/min distance | 15 / 5 / 0.0 |
| UMAP metric and seed | cosine / 42 |
| HDBSCAN minimum cluster size | 30 |
| HDBSCAN minimum samples | 10 |
| Vectorizer n-grams | 1-2 |
| Top words | 15 |

## Discovered topics

| Topic | Label | Issues |
|---:|---|---:|
| 0 | Queue configuration and scheduling | 155 |
| 1 | Timeline service data and storage | 149 |
| 2 | Client APIs and compatibility | 127 |
| 3 | Container recovery and restart | 127 |
| 4 | Opportunistic container scheduling | 105 |
| 5 | Federation routing and subclusters | 82 |
| 6 | Node labels and placement constraints | 67 |
| 7 | Docker execution and isolation | 61 |
| 8 | Reservations and application priority | 50 |
| 9 | Log aggregation and files | 47 |
| 10 | YARN services and application catalog | 40 |
| 11 | Node health and resource information | 39 |
| -1 | Outliers | 496 |

BERTopic discovered **12 non-outlier topics**. The 496 outliers represent
**32.10%** of issues. Topic `-1` is retained because HDBSCAN could not assign
those issues confidently to a dense semantic cluster; it is not treated as a
normal topic.

## Representative examples

- Queue scheduling: YARN-7419, YARN-1864, YARN-2026
- Timeline service: YARN-2520, YARN-8314, YARN-8234
- Client/API compatibility: YARN-9000, YARN-7218, YARN-2879
- Container recovery: YARN-1367, YARN-73, YARN-1372
- Opportunistic scheduling: YARN-11002, YARN-9697, YARN-5220
- Federation: YARN-8186, YARN-3664, YARN-8900
- Node labels: YARN-2494, YARN-2744, YARN-2496
- Docker execution: YARN-3611, YARN-8643, YARN-7224
- Reservations: YARN-5330, YARN-5329, YARN-5328
- Log aggregation: YARN-6875, YARN-2082, YARN-11188
- YARN services/catalog: YARN-9414, YARN-5079, YARN-4793
- Node health: YARN-11003, YARN-9923, YARN-5078

Representative documents come from BERTopic's representative-document flags,
not merely the largest membership probabilities. HDBSCAN probabilities are
cluster-membership strengths and many well-inside-cluster issues receive 1.0.

## Interpretation

BERTopic produced more specific project-level clusters than LDA, including
separate topics for federation, node labels, Docker, opportunistic containers,
timeline storage, reservations, and log aggregation. The tradeoff is that
nearly one-third of issues remain outliers. This outlier rate and the narrower
topic scope must be considered when comparing BERTopic with LDA in Step 13.
