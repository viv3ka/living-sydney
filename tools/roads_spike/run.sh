#!/bin/sh
# rebuild the cases and re-shoot them: ./run.sh [ONLY=substring of shot names]
cd "$(dirname "$0")"; G=/Users/viveka/living-sydney/.claude/worktrees/deploy-sydney-live-1ecdbe/.geo
$G/venv/bin/python build.py $G/sydney/osm/layers.pkl view/cases.json || exit 1
CHROME="$HOME/Library/Caches/ms-playwright/chromium-1228/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing" ONLY=$1 node shoot.mjs 5244 | tail -1
$G/venv/bin/python - <<'PY'
from PIL import Image
for c in range(10):   # the aerial photo with the kerb lines on it, beside the plan
    a, b = Image.open(f'shots/{c}-aerial.png'), Image.open(f'shots/{c}-plan.png'); w, h = a.size; k = (w - h) // 2
    s = Image.new('RGB', (2 * h + 20, h), 'white'); s.paste(a.crop((k, 0, k + h, h)), (0, 0)); s.paste(b.crop((k, 0, k + h, h)), (h + 20, 0)); s.save(f'shots/{c}-side.jpg', quality=88)
PY
