# Pipeline reviewer architecture

The reviewer runs after a job fails. It leaves the job's exit status intact. A developer decides which checks to perform.

```mermaid
flowchart TD
  A[Private job log] --> B[Bounded local reader]
  B --> C[Drop sensitive lines]
  C --> D[First recognized symptom]
  D -->|Unknown or offline| E[Local checklist]
  D -->|AI enabled and known| F[Fixed symptom and checklist only]
  F --> G[Model ranks checks]
  G --> H{Valid permutation?}
  H -->|No or unavailable| E
  H -->|Yes| I[Reorder local checks]
  I --> J[JSON report]
  E --> J
  J --> K[Optional Slack notification]
```

## Module contracts

| Module | Responsibility |
| --- | --- |
| collector | Stream the first 2 million decoded characters. Skip lines over 8,192 characters including the newline. |
| sanitizer | Replace sensitive lines before matching. All remaining text stays private. |
| classifier | Match rules in log order. Emit a fixed description and three reviewed checks. Never interpolate matches. |
| analyzer | Skip AI for unknowns. Optionally request a ranking with a 20-second client timeout and retries disabled. |
| validator | Accept a JSON object with only an order field containing each integer index once. |
| reporter | Deliver the resulting checklist as Slack plain text when requested. |
| cli | Parse options, open the local log and print JSON before optional delivery. |

## Extending the catalog

Add a pattern, fixed description and three checks to the classifier. Test a realistic match, a near miss and a match containing sensitive or adversarial text. Inspect the mocked provider request and report. Update the ranking contract before changing checklist length.

Future work includes distinguishing truncated input from a clean scan and measuring classification against labeled failure logs. See the [security model](security.md).
