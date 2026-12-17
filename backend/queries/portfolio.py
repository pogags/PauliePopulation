from backend.models.sample import CARDS, PORTFOLIO

def holdings():
    by = {c["id"]: c for c in CARDS}
    rows = []
    for p in PORTFOLIO:
        c = by[p["card_id"]]
        value, cost = c["price"] * p["qty"], p["cost"] * p["qty"]
        rows.append({"card_id": c["id"], "name": c["name"], "qty": p["qty"],
                     "cost": cost, "value": round(value, 2),
                     "pnl": round(value - cost, 2), "pnl_pct": round((value / cost - 1) * 100, 1)})
    return rows
