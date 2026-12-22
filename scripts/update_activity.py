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

PAPER, EDGE = "#fbfaf6", "#e2ded4"
INK, GRAY, BLUE = "#171717", "#5c5c5c", "#2747c9"
LEVELS = ["#ebe9e2", "#c9d2f3", "#93a6e9", "#5873d9", "#2747c9"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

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
    """Page 3 of the profile. calendar=None renders the labelled placeholder."""
    W, L, R = 1200, 120, 1080
    cell, gap = 14, 4
    cuts = [1, 2, 3]

    if calendar is None:
        end = date.today()
        start = end - timedelta(days=370)
        weeks = []
        d = start - timedelta(days=(start.weekday() + 1) % 7)
        while d <= end:
            weeks.append([(d + timedelta(days=i), 0) for i in range(7)])
            d += timedelta(days=7)
        stats = [("Contributions, last 12 months", "\u2014"), ("Current streak", "\u2014"),
                 ("Longest streak", "\u2014"), ("Active days", "\u2014")]
        note = "Awaiting first sync; refreshed daily from the GitHub API."
    else:
        weeks = [[(date.fromisoformat(d["date"]), d["contributionCount"])
                  for d in w["contributionDays"]] for w in calendar["weeks"]]
        flat = [x for w in weeks for x in w]
        nonzero = sorted(c for _, c in flat if c > 0)
        if len(nonzero) >= 4:
            cuts = [nonzero[len(nonzero) * q // 4 - 1] for q in (1, 2, 3)]
        cur, lon = streaks(flat)
        stats = [("Contributions, last 12 months", f"{calendar['totalContributions']:,}"),
                 ("Current streak", f"{cur} days"), ("Longest streak", f"{lon} days"),
                 ("Active days", f"{sum(1 for _, c in flat if c > 0)}")]
        note = f"Updated {date.today().isoformat()}; refreshed daily from the GitHub API."

    weeks = weeks[-53:]
    gw = len(weeks) * (cell + gap) - gap
    x0 = (W - gw) / 2

    b = T("Profile README", L, 74, "cm_i", 15, GRAY)
    b += T("github.com/mithunveluru", R, 74, "cm_tt", 15, GRAY, anchor="end")
    b += f'<line x1="{L}" y1="88" x2="{R}" y2="88" stroke="{INK}" stroke-width="0.8"/>'
    b += T("4", L, 162, "cm_b", 24, INK) + T("Activity", L + 40, 162, "cm_b", 24, INK)

    # small booktabs table of stats
    y = 210
    b += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{INK}" stroke-width="1.6"/>'
    cw = (R - L) / 4
    for i, (k, v) in enumerate(stats):
        b += T(k, L + i * cw, y + 28, "cm_i", 15.5, GRAY)
        b += T(v, L + i * cw, y + 66, "cm", 30, INK)
    y += 88
    b += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{INK}" stroke-width="1.6"/>'

    y0 = y + 70
    last_month = None
    for wi, w in enumerate(weeks):
        m = w[0][0].month
        if m != last_month and wi < len(weeks) - 2:
            b += T(MONTHS[m - 1], x0 + wi * (cell + gap), y0 - 12, "cm", 14, GRAY)
        last_month = m
    for wi, w in enumerate(weeks):
        for di, (d, c) in enumerate(w):
            if d > date.today():
                continue
            lv = level(c, cuts) if calendar is not None else 0
            b += (f'<rect x="{x0 + wi * (cell + gap):.1f}" y="{y0 + di * (cell + gap)}" width="{cell}" height="{cell}" '
                  f'rx="2" fill="{LEVELS[lv]}"/>')
    yb = y0 + 7 * (cell + gap) + 18
    lx = x0 + gw - 5 * 18 - 80
    b += T("fewer", lx, yb + 12, "cm_i", 14, GRAY)
    for i, c in enumerate(LEVELS):
        b += f'<rect x="{lx + 44 + i * 18}" y="{yb}" width="{cell}" height="{cell}" rx="2" fill="{c}"/>'
    b += T("more", lx + 44 + 5 * 18 + 4, yb + 12, "cm_i", 14, GRAY)

    cap = "Public contributions over the last 12 months. " + note
    cy = yb + 64
    capw = TW("Figure 2: ", "cm_b", 16) + TW(cap, "cm", 16)
    cx = (W - capw) / 2
    b += T("Figure 2: ", cx, cy, "cm_b", 16, INK) + T(cap, cx + TW("Figure 2: ", "cm_b", 16), cy, "cm", 16, INK)

    cy += 70
    b += f'<line x1="{L}" y1="{cy-30}" x2="{L+200}" y2="{cy-30}" stroke="{INK}" stroke-width="0.8"/>'
    b += T("Correspondence: ", L, cy, "cm_i", 16, INK)
    b += T("mithunveluru7@gmail.com", L + TW("Correspondence: ", "cm_i", 16), cy, "cm_tt", 16, BLUE)
    H = int(cy + 96)
    b += T("3", W / 2, H - 52, "cm", 16, GRAY, anchor="middle")

    alt = "Page 3. Activity. " + " ".join(f"{k}: {v}." for k, v in stats) + " Figure 2: " + cap
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
            f'<title>Activity</title><desc>{escape(alt)}</desc>'
            f'<defs><filter id="sh" x="-5%" y="-5%" width="110%" height="110%">'
            f'<feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity="0.22"/></filter></defs>'
            f'<rect x="18" y="12" width="{W-36}" height="{H-36}" rx="3" fill="{PAPER}" stroke="{EDGE}" filter="url(#sh)"/>'
            f'{b}</svg>\n')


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
