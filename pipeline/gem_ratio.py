"""Scan for cards with far more PSA 10s than PSA 9s.

Idea: when PSA 10s outnumber PSA 9s by a wide margin (2:1, 3:1, 4:1), a 10 is
common for that card, so its PSA 10 price premium over a 9 should be small.
That can explain a "cheap" PSA 10. A high ratio with a big premium is the odd
case worth a look.

Reads data/sample_cards.csv, writes data/gem_ratio.csv. Everything stays local.

Usage: python3 gem_ratio.py [min_ratio]     (default 2.0; try 3 or 4)
       POKEMON=charizard python3 gem_ratio.py 2
"""
import csv
import os
import sys
from pathlib import Path

D = Path(__file__).resolve().parent / "data"


def num(v):
    try:
        x = float(str(v).replace("$", "").replace(",", "").strip())
        return x if x > 0 else None
    except ValueError:
        return None


def main():
    min_ratio = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    mon = os.environ.get("POKEMON", "").lower()
    out = []
    for r in csv.DictReader(open(D / "sample_cards.csv")):
        if mon and r.get("pokemon", "").lower() != mon:
            continue
        pop9, pop10 = num(r.get("pop_psa9")), num(r.get("pop_psa10"))
        if not (pop9 and pop10):
            continue
        pr9, pr10 = num(r.get("price_psa9_usd")), num(r.get("price_psa10_usd"))
        notes = "; ".join(x for x in (r.get("data_note_psa9"), r.get("data_note_psa10")) if x)
        out.append({
            "pokemon": r.get("pokemon", ""), "card": r.get("card", ""), "set": r.get("set", ""),
            "number": r.get("number", ""), "pop_psa10": int(pop10), "pop_psa9": int(pop9),
            "ratio_10_to_9": round(pop10 / pop9, 2),
            "price_psa10_usd": pr10 or "", "price_psa9_usd": pr9 or "",
            "price_premium_10_over_9": round(pr10 / pr9, 2) if pr9 and pr10 else "",
            "meets_threshold": "yes" if pop10 / pop9 >= min_ratio else "",
            "data_check": notes,
        })
    out.sort(key=lambda o: -o["ratio_10_to_9"])
    with open(D / "gem_ratio.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]) if out else ["card"])
        w.writeheader()
        w.writerows(out)
    hits = [o for o in out if o["meets_threshold"]]
    print(f"{len(out)} cards with PSA 9 and 10 pop; {len(hits)} at {min_ratio:g}:1 or higher -> {D/'gem_ratio.csv'}")
    for o in out:
        prem = f"{o['price_premium_10_over_9']}x" if o["price_premium_10_over_9"] else "n/a"
        mark = "*" if o["meets_threshold"] else " "
        print(f"{mark} {o['ratio_10_to_9']:>5}:1  10s/9s={o['pop_psa10']:>6,}/{o['pop_psa9']:<6,}  10-over-9 price {prem:>6}  {o['card'][:34]} | {o['set'][:26]}")


if __name__ == "__main__":
    main()
