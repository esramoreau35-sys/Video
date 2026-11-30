#!/usr/bin/env bash
# Semaine 4 · Ton planning réutilisable : images -> effets sonores -> MP4 (sans voix ni musique).
set -euo pipefail
cd "$(dirname "$0")/.."
export PAGE=semaine-4/index.html OUT=semaine-4/output
node tools/render.js "${WORKERS:-4}" 30                       # -> semaine-4/output/video_sans_son.mp4
python3 tools/sfx.py semaine-4/output/sfx_events.json semaine-4/output/effets_sonores.wav -9
ffmpeg -y -loglevel error -i semaine-4/output/video_sans_son.mp4 -i semaine-4/output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  semaine-4/output/semaine-4-ton-planning-reutilisable.mp4
echo "OK -> semaine-4/output/semaine-4-ton-planning-reutilisable.mp4"
