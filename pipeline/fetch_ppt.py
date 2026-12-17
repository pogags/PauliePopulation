"""Pull a Pokemon's cards with PSA 9 / PSA 10 sale prices from the PokemonPriceTracker API.

Writes the raw response to data/raw/ and adds rows to data/sample_cards.csv
(pop columns left blank: pop needs a separate source). Everything stays local.

Cost: 2 credits per card (1 base + 1 for eBay graded sales). Free plan = 100/day.

Usage: python3 fetch_ppt.py charizard [limit] [offset]
       FROM_RAW=data/raw/<file>.json python3 fetch_ppt.py charizard   (rebuild, no credits)
"""
import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
API = "https://www.pokemonpricetracker.com/api/v2/cards"
FIELDS = ["pokemon", "card", "set", "number", "year", "pop_psa9", "pop_psa10",
          "price_psa9_usd", "price_psa10_usd", "sales_psa9", "sales_psa10",
          "data_note_psa9", "data_note_psa10", "rarity", "set_id", "graded_sales_all", "sample",
          "tcgplayer_id", "price_source_url", "pop_source_url", "collected_on"]
SPREAD_LIMIT = 20  # max/min sale price above this = sales from other cards or grades likely mixed in


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def grade(card, g):
    """Median sale price (robust to one-off outliers), sales count, and reasons to doubt it.
    The API's smartMarketPrice is not used as the price: on low confidence it can be one outlier sale."""
    e = card.get("ebay") or {}
    s = (e.get("salesByGrade") or {}).get(g) or {}
    price = s.get("medianPrice")
    notes = []
    smart = s.get("smartMarketPrice") or {}
    if smart.get("confidence") == "low":
        notes.append("source rates this price low confidence")
    lo, hi = s.get("minPrice"), s.get("maxPrice")
    if lo and hi and hi / lo > SPREAD_LIMIT:
        notes.append(f"sales range ${lo:,.0f} to ${hi:,.0f}: other cards or grades likely mixed in")
    if len(e.get("salesByPrinting") or {}) > 1:
        notes.append("sales mix printings (" + ", ".join(e["salesByPrinting"]) + ")")
    return (round(price, 2) if price else ""), (s.get("count") or 0), "; ".join(notes)


def main():
    load_env()
    key = os.environ.get("PPT_API_KEY")
    if not key:
        sys.exit("PPT_API_KEY missing from .env")
    name = sys.argv[1] if len(sys.argv) > 1 else "charizard"
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 45
    offset = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    q = urllib.parse.urlencode({"search": name, "cardType": "Pokemon", "sortBy": "price", "sortOrder": "desc",
                                "includeEbay": "true", "limit": limit, "offset": offset,
                                **({"maxPrice": os.environ["MAX_PRICE"]} if os.environ.get("MAX_PRICE") else {})})
    raw_dir = ROOT / "data" / "raw"
    if os.environ.get("FROM_RAW"):  # rebuild rows from a saved response, no credits
        body, left = json.loads(Path(os.environ["FROM_RAW"]).read_text()), "n/a (no call made)"
    else:
        req = urllib.request.Request(f"{API}?{q}", headers={"Authorization": f"Bearer {key}", "User-Agent": "pokemon-psa-agent/0.1"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = json.load(r)
            left = r.headers.get("x-ratelimit-daily-remaining")
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"ppt_{name}_{date.today()}_o{offset}.json").write_text(json.dumps(body))

    out = ROOT / "data" / os.environ.get("OUT", "sample_cards.csv")
    existing = []
    if out.exists():
        with open(out, newline="") as f:
            existing = list(csv.DictReader(f))
    seen = {r.get("tcgplayer_id") for r in existing}
    added = 0
    for c in body.get("data", []):
        if not re.search(rf"\b{re.escape(name)}\b", c.get("name") or "", re.I):
            continue  # whole-word match: search also hits set names, and "mew" would hit "Mewtwo"
        tid = str(c.get("tcgPlayerId") or "")
        if tid in seen:
            continue
        p9, n9, d9 = grade(c, "psa9")
        p10, n10, d10 = grade(c, "psa10")
        existing.append({
            "pokemon": name.replace("-", " ").title(), "card": c.get("name", ""), "set": c.get("setName", ""),
            "number": c.get("cardNumber", ""), "year": "", "pop_psa9": "", "pop_psa10": "",
            "price_psa9_usd": p9, "price_psa10_usd": p10, "sales_psa9": n9, "sales_psa10": n10, "data_note_psa9": d9, "data_note_psa10": d10, "rarity": c.get("rarity", ""), "set_id": c.get("setId", ""),
            "sample": os.environ.get("SAMPLE", "top30"),
            "graded_sales_all": sum((g or {}).get("count") or 0 for g in ((c.get("ebay") or {}).get("salesByGrade") or {}).values()),
            "tcgplayer_id": tid, "price_source_url": "pokemonpricetracker.com API (eBay + Fanatics graded sales)",
            "pop_source_url": "", "collected_on": str(date.today()),
        })
        seen.add(tid)
        added += 1
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(existing)
    total = body.get("metadata", {}).get("total")
    print(f"{len(body.get('data', []))} returned of {total} matching; added {added} rows -> {out}; credits left today: {left}")


if __name__ == "__main__":
    main()
