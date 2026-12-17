#!/bin/zsh
# Rebuild everything from local data: match pop -> fit models -> build both pages -> copy to Downloads.
# (To refresh prices first, run ./run_pool.sh; it uses about 6,000 API credits.)
cd "$(dirname "$0")"
python3 -I match_pop.py && python3 -I model.py && FOCUS=Charizard python3 -I model.py \
  && python3 -I build_page.py && FOCUS=Charizard python3 -I build_page.py \
  && cp "PSA Underrated Cards.html" "PSA Underrated Charizard Cards.html" ~/Downloads/
