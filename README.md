# Case studies

Three systems in depth, four in brief, and one demo you can run. Each page covers the problem, the architecture, the decisions, what broke,
and what the numbers do and do not prove.

| # | Case | Domain | The interesting part |
|---|---|---|---|
| 1 | [Event research engine](01-event-research-engine.md) | Data, own product | An LLM pipeline where the model never has the final word |
| 2 | [POS ↔ card terminal bridge](02-pos-terminal-bridge.md) | Payments, café | Never charging a guest twice on an unreliable network |
| 3 | [AI purchasing agent](03-purchasing-agent.md) | Operations, café | Earning the right to write into someone's till |

**Short write-ups:** [delivery orders → POS, real-estate sales agent, outreach agent, DanceProof platform](04-other-systems.md)

**Code you can run:** [purchasing-agent-demo](purchasing-agent-demo/), the core idea of case 3 with an eval of 16 cases.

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

- Clients are anonymous. Cases 2 and 3 and the delivery bridge were built for the same café in Cyprus.
- Client code is private. I am happy to walk through the architecture and decisions on a call.
- Every number says how it was measured. Where an effect was not measured, the page says so.
- Figures are as of 24 December 2026 unless a page gives another date.
- I build with Claude Code. Architecture, decisions, evaluation and rollout are mine.
