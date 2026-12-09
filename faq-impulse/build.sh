#!/usr/bin/env bash
# Reconstruit tout : minutage -> cartes PNG -> 3 vidéos -> effets sonores -> aperçu avec son.
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/cues.py
node tools/cards.js
for m in preview overlay green; do node tools/render.js $m "${WORKERS:-4}" 30; done
python3 ../tools/sfx.py output/sfx_events.json output/effets_sonores.wav -14
ffmpeg -y -loglevel error -i output/apercu_sans_son.mp4 -i output/effets_sonores.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -ar 48000 -shortest -movflags +faststart output/apercu.mp4
rm output/apercu_sans_son.mp4
# GitHub refuse les fichiers de plus de 100 Mo : la version transparente est coupée en deux moitiés de 30 s
ffmpeg -y -loglevel error -i output/incrustations_transparentes.mov -t 30 -c copy output/incrustations_transparentes_partie1.mov
ffmpeg -y -loglevel error -ss 30 -i output/incrustations_transparentes.mov -c copy output/incrustations_transparentes_partie2.mov
python3 tools/script_pdf.py
echo OK
