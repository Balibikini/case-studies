# Event research engine

**An LLM pipeline that finds dance events on the open web, checks them against the source page and queues them for human moderation.**

| | |
|---|---|
| **Owner** | DanceProof, the product I co-founded |
| **My role** | Architecture, evaluation, operations |
| **Period** | Since October 2026 |
| **Stack** | Python, LangGraph, Claude API, Gemini with Google Search, PostgreSQL (Supabase), Railway |
| **Scale** | 35,000+ candidates, 4,400+ domains, 30 countries enabled |

## Problem

Dance events live on thousands of small websites, in dozens of languages, in no common format. Collecting them by hand
does not scale. Collecting them carelessly is worse: a dancer who travels to an event that was cancelled, or
never existed, does not come back.

So the goal was "find events **and be able to prove each one**".

## Architecture

```mermaid
flowchart TD
    subgraph Discover
        G["Gemini + Google Search"] --> S[("Source registry")]
        P["30 country packs"] --> G
    end
    S --> Q["Crawl queue, ranked by<br/>what each source has yielded"]
    Q --> F["Polite fetch: robots.txt,<br/>5 s per host, do-not-crawl list"]
    subgraph Verify["Verification graph (LangGraph)"]
        F --> E["Extract with Claude Haiku"]
        E --> V["Verify in code:<br/>date, place, evidence"]
        V --> D["Deduplicate"]
        D --> R{"Decide"}
    end
    R -- "duplicate or invalid" --> X["Rejected, with a reason"]
    R -- "unclear" --> N["Needs review"]
    R -- "passes" --> B["Publish function<br/>(status: pending)"]
    B --> M["Human moderator"]
    M --> A[("Live catalogue")]
    M -. "rejections" .-> L["Learning loop:<br/>proposes rules in shadow"]
    L -. "owner enables" .-> V
```

## Decisions that mattered

**The model never has the final word.** Claude extracts fields. Code checks them, and a quote used as evidence has to exist
on the fetched page. The decision step is plain logic that can be read and tested.

**The database enforces the boundary.** The engine's role can write only to its own `research` schema. The single way into the
product is one database function, and it always creates a *pending* record. A prompt bug cannot publish anything.

**Auto-approval was built, tested and switched off.** I added a second, independent LLM checker to approve the easy cases. The limit for wrongly
approved events was 5%. The test showed 22%, so every event still goes to a person.

**Strategies compete in shadow.** A new extraction or ranking strategy runs beside the current one and is judged only on the cases where they
disagree. Code can reject a challenger. Only the owner can promote one.

**The engine cannot touch its own exam.** The monthly evaluation uses frozen dates and data, repeats each run to catch
lucky passes, and stores results through a separate insert-only role.

**Every euro is accounted for.** Model calls carry idempotency keys and are recorded against a monthly budget.

## Results

| Measure | Value | How measured |
|---|---|---|
| Candidates processed | 35,000+ | Production database, 23 Oct to 24 Dec 2026 |
| Filtered out as duplicate or invalid | About 60% | Same |
| Passed to human moderation | About 9,500 | Same |
| Recorded model spend | About €30 | Cost ledger, Claude and Gemini calls |
| Automated tests | 1,100+ test functions | Repository |

**What this does not prove.** Moderators still rejected 39% of the engine's proposals in the week of 16 to 22 December. That is why a human
stays in the loop, and it is the number I am working on. The full catalogue also has other sources, so its size is not this engine's result.

## What I would tell the next engineer

The extraction prompt was the easy part. Most of the work went into deciding what counts as proof, and into making it impossible for the system to skip that step.
