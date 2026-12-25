#!/bin/bash
# Film do wyników wyszukiwania w 16 językach: render-all.sh [języki …] (po 4 równolegle)
# Wymaga NODE_PATH z playwright. Wyniki: Design/appstore/video/search/<język>.mp4
cd "$(dirname "$0")"
OUT="../../../Design/appstore/video/search"
mkdir -p "$OUT"
LANGS=("$@"); [ ${#LANGS[@]} -eq 0 ] && LANGS=(en pl de fr es it pt-BR nb sv da ru ja ko zh-Hans hi th)
i=0
for l in "${LANGS[@]}"; do
  LANG_CODE=$l node render-search.js "$OUT/$l.mp4" > "${TMPDIR:-/tmp}/ringbox-search-$l.log" 2>&1 &
  i=$((i+1)); [ $((i % 4)) -eq 0 ] && wait
done
wait
