#!/usr/bin/env bash
# Render an animation page to H.264 mp4, or to a contact sheet of chosen moments.
#   render.sh <page.html> <out.mp4> <seconds> [slow=1.25] [crf=20]
#   render.sh <page.html> <sheet.png> --at t1,t2,t3,...          (preview: check every beat before the full render)
# slow 1.25 plays the page at 80% speed (the default: viewers found 1x too fast to follow).
# Use crf 29 for the cinematic kit (film grain makes files huge otherwise).
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
page="$(realpath "$1")"; out="$(realpath -m "$2")"; work="$(mktemp -d "${TMPDIR:-/tmp}/render.XXXXXX")"
name="render-$$"; trap '"$here/browser.sh" stop "$name" >/dev/null 2>&1 || true; rm -rf "${work:?}"' EXIT
eval "$("$here/browser.sh" start "$name" 1920x1200 | sed 's/^/export /')"
if [ "${3:-}" = "--at" ]; then
  node "$here/cap.mjs" "$PORT" "file://$page" "$work" "$4" 30 >/dev/null
  n=$(ls "$work" | wc -l); cols=$(( n < 3 ? n : 3 ))
  ffmpeg -loglevel error -y -pattern_type glob -i "$work/*.jpg" -vf "scale=640:-1,tile=${cols}x$(( (n + cols - 1) / cols ))" -frames:v 1 "$out"
  echo "sheet $out ($n frames, left to right, top to bottom)"
else
  secs="$3"; slow="${4:-1.25}"; crf="${5:-20}"
  len=$(python3 -c "print(round($secs*$slow,3))")
  node "$here/cap.mjs" "$PORT" "file://$page" "$work" "$len" 30 "$slow" | grep -v '^frame'
  ffmpeg -loglevel error -y -framerate 30 -i "$work/f%05d.jpg" -c:v libx264 -preset slow -crf "$crf" -pix_fmt yuv420p -movflags +faststart "$out"
  echo "video $out $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")s $(du -h "$out" | cut -f1)"
fi
