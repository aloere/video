#!/bin/bash
# assemble.sh WORKDIR OUT FPS(12 = even frames only, 24 = all). WORKDIR has frames/ caps/ mix.wav
set -e; cd "$1"; L=$(mktemp -d); i=0
for f in frames/[0-9]*.png; do n=$(basename $f .png); [ "$3" = 12 ] && [ $((10#$n % 2)) = 1 ] && continue
ln -s "$PWD/$f" $L/$(printf 'f%04d.png' $i); ln -s "$PWD/caps/$n.png" $L/$(printf 'c%04d.png' $i); i=$((i+1)); done
ffmpeg -v error -y -framerate $3 -i $L/f%04d.png -framerate $3 -i $L/c%04d.png -i mix.wav -filter_complex "[0]scale=1080:1920:flags=lanczos,unsharp=5:5:0.15,eq=gamma=1.08,vignette=PI/7[v];[v][1]overlay=format=auto,format=yuv420p[o]" -map '[o]' -map 2:a -r 24 -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
