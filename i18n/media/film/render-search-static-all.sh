#!/bin/bash
# Statyczny asset wyszukiwania 3840×2560 (PNG bez alfy) dla 16 języków → Design/appstore/search-static/<język>.png
# Użycie: NODE_PATH=<katalog z node_modules/playwright> ./render-search-static-all.sh [języki…]
cd "$(dirname "$0")" || exit 1
OUT="../../../Design/appstore/search-static"
LANGS=("$@"); [ ${#LANGS[@]} -eq 0 ] && LANGS=(en pl de fr es it pt-BR nb sv da ru ja ko zh-Hans hi th)
mkdir -p "$OUT"
python3 ../search_static_phone.py "$OUT/_phone" "${LANGS[@]}" >/dev/null || exit 1
for l in "${LANGS[@]}"; do
  LANG_CODE=$l node render-search-static.js "$OUT/$l.png" "$OUT/_phone/phone-$l.png" &
  while [ "$(jobs -r | wc -l)" -ge 4 ]; do sleep 1; done
done
wait
python3 - "$OUT" "${LANGS[@]}" <<'PY'
import sys
from PIL import Image
out = sys.argv[1]
for l in sys.argv[2:]:
    p = f"{out}/{l}.png"
    im = Image.open(p).convert("RGB")  # bez kanału alfa
    im.save(p, optimize=True)
    print(l, im.size, im.mode)
PY
