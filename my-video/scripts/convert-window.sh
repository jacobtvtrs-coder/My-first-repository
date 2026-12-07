#!/usr/bin/env bash
# Converts one time window of a long clip the same way as convert-barber.sh
# (HDR -> natural color, 1080 wide, sound kept), so very long recordings don't
# have to be converted in full.
# Usage: scripts/convert-window.sh <source.mov> <start_sec> <duration_sec> <out_name>
#   -> public/footage/barber/<out_name>.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
src=$1; start=$2; dur=$3; name=$4
out=public/footage/barber/$name.mp4
[ -f "$out" ] && { echo "have $name"; exit 0; }
HDR=$(sed -n "s/^HDR='\(.*\)'$/\1/p" scripts/convert-barber.sh)
aidx=$(ffprobe -v error -select_streams a -show_entries stream=index,codec_name -of csv=p=0 "$src" | awk -F, '$2=="aac"{print $1; exit}')
ffmpeg -v error -y -ss "$start" -t "$dur" -i "$src" -map 0:v:0 -map "0:${aidx:-a?}" \
  -vf "$HDR,scale=1080:-2:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -crf 16 -preset fast -colorspace bt709 -color_primaries bt709 \
  -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 48000 "$out" \
  && echo "done $name" || { rm -f "$out"; echo "FAILED $name"; }
