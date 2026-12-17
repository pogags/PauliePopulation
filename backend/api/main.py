from fastapi import FastAPI, HTTPException
from backend.models.sample import CARDS, SEALED
from backend.analytics.indices import overview
from backend.queries.portfolio import holdings

app = FastAPI(title="Pokemon Market API")

@app.get("/api/market")
def market(): return overview()

@app.get("/api/cards")
def cards(q: str = ""):
    return [c for c in CARDS if q.lower() in c["name"].lower()]

@app.get("/api/cards/{cid}")
def card(cid: str):
    for c in CARDS:
        if c["id"] == cid: return c
    raise HTTPException(404)

@app.get("/api/sealed")
def sealed(): return SEALED

@app.get("/api/screener")
def screener(min_price: float = 0, max_price: float = 1e9, min_change: float = -100, rarity: str = ""):
    return [c for c in CARDS if min_price <= c["price"] <= max_price
            and c["change_30d"] >= min_change and (not rarity or c["rarity"] == rarity)]

@app.get("/api/portfolio")
def portfolio(): return holdings()
