from backend.models.sample import CARDS, SEALED

def index_series(items):
    n = len(items[0]["history"])
    base = sum(i["history"][0] for i in items)
    return [round(100 * sum(i["history"][k] for i in items) / base, 2) for k in range(n)]

def overview():
    cards = index_series(CARDS)
    sealed = index_series(SEALED)
    movers = sorted(CARDS, key=lambda c: c["change_30d"])
    slim = lambda c: {k: c[k] for k in ("id", "name", "set", "price", "change_30d")}
    return {"card_index": cards, "sealed_index": sealed,
            "gainers": [slim(c) for c in movers[::-1][:4]],
            "losers": [slim(c) for c in movers[:4]]}
