#!/usr/bin/env bash
# Reconstruit la vidéo : images -> effets sonores (pop / clic) -> MP4 final. Sans voix ni musique.
set -euo pipefail
cd "$(dirname "$0")"
node tools/render.js "${WORKERS:-4}" 30     # -> output/video_sans_son.mp4 + output/sfx_events.json
python3 tools/sfx.py output/sfx_events.json output/effets_sonores.wav -10
ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  output/comment-vendre-ton-produit-digital.mp4
echo "OK -> output/comment-vendre-ton-produit-digital.mp4"
