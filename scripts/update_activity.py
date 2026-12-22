#!/usr/bin/env python3
"""Render assets/activity.svg from the GitHub contribution calendar.

Usage:
    GITHUB_TOKEN=... python3 scripts/update_activity.py            # fetch + render
    python3 scripts/update_activity.py --placeholder                # empty grid, no data
    python3 scripts/update_activity.py --from-json calendar.json    # render a saved response

Only the public contribution calendar is read. Nothing is invented: the
placeholder is clearly labelled and shows no numbers. Text is drawn from glyph
outlines (textpath.py), so this runs on a bare GitHub Actions runner.
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textpath import text as T, width as TW  # noqa: E402

LOGIN = "mithunveluru"
OUT = os.path.join(HERE, "..", "assets", "activity.svg")

BG, HAIR, HAIR2 = "#0c0d10", "#23262e", "#323640"
TEXT, MUTED, DIM, EMBER = "#ece8e1", "#a8a59f", "#74767d", "#f2a65a"
LEVELS = ["#171a20", "#4a3320", "#8c5a2b", "#cf8a45", "#f2a65a"]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-activity-svg"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def streaks(days):
    """days: list of (date, count) sorted ascending. Returns (current, longest)."""
    longest = run = 0
    for _, c in days:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    rev = list(reversed(days))
    i = 1 if rev and rev[0][1] == 0 else 0  # today may not have a contribution yet
    while i < len(rev) and rev[i][1] > 0:
        current += 1
        i += 1
    return current, longest


def level(count, cuts):
    if count <= 0:
        return 0
    for i, cut in enumerate(cuts, start=1):
        if count <= cut:
            return i
    return 4


def render(calendar=None):
    """calendar=None renders the labelled placeholder."""
    W, H = 880, 340
    cell, gap, x0, y0 = 12, 3, 42, 190
    cuts = [1, 2, 3]

    if calendar is None:
        end = date.today()
        start = end - timedelta(days=370)
        weeks = []
        d = start - timedelta(days=(start.weekday() + 1) % 7)
        while d <= end:
            weeks.append([(d + timedelta(days=i), 0) for i in range(7)])
            d += timedelta(days=7)
        stats = [("--", "LAST 12 MONTHS"), ("--", "CURRENT STREAK"), ("--", "LONGEST STREAK"), ("--", "ACTIVE DAYS")]
        footer = "FIRST SYNC PENDING  /  REFRESHED DAILY FROM THE GITHUB API"
    else:
        weeks = [[(date.fromisoformat(d["date"]), d["contributionCount"])
                  for d in w["contributionDays"]] for w in calendar["weeks"]]
        flat = [x for w in weeks for x in w]
        nonzero = sorted(c for _, c in flat if c > 0)
        if len(nonzero) >= 4:
            cuts = [nonzero[len(nonzero) * q // 4 - 1] for q in (1, 2, 3)]
        cur, lon = streaks(flat)
        stats = [(f"{calendar['totalContributions']:,}", "LAST 12 MONTHS"), (f"{cur}", "CURRENT STREAK, DAYS"),
                 (f"{lon}", "LONGEST STREAK, DAYS"), (f"{sum(1 for _, c in flat if c > 0)}", "ACTIVE DAYS")]
        footer = f"UPDATED {date.today().isoformat()}  /  PUBLIC CONTRIBUTIONS, FROM THE GITHUB API"

    weeks = weeks[-53:]
    body = T("CONTRIBUTION LOG", 44, 52, "mono_m", 12, EMBER, tracking=0.22)
    body += f'<line x1="44" y1="68" x2="{W-44}" y2="68" stroke="{HAIR}"/>'
    for i, (val, label) in enumerate(stats):
        x = 44 + i * 205
        body += T(val, x - 1, 122, "serif", 52, TEXT, tracking=-0.01)
        body += T(label, x, 148, "mono", 10, DIM, tracking=0.16)

    # month labels
    last_month = None
    for wi, w in enumerate(weeks):
        m = w[0][0].month
        if m != last_month and wi < len(weeks) - 2:
            body += T(MONTHS[m - 1], x0 + wi * (cell + gap), y0 - 10, "mono", 9, DIM, tracking=0.14)
        last_month = m

    for wi, w in enumerate(weeks):
        for di, (d, c) in enumerate(w):
            if d > date.today():
                continue
            lv = level(c, cuts) if calendar is not None else 0
            body += (f'<rect x="{x0 + wi * (cell + gap)}" y="{y0 + di * (cell + gap)}" width="{cell}" height="{cell}" '
                     f'rx="3" fill="{LEVELS[lv]}"/>')

    fy = H - 26
    body += T(footer, 44, fy + 3, "mono", 9, DIM, tracking=0.14)
    lx = W - 44 - (5 * 15) - 56
    body += T("LESS", lx, fy + 3, "mono", 9, DIM, tracking=0.14)
    for i, c in enumerate(LEVELS):
        body += f'<rect x="{lx + 38 + i * 15}" y="{fy - 7}" width="12" height="12" rx="3" fill="{c}"/>'
    body += T("MORE", lx + 38 + 5 * 15 + 4, fy + 3, "mono", 9, DIM, tracking=0.14)

    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>Contribution log</title>'
            f'<defs><radialGradient id="warm" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
            f'gradientTransform="translate({W*0.12} {-H*0.1}) scale({W*0.9} {H*0.9})"><stop offset="0" stop-color="{EMBER}" stop-opacity="0.075"/>'
            f'<stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient></defs>'
            f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="20" fill="{BG}" stroke="{HAIR}"/>'
            f'<rect width="{W}" height="{H}" rx="20" fill="url(#warm)"/>{body}</svg>\n')


def main():
    args = sys.argv[1:]
    if "--placeholder" in args:
        svg = render(None)
    elif "--from-json" in args:
        with open(args[args.index("--from-json") + 1]) as f:
            svg = render(json.load(f))
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("Set GITHUB_TOKEN (the Actions default token is enough).")
        svg = render(fetch(token))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.normpath(OUT))


if __name__ == "__main__":
    main()
