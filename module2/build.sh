#!/usr/bin/env bash
# Module 2 · « Construis ta première offre digitale » — sans voix off ni musique.
# Animation -> images -> effets sonores discrets -> MP4 final (output/module2/).
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=output/module2
mkdir -p "$OUT"
PAGE=module2/index.html OUT_DIR="$OUT" node tools/render.js "${WORKERS:-4}" 30
python3 tools/sfx.py "$OUT/sfx_events.json" "$OUT/effets_sonores.wav" -9
ffmpeg -y -loglevel error -i "$OUT/video_sans_son.mp4" -i "$OUT/effets_sonores.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart \
  "$OUT/construis-ta-premiere-offre-digitale-module2.mp4"
echo "OK -> $OUT/construis-ta-premiere-offre-digitale-module2.mp4"
