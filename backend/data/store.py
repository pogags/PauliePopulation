"""Loads the pipeline's model outputs (pipeline/data/*.csv) into memory."""
import csv
import json
import os
from pathlib import Path

DATA = Path(os.environ.get("DATA_DIR") or Path(__file__).resolve().parents[2] / "pipeline" / "data")
MODELS = {"main": "", "charizard": "_charizard"}
FLOATS = ("age_years", "ratio_10_to_9", "gem_rate_pct", "price_usd", "predicted_usd", "underrated_score",
          "price_psa9", "price_psa10")
INTS = ("pop_psa10", "pop_psa9", "pop_psa8", "graded_total", "sales", "sales_psa9", "sales_psa10")


def _num(v, cast):
    try:
        return cast(float(v))
    except (TypeError, ValueError):
        return None


def _read(name):
    p = DATA / name
    return list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []


def _score(r):
    for k in FLOATS:
        r[k] = _num(r.get(k), float)
    for k in INTS:
        r[k] = _num(r.get(k), int)
    r["drivers"] = json.loads(r["drivers"]) if r.get("drivers") else {}
    r["in_fit"] = r.get("in_fit") == "yes"
    r["data_check"] = [n for n in (r.get("data_check") or "").split("; ") if n]
    r["id"] = r.pop("tcgplayer_id")
    return r


def load():
    out = {}
    for key, sfx in MODELS.items():
        summary_p = DATA / f"model_summary{sfx}.json"
        out[key] = {
            "scores": [_score(r) for r in _read(f"model_scores{sfx}.csv")],
            "coefs": [{**c, "coefficient": _num(c["coefficient"], float)} for c in _read(f"model_coefficients{sfx}.csv")],
            "fits": json.loads(summary_p.read_text()) if summary_p.exists() else {},
        }
    out["top50"] = [{**r, "rank": int(r["rank"]), "graded_sales_top_cards": int(r["graded_sales_top_cards"])}
                    for r in _read("top50.csv")]
    return out


STORE = load()
