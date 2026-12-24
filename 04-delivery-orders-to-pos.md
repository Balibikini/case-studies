# Delivery orders → POS

**An order accepted on the Wolt tablet appears in the café's till, with the right products, modifiers and total.**

| | |
|---|---|
| **Client** | A café in Cyprus |
| **My role** | Discovery, architecture, delivery, support |
| **Status** | Live since 6 October 2026 |
| **Stack** | Node.js, Express, Wolt webhooks, Poster POS API, Telegram, Railway |

## Problem

Staff retyped every delivery order from the tablet into the till. The delivery platform and the till describe the same menu differently: "oat milk" is an option in one and a modifier in the other, an iced latte is a choice on one side and a separate product on the other.
Moving the data is simple. **Translating it without changing the price** is the work.

## Architecture

```mermaid
flowchart TD
    W["Wolt webhook"] --> R["1. Save the raw payload"]
    R --> O["2. Answer 200<br/>(platform limit: 15 s)"]
    O --> Q["3. Queue, one lane per order"]
    Q --> D{"Seen this<br/>order ID?"}
    D -- "yes" --> Z["Do nothing"]
    D -- "no" --> M["Map items and options<br/>to the POS menu"]
    M --> S{"Every product known and<br/>total matches to the cent?"}
    S -- "no" --> A["Do not create.<br/>Alert staff to enter by hand"]
    S -- "yes, unknown option" --> C1["Create, add a note,<br/>warn once a day"]
    S -- "yes" --> C2["Create in POS"]
    H["No webhooks for 3 hours<br/>during opening time"] --> T["Telegram alert"]
```

## Decisions that mattered

**Never lose an order silently.** The raw payload is on disk before anything else happens. From that moment, an order is either in the till or in an alert to a person. There is no third outcome by design.

**The sum is the safety check.** The bridge adds up its own lines and compares them with the delivery platform's total. If they differ by a cent, it does not create the order.

**Unknown is not the same as unsafe.** At first, any unknown option blocked the order. In practice a new porridge topping was stopping real orders. Now, if the total matches and every product is known, the order goes through with a note. Money problems still block.

**Three modes, switchable without a deploy.** `off` records, `shadow` computes the full order and writes nothing, `live` creates it. The pilot spent a week in shadow.

**Cancelling is guarded.** The till has no "cancel" call, only deleting a receipt. The bridge deletes one only if it created it, the receipt names this order, and it is still open.

**Silence is an alert.** A dead webhook produces no errors. Three quiet hours in opening time do.

## Results

| Measure | Value | How measured |
|---|---|---|
| Time in production | Since 6 October 2026 | Mode-change log |
| Orders blocked in November | 7, all from new menu items without a POS ID | Re-check of the month's saved payloads |
| Automated checks | 153 | Test run, 30 November 2026 |

**What this does not prove.** The time staff save on retyping was not measured.

## What I would tell the next engineer

Keep the raw payloads. Months later you can re-run a whole month through today's code and answer "what would have happened?" in a minute.
