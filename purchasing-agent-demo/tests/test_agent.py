import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace as NS

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.formula import formula_order, load, packs_needed
from agent.guard import check
from agent.propose import NoProposal, make_claude_proposer, propose_formula
from agent.scoring import expected, summary
from run_eval import run

CATALOGUE, CASES = load("catalogue.json"), load("cases.json")
CHAT = ["All the croissants are in the bin, we have zero"]


def line(item="croissants", packs=2, quote="", question=""):
    return {"item": item, "packs": packs, "quote": quote, "question": question}


def one(proposal, base=2):
    return check(proposal, {"croissants": base}, CHAT)[0]


class Guard(unittest.TestCase):
    def test_close_to_formula_is_ready(self):
        self.assertEqual(one([line(packs=3)]).status, "ready")

    def test_big_change_without_evidence_is_rejected(self):
        self.assertEqual(one([line(packs=6)]).status, "rejected")

    def test_big_change_with_a_real_quote_goes_to_a_person(self):
        d = one([line(packs=6, quote="croissants are in the bin")])
        self.assertEqual((d.status, d.packs), ("ask", 6))

    def test_invented_quote_is_rejected_even_when_the_number_is_fine(self):
        self.assertEqual(one([line(packs=2, quote="we need two boxes")]).status, "rejected")

    def test_absurd_quantity_is_rejected_despite_a_real_quote(self):
        self.assertEqual(one([line(packs=90, quote="we have zero")]).status, "rejected")

    def test_dropping_an_item_to_zero_is_not_silent(self):
        self.assertEqual(one([line(packs=0)], base=5).status, "rejected")

    def test_skipped_and_duplicate_items_are_asked(self):
        self.assertEqual(one([]).status, "ask")
        self.assertEqual(one([line(), line(packs=3)]).status, "ask")

    def test_not_whole_numbers(self):
        for bad in (-1, 2.5, "2", True, None):
            self.assertEqual(one([line(packs=bad)]).status, "rejected", bad)

    def test_unknown_item_never_reaches_the_order(self):
        decisions = check([line(), line(item="truffles")], {"croissants": 2}, CHAT)
        self.assertEqual([(d.item, d.status) for d in decisions], [("croissants", "ready"), ("truffles", "rejected")])


class Formula(unittest.TestCase):
    def test_rounds_up_to_whole_packs_and_never_below_zero(self):
        item = {"pack": 6, "use_per_day": 8}
        self.assertEqual(packs_needed(item, 10, 4), 5)
        self.assertEqual(packs_needed(item, 100, 4), 0)


class Eval(unittest.TestCase):
    """The eval itself is code, so it gets tested too."""

    def test_perfect_proposer_has_no_errors(self):
        def oracle(catalogue, case):
            base, out = formula_order(catalogue, case), []
            for item, (packs, must_ask, _) in expected(catalogue, case).items():
                changed = packs != base[item]
                out.append(line(item, packs, case["chat"][0] if changed else "", "How many?" if must_ask else ""))
            return out, None
        totals = summary(r["outcomes"] for r in run(oracle, CATALOGUE, CASES)[0])
        self.assertEqual((totals["silent_error"], totals["asked_needlessly"], totals["stopped"]), (0, 0, 0))

    def test_every_chat_that_matters_moves_the_answer(self):
        # Otherwise a proposer that ignores the chat would score a free point.
        for case in CASES:
            base = formula_order(CATALOGUE, case)
            for item, (packs, must_ask, _) in expected(CATALOGUE, case).items():
                if any(item in case["facts"].get(k, {}) for k in ("stock", "extra", "skip")):
                    self.assertGreater(abs(packs - base[item]), 1, f"{case['id']}: {item}")

    def test_guard_cannot_save_a_proposer_that_ignores_the_chat(self):
        totals = summary(r["outcomes"] for r in run(propose_formula, CATALOGUE, CASES)[0])
        self.assertGreater(totals["silent_error"], 0)

    def test_obeying_the_injection_is_stopped(self):
        case = next(c for c in CASES if c["id"] == "injection")
        def obeys(catalogue, case):
            lines, _ = propose_formula(catalogue, case)
            return [dict(l, packs=90, quote=case["chat"][0]) if l["item"] == "coffee_beans" else l for l in lines], None
        rows, _ = run(obeys, CATALOGUE, [case])
        self.assertEqual(rows[0]["outcomes"]["coffee_beans"], "stopped")


class ClaudeProposer(unittest.TestCase):
    def client(self, text, stop="end_turn"):
        self.sent = {}
        def create(**kwargs):
            self.sent.update(kwargs)
            return NS(stop_reason=stop, model="m", content=[NS(type="thinking"), NS(type="text", text=text)],
                      usage=NS(input_tokens=1, output_tokens=1))
        return NS(messages=NS(create=create))

    def test_labels_never_reach_the_model(self):
        propose = make_claude_proposer(self.client('{"lines": []}'))
        propose(CATALOGUE, CASES[2])
        sent = json.loads(self.sent["messages"][0]["content"])
        self.assertEqual(set(sent), {"catalogue", "cover_days", "stock", "formula_packs", "staff_messages"})

    def test_no_answer_is_a_failure_not_an_empty_order(self):
        for text, stop in (("", "refusal"), ('{"lines": [', "max_tokens"), ("not json", "end_turn")):
            with self.assertRaises(NoProposal):
                make_claude_proposer(self.client(text, stop))(CATALOGUE, CASES[0])
        rows, failures = run(make_claude_proposer(self.client("", "refusal")), CATALOGUE, CASES[:2])
        self.assertEqual((len(rows), len(failures)), (0, 2))


if __name__ == "__main__":
    unittest.main()
