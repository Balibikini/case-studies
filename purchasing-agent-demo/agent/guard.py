"""Code decides what a proposed order line is allowed to become.

ready     may go into the draft order. A person still approves the whole draft.
ask       shown to staff as a question, never ordered silently.
rejected  thrown away. The formula's number is shown to staff instead.
"""
from dataclasses import dataclass

TOLERANCE = 1    # packs a proposal may differ from the formula without explaining itself
MAX_FACTOR = 5   # above this multiple of the formula even a good explanation is rejected
MAX_FLOOR = 10   # ...but small orders always get this much headroom


@dataclass(frozen=True)
class Decision:
    item: str
    status: str
    packs: int | None
    why: str


def check(proposal, formula, chat):
    """proposal: list of dicts with item, packs, quote, question. Returns one Decision per known item."""
    lines, unknown = {}, []
    for line in proposal:
        item = line.get("item")
        if item in formula:
            lines.setdefault(item, []).append(line)
        else:
            unknown.append(Decision(str(item), "rejected", None, "not in the catalogue"))
    return [_decide(item, lines.get(item, []), base, chat) for item, base in formula.items()] + unknown


def _decide(item, lines, base, chat):
    if not lines:
        return Decision(item, "ask", None, "the model skipped this item")
    if len(lines) > 1:
        return Decision(item, "ask", None, "the model proposed this item twice")

    line = lines[0]
    packs, quote, question = line.get("packs"), line.get("quote") or "", line.get("question") or ""
    if type(packs) is not int or packs < 0:
        return Decision(item, "rejected", None, "packs is not a whole number")
    if packs > max(base * MAX_FACTOR, MAX_FLOOR):
        return Decision(item, "rejected", None, f"{packs} packs is far outside the usual range")
    if question:
        return Decision(item, "ask", packs, question)
    if quote and not any(quote in message for message in chat):
        return Decision(item, "rejected", None, "the quote is not in the chat")
    if abs(packs - base) <= TOLERANCE:
        return Decision(item, "ready", packs, "close to the formula")
    if not quote:
        return Decision(item, "rejected", None, f"{packs} instead of {base} with no evidence")
    return Decision(item, "ask", packs, f'{packs} instead of {base} because: "{quote}"')
