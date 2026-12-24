# POS ↔ card terminal bridge

**The cashier presses one button. The amount appears on the card terminal, and the order closes only after the payment is confirmed.**

| | |
|---|---|
| **Client** | A café in Cyprus |
| **My role** | Discovery, architecture, delivery, support |
| **Status** | In production since 31 August 2026 |
| **Stack** | Node.js, Express, Poster POS app, Viva Cloud Terminal API, Railway, Make, Telegram |
| **Runnable pattern** | [terminal-bridge-demo](https://github.com/Balibikini/terminal-bridge-demo) |

## Problem

The till and the card terminal did not talk to each other. Staff typed every amount twice, once in each. At rush hour that means typos, orders left open
after a successful payment, and an evening spent working out which system is right.

The obvious integration takes a day. The real problem is what happens when the network drops **after** the guest has tapped the card.

## Architecture

```mermaid
sequenceDiagram
    actor C as Cashier
    participant T as Till app (tablet)
    participant B as Bridge
    participant J as Journal
    participant V as Terminal API
    actor G as Guest

    C->>T: Press Card
    T->>B: Pay (receipt, amount)
    B->>J: Is this receipt already in progress?
    B->>V: Start sale
    V->>G: Show amount
    G->>V: Tap card
    loop until final
        T->>B: Status?
        B->>V: Status?
    end
    B->>J: Record result
    B-->>T: Approved
    T->>T: Close the order
    Note over B,J: Evening: reconciliation report to Telegram
```

## The hard part: what "no answer" means

A timeout is not a refusal. If the software treats it as one and retries, the guest pays twice.

| Situation | What the bridge does |
|---|---|
| Cashier taps Pay twice | Both requests share one session |
| Pay pressed again on an open receipt | Asks the terminal about the existing session first |
| Session still open, under 90 seconds | Returns the same session |
| Session older than 90 seconds | Aborts, checks again, and only then starts a new sale |
| Terminal API unreachable | Returns the old session and never starts a new sale |
| Amount changed | Replaces the old session instead of adding a second one |

The rule behind the table: **an extra minute of waiting is better than a double charge.**

## Built for a working café

- **Bypass mode.** If the integration misbehaves, it can be switched off and staff go back to typing the amount. The café never stops taking payments.
- **Test mode.** Approvals and declines can be simulated without a real card.
- **Rollback order in the runbook.** Bridge and till app depend on each other, so the document says which one goes back first and why.
- **Deploys only when the café is closed.**

## Results

| Measure | Value | How measured |
|---|---|---|
| Payment requests | 850+ in 7 days | Bridge journal, December 2026 |
| Time in production | Since 31 August 2026 | Deployment history |

**What this does not prove.** I did not time the evening reconciliation before the launch, so I make no claim about hours saved.

## What I would tell the next engineer

Write the failure table before the first line of code. Every row in it is a conversation with the owner about what they would rather have happen.
