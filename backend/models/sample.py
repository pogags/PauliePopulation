"""Placeholder data. Replace with your real models and queries."""
import math, random

random.seed(7)

def _series(base, n=30, vol=0.03):
    out, p = [], base
    for i in range(n):
        p *= 1 + random.uniform(-vol, vol * 1.2)
        out.append(round(p, 2))
    return out

_CARDS = [
    ("base1-4", "Charizard", "Base Set", "Holo Rare", 420),
    ("base1-2", "Blastoise", "Base Set", "Holo Rare", 160),
    ("base1-15", "Venusaur", "Base Set", "Holo Rare", 130),
    ("neo1-9", "Lugia", "Neo Genesis", "Holo Rare", 310),
    ("swsh7-215", "Umbreon VMAX (Alt Art)", "Evolving Skies", "Secret Rare", 560),
    ("swsh7-218", "Rayquaza VMAX (Alt Art)", "Evolving Skies", "Secret Rare", 290),
    ("sv3pt5-199", "Charizard ex", "151", "Special Illustration", 190),
    ("sv3pt5-205", "Mew ex", "151", "Special Illustration", 75),
    ("sm12-247", "Pikachu & Zekrom GX", "Cosmic Eclipse", "Secret Rare", 95),
    ("ex12-100", "Gold Star Rayquaza", "EX Deoxys", "Rare", 880),
]
CARDS = []
for cid, name, s, r, base in _CARDS:
    h = _series(base)
    CARDS.append({"id": cid, "name": name, "set": s, "rarity": r, "price": h[-1],
                  "change_30d": round((h[-1] / h[0] - 1) * 100, 1),
                  "volume_7d": random.randint(8, 240), "history": h})

_SEALED = [
    ("Evolving Skies Booster Box", "Evolving Skies", 1150),
    ("151 Elite Trainer Box", "151", 140),
    ("Base Set Booster Box (1st Ed.)", "Base Set", 420000),
    ("Crown Zenith ETB", "Crown Zenith", 95),
    ("Obsidian Flames Booster Box", "Obsidian Flames", 130),
]
SEALED = []
for name, s, base in _SEALED:
    h = _series(base, vol=0.015)
    SEALED.append({"id": name.lower().replace(" ", "-"), "name": name, "set": s,
                   "price": h[-1], "change_30d": round((h[-1] / h[0] - 1) * 100, 1), "history": h})

PORTFOLIO = [
    {"card_id": "base1-4", "qty": 1, "cost": 350},
    {"card_id": "swsh7-215", "qty": 2, "cost": 420},
    {"card_id": "sv3pt5-199", "qty": 4, "cost": 120},
    {"card_id": "neo1-9", "qty": 1, "cost": 340},
]
