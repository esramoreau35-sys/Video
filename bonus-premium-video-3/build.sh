#!/usr/bin/env bash
# Bonus premium · Vidéo 3 · « Les stories, le pont vers les DM »
# images -> effets sonores (pop / clic) -> MP4 (sans voix ni musique).
set -euo pipefail
cd "$(dirname "$0")/.."
export PAGE=bonus-premium-video-3/index.html OUT=bonus-premium-video-3/output
node tools/render.js "${WORKERS:-4}" 30                       # -> output/video_sans_son.mp4
python3 tools/sfx.py $OUT/sfx_events.json $OUT/effets_sonores.wav -12
ffmpeg -y -loglevel error -i $OUT/video_sans_son.mp4 -i $OUT/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  $OUT/les-stories-le-pont-vers-les-dm.mp4
echo "OK -> $OUT/les-stories-le-pont-vers-les-dm.mp4"
