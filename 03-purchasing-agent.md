# AI purchasing agent

**An agent that works out what a café is about to run out of, drafts the supplier order and waits for a person to approve it.**

| | |
|---|---|
| **Client** | A café in Cyprus |
| **My role** | Discovery, architecture, evaluation, delivery |
| **Status** | Live pilot since December 2026 |
| **Stack** | Node.js, PostgreSQL, Claude API (text and vision), Poster POS API, Telegram, Railway |
| **Runnable idea** | [purchasing-agent-demo](purchasing-agent-demo/), with an eval |

## Problem

Ordering lived in the heads of two or three people and in a group chat. Order too little and a dish disappears from the menu. Order too much and it goes in the bin.
Stock figures in the till drift from reality, because write-offs and deliveries are entered late or not at all.

A forecast on top of wrong stock data is a confident wrong answer. So the agent had to handle messy inputs before it could be useful.

## Architecture

```mermaid
flowchart TD
    subgraph Inputs
        P["POS: sales, stock,<br/>recipes, deliveries"]
        C["Staff chat: text<br/>and photos"]
    end
    P --> E[("Append-only event log")]
    C --> U["Claude reads messages<br/>and write-off photos"]
    U --> K["Code validates product,<br/>unit and quantity"]
    K -- "unclear" --> Q["Asks staff<br/>one short question"]
    Q --> E
    K --> E
    E --> F["Usage model"]
    F --> D["Draft order"]
    D --> H{"Staff tap"}
    H -- "approve or edit" --> S["Order goes to supplier"]
    S --> R["Delivery confirmed"]
    R --> W["Write to POS"]
    W --> B{"Read back:<br/>does it match?"}
    B -- "yes" --> E
    B -- "no" --> X["Kill switch.<br/>Only a human resets it"]
```

## Decisions that mattered

**Events first, state second.** Every sale, delivery, write-off, message and tap goes into an append-only log. When a number looks wrong, I can replay how it came about.

**Shadow before action.** The agent started by only computing, while people ordered as before. Its drafts are compared with what the café really ordered. Rules that miss their target stay in shadow: the "will run out" alert reached 51.9% against a 70% target, so it is
not used for decisions.

**Every write is read back.** After writing a delivery into the POS, the agent reads it again and compares. A mismatch trips a kill switch that the code cannot reset. It has fired once on a false alarm, because the check itself read the wrong
field. Stopping was still the right behaviour.

**Real conversations as a regression test.** Before a deploy, 14 days of real chat messages run through the new code, and differences are reviewed.

**Designed for a second café.** Tenant ID in the data model and settings that cascade from café to category, supplier and ingredient. A new location should be configuration, not a fork.

**Respect the till.** One request per second and a circuit breaker, because a purchasing agent must never slow down the system that takes the money.

## Results

| Measure | Value | How measured |
|---|---|---|
| Draft vs. real order | 61 of 74 lines (82%) within 1 unit | One week, 7 to 13 December 2026 |
| Usage model error | WAPE 25.4%, bias +1.4% | Backtest: 12,136 item-days over 56 dates |
| Automated tests | 1,900+ | Full run, 24 December 2026 |

WAPE is the total absolute error divided by total real usage. Bias near zero means the model does not systematically over- or under-order.

**What this does not prove.** One week and one café is a promising pilot, not a trend. Savings and waste reduction have not been measured yet.

## The part that is not code

Staff do not fill in forms, but they do answer one clear question in the chat they already use. The agent is built around that.
