#!/bin/sh
# sh blender/video.sh ПАПКА_С_КАДРАМИ (после blender/grade.py)
set -e; cd "$(dirname "$0")/../media"
X="-c:v libx264 -pix_fmt yuv420p -preset slow -movflags +faststart -an -loglevel error -y"
ffmpeg -framerate 20 -i "$1/fly_%03d.png" $X -crf 23 fly.mp4
for m in dim lit; do ffmpeg -stream_loop 7 -framerate 12 -i "$1/${m}_%03d.png" $X -crf 24 $m.mp4; done
ffmpeg -i "$1/fly_000.png" -q:v 3 -loglevel error -y out.jpg
[ -f "$1/far_000.png" ] && ffmpeg -i "$1/far_000.png" -q:v 4 -loglevel error -y far.jpg
