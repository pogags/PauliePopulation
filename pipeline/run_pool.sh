#!/bin/zsh
# Top 30 cards by price, with graded sales, for every Pokemon in pool.txt (~6,200 credits).
cd "$(dirname "$0")"
while read -r mon; do
  [[ -z "$mon" ]] && continue
  OUT=pool_cards.csv python3 -I fetch_ppt.py "$mon" 30 0 || echo "FAILED $mon"
  sleep 1.2
done < pool.txt
echo POOL_DONE
