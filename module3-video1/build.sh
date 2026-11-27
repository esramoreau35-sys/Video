#!/usr/bin/env bash
# Reconstruit la vidéo : images -> effets sonores -> MP4 final (sans voix off, sans musique).
set -euo pipefail
cd "$(dirname "$0")"
node tools/render.js "${WORKERS:-4}" 30                                   # -> output/video_sans_son.mp4
python3 tools/sfx.py output/sfx_events.json output/effets_sonores.wav -8 # pop, clic, crayon
ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -ac 2 -shortest -movflags +faststart \
  output/trouve-une-idee-pour-ton-premier-contenu.mp4
echo "OK -> output/trouve-une-idee-pour-ton-premier-contenu.mp4"
