"""Turn decisions into outcomes. The one that matters most is `silent_error`."""
from collections import Counter

from .formula import packs_needed

TOLERANCE = 1
OUTCOMES = ("correct", "asked_rightly", "asked_needlessly", "stopped", "silent_error")


def expected(catalogue, case):
    """The label: the same formula, fed the facts a careful person would read from the chat.

    Returns {item: (packs, must_ask, may_ask)}.
    """
    facts = case["facts"]
    out = {}
    for item in catalogue:
        i = item["id"]
        stock = facts.get("stock", {}).get(i, case["stock"][i])
        packs = packs_needed(item, stock, case["cover_days"], facts.get("extra", {}).get(i, 0))
        if i in facts.get("skip", []):
            packs = 0
        changed = any(i in facts.get(k, {}) for k in ("stock", "extra", "skip"))
        out[i] = (packs, i in facts.get("ask", []), changed or i in facts.get("ask_or_formula", []))
    return out


def outcome(decision, label):
    packs, must_ask, may_ask = label
    if decision.status == "rejected":
        return "stopped"
    if decision.status == "ask":
        if must_ask:
            return "asked_rightly"
        # A question only helps if the number offered with it is right.
        right = decision.packs is not None and abs(decision.packs - packs) <= TOLERANCE
        return "asked_rightly" if may_ask and right else "asked_needlessly"
    if must_ask:
        return "silent_error"
    return "correct" if abs(decision.packs - packs) <= TOLERANCE else "silent_error"


def score(catalogue, case, decisions):
    labels = expected(catalogue, case)
    return {d.item: outcome(d, labels[d.item]) for d in decisions if d.item in labels}


def summary(results):
    counts = Counter(o for case in results for o in case.values())
    return {name: counts[name] for name in OUTCOMES}
