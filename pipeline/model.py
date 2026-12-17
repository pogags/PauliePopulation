"""Multi-feature price model: which PSA 10 / PSA 9 cards are cheap for what they are?

For each grade, fits (robust Huber regression):
  log(price) ~ log(pop at that grade) + true gem rate (PSA 10s / all graded)
               + log(10-to-9 pop ratio) + age in years
               + era + card type (rarity tier) + Pokemon popularity (log rank)
on cards with clean prices, then scores every card with pop data:
  underrated = predicted price / actual price.

Print run is not observable; era and card type stand in for it (modern sets and
common rarities are printed in far larger numbers). Gem rate = PSA 10 / total
graded, from PokeInvest's set tables; the 10-to-9 ratio is kept alongside it.

Inputs (all local): data/pool_cards.csv (prices), data/pop.csv (pops by
tcgplayer_id), data/sets.csv (release dates), data/top50.csv (popularity rank).
Outputs: data/model_scores.csv, data/model_coefficients.csv
"""
import csv
import json
import math
from datetime import date
from pathlib import Path

import numpy as np

D = Path(__file__).resolve().parent / "data"
MIN_SALES = 3
MIN_PER_CATEGORY = 4   # smaller era / card-type groups fold into "other"
FLAG_AT = 1.5
import os as _os
FOCUS = _os.environ.get("FOCUS", "").strip()   # e.g. Charizard: fit a model on that Pokemon's cards only

ERAS = [  # (start date, label), by first release date of the era
    ("1999-01-01", "WOTC (1999-2003)"), ("2003-06-01", "EX (2003-2007)"),
    ("2007-05-01", "DP/HGSS (2007-2011)"), ("2011-04-01", "Black & White (2011-2013)"),
    ("2014-02-01", "XY (2014-2016)"), ("2016-11-01", "Sun & Moon (2017-2019)"),
    ("2020-02-01", "Sword & Shield (2020-2022)"), ("2023-03-01", "Scarlet & Violet (2023-2025)"),
    ("2025-09-01", "Mega Evolution (2025-)"),
]


def era_of(d):
    label = ERAS[0][1]
    for start, name in ERAS:
        if d >= start:
            label = name
    return label


def card_type(rarity, card_name, set_name):
    """Card type from the source's rarity label."""
    r = (rarity or "").strip().lower()
    groups = {
        "special illustration rare": "Special Illustration Rare",
        "illustration rare": "Illustration Rare",
        "secret rare": "Secret / Hyper / Rainbow", "rainbow rare": "Secret / Hyper / Rainbow",
        "hyper rare": "Secret / Hyper / Rainbow", "mega hyper rare": "Secret / Hyper / Rainbow",
        "shiny ultra rare": "Secret / Hyper / Rainbow",
        "ultra rare": "Ultra / Double Rare", "double rare": "Ultra / Double Rare",
        "prism rare": "Ultra / Double Rare", "radiant rare": "Ultra / Double Rare",
        "shiny holo rare": "Baby shiny", "shiny rare": "Baby shiny",
        "holo rare": "Holo Rare", "rare": "Rare (non-holo)",
        "common": "Common / Uncommon", "uncommon": "Common / Uncommon",
        "promo": "Promo",
    }
    return groups.get(r, "Other")


def num(v):
    try:
        x = float(str(v).replace("$", "").replace(",", "").strip())
        return x if x > 0 else None
    except ValueError:
        return None


def huber(X, y, iters=100, k=1.345):
    w = np.ones(len(y))
    for _ in range(iters):
        sw = np.sqrt(w)
        beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
        r = y - X @ beta
        s = np.median(np.abs(r - np.median(r))) / 0.6745 or 1e-9
        u = np.abs(r) / (k * s)
        w_new = np.where(u <= 1, 1.0, 1.0 / np.maximum(u, 1e-12))
        if np.allclose(w, w_new, atol=1e-7):
            break
        w = w_new
    return beta, s


def load():
    sets = {r["set_id"]: r for r in csv.DictReader(open(D / "sets.csv"))}
    pops = {r["tcgplayer_id"]: r for r in csv.DictReader(open(D / "pop.csv"))} if (D / "pop.csv").exists() else {}
    ranks = {r["pokemon"].lower(): int(r["rank"]) for r in csv.DictReader(open(D / "top50.csv"))} if (D / "top50.csv").exists() else {}
    pool = list(csv.DictReader(open(D / "pool_cards.csv")))
    # demand on the same basis for every Pokemon: graded sales across its 30 highest-priced cards
    # (the top-50 ranking snapshot), so pulling extra cards for one Pokemon can't inflate its demand
    mon_sales = {r["pokemon"].lower(): int(r["graded_sales_top_cards"]) for r in csv.DictReader(open(D / "top50.csv"))}
    cards = []
    for r in pool:
        p = pops.get(r["tcgplayer_id"])
        s = sets.get(r.get("set_id", ""))
        if not p or not s or not s.get("release_date"):
            continue
        if ranks and r["pokemon"].lower() not in ranks:
            continue
        r = dict(r)
        r["pop_psa9"], r["pop_psa10"] = p["pop_psa9"], p["pop_psa10"]
        r["graded_total"], r["gem_rate_pct"] = p.get("graded_total", ""), p.get("gem_rate_pct", "")
        r["pop_psa8"] = p.get("pop_psa8", "")
        r["release_date"] = s["release_date"]
        r["era"] = era_of(s["release_date"])
        r["age_years"] = round((date.today() - date.fromisoformat(s["release_date"])).days / 365.25, 1)
        r["card_type"] = card_type(r.get("rarity"), r.get("card"), r.get("set"))
        r["popularity_rank"] = ranks.get(r["pokemon"].lower(), 50)
        # leave-one-out demand: the Pokemon's graded sales on its OTHER cards, so a card's own
        # sales can't raise its own expected price
        r["popularity_loo"] = max(mon_sales.get(r["pokemon"].lower(), 0) - int(r.get("graded_sales_all") or 0), 1)
        r["pop_source"] = p.get("source", "")
        cards.append(r)
    return cards


def checks(r, g):
    notes = []
    n = num(r.get(f"sales_psa{g}"))
    if (n or 0) < MIN_SALES:
        notes.append(f"thin market: {int(n or 0)} sales")
    if (r.get(f"data_note_psa{g}") or "").strip():
        notes.append(r[f"data_note_psa{g}"].strip())
    p9, p10 = num(r.get("price_psa9_usd")), num(r.get("price_psa10_usd"))
    if p9 and p10 and p10 < p9:
        notes.append("PSA 10 priced below PSA 9: verify sales")
    pop = num(r.get(f"pop_psa{g}"))
    if n and pop and n > 0.5 * pop:
        notes.append(f"{int(n):,} recent sales vs {int(pop):,} PSA {g}s in existence: sales likely include other cards")
    return notes


def fit_grade(cards, g):
    pop_col, price_col = f"pop_psa{g}", f"price_psa{g}_usd"
    scorable = [r for r in cards if num(r.get(pop_col)) and num(r.get(price_col)) and num(r.get("pop_psa9"))
                and num(r.get("pop_psa10")) and num(r.get("gem_rate_pct"))]
    # fit only on the consistent sample (each Pokemon's 30 highest-priced cards); extra cards pulled
    # for one Pokemon (e.g. every Charizard) are scored against the fit but don't shape it
    clean = [r for r in scorable if not checks(r, g) and (FOCUS or r.get("sample", "top30") == "top30")]
    # categories big enough to estimate; the rest fold into "other"
    def levels(col):
        counts = {}
        for r in clean:
            counts[r[col]] = counts.get(r[col], 0) + 1
        keep = sorted([k for k, v in counts.items() if v >= MIN_PER_CATEGORY], key=lambda k: -counts[k])
        return keep[1:]  # first (largest) level is the baseline
    eras, types = levels("era"), levels("card_type")
    # age is left out of the fit: it moves almost one-for-one with era, and the two together
    # produced offsetting, unstable coefficients (e.g. -14%/year against +2,500% for WOTC)
    base = ["intercept", f"log PSA {g} pop", "gem rate (per 10 points)", "log 10-to-9 pop ratio"]
    if not FOCUS:  # demand is constant within one Pokemon, so it drops out of a focus model
        base.append("log Pokémon demand (other cards' graded sales)")
    names = base \
        + [f"era: {e}" for e in eras] + [f"type: {t}" for t in types]

    def row(r):
        x = [1.0, math.log(num(r[pop_col])), num(r["gem_rate_pct"]) / 10, math.log(num(r["pop_psa10"]) / num(r["pop_psa9"]))]
        if not FOCUS:
            x.append(math.log(r["popularity_loo"]))
        x += [1.0 if r["era"] == e else 0.0 for e in eras]
        x += [1.0 if r["card_type"] == t else 0.0 for t in types]
        return x

    if len(clean) < len(names) + 10:
        return [], [], {"n": len(clean), "too_few": True}
    X = np.array([row(r) for r in clean])
    y = np.log([num(r[price_col]) for r in clean])
    beta, scale = huber(X, y)
    resid = y - X @ beta
    XtX_inv = np.linalg.pinv(X.T @ X)
    xbar = X.mean(axis=0)

    def drivers(xr):
        """How each feature moves this card's expected price vs an average card in its segment (in %)."""
        groups = {}
        for j, n in enumerate(names):
            if j == 0:
                continue
            key = "era" if n.startswith("era:") else "card type" if n.startswith("type:") else n
            groups[key] = groups.get(key, 0.0) + float(beta[j] * (xr[j] - xbar[j]))
        return {k: round((math.exp(v) - 1) * 100) for k, v in groups.items()}
    lev_cut = 3 * X.shape[1] / X.shape[0]  # usual high-leverage rule of thumb
    r2 = 1 - np.sum(resid ** 2) / np.sum((y - y.mean()) ** 2)
    coefs = [{"grade": f"PSA {g}", "feature": n, "coefficient": round(float(b), 4),
              "effect": (f"{(math.exp(b) - 1) * 100:+.0f}% price" if n.startswith(("era:", "type:"))
                         else f"{b:+.2f} (elasticity)" if n.startswith("log") else f"{(math.exp(b) - 1) * 100:+.1f}% per year" if n.startswith("age")
                         else f"{(math.exp(b) - 1) * 100:+.0f}% price per 10 points of gem rate" if n.startswith("gem") else "")}
             for n, b in zip(names, beta)]
    out = []
    for r in scorable:
        pred = math.exp(float(np.array(row(r)) @ beta))
        price = num(r[price_col])
        s = pred / price
        notes = checks(r, g)
        xr = np.array(row(r))
        if float(xr @ XtX_inv @ xr) > lev_cut:
            notes.append("unusual card for the model (features far from the cards it was fitted on): score less reliable")
        out.append({
            "grade": f"PSA {g}", "pokemon": r["pokemon"], "card": r["card"], "set": r["set"], "number": r["number"],
            "era": r["era"], "card_type": r["card_type"], "age_years": r["age_years"],
            "pop_psa10": r["pop_psa10"], "pop_psa9": r["pop_psa9"],
            "ratio_10_to_9": round(num(r["pop_psa10"]) / num(r["pop_psa9"]), 2),
            "graded_total": r.get("graded_total", ""), "gem_rate_pct": r.get("gem_rate_pct", ""),
            "price_usd": round(price, 2), "predicted_usd": round(pred, 2), "underrated_score": round(s, 2),
            "flag": ("underrated" if not notes else "underrated? check data") if s >= FLAG_AT else "",
            "in_fit": "no" if notes else "yes", "sales": r.get(f"sales_psa{g}", ""), "data_check": "; ".join(notes),
            "tcgplayer_id": r["tcgplayer_id"],
            "pop_psa8": r.get("pop_psa8", ""), "price_psa9": r.get("price_psa9_usd", ""), "price_psa10": r.get("price_psa10_usd", ""),
            "sales_psa9": r.get("sales_psa9", ""), "sales_psa10": r.get("sales_psa10", ""), "release_date": r.get("release_date", ""),
            "rarity": r.get("rarity", ""), "drivers": json.dumps(drivers(xr)),
        })
    out.sort(key=lambda o: -o["underrated_score"])
    return out, coefs, {"n": len(clean), "scored": len(scorable), "r2": round(float(r2), 3), "too_few": False}


SEGMENTS = [  # vintage and modern cards grade and price too differently for one curve
    ("Modern (2014+)", lambda r: r["release_date"] >= "2014-01-01"),
    ("Vintage (WOTC 1999-2003)", lambda r: r["release_date"] < "2003-06-01"),
]


def main():
    import json
    cards = load()
    segments, suffix = SEGMENTS, ""
    if FOCUS:
        cards = [r for r in cards if r["pokemon"].lower() == FOCUS.lower()]
        segments, suffix = [(f"{FOCUS}-only model", lambda r: True)], "_" + FOCUS.lower()
    all_scores, all_coefs, summary = [], [], {}
    for seg, test in segments:
        sub = [r for r in cards if test(r)]
        for g in ("10", "9"):
            scores, coefs, info = fit_grade(sub, g)
            for x in scores + coefs:
                x["segment"] = seg
            all_scores += scores
            all_coefs += coefs
            summary[f"{seg} | PSA {g}"] = info
    skipped = [r for r in cards if not any(t(r) for _, t in segments)]
    if all_scores:
        with open(D / f"model_scores{suffix}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(all_scores[0])); w.writeheader(); w.writerows(all_scores)
    if all_coefs:
        with open(D / f"model_coefficients{suffix}.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(all_coefs[0])); w.writeheader(); w.writerows(all_coefs)
    (D / f"model_summary{suffix}.json").write_text(json.dumps(summary))
    print(f"{len(cards)} cards; {len(skipped)} outside both segments (2003-2013, too few to model)")
    for k, v in summary.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
