# Case studies

Seven systems I designed and took into production, written up the way I would hand them over: the problem, the architecture,
the decisions that mattered, what broke, and what the numbers do and do not prove.

| # | Case | Domain | The interesting part |
|---|---|---|---|
| 1 | [Event research engine](01-event-research-engine.md) | Data, own product | An LLM pipeline where the model never has the final word |
| 2 | [POS ↔ card terminal bridge](02-pos-terminal-bridge.md) | Payments, café | Never charging a guest twice on an unreliable network |
| 3 | [AI purchasing agent](03-purchasing-agent.md) | Operations, café | Earning the right to write into someone's till |
| 4 | [Delivery orders → POS](04-delivery-orders-to-pos.md) | Integration, café | An order is never lost silently |
| 5 | [Real-estate sales agent](05-real-estate-sales-agent.md) | Sales, agency | Several chat channels, one memory, a metered budget |
| 6 | [Outreach agent](06-outreach-agent.md) | Growth, own product | A self-improving loop that cannot improvise |
| 7 | [DanceProof platform](07-danceproof-platform.md) | Product, own | From a no-code start to owned infrastructure |

## The pattern they share

```mermaid
flowchart LR
    I["Real-world input"] --> M["Model proposes"]
    M --> C["Code checks"]
    C -- "fails" --> X["Stop and say why"]
    C -- "passes" --> H["Human approves"]
    H --> W["Write"]
    W --> V["Read back"]
    V -- "mismatch" --> K["Kill switch"]
    V -- "match" --> L["Log and measure"]
    L -. "evals" .-> M
```

Not every system needs every box. The more expensive a mistake is, the more of them it gets.

## Ground rules for these pages

- Clients are anonymous. Cases 2, 3 and 4 were built for the same café in Cyprus.
- The code is private. I am happy to walk through the architecture and decisions on a call.
- Every number says how it was measured. Where an effect was not measured, the page says so.
- Figures are as of 24 December 2026 unless a page gives another date.
- I build with Claude Code. Architecture, decisions, evaluation and rollout are mine.
