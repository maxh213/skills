#!/usr/bin/env bash
# Headful Chromium in its own virtual X display, driven over the DevTools port.
#   browser.sh start <name> <WxH> [chrome args...]   prints DISPLAY, PORT, W, H and saves them to $STATE/<name>.env
#   browser.sh stop <name>                           kills that browser and display by saved PID, removes its profile
# It never touches the real desktop: WAYLAND_DISPLAY is unset and Chromium is forced onto X11 inside Xvfb.
# Animations: start anim 1920x1200.  Phone recordings: record.sh sets its own size and pixel density.
set -euo pipefail
STATE="${SPRINT_DEMO_STATE:-${TMPDIR:-/tmp}/sprint-demo-browsers}"; mkdir -p "$STATE"
CH="${CHROMIUM:-$(ls -d "$HOME"/.cache/ms-playwright/chromium-*/chrome-linux64/chrome 2>/dev/null | sort -V | tail -1)}"
cmd="${1:-}"; name="${2:-}"; [ -n "$cmd" ] && [ -n "$name" ] || { sed -n '2,7p' "$0"; exit 2; }
envf="$STATE/$name.env"
case "$cmd" in
start)
  size="${3:?WxH}"; shift 3
  [ -x "$CH" ] || { echo "no Chromium: set CHROMIUM or run 'npx playwright install chromium'" >&2; exit 1; }
  [ -f "$envf" ] && "$0" stop "$name" >/dev/null 2>&1 || true
  n=90; while [ -e "/tmp/.X11-unix/X$n" ] || [ -e "/tmp/.X$n-lock" ]; do n=$((n+1)); done
  port=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1])')
  Xvfb ":$n" -screen 0 "${size}x24" -nolisten tcp >/dev/null 2>&1 & xpid=$!
  for _ in $(seq 30); do [ -e "/tmp/.X11-unix/X$n" ] && break; sleep 0.1; done
  prof="$STATE/$name-profile"; mkdir -p "$prof"
  env -u WAYLAND_DISPLAY XDG_SESSION_TYPE=x11 DISPLAY=":$n" "$CH" --ozone-platform=x11 --user-data-dir="$prof" \
    --no-first-run --no-default-browser-check --disable-sync --password-store=basic --allow-file-access-from-files \
    --hide-scrollbars --window-position=0,0 $(case " $* " in *" --window-size="*) ;; *) echo "--window-size=${size/x/,}";; esac) --remote-debugging-port="$port" "$@" $(case " $* " in *" --app="*) ;; *) echo about:blank;; esac) \
    >"$STATE/$name-chrome.log" 2>&1 & cpid=$!
  for _ in $(seq 150); do curl -s "127.0.0.1:$port/json/version" >/dev/null 2>&1 && break; sleep 0.1; done
  curl -s "127.0.0.1:$port/json/version" >/dev/null || { echo "Chromium did not start, see $STATE/$name-chrome.log" >&2; kill $cpid $xpid 2>/dev/null; exit 1; }
  printf 'DISPLAY=:%s\nPORT=%s\nW=%s\nH=%s\nXPID=%s\nCPID=%s\n' "$n" "$port" "${size%x*}" "${size#*x}" "$xpid" "$cpid" > "$envf"
  grep -v PID "$envf" ;;
stop)
  [ -f "$envf" ] || { echo "no browser named $name"; exit 0; }
  # shellcheck disable=SC1090
  . "$envf"; kill "$CPID" 2>/dev/null || true; sleep 0.5; kill "$XPID" 2>/dev/null || true
  rm -rf "${STATE:?}/${name:?}-profile" "${STATE:?}/${name:?}-chrome.log" "$envf"; echo "stopped $name" ;;
*) sed -n '2,7p' "$0"; exit 2 ;;
esac
