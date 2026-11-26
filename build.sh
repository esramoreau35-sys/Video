#!/usr/bin/env bash
# Reconstruit toute la vidéo : minutage -> images -> effets sonores -> MP4 final.
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/cues.py
node tools/render.js "${WORKERS:-4}" 30
python3 tools/sfx.py output/sfx_events.json output/effets_sonores.wav
ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest -movflags +faststart \
  output/construis-ta-premiere-offre-digitale.mp4
echo "OK -> output/construis-ta-premiere-offre-digitale.mp4"
