# DanceProof platform

**An international dance-events product: web, iOS and Android apps, a CRM for studios and the automation behind them.**

| | |
|---|---|
| **Owner** | DanceProof. I am the technical co-founder |
| **My role** | Product engineering, architecture, security, operations |
| **Period** | Since April 2026 |
| **Stack** | React, TypeScript, Vite, Tailwind, Supabase (Postgres, Auth, Edge Functions), Capacitor, Vercel, Sentry |
| **Scale** | 33,000 events in 28 countries |

## Problem

Dancers look for events in scattered chats and posts. Studios answer the same questions by hand. The product needed to serve both from one data model, in several languages, with one technical person.

## Architecture

```mermaid
flowchart TD
    subgraph Clients
        WEB["Web app"]
        MOB["iOS and Android<br/>(Capacitor)"]
        CRM["Studio CRM"]
    end
    WEB & MOB & CRM --> RLS{"Row-level security"}
    RLS --> PG[("Postgres: 109 tables")]
    WEB & MOB & CRM --> FN["Edge Functions"]
    FN --> PG
    ENG["Event research engine"] -- "pending only" --> MOD["Moderation"]
    MOD --> PG
    AUTO["Automations: translation,<br/>alerts, publishing"] <--> FN
    PG --> BK["Backup, checksum,<br/>watchdog"]
```

## Decisions that mattered

**Start fast, then own it.** The first version was built on Lovable, an AI app builder, to test the idea. In August 2026 I moved the database to our own Supabase project and hosting to Vercel. I wrote a
[small tool](https://github.com/Balibikini/dp-migration-toolkit) to compare row counts on both sides, because "it looks fine" is not evidence.

**Security lives in the database.** Row-level security is enabled on every public table, so a bug in the interface is not automatically a data leak.

**Three speeds of change.** A text fix, a feature and a change to payments or permissions do not deserve the same process. Each has its own checks, from "ship it" to a written plan with a rollback.

**One codebase, three platforms.** Capacitor wraps the web app for both stores. With one technical person, the best architecture is the one that person can maintain.

## An incident worth sharing

Backups ran on a schedule. For four weeks in November and December they quietly failed, and nothing said so. Now each backup is verified by size and checksum before old copies are removed, and a separate
watchdog raises an alert if a fresh one is missing. The lesson applies to every automation I build: **monitor for the absence of success, not only for errors.**

## Results

| Measure | Value | How measured |
|---|---|---|
| Events in the catalogue | 33,000 in 28 countries | Production database |
| Public tables with row-level security | 109 of 109 | Database check, 24 December 2026 |
| Test files | 330+ | Repository |

**What this does not prove.** Catalogue size is not usage. User numbers are not published here.

## What I would tell the next engineer

An AI builder gets you to a real product quickly. Plan the exit on the first day: know where the data lives and how you will prove that all of it moved.
