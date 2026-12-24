"""The boring forecast. It knows stock and average use, and cannot read the chat."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SAFETY_DAYS = 1


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def packs_needed(item, stock, cover_days, extra=0):
    need = item["use_per_day"] * (cover_days + SAFETY_DAYS) + extra - stock
    # round() first: 2.5 * 4 - 3 must not become 8 packs because of float noise
    return max(0, math.ceil(round(need / item["pack"], 6)))


def formula_order(catalogue, case):
    return {i["id"]: packs_needed(i, case["stock"][i["id"]], case["cover_days"]) for i in catalogue}
