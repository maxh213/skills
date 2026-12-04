# Where the sprint record lives

Set up once per shell:

```bash
PLUGIN_ROOT=$(python3 …/scripts/credentials.py plugin-root)
CU_TOKEN=$(python3 "$PLUGIN_ROOT/scripts/credentials.py" get clickup.token)
TEAM_ID=$(python3 "$PLUGIN_ROOT/scripts/credentials.py" get clickup.team_id)
SLACK_TOKEN=$(python3 "$PLUGIN_ROOT/scripts/credentials.py" get slack.token)
GITHUB_ORG=$(python3 "$PLUGIN_ROOT/scripts/credentials.py" get github.org)
```

Save raw API pages to files in the scratchpad and work from those. Responses are large, and you will come back to them for every slide.

## 1. The demo, its card and the previous deck

- **Sprint and window:** `python3 "$PLUGIN_ROOT/skills/sprint-tasks/scripts/sprint_tasks.py" --all` prints the sprint list. Its name carries the dates (`Sprint N (M/D - M/D)`). Take the list id from there and fetch every task, closed ones included:
  `GET /api/v2/list/{list_id}/task?include_closed=true&subtasks=true&page={0,1,…}` until a page comes back empty.
- **Demo cards:** demo cards are often not in the sprint list (past ones were called "Gather staging content for the Sprint N sprint demo"). Search the team's recent tasks and keep names containing demo, presentation or review (also "prezentacja"):
  `GET /api/v2/team/{TEAM_ID}/task?include_closed=true&subtasks=true&order_by=updated&date_updated_gt={ms, ~40 days ago}&page=N`
- **The previous demo:** the previous demo card's comments usually hold the link to its deck (`claude.ai/artifact/…`) and the notes people left at that demo. Those notes become the "since the last demo" slide. Comments need the internal id: `GET /api/v2/task/{internal_id}/comment`. If there is no link, try `list_artifacts` with `query: "demo"`, then ask the user.
- **Demo time and place:** earlier agent sessions often know them (`grep -l -i 'sprint demo' ~/.claude*/projects/*/*.jsonl`), as do the team channels. Note which site to demo on (live demo groups or staging) and whether staging is current.

## 2. The record, per source

**ClickUp, per card:** keep `custom_id`, name, status, assignees, `date_done`, `url`, the description, comments, and `attachments[].url` (screenshots and videos people already made). Download attachments into their own folder under the scratchpad and look at each one before it goes anywhere near a slide.

**GitHub:** find the repos from the links in the cards and PR titles. Then:

```bash
gh pr list --repo "$GITHUB_ORG/<repo>" --state merged --search "merged:>=<window start>" --limit 200 \
  --json number,title,author,mergedAt,url
gh pr list --repo "$GITHUB_ORG/<repo>" --state open --json number,title,author,reviewDecision,url
gh api repos/$GITHUB_ORG/<repo>/pulls/<n> -q .body   # before/after screenshots, often pub-*.r2.dev or user-attachments links
```

A merged PR is "Live" only once it is deployed. Check the deploy, or ask if unsure.

**Slack:** list the project's channels (`conversations.list`, `types=public_channel,private_channel`; names containing the project's slug, plus the team channel). Then pull each one's history for the window (`conversations.history?channel=…&oldest=<window start epoch>&limit=200`, paginate) and the replies of every message with `reply_count` (`conversations.replies`). Use `search.messages` (`query=<topic> after:YYYY-MM-DD`) for specific facts, such as someone's self-development or a decision. Skip review-request pings when reading. Resolve user ids to names with `users.info`.

**Measurements a slide will quote:** take them from the system, not from memory or a card.

- **Deploy time:** CI build history for the production deploy trigger, e.g.

  ```bash
  gcloud builds list --project=<p> --region=<r> --filter='substitutions.TRIGGER_NAME="<trigger>" AND createTime>"<date>"' --format='value(createTime,startTime,finishTime,status)'
  ```

  Then compare the median before against the runs since the change, and give the count and date range in the notes.
- **Machines:** `gcloud compute instances list --project=<p>`, which gives the name, size, labels and creation date.
- **Results the user links:** use `read_artifact`. A Data-type artifact keeps its content in its database: `db_list` the `datasets` collection, `db_get` the `files/index.html` path, then `read_asset` each dataset's blob id. Read the verdicts and the "what it doesn't show" notes, not just the headline figures.

**Self-development and anything personal:** use only what the person said themselves (Slack, a README, their DMs with the user), or what the user tells you. Say in the hand-over which parts rest on the user's word alone.

## The digest

One line per item, in the scratchpad:

```text
GLOBAL-123 | Sticky sign-up button | built: A · design: B · checked: C | Live since 4 Dec (PR 140 merged, deployed) | card video, PR screenshots | slide: sticky
GLOBAL-124 | Signature counter | built: D | In review (PR 119, 1 approval) | PR screenshot | slide: gaps
GLOBAL-125 | Rename env var | E | done | none | skip: not visible to anyone
```

Add lines for non-card work: decisions, workshops, design rounds, test results, self-development. Then check that every team member appears at least once.
