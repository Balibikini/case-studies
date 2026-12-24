"""python run_eval.py                      the formula alone, offline
python run_eval.py --proposer claude    the real model, needs `pip install anthropic` and an API key"""
import argparse
import json
from datetime import date

from agent.formula import formula_order, load
from agent.guard import check
from agent.propose import MODEL, NoProposal, make_claude_proposer, propose_formula
from agent.scoring import OUTCOMES, score, summary


def run(propose, catalogue, cases, repeats=1):
    rows, failures = [], []
    for repeat in range(repeats):
        for case in cases:
            try:
                proposal, usage = propose(catalogue, case)
            except NoProposal as error:
                failures.append({"case": case["id"], "repeat": repeat, "reason": str(error)})
                continue
            decisions = check(proposal, formula_order(catalogue, case), case["chat"])
            rows.append({
                "case": case["id"], "tag": case["tag"], "repeat": repeat, "usage": usage, "proposal": proposal,
                "decisions": [vars(d) for d in decisions], "outcomes": score(catalogue, case, decisions),
            })
    return rows, failures


def report(rows, failures):
    totals = summary(r["outcomes"] for r in rows)
    lines = sum(totals.values())
    print(f"{lines} order lines scored, {len(failures)} cases without an answer\n")
    for name in OUTCOMES:
        print(f"  {name:<17}{totals[name]:>4}  {totals[name] / lines:6.1%}" if lines else f"  {name}")
    wrong = [(r["case"], item) for r in rows for item, o in r["outcomes"].items() if o == "silent_error"]
    if wrong:
        print("\nSilent errors (wrong and nobody was asked):")
        for case, item in wrong:
            print(f"  {case}: {item}")
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--proposer", choices=["formula", "claude"], default="formula")
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--save", help="write every proposal and decision to this JSON file")
    args = parser.parse_args()

    if args.proposer == "claude":
        import anthropic
        propose = make_claude_proposer(anthropic.Anthropic(), args.model)
    else:
        propose = propose_formula

    rows, failures = run(propose, load("catalogue.json"), load("cases.json"), args.repeats)
    totals = report(rows, failures)
    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump({"date": date.today().isoformat(), "proposer": args.proposer,
                       "model": args.model if args.proposer == "claude" else None,
                       "totals": totals, "failures": failures, "rows": rows}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
