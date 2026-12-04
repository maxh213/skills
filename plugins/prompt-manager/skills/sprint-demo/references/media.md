# Pictures, recordings and animations

Scripts are in `$PLUGIN_ROOT/skills/sprint-demo/scripts/`. They need Chromium (they find Playwright's under `~/.cache/ms-playwright`, or use `$CHROMIUM`), plus Xvfb, ffmpeg, node, xdotool, ImageMagick and Pillow. Every browser runs headful inside its own Xvfb display, never on the user's desktop.

## Picking the visual

| The slide is about | Show |
|---|---|
| Something a visitor or admin user can see | A screenshot from the card or PR, or a screen recording of the real flow |
| A change that only shows when you do something (a sticky bar, a list opening, a confirmation) | A screen recording |
| Invisible work: infrastructure, test results, how an AI helper works | An explainer animation, full screen |
| A number that moved | A big before/after on an accent slide; a data-driven animation if it needs a story |
| Designs, reports, recordings, decisions | Links on the card |

## Pictures

1. Download every attachment and PR image into its own folder.
2. Look at all of them on a contact sheet (`magick montage -label '%f' … -geometry 300x300+6+6 sheet.png`, then read the sheet).
3. Drop any picture that would misrepresent the change: one showing the closed field when the change is the open list, or one from before the change. Note any placeholders or test data in the speaker notes.
4. Crop to the part that matters with Pillow (`Image.open(p).crop((l,t,r,b))`) and check the crop.
5. Upload with `upload_asset` (up to 10 files per call) and use the returned `/_blob/<id>`. Write alt text describing what the picture actually shows.

## Video files

- **Format:** H.264 mp4, `-pix_fmt yuv420p -movflags +faststart`, no audio.
- **Convert GIFs:** `ffmpeg -i in.gif -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart out.mp4`.
- **The still:** take the frame that shows the change (`ffmpeg -ss <t> -i clip.mp4 -frames:v 1 still.png`) and upload it with the clip.
- **Broken files:** a webm that won't decode gets skipped, and the hand-over says so.
- **Checking:** look at frames of every video before upload, via a contact sheet of 5–8 moments.

## Screen recordings: genuine flows

`record.sh <url> <steps.txt> <out.mp4> [430x880]` opens the URL in a phone-sized app window. It records only the page, at 2× density, while `drive.mjs` performs the steps with real X mouse and keyboard input, so native popups such as `<select>` lists open on camera.

```text
# steps.txt: one step per line
scroll #firstName
pause 800
click #firstName
type Ada 120
click select[name=country]
pause 900
type pol 150
key Return
click #email
type ada@example.org 90
click button[type=submit]
wait h1 8000
pause 1500
```

Steps: `goto`, `pause`, `scroll`, `click`, `type <text> [delayMs]`, `key <name> [count]`, `wait <selector> [ms]`, `eval <js>`. Use the same `drive.mjs` alone (`DISPLAY=:N node drive.mjs <port> <steps>`) with a browser from `browser.sh start`.

- **Where:** record on the live site's demo pages, never on staging if staging is behind. Use a test identity (`ada@example.org`) and say in the notes where it was recorded.
- **When the change isn't live yet:** run its pull request locally.
  1. `git worktree add --detach <dir> origin/<branch>`, then install.
  2. Start a throwaway database container, run the migrations and seed, and set emails to go to a log.
  3. Record the real flow there and label the video "(test run)" on the slide.
  4. If a step happens off screen, such as the email arriving, show a short card that says what happens and that this is a test computer (serve it over `python3 -m http.server`, because a web page can't navigate to `file://`). Then open the real link from the log.
  5. Afterwards, stop the servers, remove the containers and the test data, and tell the user about the worktree and any `.env` you left.
- **A step too quick to see** (a spinner shown for 70 ms): slow only that segment and say so in the notes. For example: `trim` it out, `setpts=(PTS-STARTPTS)*N` it, then `concat` it back with the real-time parts. Everything else stays real time.
- **Trimming:** cut the dead start and end (`-ss`, `-t`).

## Explainer animations

Each animation is a 1920×1080 web page whose CSS animations start at `--at` seconds. `seek(t)` freezes them at time t, `render.sh` captures every frame through DevTools, and ffmpeg encodes them. That makes the motion smooth and exact, whatever the machine's speed.

**Two kits** (`scripts/motion/`):

- `flat.py`: the deck's own colours, a dark navy stage, Roboto, captions along the bottom. It provides `cap()`, `stars()`, `server()`, and the classes `.tile .card .pill .stamp .avatar .tick .fly .out .pop .win .grow .cover`. Use it by default: it matches the deck.
- `cinematic.py`: a sky-to-horizon gradient, perspective floor, clouds, film grain, a white monolith "server", 3D paper cards, a blue selection box, and serif headlines that rise word by word. It provides `base()`, `headline()`, `sel()`, `paper()`. It's for a "wow" version; offer it as an alternative slide.

```python
import sys; sys.path.insert(0, '<scripts>/motion'); from flat import *
body  = stars(70, 11) + server(0.4, 'A practice copy of the live site', 'same size, same settings')
body += cap(0.5, 3.6, 'We made a practice copy of the live site.')
body += '<div class="a pop" style="--at:4.2s;left:760px;top:640px;font-size:84px;font-weight:700" id="n">0</div>'
js = "<script>window.onSeek=t=>{n.textContent=Math.round(Math.min(1,Math.max(0,(t-4.2)/7.8))*20947).toLocaleString('en-GB')}</script>"
write('scene.html', page('', body, js))
```

Use `window.onSeek(t)` for anything text-based that changes over time, such as counters or a clock.

**Writing the beats:**

- One idea per beat, and one caption per beat in plain words. Allow 3.5–4.5 s per beat in page time.
- Before writing, list the beats with their facts and sources. Every element on screen comes from the evidence (a README, someone's own message, the results data), and the notes cite it.
- Draw quantities to scale, so a bar for 50,000 next to 1.2 million looks tiny, and put the real figure beside it. Label partial results on screen.
- Show real people with their Slack photos (`slack_photos.py <dir> "Name" …`); a "DEFAULT AVATAR" result means use initials. The hand-over asks the user to check consent, and that matters more once the deck is shared widely.
- End with a summary card, such as "What we can expect", with three rows: ✓ proven, ! needs fixing, → next.
- Keep everything inside the safe area. Headlines and captions must not run into objects: check at every beat.

**Workflow:**

1. Write the generator in the scratchpad and run it to produce the page.
2. Preview every beat: `render.sh scene.html sheet.png --at 2,6,10,…`, then read the sheet. Fix overlaps, wrapping and empty moments, and preview again.
3. Do the full render: `render.sh scene.html out.mp4 <page seconds> [slow=1.25] [crf=20]`. The default plays at 80% speed, because 1× was too fast to follow. For the cinematic kit, call `make_noise(<page dir>)` before rendering, and use crf 29, because film grain makes files ten times bigger.
4. Make a contact sheet from the mp4 and look at it. Pick the still (often the summary card) and upload both files.
5. Put the video on its own `class="dark"` slide as a full-screen `<img data-video>`. The notes give its length, what each beat shows and the sources.

## Gotchas

- **The user's real desktop:** Chromium started without `env -u WAYLAND_DISPLAY … --ozone-platform=x11` opens there. Use `browser.sh`, which does this for you.
- **Killing processes:** `pkill -f <pattern>` can match your own shell and kill it. Stop things by saved PID (`browser.sh stop`) or by the PID listening on a port (`ss -ltnp`).
- **ffmpeg:** `-vsync` is gone; use `-fps_mode passthrough`.
- **zsh:** `set -- $pair` doesn't split words in zsh. Loop over explicit values instead.
- **Unreadable artifacts:** an artifact link the tools can't open stays unread. Ask for another link or a screenshot.
