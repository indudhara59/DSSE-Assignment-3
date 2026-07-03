# Week 2 coherence results

All models use alpha `0.01`, eta `0.01`, 100 iterations, random state `42`,
and the top 20 words per topic. Coherence is calculated from the actual token
lists for all 1,545 issues.

## Scores

| Topics | Baseline c_v | Baseline u_mass | Adjusted c_v | Adjusted u_mass |
|---:|---:|---:|---:|---:|
| 3 | 0.3376 | -1.7271 | 0.2594 | -2.9113 |
| 4 | 0.3401 | -1.9155 | 0.2567 | -2.6220 |
| 5 | 0.3224 | -1.9959 | 0.2434 | -2.7020 |
| 6 | **0.3556** | -1.9631 | 0.2531 | -2.9899 |
| 7 | 0.3368 | -2.2339 | 0.2610 | -2.9587 |
| 8 | 0.3436 | -2.1992 | **0.2806** | -3.6187 |
| 9 | 0.3242 | -2.4048 | 0.2682 | -3.3313 |
| 10 | 0.3026 | -2.5484 | 0.2639 | -3.2570 |

Higher `c_v` is better. For `u_mass`, a value closer to zero is better.

## Best scores

| Corpus | Best c_v | Best u_mass |
|---|---|---|
| Baseline | 6 topics: 0.3556 | 3 topics: -1.7271 |
| Ontology-adjusted | 8 topics: 0.2806 | 4 topics: -2.6220 |

## Interpretation

- The baseline corpus has higher `c_v` coherence at every tested topic count.
- The baseline corpus also has better (less negative) `u_mass` coherence at
  every tested topic count.
- Baseline c_v reaches its maximum at six topics. Eight topics is the next
  strongest among the larger models and remains useful for comparison.
- Adjusted c_v reaches its maximum at eight topics, but this score is still
  lower than every baseline score.
- The very low adjusted u_mass score at eight topics reflects weak
  document-level co-occurrence among many top words, despite its lower
  perplexity.
- These results support the Step 7 qualitative finding: broad ontology
  replacement made the corpus easier to predict but made its topics less
  semantically coherent.

No final model is selected in Step 8. Coherence supplies evidence for Step 9,
where topic meaning, duplication, size, and stability must also be considered.
