from fastapi import FastAPI, HTTPException
from backend.data.store import STORE

app = FastAPI(title="PSA Pop Analysis API")

LIST_FIELDS = ("id", "grade", "pokemon", "card", "set", "number", "era", "card_type", "segment", "release_date",
               "pop_psa10", "pop_psa9", "gem_rate_pct", "ratio_10_to_9", "price_usd", "predicted_usd",
               "underrated_score", "flag", "in_fit", "sales")
SORTS = {"score": "underrated_score", "price": "price_usd", "pop": "pop_psa10", "gem": "gem_rate_pct", "sales": "sales"}


def model(name):
    if name not in ("main", "charizard"):
        raise HTTPException(404, "unknown model")
    return STORE[name]


@app.get("/health")
def health(): return {"ok": True}


@app.get("/api/summary")
def summary(model_name: str = "main"):
    m = model(model_name)
    s = m["scores"]
    return {"cards": len({r["id"] for r in s}), "rows": len(s),
            "underrated": sum(1 for r in s if r["flag"] == "underrated"),
            "to_check": sum(1 for r in s if r["flag"] == "underrated? check data"),
            "fits": m["fits"], "segments": sorted({r["segment"] for r in s}),
            "pokemon": sorted({r["pokemon"] for r in s})}


@app.get("/api/scores")
def scores(model_name: str = "main", grade: str = "", segment: str = "", flag: str = "", pokemon: str = "",
           q: str = "", min_score: float = 0, max_price: float = 1e12, clean_only: bool = False,
           sort: str = "score", limit: int = 200):
    rows = model(model_name)["scores"]
    out = [r for r in rows
           if (not grade or r["grade"] == f"PSA {grade}")
           and (not segment or r["segment"] == segment)
           and (not pokemon or r["pokemon"] == pokemon)
           and (not flag or (flag == "any" and r["flag"]) or r["flag"] == flag)
           and (not q or q.lower() in r["card"].lower() or q.lower() in r["set"].lower())
           and r["underrated_score"] is not None and r["underrated_score"] >= min_score
           and r["price_usd"] is not None and r["price_usd"] <= max_price
           and (not clean_only or r["in_fit"])]
    key = SORTS.get(sort, "underrated_score")
    out.sort(key=lambda r: (r[key] is None, -(r[key] or 0)))
    return {"total": len(out), "rows": [{k: r[k] for k in LIST_FIELDS} for r in out[:max(1, min(limit, 1000))]]}


@app.get("/api/cards/{cid}")
def card(cid: str, model_name: str = "main"):
    rows = [r for r in model(model_name)["scores"] if r["id"] == cid]
    if not rows:
        raise HTTPException(404, "card not found")
    return {"id": cid, "card": rows[0]["card"], "pokemon": rows[0]["pokemon"], "set": rows[0]["set"],
            "grades": sorted(rows, key=lambda r: r["grade"], reverse=True)}


@app.get("/api/model")
def model_info(model_name: str = "main"):
    m = model(model_name)
    return {"coefs": m["coefs"], "fits": m["fits"]}


@app.get("/api/top50")
def top50(): return STORE["top50"]
