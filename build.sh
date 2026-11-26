#!/usr/bin/env bash
# Reconstruit toute la vidéo : voix off + minutage -> images -> effets sonores -> MP4 final.
# Sans voix off générée : remplacer la première ligne par « python3 tools/cues.py ».
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/voice.py                      # voix off Kokoro + minutage réel (src/cues.js)
node tools/render.js "${WORKERS:-4}" 30     # -> output/video_sans_son.mp4
python3 tools/sfx.py output/sfx_events.json output/effets_sonores.wav -16
# Mixage : voix off au premier plan, effets discrets dessous
ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/voix_off.wav -i output/effets_sonores.wav \
  -filter_complex "[1:a]aresample=48000,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[v];[v][2:a]amix=inputs=2:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  output/construis-ta-premiere-offre-digitale.mp4
echo "OK -> output/construis-ta-premiere-offre-digitale.mp4"
