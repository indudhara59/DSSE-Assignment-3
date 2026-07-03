# Step 13: LDA and BERTopic comparison

## Overall comparison

| Property | LDA | BERTopic |
|---|---|---|
| Input | Preprocessed token-count matrix | Cleaned summary + description embeddings |
| Topics | 6 | 12 non-outlier topics |
| Issues assigned | 1,545 (100%) | 1,049 (67.90%) |
| Outliers | None | 496 (32.10%) |
| Topic style | Broad, overlapping design themes | Narrower, project-specific semantic clusters |
| Multiple topics per issue | Explicit probability mixture | One HDBSCAN cluster or outlier |

LDA gives complete coverage and models mixed-topic issues. BERTopic produces
more specific and often more immediately interpretable clusters, but leaves
nearly one-third of issues unclustered.

## Corresponding topics

| LDA topic | BERTopic topic(s) | Relationship |
|---|---|---|
| 1. Cluster coordination and container lifecycle | 3. Container recovery; 11. Node health | BERTopic separates recovery/restart and health concerns from the broader lifecycle theme. |
| 2. Logging, files and operational data | 9. Log aggregation | BERTopic extracts a focused log cluster from LDA's mixed operational-data topic. |
| 3. Queue scheduling and capacity policies | 0. Queue scheduling; 8. Reservations/priority | BERTopic separates core queue configuration from reservation and priority mechanisms. |
| 4. Service frameworks and APIs | 1. Timeline service; 2. Client APIs; 10. Services/catalog | One broad LDA service topic becomes three BERTopic clusters. |
| 5. Container runtime and local execution | 7. Docker execution | BERTopic isolates Docker/image/executor issues from the wider runtime topic. |
| 6. Resource requests and hardware allocation | 4. Opportunistic scheduling; 6. Node labels | BERTopic separates opportunistic allocation from labels and placement constraints. |

The strongest issue-assignment overlap is between LDA queue scheduling and
BERTopic queue scheduling: 111 shared issues, with Jaccard similarity 0.359.
Other Jaccard values are lower because LDA topics are broad mixtures while
BERTopic clusters are narrower subsets.

## Common topics and keywords

- **Queue scheduling:** `queue`, `capacity`, `scheduler`, `fair`, `preemption`,
  `resource`.
- **Container lifecycle/recovery:** `container`, `rm`, `nm`, `restart`, `state`,
  `node`.
- **Resource allocation:** `resource`, `container`, `memory`, `cpu`,
  `scheduling`, `cluster`.
- **Services and APIs:** `service`, `client`, `api`, `rest`, `web`, `timeline`.
- **Docker/runtime:** `docker`, `container`, `image`, `executor`, `isolation`,
  `launch`.
- **Logging/files:** `log`, `aggregation`, `file`, `files`, `controller`,
  `directory`.

## Topics unique or more visible in BERTopic

BERTopic makes several narrower subjects independently visible:

- Federation routing and subclusters
- Timeline service storage
- Opportunistic container scheduling
- Node labels and placement constraints
- Reservations and application priority
- Application catalog/native YARN services
- Node health checking

Federation routing is the clearest BERTopic-specific topic: it does not have a
direct standalone LDA counterpart. The other narrow topics occur inside broader
LDA themes.

## Topics more visible in LDA

LDA better represents cross-cutting, mixed themes such as general resource
requests/hardware allocation and broad cluster coordination. These concerns are
distributed among multiple BERTopic clusters or its outlier group rather than
appearing as one semantic cluster.

## Effect of ontology replacement on LDA

Ontology replacement did not improve the selected LDA result:

- Baseline coherence was higher for every tested topic count.
- Broad ontology tokens dominated the adjusted models.
- One adjusted topic absorbed 38-46% of issues.
- Detailed distinctions collapsed into generic ontology-class combinations.

Therefore, the final comparison uses baseline K6 LDA, while retaining the
ontology experiment as evidence that aggressive abstraction was unsuitable.

## Research Question 1 answer

LDA identifies six broad themes: cluster/container lifecycle, operational
logging and files, queue scheduling, service frameworks/APIs, container runtime,
and resource allocation. BERTopic identifies twelve narrower themes, including
queue scheduling, timeline storage, client APIs, recovery, opportunistic
scheduling, federation, node labels, Docker, reservations, log aggregation,
native services/catalog, and node health.

The models agree on the major scheduling, lifecycle, allocation, service,
runtime, and logging areas. BERTopic provides more specific subtopics and cleaner
semantic labels, while LDA provides full corpus coverage and explicit topic
mixtures. The two methods are complementary rather than interchangeable.
