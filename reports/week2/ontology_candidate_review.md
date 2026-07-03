# Week 2 ontology candidate review

All 408 Week 1 candidates now have an explicit decision. These decisions have
**not** yet been applied to the corpus.

| Decision | Candidates |
|---|---:|
| Keep | 150 |
| Remove | 78 |
| Replace | 180 |

## Review policy

- Remove Rust cleaner markers because they repeatedly dominated baseline LDA topics.
- Remove `yarn` and `jira` because they identify the project/tracker rather than a design topic.
- Remove only clearly generic discourse words that obscured the baseline topics.
- Replace single-class exact ontology matches.
- Replace a small set of high-confidence Yarn component abbreviations and names.
- Keep unmatched technical terms instead of guessing an ontology class.
- Resolve multi-class matches only when sampled Yarn contexts support one meaning.

## Ambiguous ontology terms reviewed from Yarn contexts

| Term | Decision | Reason |
|---|---|---|
| `queue` | Keep | It can describe both a scheduler structure and a scheduling pattern. |
| `api` | Replace with Technology | Sampled issues consistently discuss an API technology/interface. |
| `client` | Replace with Component | Sampled issues use it as a client component. |
| `store` | Keep | It can mean a state-store component or the action of storing. |
| `rest` | Replace with Technology | Sampled issues use REST as an API technology. |
| `call` | Replace with Connector | Sampled contexts use it as a communication/action term. |
| `server` | Replace with Component | Sampled issues use it as a processing component. |
| `endpoint` | Replace with Component | Sampled issues discuss concrete scheduler/API endpoints. |
| `rpc` | Replace with Technology | Sampled issues use RPC as a communication technology. |
| `platform` | Replace with Technology | Sampled issues use it in a technology/platform sense. |
| `database` | Replace with Technology | Sampled issues discuss database backends/technology. |
| `stream` | Keep | Contexts mix streaming data, APIs, and ordinary stream actions. |

## Manual Yarn-specific replacements

The following high-frequency terms were absent from a single ontology class but
are sufficiently clear in this corpus:

| Terms | Replacement |
|---|---|
| `container`, `rm`, `scheduler`, `cluster`, `nm`, `nodemanager` | Component |

## Replacement totals

| Ontology class | Terms replaced |
|---|---:|
| Component | 45 |
| Connector | 35 |
| Connector Data | 13 |
| Pattern | 23 |
| Quality Attribute | 26 |
| Requirement | 12 |
| Technology | 26 |

The complete auditable decision table is `ontology_candidate_decisions.csv`.
Step 6 will apply this table to a separate corpus while preserving the Week 1
baseline.
