#!/usr/bin/env bash
# Vidéo promo 9:16 « L’Élan by Esra », version holographique (1080×1920, 14 s).
#   ./promo/build.sh                 -> sans voix : textes à l'écran + petits effets sonores discrets
#   ./promo/build.sh ma-voix.m4a     -> avec ta voix (bien audible), effets sonores plus bas dessous
set -euo pipefail
cd "$(dirname "$0")/.."
python3 promo/render_holo.py                              # -> output/promo-holo_sans-son.mp4
python3 tools/sfx.py output/promo-holo_sfx.json output/promo-holo_effets.wav -6
OUT=output/promo-holo-elan-by-esra_9x16.mp4
if [ $# -ge 1 ]; then
  # Ta voix démarre à 0 s ; elle est nettoyée, compressée et passe devant les effets (-8 dB de plus).
  ffmpeg -y -loglevel error -i output/promo-holo_sans-son.mp4 -i "$1" -i output/promo-holo_effets.wav -filter_complex \
    "[1:a]aresample=48000,highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,apad[v];[2:a]aresample=48000,volume=-8dB[s];[v][s]amix=inputs=2:normalize=0:duration=first,atrim=0:14,loudnorm=I=-14:TP=-1.5:LRA=9,aformat=channel_layouts=stereo[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -t 14 -movflags +faststart output/promo-holo-elan-by-esra_9x16_avec-voix.mp4
  echo "OK -> output/promo-holo-elan-by-esra_9x16_avec-voix.mp4"
else
  ffmpeg -y -loglevel error -i output/promo-holo_sans-son.mp4 -i output/promo-holo_effets.wav -filter_complex \
    "[1:a]aresample=48000,atrim=0:14,aformat=channel_layouts=stereo[a]" \
    -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -ar 48000 -t 14 -movflags +faststart "$OUT"
  echo "OK -> $OUT"
fi
