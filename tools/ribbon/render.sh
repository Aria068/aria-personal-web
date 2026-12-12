#!/usr/bin/env bash
# Build the ribbon renderer and encode the seamless hero loop used by v2.html.
set -euo pipefail
cd "$(dirname "$0")"
W=${W:-1280}; H=${H:-720}; FPS=${FPS:-30}; SECONDS_LOOP=6
OUT=../../assets/ribbon-loop.mp4
mkdir -p ../../assets
g++ -std=c++20 -O3 -march=native -o /tmp/ribbon-render ribbon.cpp
/tmp/ribbon-render "$W" "$H" 0 $((FPS * SECONDS_LOOP)) "$FPS" |
  ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s "${W}x${H}" -r "$FPS" -i - \
    -c:v libx264 -preset slow -crf 22 -pix_fmt yuv420p -movflags +faststart -an "$OUT"
ffmpeg -y -loglevel error -i "$OUT" -c:v libvpx-vp9 -b:v 0 -crf 34 -row-mt 1 -an ../../assets/ribbon-loop.webm
ffmpeg -y -loglevel error -i "$OUT" -frames:v 1 -q:v 3 ../../assets/ribbon-poster.jpg
ls -la "$OUT" ../../assets/ribbon-poster.jpg
