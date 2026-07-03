# DSSE Assignment 3 — Week 2 Topic Modeling Report

## Scope

Week 2 applies LDA and BERTopic to 1,545 Yarn design issues prepared during
Week 1. The objective is to answer:

> What topics emerge from LDA and BERTopic, what are their common keywords,
> and how many issues discuss each topic?

The Week 1 baseline corpus was preserved unchanged throughout the experiments.

## Data

- Issues: 1,545
- Baseline vocabulary: 6,481 terms
- Baseline document-term matrix: 1,545 × 6,481
- Baseline tokens: 77,982
- BERTopic input: cleaned issue summary plus description

## LDA methodology

Initial LDA experiments used 8 and 10 topics, alpha `0.01`, eta `0.01`, 100
iterations, seed `42`, and the top 20 words per topic. Perplexity was calculated
from the document-term matrix, and issue ordering came from the authoritative
Week 1 matrix-row mapping.

Models with 3–10 topics were evaluated using `c_v` and `u_mass` coherence.
Important candidates were also tested with seeds 42, 50, and 100.

### Coherence results

| Topics | Baseline c_v | Baseline u_mass | Ontology c_v | Ontology u_mass |
|---:|---:|---:|---:|---:|
| 3 | 0.3376 | -1.7271 | 0.2594 | -2.9113 |
| 4 | 0.3401 | -1.9155 | 0.2567 | -2.6220 |
| 5 | 0.3224 | -1.9959 | 0.2434 | -2.7020 |
| 6 | **0.3556** | -1.9631 | 0.2531 | -2.9899 |
| 7 | 0.3368 | -2.2339 | 0.2610 | -2.9587 |
| 8 | 0.3436 | -2.1992 | **0.2806** | -3.6187 |
| 9 | 0.3242 | -2.4048 | 0.2682 | -3.3313 |
| 10 | 0.3026 | -2.5484 | 0.2639 | -3.2570 |

The final LDA model uses the baseline corpus with six topics, alpha `0.01`, eta
`0.01`, 100 iterations, and seed `42`. It achieved the highest baseline `c_v`
and was more stable than K8 across repeated seeds.

## Ontology experiment

The ontology workbook yielded 408 review candidates. Every candidate received
an explicit keep, remove, or replace decision:

| Decision | Terms |
|---|---:|
| Replace | 180 |
| Remove | 78 |
| Keep | 150 |

The adjusted corpus retained all 1,545 issues and produced a 1,545 × 6,228
matrix. It removed 12,457 token occurrences, applied 18,442 single-token
replacements, and applied 62 multiword replacements.

The adjusted models had lower perplexity but worse coherence and interpretation.
`ontology_component` occurred 9,332 times, broad classes dominated most topics,
and one topic absorbed 38–46% of issues. Therefore, the adjusted corpus was not
selected for the final LDA model.

## Final LDA topics

| Topic | Label | Dominant issues | Mean dominant probability |
|---:|---|---:|---:|
| 1 | Cluster coordination and container lifecycle | 328 | 0.663 |
| 2 | Logging, files and operational data | 220 | 0.683 |
| 3 | Queue scheduling and capacity policies | 265 | 0.718 |
| 4 | Service frameworks and APIs | 345 | 0.703 |
| 5 | Container runtime and local execution | 110 | 0.660 |
| 6 | Resource requests and hardware allocation | 277 | 0.713 |

The average dominant-topic probability is 0.693. Using probability 0.20 as the
primary presence threshold, 992 issues (64.21%) contain at least two substantial
LDA topics. Thus, most issues have a recognizable dominant topic but commonly
combine it with another design concern.

## BERTopic methodology

BERTopic used `sentence-transformers/all-MiniLM-L6-v2` embeddings (384
dimensions), UMAP with 15 neighbors and seed 42, HDBSCAN with minimum cluster
size 30 and minimum samples 10, and unigram/bigram c-TF-IDF representations.

## BERTopic topics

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

BERTopic assigned 1,049 issues to 12 clusters and classified 496 issues
(32.10%) as outliers.

## LDA and BERTopic comparison

Both methods identify scheduling, container lifecycle, resource allocation,
service/API, runtime/Docker, and logging concerns.

BERTopic separates the broad LDA topics into narrower clusters. For example:

- LDA queue scheduling separates into queue configuration and reservations.
- LDA service frameworks/APIs separates into timeline storage, client APIs, and
  native services/application catalog.
- LDA resource allocation separates into opportunistic scheduling and node
  labels/placement constraints.
- LDA runtime separates into a focused Docker execution cluster.

Federation routing is the clearest BERTopic-specific topic without a direct
standalone LDA counterpart. Conversely, LDA better preserves broad cross-cutting
resource and coordination concerns and assigns every issue.

## Research Question 1 answer

LDA identifies six broad topics: cluster/container lifecycle, operational
logging and files, queue scheduling, service frameworks/APIs, container runtime,
and resource allocation. BERTopic identifies twelve narrower topics: queue
scheduling, timeline storage, client APIs, container recovery, opportunistic
scheduling, federation, node labels, Docker, reservations, log aggregation,
native services/catalog, and node health.

The common keywords reflect the shared areas: `queue`, `capacity`, `scheduler`,
`container`, `rm`, `nm`, `restart`, `resource`, `memory`, `cpu`, `service`,
`client`, `api`, `rest`, `docker`, `image`, `log`, and `file`.

LDA offers complete coverage and explicit topic mixtures. BERTopic offers more
specific semantic clusters but leaves 32.10% of issues as outliers. The methods
are complementary: LDA describes broad themes across the entire corpus, while
BERTopic highlights focused subcommunities of issues.

## Limitations

- Baseline LDA topics remain affected by marker and generic terms.
- LDA stability across seeds is moderate rather than strong.
- Broad ontology replacement over-compressed the vocabulary.
- BERTopic has a substantial outlier rate and depends on embedding/clustering
  parameters.
- Topic labels are reviewed human interpretations, not ground-truth classes.

## Main deliverables

- `reports/week2/final_model_evaluation/` — selected LDA and stability evidence
- `reports/week2/final_topic_analysis/` — issue-level LDA proportions
- `reports/week2/final_lda_topics/` — labels and representative issues
- `reports/week2/coherence/` — coherence scores and plots
- `reports/week2/ontology_lda/` — ontology-adjusted experiments
- `reports/week2/bertopic/` — BERTopic assignments, topics, and representatives
- `reports/week2/model_comparison/` — cross-model catalog, mapping, and heatmap
- `reports/week2/deliverable_manifest.csv` — checksums for key outputs

## Reproduction

Create a Python 3.12 environment and install `requirements-week2.txt`, then run:

```powershell
python scripts/run_week2_lda.py
python scripts/review_week2_ontology_candidates.py
python scripts/build_week2_ontology_corpus.py
python scripts/run_week2_coherence.py
python scripts/analyze_week2_topic_proportions.py
python scripts/label_week2_lda_topics.py
python scripts/run_week2_bertopic.py
python scripts/label_week2_bertopic.py
python scripts/compare_week2_topic_models.py
python scripts/finalize_week2_deliverables.py
```

