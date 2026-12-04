---
name: sprint-demo
description: >
  Build the end-of-sprint demo deck: a claude.ai Slides artifact that shows non-technical colleagues
  what the whole team did this sprint, grounded in ClickUp, GitHub, Slack and live measurements, with
  real screenshots, genuine screen recordings and explainer animations. Use when the user asks for the
  sprint demo, demo slides or deck, a sprint review presentation, or /sprint-demo.
argument-hint: "[sprint number] [demo date and time] [previous demo deck link]"
---

# Sprint demo deck

The deck is presented by the user to the product owner and colleagues, most of them not developers. A good one reads like a story of the sprint: what people outside the team can now see, what changed behind the scenes and why it matters, what the team learned, what is honestly not done, then a live demo. Every sentence on a slide can be traced to a card, a merged change, a message or a measurement, and the trace sits in that slide's speaker notes.

`$PLUGIN_ROOT` is `python3 …/scripts/credentials.py plugin-root`; tokens come from `credentials.py get clickup.token|slack.token|clickup.team_id|github.org|gcp.project`. Scripts live in `$PLUGIN_ROOT/skills/sprint-demo/scripts/`. If the org's `deck-planning` skill is installed, load it too: its accuracy and privacy rules apply on top of these.

## The bar (applies to every step)

- **Plain words.** Name things by what they do for people ("the groups' admin", "a developer's AI helper", "a practice copy of the live site"), never by internal tool, service or repo names. Ticket ids, pull request numbers, machine names and figures with units go in the speaker notes, which are for questions.
- **Evidence.** Every claim comes from the sprint record (step 2). If something can't be traced, cut it or mark the gap for the user. Numbers are measured from the source, and the notes say how. A number worked out from others ("about 1.2 million a day at that pace") is labelled as worked out. Partial results are labelled on the slide itself ("part 1", "test still running · first results").
- **Genuine media.** A recording shows a real person's flow: every field typed, every click made. A canned clip that skips steps is not a user flow, even if it came from the pull request. Anything staged is disclosed on screen and in the notes: a test computer instead of the live site, a slowed step, an explanatory card.
- **Honest status.** Pills say what is true today: Live (merged and deployed), In review, In progress, Next. The gaps slide says what isn't done, including things that sound bad.
- **People.** Credit the people who did each piece ("Built by …, design by …, checked by …"), using names as the team writes them. Never frame a slide as "you asked" unless the audience did ask. Notes from the last demo are "Notes from the <date> demo".
- **Private.** Leave illness, people leaving, working-hours disputes and similar HR matters off the slides. Tell the user about anything sensitive you kept or left off. Colleagues' photos need their consent.
- **Live deck.** The user edits the deck on its page while you work. Re-read every file you are about to replace, and never overwrite their edits (see `references/deck.md`).

## Steps

### 1. Pin the demo

Find the current sprint, its date window, the demo date and time, and the previous demo. Run `sprint-tasks` for the sprint. Then find the demo card, the previous sprint's demo card and the previous deck, as described in `references/evidence.md`, section 1. A missing demo card is normal: take the user's request as the task and create no card.

**Done when** you know the sprint window, the demo slot, and the previous deck. Its `deck.json`, `deck.css` and every slide must be read, or the user must have confirmed there is none. Take the look, the outline and the speaker-note style from it.

### 2. Gather the sprint record

Pull everything the team did in the window: every card in the sprint list (closed included), with status, assignees, comments and attachments. Add merged and open pull requests, the team channels' history with threads, and any results artifacts or measurements a slide will quote. Commands are in `references/evidence.md`, section 2.

Write a **digest** in the scratchpad with one line per card: id, title, people, true state today, the evidence links, the visual candidates (screenshots, videos, artifacts) and the slide it feeds, or "skip" with a reason. Add the non-card work found in Slack and pull requests: decisions, workshops, design work, self-development, infrastructure.

**Done when** every card in the sprint list is in the digest and every team member's work appears in it. Anyone with nothing found gets flagged for the user, not left out silently.

### 3. Outline

Start from the previous deck's outline and fit this sprint's digest to it. The shape that worked:

1. Cover, then the sprint in one sentence.
2. Since the last demo: the notes from that demo and what became of them.
3. What visitors notice now: one slide per visible change, each with a screenshot or recording.
4. What the admin users (groups, editors) can now do.
5. Behind the scenes: speed, sturdiness, privacy, tests. Use big numbers with before and after, and explainer animations for invisible work.
6. Planning ahead: workshops, design, decisions.
7. Self-development: how people are learning new tools, one animation per set-up.
8. What is not done yet.
9. Live demo: three steps, links, and what to check beforehand in the notes.

Group the slides into 4–6 sections in `deck.json`, each with a one-line description. Give each slide one idea, a headline a non-technical colleague would say out loud, and 2–4 short cards or points.

**Done when** each planned slide has its headline, its evidence from the digest and its visual.

### 4. Build the deck

Create the Slides artifact and carry over the previous deck's design system, `deck.css` and slide patterns, or `templates/deck.css` if there is no previous deck. Write the slides and publish the cover first, then batches of two or three, so the user can watch it fill. Mechanics, slide patterns and the publishing rules are in `references/deck.md`.

**Done when** every outlined slide is published and every slide has speaker notes. The notes carry the sources, the people, the exact figures and what the slide does not claim.

### 5. Visuals

Every slide that talks about something people can see shows it, and every piece of invisible work worth a slide gets an explainer animation. Read `references/media.md` before making any of them. In order of preference:

1. Real screenshots from cards and pull requests, cropped to the part that matters.
2. A genuine screen recording on the live demo site, or on a local run of the pull request when the change isn't live yet.
3. A motion-graphics animation rendered frame by frame. Use the flat kit by default; the cinematic kit is for a "wow" alternative.
4. Links to designs, reports and recordings, for everything else.

**Done when** each visual has been looked at frame by frame or as a contact sheet before upload. Each video plays as an mp4 with a still that shows the change, and alt text describes what is actually shown.

### 6. Read it back

Read every slide and every note against the digest and the bar above. Check that the claims are traced, the words are plain, the names and credits are right, the numbers are exact or labelled, the statuses are true today, and nothing private is on a slide. Fix what fails. Dense slides can't be previewed here, so work out their heights against the 1920×1080 canvas (see `references/deck.md`).

**Done when** every slide passes, or its remaining problem is on the hand-over list.

### 7. Hand over

Reply with:

- The deck link.
- One line per section on what's in it.
- What to check before the demo:
  - Any sensitive slide.
  - Consent for photos of people.
  - Gaps where you found nothing, such as a team member with no work found.
  - Statuses that may change before the demo.
  - That you couldn't preview the deck pages, so the user should page through them once.
- Anything you left behind, such as a worktree or a local `.env`.

Stop every browser, virtual display, local server and container you started; `browser.sh stop` and the render and record scripts already clean up after themselves.

## When the user asks for changes

- **A different style:** keep what exists and add the new version as an alternative slide right after the original. Start its notes with "ALTERNATIVE VERSION: keep one of the two". The user chooses.
- **Too fast:** render again with a larger slow factor (`render.sh … <seconds> 1.5`). Don't stretch the existing mp4, which judders. Update the stated lengths in the notes. Leave screen recordings at real speed unless asked, because their notes say "real time".
- **New results, such as a test that finished:** update the animation, then every slide that mentions the same work: status cards, the gaps slide and the notes. Keep labels like "first results" true.
- **A link you can't open:** say so and ask for another link or a screenshot. Don't guess at its contents.
- **The user changes wording on the page:** their wording wins. Read it before your next edit and keep it.
