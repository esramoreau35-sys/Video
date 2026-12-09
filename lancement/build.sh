#!/usr/bin/env bash
# Vidéo de lancement L'Élan by Esra (9:16, 1080x1920, 30 i/s, 34,5 s)
# images -> effets sonores -> musique -> mixage.
# Si output/voix_off.wav existe (ta voix, calée sur docs/voix-off-lancement.md),
# elle est mixée au premier plan et la musique baisse automatiquement quand tu parles.
set -euo pipefail
cd "$(dirname "$0")"
node tools/render.js "${WORKERS:-4}" 30                                   # -> output/video_sans_son.mp4 + sfx_events.json
python3 ../tools/sfx.py output/sfx_events.json output/effets_sonores.wav -14
python3 tools/music.py 34.5 output/musique.wav

if [ -f output/voix_off.wav ]; then
  ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/voix_off.wav -i output/musique.wav -i output/effets_sonores.wav \
    -filter_complex "[1:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,asplit[v][vk];\
[2:a]volume=-15dB[m];[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];\
[3:a]aresample=48000,volume=-5dB[s];[v][md][s]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
    output/lancement-elan-599.mp4
  echo "OK -> output/lancement-elan-599.mp4 (avec ta voix)"
else
  # Sans voix : musique basse + effets, prête à recevoir la voix dans CapCut
  ffmpeg -y -loglevel error -i output/video_sans_son.mp4 -i output/musique.wav -i output/effets_sonores.wav \
    -filter_complex "[1:a]volume=-9dB[m];[2:a]aresample=48000[s];[m][s]amix=inputs=2:normalize=0,loudnorm=I=-20:TP=-2:LRA=9[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart \
    output/lancement-elan-599-sans-voix.mp4
  echo "OK -> output/lancement-elan-599-sans-voix.mp4 (musique + effets, sans voix)"
fi
