# PauliePopulation

Finds PSA 10 and PSA 9 Pokémon cards that are cheap for what they are. Each card's
price is compared with what similar cards fetch, given its PSA pop, true gem rate
(PSA 10s ÷ all graded), 10s-per-9 ratio, era, card type and Pokémon demand.

Two pages come out of it:
- **Top 50 Pokémon**: the 50 Pokémon with the most graded sales, scored together
  (modern 2014+ and vintage WOTC modelled separately).
- **Charizard**: every Charizard with pop data, scored by a Charizard-only model.

## Repo layout

| Path | What it is |
|---|---|
| `server.py` | Small web server for Railway; serves `public/`. Optional password. |
| `public/` | Where the built pages go (`index.html`, `charizard.html`). Not committed: they contain the scored data. |
| `pipeline/fetch_ppt.py` | Pulls cards + PSA 9/10 sale prices from the PokemonPriceTracker API |
| `pipeline/match_pop.py` | Joins PSA pop tables (saved locally) to the priced cards |
| `pipeline/model.py` | Robust regression; scores every card (`FOCUS=Charizard` for the Charizard model) |
| `pipeline/build_page.py` + `page_template.html` | Builds the single-file HTML pages |
| `pipeline/gem_ratio.py` | 10-to-9 ratio scan (`python3 gem_ratio.py 3` for 3:1) |
| `pipeline/run_pool.sh` / `run_all.sh` | Pull prices for every Pokémon in `pool.txt` / rebuild everything |

## Running the pipeline locally

1. Put your own API key in `pipeline/.env` (never commit it):
   `PPT_API_KEY=...`
2. `cd pipeline && ./run_pool.sh` to pull prices (about 6,000 credits).
3. Save PSA pop tables as CSVs in `pipeline/data/pokeinvest/` (one per set).
4. `./run_all.sh` to match, fit, and build the pages.
5. Copy the two pages into `public/` to serve them.

`data/` and `.env` are git-ignored.

## Deploying on Railway

1. New project → Deploy from GitHub repo → `pogags/PauliePopulation`.
2. Railway runs `python server.py` (see `railway.json`); it sets `PORT` itself.
3. Optional password: in the service's **Variables**, add `SITE_USER` and `SITE_PASSWORD`.
4. Health check: `/health`.

Without pages in `public/`, the site shows a placeholder.

## Data notes

- Prices: median PSA 9 / PSA 10 sales (eBay + Fanatics Collect) via PokemonPriceTracker.
  Their terms limit sharing their data publicly on the free/API plans.
- Pop: PSA population by grade and total graded, from PokeInvest set pages
  (built from PSA's population report).
- Not investment advice; a screen for cards worth a closer look.
