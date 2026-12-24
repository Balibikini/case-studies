# Real-estate sales agent

**An agent that answers property enquiries in chat, qualifies the lead, books a call and hands the manager a ready profile.**

| | |
|---|---|
| **Client** | A real-estate agency (anonymous) |
| **My role** | Discovery, architecture, delivery, handover |
| **Status** | In production in July 2026. This page describes that version |
| **Stack** | Make, Claude API with tool use, Airtable, WhatsApp Business API, Telegram, Meta Graph API, Google Calendar |

## Problem

Enquiries came in at any hour, in three languages, through several channels. One manager answered them. Serious buyers waited in the same queue as casual questions, and leads that went quiet stayed quiet.

## Architecture

```mermaid
flowchart TD
    subgraph Channels
        T["Telegram"]
        W["WhatsApp"]
        I["Instagram and Messenger<br/>(test accounts, pending Meta review)"]
        L["Landing page and<br/>lead ads"]
    end
    T & W & I --> G["Duplicate guard"]
    G --> A["Claude: reply + qualify_lead tool"]
    MEM[("Conversation memory")] <--> A
    CFG["Prompt and facts<br/>in Airtable"] --> A
    A --> CRM[("CRM in Airtable")]
    L --> CRM
    CRM --> V["VIP alert"]
    CRM --> B["Call booking<br/>and reminders"]
    CRM --> F["Follow-up touches"]
    CRM --> R["Daily and weekly reports"]
    V & R --> H["Manager"]
    MON["Health monitor"] -. "watches" .-> A
```

The agent talks in English, Russian and Hebrew. It asks about goal, budget, area and urgency, and scores the lead as VIP, hot, warm or cold.

## Decisions that mattered

**Structured output through a tool.** The model fills in a `qualify_lead` call instead of free text, so scoring, alerts and booking run on fields, not on parsing prose.

**Conversation memory and CRM are different things.** The raw dialogue lives in a fast store for the model. Airtable holds the state of the lead for people.

**Three ways to make a change, by risk.** Tone and facts are a text field the owner can edit. Client messages are a table. Only structural changes touch the workflows, with a backup and a regression run on a test bot.

**Cost is an architectural constraint.** The automation platform bills per step. One client message cost 12 operations and a full conversation about 140, so capacity could be calculated in advance. Checking less often and
removing repeated queries saved more than merging workflows, which I tested and rejected.

**Every trigger can fire twice.** Message, alert and post-call prompts each have their own guard key, so a repeated webhook does not become a repeated message.

**A handover for a non-technical owner.** The runbook goes from symptom to action: "the bot is silent in WhatsApp, check these three things in this order". The prompt is backed up every night.

## Results

| Measure | Value | How measured |
|---|---|---|
| Workflows in the running system | 16 | Handover checklist, 15 July 2026 |
| Background load after optimisation | About 215 to 280 operations a day | Estimate in the architecture notes, 14 July 2026 |

**What this does not prove.** I have no verified figures for conversion or revenue, so none are given here.

## What I would tell the next engineer

The two outages that hurt most had nothing to do with AI. The automation plan ran out of operations and everything stopped at once. Monitor the budget as closely as the bot.
