# Step 9: Final LDA model selection

## Selected model

| Setting | Selected value |
|---|---|
| Corpus | Unchanged Week 1 baseline |
| Number of topics | 6 |
| Alpha | 0.01 |
| Eta | 0.01 |
| Maximum iterations | 100 |
| Random state | 42 |
| c_v coherence | 0.3556 |
| u_mass coherence | -1.9631 |
| Training perplexity | 1452.52 |

The selected outputs are in `k6_seed42`.

## Why six topics were selected

- Six topics produced the highest baseline c_v score among 3-10 topics.
- All six topics have meaningful numbers of issues (110-345); none is empty or
  extremely small.
- The model preserves recognizable distinctions between container lifecycle,
  logging/data, queue scheduling, services/APIs, Docker/local isolation, and
  resource allocation.
- Six topics were more stable than eight topics across seeds 42, 50, and 100.
- The ontology-adjusted models were rejected because broad ontology labels
  dominated and one topic absorbed 38-46% of all issues.

## Topic interpretation and size

| Topic | Issues | Provisional interpretation | Assessment |
|---:|---:|---|---|
| 1 | 328 | Container/node lifecycle, restart and heartbeat | Clear, though it overlaps slightly with resource allocation. |
| 2 | 220 | Logging, files, entities and data storage | More mixed than the other topics and affected by marker terms. |
| 3 | 265 | Queue scheduling, capacity, fairness and preemption | Clear and useful. |
| 4 | 345 | Services, clients, APIs, REST and timeline/web features | Broad but recognizable. |
| 5 | 110 | Docker, tasks, local files/disks and isolation | Clear and the smallest valid topic. |
| 6 | 277 | Resource/container allocation, memory and CPU | Clear and useful. |

## Stability comparison

Topic IDs were aligned across seeds by maximizing Jaccard similarity between
their top-20 keyword sets. Dominant-topic agreement was then calculated after
this alignment.

| Candidate | Compared seed | Mean matched keyword Jaccard | Dominant assignment agreement |
|---|---:|---:|---:|
| K6 | 50 | 0.399 | 35.7% |
| K6 | 100 | 0.474 | 39.7% |
| K8 | 50 | 0.388 | 28.0% |
| K8 | 100 | 0.351 | 29.3% |

The absolute stability is moderate rather than strong, reflecting noise in the
baseline vocabulary, but K6 is consistently more stable than K8.

## Why the alternatives were rejected

- **K3:** best baseline u_mass, but too coarse for the assignment's goal of
  identifying multiple design subjects.
- **K8:** near-best c_v and more detailed, but less stable and contains more
  fragmented/mixed topics.
- **K10:** lower c_v, weaker u_mass, and additional small or mixed topics.
- **Ontology-adjusted K8:** best adjusted c_v, but still below every baseline
  c_v score and heavily dominated by broad ontology tokens.

Coherence was not used alone. Topic meaning, issue distribution, duplication,
cross-seed stability, and general software-design relevance were considered.

