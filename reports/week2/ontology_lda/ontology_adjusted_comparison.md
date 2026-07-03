# Baseline versus ontology-adjusted LDA

The adjusted models use the same alpha (`0.01`), eta (`0.01`), iterations
(`100`), seed (`42`), and displayed word count (`20`) as the baseline models.

## Numerical comparison

| Topics | Baseline perplexity | Adjusted perplexity | Baseline largest topic | Adjusted largest topic |
|---:|---:|---:|---:|---:|
| 8 | 1433.54 | 756.61 | 358 issues (23.2%) | 709 issues (45.9%) |
| 10 | 1441.34 | 762.86 | 237 issues (15.3%) | 585 issues (37.9%) |

Perplexity decreased substantially. This is not sufficient evidence of a better
model: replacement reduced the vocabulary and made many documents share the
same seven ontology tokens, which makes the adjusted corpus easier to predict.

## Eight-topic adjusted model

| Topic | Issues | Provisional interpretation | Comparison with baseline |
|---:|---:|---|---|
| 1 | 23 | Queue hierarchy and capacity configuration | Clear subject, but extremely small compared with the baseline queue-scheduling topic. |
| 2 | 308 | General lifecycle/failure topic | All seven ontology classes dominate; less specific than the comparable baseline lifecycle topics. |
| 3 | 23 | Priority, requirements and health/documentation | Small and mixed. |
| 4 | 105 | Preemption, disk/image and federation | Somewhat recognizable but ontology-heavy. |
| 5 | 201 | Labels, placement, constraints and upgrades | Recognizable and potentially useful. |
| 6 | 95 | Timeline, storage, reservation and flow | Mixed; less clear than the baseline timeline topic. |
| 7 | 81 | Resource, memory and CPU allocation | Clear and useful. |
| 8 | 709 | Broad component/technology activity | Overly broad; all seven ontology classes dominate and almost 46% of issues fall here. |

## Ten-topic adjusted model

| Topic | Issues | Provisional interpretation | Comparison with baseline |
|---:|---:|---|---|
| 1 | 20 | Queue hierarchy and capacity/preemption | Clear but extremely small. |
| 2 | 270 | General lifecycle, restart and failure | Ontology-heavy and broad. |
| 3 | 34 | Requirements, storage and aggregation | Mixed and small. |
| 4 | 93 | GPU, disk, image and isolation | Clearer than its adjusted K8 counterpart. |
| 5 | 186 | Labels, placement, capacity and priority | Recognizable and useful. |
| 6 | 64 | Storage, queries, flows and tracking | Mixed. |
| 7 | 75 | Resource, memory and configuration | Recognizable but small. |
| 8 | 585 | Broad component/technology activity | Overly broad; all ontology classes dominate and almost 38% of issues fall here. |
| 9 | 61 | Allocation, scheduling, federation and reservation | Clear and useful. |
| 10 | 157 | Upgrade, capacity and resource management | Partly recognizable but ontology-heavy. |

## Did the topics improve?

The topics changed substantially, but the current full replacement strategy did
not consistently improve interpretability.

Improvements:

- Cleaner marker terms and project/tracker terms no longer dominate topics.
- Resource allocation, GPU/isolation, placement, queue hierarchy, and scheduling
  remain visible.
- Training perplexity is lower.

Problems introduced:

- `ontology_component` occurs 9,332 times and dominates most topics.
- Every adjusted topic has 3-7 ontology class labels among its top 20 terms.
- One broad topic absorbs 45.9% of issues in K8 and 37.9% in K10.
- Several detailed baseline distinctions were collapsed into generic ontology
  combinations.
- Very small topics appeared (20-34 issues), alongside one excessively large
  topic.

## Step 7 conclusion

Ontology replacement successfully removes obvious noise, but replacing all 180
approved terms with broad classes is too aggressive for this corpus. The result
is easier for LDA to predict but often less informative to a human reader.

No corpus revision or final-model choice is made in Step 7. Later coherence and
model-selection steps must consider this imbalance; a subsequent iteration may
retain marker/generic-term removal while limiting ontology replacement to more
specific classes or selected high-impact terms.
