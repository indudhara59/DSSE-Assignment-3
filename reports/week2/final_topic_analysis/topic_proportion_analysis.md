# Step 10: Final LDA topic-proportion analysis

This analysis uses the selected baseline K6 model with seed 42.

## Topic prevalence

| Topic | Dominant issues | Percent | Mean probability | Issues with probability >= 0.20 |
|---:|---:|---:|---:|---:|
| 1 | 328 | 21.23% | 0.203 | 568 |
| 2 | 220 | 14.24% | 0.146 | 398 |
| 3 | 265 | 17.15% | 0.178 | 475 |
| 4 | 345 | 22.33% | 0.215 | 573 |
| 5 | 110 | 7.12% | 0.082 | 229 |
| 6 | 277 | 17.93% | 0.176 | 456 |

Topic 4 is the most common dominant topic. Topic 5 is the least common, but it
still dominates 110 issues and is substantially present in 229 issues.

## Dominant-topic confidence

| Confidence | Definition | Issues | Percent |
|---|---|---:|---:|
| Strong | Probability >= 0.70 | 667 | 43.17% |
| Moderate | 0.50-0.70 | 600 | 38.83% |
| Weak | Below 0.50 | 278 | 17.99% |

- Mean dominant probability: **0.6930**
- Median dominant probability: **0.6598**
- Minimum dominant probability: **0.2388**
- Maximum dominant probability: **0.9999**

Most issues have a reasonably identifiable dominant topic: 82.01% have a
dominant probability of at least 0.50.

## How many topics occur in one issue?

The primary topic-presence threshold is **0.20**. This is slightly higher than
the uniform six-topic probability of `1/6 = 0.1667`, so a topic must exceed a
neutral share before being counted as substantially present.

| Substantial topics (>= 0.20) | Issues | Percent |
|---:|---:|---:|
| 1 | 553 | 35.79% |
| 2 | 834 | 53.98% |
| 3 | 154 | 9.97% |
| 4 | 4 | 0.26% |

At this threshold, **992 issues (64.21%)** contain at least two substantial
topics. Two-topic mixtures are the most common outcome.

As a sensitivity check, threshold 0.10 identifies 1,191 mixed-topic issues
(77.09%). Because 0.10 is below the uniform probability, this secondary result
is intentionally more inclusive and should not replace the primary 0.20 result.

## Interpretation

The corpus is neither purely single-topic nor completely diffuse. Most issues
have one recognizable dominant topic, while nearly two-thirds also contain a
second substantial topic. This fits issue discussions that combine, for
example, a resource-allocation concern with a scheduling, lifecycle, or API
concern.
