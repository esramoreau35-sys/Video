#!/usr/bin/env bash
# cils.mp4 (720x1184, retouché) + audio d'origine -> reel 1080x1920 avec textes fixes
set -euo pipefail
SRC="$1"; CILS="$2"; ASS="$3"; OUT="$4"
ffmpeg -v error -y -i "$CILS" -i "$SRC" \
  -filter_complex "[0:v]crop=666:1184:27:0,scale=1080:1920:flags=lanczos,setsar=1,ass=$ASS[v]" \
  -map "[v]" -map 1:a -c:v libx264 -preset slow -crf 17 -profile:v high -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -r 30 \
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart -shortest "$OUT"
