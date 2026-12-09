#!/usr/bin/env bash
# Vidéo de lancement L'Élan by Esra (9:16, 1080x1920, 30 i/s), sans musique de fond.
# voix off -> images recalées sur la voix -> effets sonores -> mixage.
# Pour mettre ta propre voix : remplace output/voix_off.wav et adapte src/voice.js
# (début/fin de chaque sous-titre), puis lance ce script avec SKIP_TTS=1.
set -euo pipefail
cd "$(dirname "$0")"
[ "${SKIP_TTS:-0}" = 1 ] || python3 tools/voice.py          # -> output/voix_off.wav + src/voice.js
node tools/render.js "${WORKERS:-4}" 30                      # -> output/video_sans_son.mp4 + sfx_events.json
python3 ../tools/sfx.py output/sfx_events.json output/effets_sonores.wav -14
ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/voix_off.wav -i output/effets_sonores.wav \
  -filter_complex "[1:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=120[v];\
[2:a]aresample=48000,volume=-8dB[s];[v][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
  output/lancement-elan-599.mp4
echo "OK -> output/lancement-elan-599.mp4"
