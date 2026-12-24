# Outreach agent

**An agent that reads campaign results, proposes one change to the email, tests it against hard rules and hands a person a draft.**

| | |
|---|---|
| **Owner** | DanceProof, the product I co-founded |
| **My role** | Architecture, prompts, guardrails, operations |
| **Status** | Ran in November and December 2026, currently paused |
| **Stack** | Python (standard library only), Claude API, Supabase Edge Functions, GitHub Actions, SMTP and IMAP |

## Problem

We invite dance studios to claim their page. "Let AI write the emails" is how a small company burns its domain and its name. I wanted a system that learns from results but has no way to send anything on its own, and whose
drafts cannot carry an invented promise or link past the checks.

## Architecture

```mermaid
flowchart TD
    DB[("Campaign data")] --> R["SQL report:<br/>what worked"]
    R --> P["Model proposes<br/>ONE change"]
    P --> C{"Code checks: claims,<br/>links, digits, length"}
    C -- "fail" --> X["Rejected and logged"]
    C -- "pass" --> V{"Independent<br/>verifier prompt"}
    V -- "fail" --> X
    V -- "pass" --> D["Draft"]
    D --> H{"Human approves"}
    H --> S["Send"]
    S --> DB
    IN["Replies"] --> RED["Strip emails, phones,<br/>links, handles"]
    RED --> CL["Model returns<br/>a category only"]
    CL --> RULE["Database rules act<br/>(for example, stop contact)"]
    RULE --> DB
```

## Decisions that mattered

**The agent has three verbs.** A gateway function lets it read the report, save a draft and write to the journal. It never holds a database key, so "delete" and "send" do not exist for it.

**One change at a time.** Rewriting the whole email gives a better-looking text and teaches nothing. A single change can be credited or blamed.

**Replies are hostile input.** An incoming email can contain "ignore your instructions". The text is passed as marked data, the model may only return a category, and database rules decide what happens.

**Less personal data by design.** Addresses, phones, links and handles are removed before the text reaches the model.

**No dependencies.** The agent runs on Python's standard library: less to patch, less to trust.

## Results

| Measure | Value | How measured |
|---|---|---|
| Emails sent | 1,565 | Campaign database |
| Studios and teachers contacted | 928 in 13 countries | Same |
| Opened their personal page | 111 | Same |
| Profiles approved | 17 | Same |

**What this does not prove.** Conversion is low, and I present this as a safe system rather than a growth success.

## What I would tell the next engineer

Decide what the agent must be unable to do, and take those abilities away in infrastructure. A prompt is a request. A missing permission is a guarantee.
