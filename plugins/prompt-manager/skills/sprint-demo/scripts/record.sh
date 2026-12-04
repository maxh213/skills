#!/usr/bin/env bash
# Screen-record a genuine flow at phone size: start a kiosk browser on <url>, record its whole virtual
# screen while drive.mjs performs <steps.txt>, then stop everything.
#   record.sh <url> <steps.txt> <out.mp4> [WxH css size=430x880]
# Output is the page viewport at 2x pixel density, without the browser's own bars. Trim the start and end afterwards with
# ffmpeg -ss/-t, then pick a still frame that shows the change itself.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
url="$1"; steps="$(realpath "$2")"; out="$(realpath -m "$3")"; css="${4:-430x880}"
cw=${css%x*}; chh=${css#*x}; name="rec-$$"
command -v xdotool >/dev/null || { echo "needs xdotool" >&2; exit 1; }
trap '"$here/browser.sh" stop "$name" >/dev/null 2>&1 || true' EXIT
# An app window (narrow enough for phone width) on a roomy screen, so native popups open where they
# should; only the page viewport, below the window's own bars, is recorded.
eval "$("$here/browser.sh" start "$name" "$(( cw * 2 + 200 ))x$(( chh * 2 + 400 ))" --force-device-scale-factor=2 --window-size="$cw,$(( chh + 60 ))" --app="$url" | sed 's/^/export /')"
sleep 3; node "$here/drive.mjs" "$PORT" wait body 15000
read -r X0 Y0 VW VH < <(node "$here/drive.mjs" "$PORT" eval "[Math.round(screenX*devicePixelRatio),Math.round((screenY+outerHeight-innerHeight)*devicePixelRatio),Math.floor(innerWidth*devicePixelRatio/2)*2,Math.floor(innerHeight*devicePixelRatio/2)*2].join(' ')" | tr -d '"')
ffmpeg -loglevel error -y -f x11grab -draw_mouse 0 -framerate 30 -video_size "${VW}x${VH}" -i "$DISPLAY.0+$X0,$Y0" \
  -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p "$out" & fp=$!
sleep 1; node "$here/drive.mjs" "$PORT" "$steps"; sleep 1.5
kill -INT $fp; wait $fp 2>/dev/null || true
echo "recorded $out $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")s"
