#!/usr/bin/env bash
# Bonus · Vidéo 4 « Le setting en DM » : images -> effets sonores -> MP4 (sans voix ni musique).
set -euo pipefail
cd "$(dirname "$0")/.."
export PAGE=bonus-video4/index.html OUT=bonus-video4/output
node tools/render.js "${WORKERS:-4}" 30                       # -> bonus-video4/output/video_sans_son.mp4
python3 tools/sfx.py bonus-video4/output/sfx_events.json bonus-video4/output/effets_sonores.wav -14
ffmpeg -y -loglevel error -i bonus-video4/output/video_sans_son.mp4 -i bonus-video4/output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  bonus-video4/output/video-4-le-setting-en-dm.mp4
echo "OK -> bonus-video4/output/video-4-le-setting-en-dm.mp4"
