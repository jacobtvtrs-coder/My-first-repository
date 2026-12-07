#!/usr/bin/env bash
# Renders the barber reels and evens out their sound level (-16 LUFS: the
# natural clipper/room sound, leaving room for Instagram music on top).
# Usage: scripts/render-reels.sh [reel ids...]   (default: all)
set -uo pipefail
cd "$(dirname "$0")/.."
BROWSER=${BROWSER:-/opt/pw-browsers/chromium-1243/chrome-linux64/chrome}
ids=("$@")
[ ${#ids[@]} -eq 0 ] && ids=(reel1-result-first reel2-curls reel3-asmr reel4-loop reel5-bw-to-color reel6-double reel7-strobe)
mkdir -p out/reels
for id in "${ids[@]}"; do
  npx remotion render "$id" "out/reels/$id.raw.mp4" --browser-executable="$BROWSER" --crf=14 --log=error || { echo "FAILED $id"; continue; }
  if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "out/reels/$id.raw.mp4" | grep -q .; then
    ffmpeg -v error -y -i "out/reels/$id.raw.mp4" -c:v copy \
      -af "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000" -c:a aac -b:a 192k \
      -movflags +faststart "out/reels/$id.mp4"
  else
    cp "out/reels/$id.raw.mp4" "out/reels/$id.mp4"
  fi
  rm -f "out/reels/$id.raw.mp4"
  echo "done $id $(ffprobe -v error -show_entries format=duration -of csv=p=0 out/reels/$id.mp4)s"
done
