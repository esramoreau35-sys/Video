#!/usr/bin/env bash
# Bonus · Comment vendre son produit digital ? — vidéo 2 « Écrire un CTA qui donne envie d’agir »
# images -> effets sonores -> MP4 (sans voix ni musique).
set -euo pipefail
cd "$(dirname "$0")/.."
export PAGE=bonus-cta/index.html OUT=bonus-cta/output
node tools/render.js "${WORKERS:-4}" 30                       # -> bonus-cta/output/video_sans_son.mp4
python3 tools/sfx.py bonus-cta/output/sfx_events.json bonus-cta/output/effets_sonores.wav -14
ffmpeg -y -loglevel error -i bonus-cta/output/video_sans_son.mp4 -i bonus-cta/output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  bonus-cta/output/ecrire-un-cta-qui-donne-envie-d-agir.mp4
echo "OK -> bonus-cta/output/ecrire-un-cta-qui-donne-envie-d-agir.mp4"
