#!/usr/bin/env python3
"""Render assets/activity.svg from the GitHub contribution calendar.

Usage:
    GITHUB_TOKEN=... python3 scripts/update_activity.py            # fetch + render
    python3 scripts/update_activity.py --placeholder                # empty grid, no data
    python3 scripts/update_activity.py --from-json calendar.json    # render a saved response

Only the public contribution calendar is read. Nothing is invented: the
placeholder is clearly labelled and shows no numbers.
"""
import json
import os
import sys
import urllib.request
from datetime import date, timedelta
from html import escape

LOGIN = "mithunveluru"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "activity.svg")

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
LEVELS = ["#151d28", "#0f4c4a", "#14827a", "#2fbfae", "#5eead4"]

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
    i = 0
    if rev and rev[0][1] == 0:  # today may not have a contribution yet
        i = 1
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
    W, H = 880, 330
    cell, gap, x0, y0 = 12, 3, 42, 172
    cuts = [1, 2, 3]

    if calendar is None:
        end = date.today()
        start = end - timedelta(days=370)
        weeks = []
        d = start - timedelta(days=(start.weekday() + 1) % 7)
        while d <= end:
            weeks.append([(d + timedelta(days=i), 0) for i in range(7)])
            d += timedelta(days=7)
        stats = [("--", "LAST 12 MONTHS"), ("--", "CURRENT STREAK"),
                 ("--", "LONGEST STREAK"), ("--", "ACTIVE DAYS")]
        footer = "FIRST SYNC PENDING  /  UPDATED DAILY FROM THE GITHUB API"
    else:
        weeks = [[(date.fromisoformat(d["date"]), d["contributionCount"])
                  for d in w["contributionDays"]] for w in calendar["weeks"]]
        flat = [x for w in weeks for x in w]
        nonzero = sorted(c for _, c in flat if c > 0)
        cuts = ([nonzero[len(nonzero) * q // 4 - 1] for q in (1, 2, 3)]
                if len(nonzero) >= 4 else [1, 2, 3])
        cur, lon = streaks(flat)
        stats = [(f"{calendar['totalContributions']:,}", "LAST 12 MONTHS"),
                 (f"{cur} d", "CURRENT STREAK"), (f"{lon} d", "LONGEST STREAK"),
                 (f"{sum(1 for _, c in flat if c > 0)}", "ACTIVE DAYS")]
        footer = f"UPDATED {date.today().isoformat()}  /  PUBLIC CONTRIBUTIONS, FROM THE GITHUB API"

    weeks = weeks[-53:]

    cells = []
    for wi, w in enumerate(weeks):
        for di, (d, c) in enumerate(w):
            if d > date.today():
                continue
            lv = level(c, cuts) if calendar is not None else 0
            x, y = x0 + wi * (cell + gap), y0 + di * (cell + gap)
            cells.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{LEVELS[lv]}"/>')

    stat_svg = []
    for i, (val, label) in enumerate(stats):
        x = 42 + i * 205
        stat_svg.append(
            f'<text x="{x}" y="116" font-family="{SANS}" font-size="34" font-weight="700" fill="#e6edf3">{escape(val)}</text>'
            f'<text x="{x}" y="140" font-family="{MONO}" font-size="12" letter-spacing="1" fill="#748195">{escape(label)}</text>')

    legend_x = W - 42 - 5 * 15 - 60
    legend = "".join(f'<rect x="{legend_x + 34 + i * 15}" y="{H - 42}" width="12" height="12" rx="2.5" fill="{c}"/>'
                     for i, c in enumerate(LEVELS))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Contribution log">
  <defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#1b2430"/></pattern></defs>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="#0b0f14" stroke="#1f2937"/>
  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="url(#dots)"/>
  <rect x="42" y="38" width="10" height="10" fill="#5eead4"/>
  <text x="66" y="48" font-family="{MONO}" font-size="18" letter-spacing="4" fill="#5eead4">CONTRIBUTION LOG</text>
  {"".join(stat_svg)}
  {"".join(cells)}
  <text x="42" y="{H-31}" font-family="{MONO}" font-size="11" letter-spacing="1" fill="#748195">{escape(footer)}</text>
  <text x="{legend_x}" y="{H-31}" font-family="{MONO}" font-size="11" fill="#748195">less</text>
  {legend}
  <text x="{legend_x + 34 + 5 * 15 + 4}" y="{H-31}" font-family="{MONO}" font-size="11" fill="#748195">more</text>
</svg>
'''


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
