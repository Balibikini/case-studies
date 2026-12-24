# Four more systems, briefly

Numbers come from saved order payloads (Wolt), the campaign database (outreach) and the production database (DanceProof), as of 24 December 2026.

## Delivery orders → POS

Café in Cyprus. Live since 6 October 2026. Node.js, Wolt webhooks, Poster POS API.

Staff used to retype every delivery order into the till. Now accepted Wolt orders appear there by themselves. Moving the data was easy; the two systems describe
the same menu differently, and the price must not change on the way. So the bridge saves the raw order first, maps it, and creates it only if the total matches to the cent.
Anything else becomes an alert to a person.

It spent a week in shadow mode before writing anything. At first every unknown option blocked an order, and a new porridge topping stopped real sales. Now an order with a known product and a matching total goes through with a note.
In November 7 orders were blocked, all because new menu items had no POS ID yet. I have not measured the time staff save.

## Real-estate sales agent

Agency, anonymous. In production in July 2026. Make, Claude API with tool use, Airtable, WhatsApp, Telegram.

It answers enquiries in English, Russian and Hebrew, asks about goal, budget, area and urgency, scores the lead and offers a call. The model fills in a structured `qualify_lead` call, so alerts and
booking never depend on parsing its prose. The owner can change tone and facts in a text field, without touching a workflow.

The two worst outages had nothing to do with AI: the automation plan ran out of operations and everything stopped at once. Since then I treat the platform's budget as something to monitor.
I have no verified conversion figures, so I give none.

## Outreach agent

My own product, DanceProof. Ran in November and December 2026, currently paused. Python, Claude API, Supabase Edge Functions.

It reads campaign results, proposes one change to the email, and leaves a draft for a person. It cannot send or delete, because the gateway it talks to has no such function. Incoming replies are treated as hostile input: contacts are
stripped and the model may only return a category.

1,565 emails went to 928 studios and teachers in 13 countries. 111 opened their page and 17 profiles were approved. The safety design held; as a growth channel it is weak so far.

## DanceProof platform

The product I co-founded, as its technical half. Since April 2026. React, TypeScript, Supabase, Capacitor, Vercel.

Web, iOS and Android from one codebase, with 33,000 events in 28 countries. The first version was built on Lovable, an AI app builder. In August 2026 I moved the database to our own Supabase project and hosting to Vercel, and wrote
a [small tool](https://github.com/Balibikini/dp-migration-toolkit) to compare row counts on both sides. Row-level security is on for all 109 public tables.

Backups once failed quietly for four weeks. Each one is now checked by size and checksum, and a separate watchdog raises an alert when a fresh one is missing.
