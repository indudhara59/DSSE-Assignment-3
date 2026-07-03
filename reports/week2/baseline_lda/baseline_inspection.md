# Week 2 baseline LDA inspection

## Experiment configuration

Both models use the unchanged Week 1 document-term matrix (`1545 x 6481`).

| Setting | Value |
|---|---:|
| Alpha | 0.01 |
| Eta | 0.01 |
| Maximum iterations | 100 |
| Random state | 42 |
| Reported words per topic | 20 |

## Eight-topic model

Perplexity: **1433.54**

| Topic | Issues | Provisional interpretation | Baseline observation |
|---:|---:|---|---|
| 1 | 158 | Timeline, event and log processing | Partly recognizable, but `simpleclassname`, `rm`, `yarn`, `need`, and other generic terms weaken it. |
| 2 | 113 | Files, logging and configuration/code changes | Weak and mixed; heavily affected by marker terms such as `simpleclassname`, `simplemethodorvariablename`, `methodorvariablename`, `versionnumber`, and `githublink`. |
| 3 | 227 | Queue scheduling and capacity policies | Clear and useful despite marker and generic terms. |
| 4 | 216 | Services and REST APIs | Recognizable, but `yarn`, marker terms, and generic verbs dilute it. |
| 5 | 75 | User/application entities and UI | Moderately recognizable; it is the smallest topic and needs representative-issue inspection later. |
| 6 | 197 | Resource and container allocation | Clear and useful, with some generic words. |
| 7 | 358 | Node/container support, Docker and federation | Mixed and the largest topic; `simpleclassname`, `jira`, `yarn`, `rm`, and generic terms are prominent. |
| 8 | 201 | Container/application lifecycle and restart failures | Clear and useful, although `nm`, `rm`, `need`, and `would` add noise. |

## Ten-topic model

Perplexity: **1441.34**

| Topic | Issues | Provisional interpretation | Baseline observation |
|---:|---:|---|---|
| 1 | 149 | Timeline, logging, web and cache data | Recognizable but mixed and affected by `simpleclassname`, `yarn`, `use`, and `need`. |
| 2 | 130 | Resource labels, node support and APIs | Mixed; markers and generic verbs prevent a confident label. |
| 3 | 180 | Implementation, interfaces and storage | Weak/general and marker-dominated. |
| 4 | 159 | Services, REST APIs, configuration and upgrades | Clear and useful, with some project and marker noise. |
| 5 | 53 | User/application entities and job flows | Moderately recognizable but small and somewhat mixed. |
| 6 | 142 | Resource/container placement and constraints | Clear and useful. |
| 7 | 237 | Docker/container federation and routing | Recognizable, but marker, project, and generic terms remain prominent. |
| 8 | 197 | Container lifecycle, restart and failure handling | Clear and useful. |
| 9 | 122 | Node scheduling, reservations and utilization | Clear and useful. |
| 10 | 176 | Queue scheduling, capacity and preemption policies | Clear and useful. |

## Baseline findings

- Both models produce several meaningful Yarn design topics, especially queue scheduling, resource allocation, services/APIs, federation, and container lifecycle.
- Cleaner markers repeatedly appear among the highest-weight terms. The strongest examples are `simpleclassname`, `methodorvariablename`, `simplemethodorvariablename`, `versionnumber`, and `githublink`.
- Project or subsystem terms such as `yarn`, `jira`, `rm`, `nm`, and `hadoop` frequently influence the topics.
- Generic words such as `use`, `need`, `add`, `new`, `would`, `one`, `make`, and `support` also reduce interpretability.
- The ten-topic model separates node scheduling from queue scheduling more clearly, but it also creates additional weak/mixed implementation topics.
- The eight-topic model has slightly lower training perplexity, but no final model should be selected at this stage. Coherence, ontology-adjusted results, representative issues, and stability checks are still required by later steps.

## Output integrity

- Both models contain exactly 1,545 unique issue assignments.
- Dominant-topic counts sum to 1,545 for each model.
- Every issue's topic probabilities sum to 1 within floating-point precision.
- Topic keyword tables and PNG plots were generated for both models.
