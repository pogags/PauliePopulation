"""Join PokeInvest pop tables (data/pokeinvest/*.csv) to priced cards (data/pool_cards.csv).

Match = same set page + same card number + Pokemon name in the PokeInvest card name.
Variant rows ([Reverse Holo], [1st Edition], ...) are used only when the priced card
says so (e.g. set "Base Set (Shadowless)" -> [Shadowless]); otherwise the plain row.
Anything ambiguous is left unmatched and listed, never guessed.

Writes data/pop.csv: tcgplayer_id, pop_psa8, pop_psa9, pop_psa10, graded_total,
gem_rate_pct, source, refresh_date, match_note. Plus data/pop_unmatched.csv.
"""
import csv
import glob
import re
from pathlib import Path

D = Path(__file__).resolve().parent / "data"

# PokemonPriceTracker set name -> (PokeInvest page slug stem, required variant or "")
SET_MAP = {
    "SWSH07: Evolving Skies": ("evolving-skies", ""),
    "SM - Team Up": ("team-up", ""),
    "Hidden Fates: Shiny Vault": ("hidden-fates", ""), "Hidden Fates": ("hidden-fates", ""),
    "SWSH: Crown Zenith: Galarian Gallery": ("crown-zenith", ""), "SWSH: Crown Zenith": ("crown-zenith", ""),
    "SV: Prismatic Evolutions": ("prismatic-evolutions", ""),
    "Team Rocket": ("team-rocket", ""),
    "SM - Cosmic Eclipse": ("cosmic-eclipse", ""),
    "SWSH: Sword & Shield Promo Cards": ("promos_swsh-era", ""),
    "SV: Scarlet & Violet 151": ("scarlet-and-violet-151", ""),
    "SM Promos": ("promos_sm-era", ""),
    "SM - Unified Minds": ("unified-minds", ""),
    "SWSH09: Brilliant Stars": ("brilliant-stars", ""), "SWSH09: Brilliant Stars Trainer Gallery": ("brilliant-stars", ""),
    "ME: Ascended Heroes": ("ascended-heroes", ""),
    "Gym Challenge": ("gym-challenge", ""),
    "SV10: Destined Rivals": ("destined-rivals", ""),
    "Fossil": ("fossil", ""),
    "ME01: Mega Evolution": ("mega-evolution", ""),
    "SM - Unbroken Bonds": ("unbroken-bonds", ""),
    "SM - Lost Thunder": ("lost-thunder", ""),
    "SV: Scarlet & Violet Promo Cards": ("promos_sv-era", ""),
    "Base Set": ("base-set", ""), "Base Set (Shadowless)": ("base-set", "shadowless"),
    "SV: Paldean Fates": ("paldean-fates", ""),
    "Skyridge": ("skyridge", ""),
    "Expedition": ("expedition", ""),
    "WoTC Promo": ("promos_wizards-era", ""),
    "ME02: Phantasmal Flames": ("phantasmal-flames", ""),
    "XY - Flashfire": ("flashfire", ""),
    "SM - Burning Shadows": ("burning-shadows", ""),
    "Champion's Path": ("champions-path", ""),
    # added for the Charizard run
    "XY Promos": ("promos_xy-era", ""), "XY - Evolutions": ("evolutions", ""),
    "SV03: Obsidian Flames": ("obsidian-flames", ""), "ME: Mega Evolution Promo": ("promos_me", ""),
    "Supreme Victors": ("supreme-victors", ""), "Generations": ("generations", ""),
    "Generations: Radiant Collection": ("generations", ""), "SWSH03: Darkness Ablaze": ("darkness-ablaze", ""),
    "Pokemon GO": ("go", ""), "Shining Fates: Shiny Vault": ("shining-fates", ""),
    "SWSH: Shining Fates": ("shining-fates", ""), "Celebrations": ("celebrations", ""),
    "Celebrations: Classic Collection": ("celebrations", ""), "Legendary Collection": ("legendary-collection", ""),
    "Stormfront": ("stormfront", ""),
}


def norm_number(n):
    n = (n or "").split("/")[0].strip().upper()
    n = n.lstrip("#")
    m = re.fullmatch(r"([A-Z-]*)0*(\d+)", n)  # 004 -> 4, H09 -> H9, SWSH066 -> SWSH66 (same rule both sides)
    return (m.group(1) + m.group(2)) if m else n


def load_tables():
    tables = {}
    for f in glob.glob(str(D / "pokeinvest" / "*.csv")):
        stem = Path(f).stem
        tables[stem] = list(csv.DictReader(open(f)))
    return tables


def find_table(tables, slug):
    if slug in tables:                       # exact file name first
        return slug, tables[slug]
    hits = [st for st in tables if st.endswith("_" + slug) or st.startswith(slug + "_") or st.startswith(slug)]
    if len(hits) == 1:                       # e.g. "promos_me" -> "promos_me-era"
        return hits[0], tables[hits[0]]
    return None, None                        # ambiguous or missing: never guess


def main():
    tables = load_tables()
    matched, unmatched = [], []
    for r in csv.DictReader(open(D / "pool_cards.csv")):
        m = SET_MAP.get(r["set"])
        if not m:
            continue
        stem, rows = find_table(tables, m[0])
        if not rows:
            unmatched.append({**r, "why": f"no PokeInvest table for {m[0]}"}); continue
        special = [w for w in ("[staff]", "stamped", "prerelease", "reverse", "1st edition", "cosmos", "jumbo", "duplicate", "stamp", "master ball", "poke ball", "pokeball", "energy symbol")
                   if w in r["card"].lower()]
        if special and not m[1]:
            unmatched.append({**r, "why": f"special variant ({special[0]}): PokeInvest row may be a different version"}); continue
        num = norm_number(r["number"])
        mon = r["pokemon"].lower().replace(" ", "-")
        cands = [x for x in rows if norm_number(x["card_number"]) == num
                 and (mon in x["card_name"].lower().replace(" ", "-") or mon.replace("-", " ") in x["card_name"].lower())]
        want = m[1]
        if want:
            cands = [x for x in cands if want in (x["variant"] or "").lower()]
        else:
            plain = [x for x in cands if not (x["variant"] or "").strip()]
            cands = plain or cands
        if len(cands) != 1:
            unmatched.append({**r, "why": f"{len(cands)} candidate rows in {stem}"}); continue
        x = cands[0]
        matched.append({
            "tcgplayer_id": r["tcgplayer_id"], "pop_psa8": x["psa8"], "pop_psa9": x["psa9"], "pop_psa10": x["psa10"],
            "graded_total": x["graded"], "gem_rate_pct": x["gem_rate_pct"], "source": f"PokeInvest {stem}",
            "refresh_date": x["refresh_date"], "match_note": x["card_label"],
        })
    with open(D / "pop.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["tcgplayer_id", "pop_psa8", "pop_psa9", "pop_psa10", "graded_total",
                                          "gem_rate_pct", "source", "refresh_date", "match_note"])
        w.writeheader(); w.writerows(matched)
    with open(D / "pop_unmatched.csv", "w", newline="") as f:
        cols = ["pokemon", "card", "set", "number", "tcgplayer_id", "why"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(unmatched)
    print(f"matched {len(matched)}; unmatched {len(unmatched)} (see data/pop_unmatched.csv)")


if __name__ == "__main__":
    main()
