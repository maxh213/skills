#!/usr/bin/env python3
"""Download people's Slack profile photos, for animations and slides that show the team.

    python3 slack_photos.py <outdir> "First Last" UABC123 "Nickname" ...

Each argument is a Slack user id or a name (matched against real name, display name and handle,
case-insensitive; a name that matches more than one person is skipped and its candidates listed).
Writes <outdir>/<slug>.jpg|png and prints one line per person. "DEFAULT AVATAR" means the person has
no photo: use their initials instead of the generic image. The token is slack.token from the
prompt-manager credential store, or $SLACK_TOKEN.
"""
import json, os, re, subprocess, sys, urllib.parse, urllib.request
from pathlib import Path

def token():
    if os.environ.get('SLACK_TOKEN'):
        return os.environ['SLACK_TOKEN']
    creds = Path(__file__).resolve().parents[3] / 'scripts' / 'credentials.py'
    return subprocess.run([sys.executable, str(creds), 'get', 'slack.token'], capture_output=True, text=True, check=True).stdout.strip()

def api(tok, method, **params):
    req = urllib.request.Request(f'https://slack.com/api/{method}?{urllib.parse.urlencode(params)}', headers={'Authorization': f'Bearer {tok}'})
    r = json.load(urllib.request.urlopen(req))
    if not r.get('ok'):
        raise SystemExit(f'{method}: {r.get("error")}')
    return r

def all_users(tok):
    users, cursor = [], ''
    while True:
        r = api(tok, 'users.list', limit=500, cursor=cursor)
        users += [u for u in r['members'] if not u.get('deleted') and not u.get('is_bot')]
        cursor = r.get('response_metadata', {}).get('next_cursor')
        if not cursor:
            return users

def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    tok = token(); users = None
    for want in sys.argv[2:]:
        if re.fullmatch(r'[UW][A-Z0-9]{6,}', want):
            u = api(tok, 'users.info', user=want)['user']
        else:
            users = users or all_users(tok)
            w = want.lower()
            hits = [u for u in users if w in {(u.get('real_name') or '').lower(), (u['profile'].get('display_name') or '').lower(), u['name'].lower()}]
            hits = hits or [u for u in users if (u.get('real_name') or '').lower().startswith(w)]
            if len(hits) != 1:
                print(f'{want}: {"no match" if not hits else "ambiguous: " + ", ".join(h.get("real_name", h["name"]) + " " + h["id"] for h in hits)}')
                continue
            u = hits[0]
        p = u['profile']; url = p.get('image_512') or p.get('image_192')
        slug = re.sub(r'[^a-z0-9]+', '-', (u.get('real_name') or u['name']).lower()).strip('-')
        ext = 'png' if url.split('?')[0].endswith('.png') else 'jpg'
        data = urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': f'Bearer {tok}'})).read()
        (out / f'{slug}.{ext}').write_bytes(data)
        print(f'{want}: {u.get("real_name")} {u["id"]} -> {out / f"{slug}.{ext}"}' + ('' if p.get('is_custom_image') else '  DEFAULT AVATAR'))

if __name__ == '__main__':
    main()
