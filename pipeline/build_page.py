"""Build one self-contained HTML page (opens offline) from the model output.

Reads data/model_scores.csv, model_coefficients.csv, model_summary.json, top50.csv,
pool_cards.csv, pop.csv, pop_unmatched.csv. Writes "PSA Underrated Cards.html".
"""
import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = ROOT / "data"


def rows(name):
    return list(csv.DictReader(open(D / name)))


def main():
    import os
    focus = os.environ.get("FOCUS", "")
    sfx = "_" + focus.lower() if focus else ""
    scores = rows(f"model_scores{sfx}.csv")
    coefs = rows(f"model_coefficients{sfx}.csv")
    top50 = rows("top50.csv")
    fits = json.loads((D / f"model_summary{sfx}.json").read_text())
    pool = rows("pool_cards.csv")
    pop = rows("pop.csv")
    unmatched = rows("pop_unmatched.csv")
    for s in scores:
        s["url"] = f"https://www.tcgplayer.com/product/{s['tcgplayer_id']}"

    reasons = Counter()
    for s in scores:
        for n in filter(None, (s["data_check"] or "").split("; ")):
            key = ("thin market" if n.startswith("thin market") else "low-confidence price" if "low confidence" in n
                   else "sales range too wide" if "sales range" in n else "mixed printings" if "printings" in n
                   else "sales exceed half the pop" if "in existence" in n else "PSA 10 below PSA 9" if "below PSA 9" in n
                   else "unusual for the model" if "unusual card" in n else "other")
            reasons[key] += 1
    refresh = sorted({p["refresh_date"] for p in pop if p.get("refresh_date")})
    meta = {
        "built": str(date.today()), "pool_cards": len(pool), "pool_pokemon": len({r["pokemon"] for r in pool}),
        "pop_matched": len(pop), "pop_unmatched": len(unmatched), "pop_sets": len({p["source"] for p in pop}),
        "refresh": f"{refresh[0]} to {refresh[-1]}" if refresh else "", "reasons": reasons.most_common(),
        "scored_cards": len({s["tcgplayer_id"] for s in scores}),
    }
    tpl = (ROOT / "page_template.html").read_text()
    out = ROOT / "PSA Underrated Cards.html"
    if focus:
        all_n = len({s["tcgplayer_id"] for s in scores})
        meta["focus"], meta["model_cards"] = focus, all_n
        meta["scored_cards"] = len({s["tcgplayer_id"] for s in scores})
        out = ROOT / f"PSA Underrated {focus} Cards.html"
        start, end = tpl.index('<h2 id="top50">'), tpl.index('<h2 id="segments">')
        tpl = (tpl[:start] + f'<h2 id="top50">{focus} at a glance</h2><div id="glance"></div>\n' + tpl[end:])
        tpl = tpl.replace("<title>Underrated PSA Pokémon cards</title>", f"<title>Underrated PSA {focus} cards</title>")
        tpl = tpl.replace("<h1>Underrated PSA Pokémon cards</h1>", f"<h1>Underrated PSA {focus} cards</h1>")
        tpl = tpl.replace('<a href="#top50">Top 50 Pokémon</a>', f'<a href="#top50">{focus} at a glance</a>')
        tpl = tpl.replace("The top 50 Pokémon by graded sales. Each PSA 10 and PSA 9",
                          f"Every {focus} card with PSA pop data. Each PSA 10 and PSA 9")
        tpl = tpl.replace("Built __DATE__.</p>", f"This page uses its own {focus}-only model, fitted on {all_n} {focus} cards, so each card is compared with other {focus}s (same era, card type, pop and gem rate). Pokémon demand drops out, since it's the same for every card here. Built __DATE__.</p>")
    data = json.dumps({"scores": scores, "coefs": coefs, "top50": top50, "fits": fits, "meta": meta})
    page = tpl.replace("__DATA__", data.replace("</", "<\\/")).replace("__DATE__", meta["built"])
    out.write_text(page)
    print(f"wrote {out} ({out.stat().st_size // 1024} KB, {meta['scored_cards']} cards)")


if __name__ == "__main__":
    main()
