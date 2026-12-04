# Building and publishing the Slides deck

## Create it

1. Call the artifacts `guide` tool with `intent: "slides"` and follow its answer. It names the Slides type to start from. Read that type's `SKILL.md` and its `reference/deck-files.md`, plus `reference/images.md` before the first picture.
2. `create_from_type` with the title "<Project> Sprint N demo". The deck starts private to the user.
3. Carry over the previous deck's look:
   - its `deck.json` `designSystems` entry, with the tokens copied in using `copy_file` (to `project/ds/<namespace>/tokens.json`);
   - its `faces` (fonts);
   - its `project/deck.css`.

   With no previous deck, use `templates/deck.css` and the project's design system from `list_artifacts` (`type: "Design System"`).
4. Write the files locally (scratchpad), then send them with `publish_files` (`mode: "patch"`). `deck.json` lists `order`, `cover`, and `sections` (`s1…`, each with `start` and a one-line `description`).

## Slide patterns (classes from `templates/deck.css`)

Every slide is `<section id="<id>" data-transition="fade">`. Add `class="dark"` for the cover, demo and video slides, and `class="accent"` for big-number slides. Each slide has an `<aside>` with the speaker notes. Items with `class="in" style="--i:N"` rise in one after another.

```html
<!-- a row of cards with status, people and links -->
<p class="eyebrow">Behind the scenes</p>
<h2>Getting ready for busy days</h2>
<div class="row">
  <div class="card in" style="--i:0"><div class="pillrow"><p class="pill ok">Live</p></div>
    <h3>No freezing when it's slow</h3><p class="txt">One or two plain sentences.</p>
    <p class="by">Name · checked by Name · <a href="…">card</a></p></div>
  …
</div>
<p class="foot">Project · Sprint N demo</p>
<aside>Sources (ticket ids, PR numbers), exact figures, who did what, and what the slide doesn't claim.</aside>
```

Pills: `ok` = Live, `wip` = In review or In progress, `todo` = Next. Card variants: `top` (teal top rule), `tonal`, `warn` (an issue to raise), `deep` (on accent slides).

```html
<!-- a phone video beside its points -->
<div class="media">
  <img class="phone" src="/_blob/<still>" data-video="/_blob/<clip>" alt="What the recording shows, step by step" style="width:290px;height:628px">
  <div class="points">
    <p class="note in" style="--i:1"><b>Scroll past the form,</b> and a button slides up.</p>
    <p class="by-line in" style="--i:4">Built by … from …'s design.</p>
    <p class="links in" style="--i:5"><a href="…">Try it on the demo site</a></p>
  </div>
</div>
```

Other patterns:

- **A row of screenshots:** `.row > .shot` with an `img.pic`, `h3`, `.txt` and `.by` inside each shot.
- **Before/after numbers:** a `.stats` block holding `.stat.before`, an arrow, and `.stat`, each with `.num`, `.unit` and `.txt`.
- **Live-demo steps:** `.dsteps > .dstep`.
- **Small items with a state:** `.grid9 > .mail(.live)`.
- **A full-screen video:** one `<img src="/_blob/<still>" data-video="/_blob/<clip>" alt="…" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover">` and the notes.

A video is always an `<img>` with `data-video`, and its still shows the change itself. The Slides type only shows files uploaded into the deck. External picture links (R2, GitHub) don't display, so upload them first (`references/media.md`).

## Publishing while the user edits

- Publish the cover first, then two or three slides at a time.
- **Before every publish after the first:** call `get_artifact`. If the version isn't your last one, the user has edited on the page: re-read (`read_file`) every file you are about to send and make your change on what it holds now. A publish warning that the previous version "was saved from the artifact's page" means the same thing. Tell the user which files you replaced.
- **A 409 conflict:** list the files again, re-read, and redo the change. Never resend an old copy.
- **Small text changes:** use `edit_version` with exact `old_text` (it must be unique in the file).
- **Public artifacts:** once the user shares the deck publicly, every save and upload must pass `shared_live: "public"` and `artifact_title`.
- **Slides the user deleted:** they stay deleted. Keep their wording changes too.

## Checking the layout

The deck viewer can't be rendered from here. For dense slides (two card rows, long headlines, pictures with captions), add up the heights against the 1080-pixel canvas: the padding is 128 px at the top and 160 px at the bottom, so 792 px is usable.

- A two-line `h2` at 64 px is about 140 px.
- A card line at 26 px is about 35 px.

Keep headlines to one line where possible: give the `h2` an explicit `width:1560px` and shorten it until it fits. Tell the user that the deck pages weren't previewed.
