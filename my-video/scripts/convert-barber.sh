#!/usr/bin/env bash
# Converts the "Barber videos" folder clips to 1080p normal (BT.709) video with
# natural color (HDR phone clips are tone-mapped), keeping their own sound.
# Output: public/footage/barber/<name>.<driveid>.mp4 (short side 1080px).
set -euo pipefail
cd "$(dirname "$0")/.."
HDR='zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=pc'
mkdir -p public/footage/barber
for f in "$@"; do
  base=$(basename "$f"); base=${base%.*}
  out=public/footage/barber/$base.mp4
  [ -f "$out" ] && continue
  trc=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")
  # iPhones also record a spatial-audio track ffmpeg can't read: use the
  # normal (AAC) track.
  aidx=$(ffprobe -v error -select_streams a -show_entries stream=index,codec_name -of csv=p=0 "$f" | awk -F, '$2=="aac"{print $1; exit}')
  amap="-map 0:${aidx:-a?}"
  if [ "$trc" = "arib-std-b67" ] || [ "$trc" = "smpte2084" ]; then vf="$HDR,"; else vf=""; fi
  ffmpeg -v error -y -i "$f" -map 0:v:0 $amap \
    -vf "${vf}scale='if(gt(iw,ih),-2,1080)':'if(gt(iw,ih),1080,-2)':flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -crf 16 -preset fast -colorspace bt709 -color_primaries bt709 \
    -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 48000 "$out" \
    && echo "done $base" || { rm -f "$out"; echo "FAILED $base"; }
done
