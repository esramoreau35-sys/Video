#!/usr/bin/env bash
# Module 4 · Semaine 4 — « Tester, ajuster et avancer en autonomie »
# Sans voix off ni musique : images -> effets sonores discrets (pop, clic, crayon) -> MP4 final.
set -euo pipefail
cd "$(dirname "$0")/.."
export VIDEO_DIR=module4
node tools/render.js "${WORKERS:-4}" 30                 # -> module4/output/video_sans_son.mp4
python3 tools/sfx.py module4/output/sfx_events.json module4/output/effets_sonores.wav -7
ffmpeg -y -loglevel error -i module4/output/video_sans_son.mp4 -i module4/output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -ac 2 -shortest -movflags +faststart \
  module4/output/tester-ajuster-avancer-en-autonomie.mp4
echo "OK -> module4/output/tester-ajuster-avancer-en-autonomie.mp4"
