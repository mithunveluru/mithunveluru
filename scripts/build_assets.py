#!/usr/bin/env python3
"""Generate every SVG in assets/ for the profile README.

    python3 scripts/build_assets.py

Design system: warm graphite, one ember accent, glacier blue for "served" data,
rose for rejected traffic. Instrument Serif for display, Inter for reading,
JetBrains Mono for micro labels. All type is drawn as outlines (see textpath.py),
so nothing depends on fonts installed on the viewer's device.

Edit the data in CARDS / FACTS / STACK below, re-run, commit.
activity.svg is refreshed daily by scripts/update_activity.py.
"""
import math
import os
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textpath import text as T, width as TW  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "assets"))
os.makedirs(OUT, exist_ok=True)

BG, SURF, SURF2 = "#0c0d10", "#13151a", "#181b21"
HAIR, HAIR2 = "#23262e", "#323640"
TEXT, MUTED, DIM = "#ece8e1", "#a8a59f", "#74767d"
EMBER, EMBER_D = "#f2a65a", "#a9642b"
GLACIER, ROSE = "#8fd0e0", "#e5636f"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def doc(w, h, body, title, desc="", defs="", style="", r=20, glow=True, border=True):
    g = ""
    if glow:
        defs += (f'<radialGradient id="warm" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" '
                 f'gradientTransform="translate({w*0.12} {-h*0.1}) scale({w*0.9} {h*0.9})">'
                 f'<stop offset="0" stop-color="{EMBER}" stop-opacity="0.075"/><stop offset="1" stop-color="{EMBER}" stop-opacity="0"/></radialGradient>')
        g = f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#warm)"/>'
    stroke = f' stroke="{HAIR}"' if border else ""
    d = f"<desc>{escape(desc)}</desc>" if desc else ""
    st = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{escape(title)}</title>{d}{st}<defs>{defs}</defs>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{r}" fill="{BG}"{stroke}/>{g}{body}</svg>\n')


def wrap(s, face, size, maxw):
    lines, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if TW(t, face, size) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines


def arrow_ne(cx, cy, s, color, sw=1.8):
    """Small north-east arrow drawn from strokes."""
    return (f'<path d="M{cx-s} {cy+s} L{cx+s} {cy-s} M{cx-s*0.15} {cy-s} H{cx+s} V{cy+s*0.15}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def smooth(points):
    d = f"M{points[0][0]:.1f} {points[0][1]:.1f}"
    n = len(points)
    for i in range(n - 1):
        p0 = points[i - 1] if i > 0 else points[i]
        p1, p2 = points[i], points[i + 1]
        p3 = points[i + 2] if i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f" C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


# --------------------------------------------------------------------------- header
def header():
    W, H = 1200, 540
    x0, x1, base, limit = 64, 1136, 478, 428
    period = 10.0
    bursts = [(318, 96, 34), (640, 124, 38), (936, 78, 30)]

    def sig(x):
        y = 462 - 9 * math.sin(x / 57.0) - 5 * math.sin(x / 23.0 + 1.0)
        for c, a, w in bursts:
            y -= a * math.exp(-((x - c) / w) ** 2)
        return y

    pts = [(x, sig(x)) for x in range(x0, x1 + 1, 8)]
    curve = smooth(pts)
    area = f"{curve} L{x1} {base} L{x0} {base} Z"

    defs = (f'<clipPath id="below"><rect x="0" y="{limit}" width="{W}" height="{H-limit}"/></clipPath>'
            f'<clipPath id="above"><rect x="0" y="0" width="{W}" height="{limit}"/></clipPath>'
            f'<linearGradient id="served" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{GLACIER}" stop-opacity="0.30"/>'
            f'<stop offset="1" stop-color="{GLACIER}" stop-opacity="0.02"/></linearGradient>'
            f'<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="6" stroke="{ROSE}" stroke-width="1.6" stroke-opacity="0.75"/></pattern>'
            f'<linearGradient id="trail" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{EMBER}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{EMBER}" stop-opacity="0.22"/></linearGradient>')
    style = f"""
.scan{{animation:scan {period}s linear infinite}}
.lab{{opacity:0;animation:tag {period}s linear infinite}}
@keyframes scan{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}97%{{opacity:1}}100%{{transform:translateX({x1-x0}px);opacity:0}}}}
@keyframes tag{{0%{{opacity:0;transform:translateY(6px)}}4%{{opacity:1;transform:translateY(0)}}42%{{opacity:1}}62%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.scan{{display:none}}.lab{{animation:none;opacity:1}}}}
"""
    b = ""
    # top rail
    b += T("AI ENGINEER  /  PRODUCT ENGINEER", 64, 52, "mono_m", 13, EMBER, tracking=0.22)
    b += T("VIT VELLORE  /  CLASS OF 2027", x1, 52, "mono", 13, DIM, anchor="end", tracking=0.18)
    b += f'<line x1="{x0}" y1="72" x2="{x1}" y2="72" stroke="{HAIR}"/>'
    # name
    b += T("Mithun", 58, 188, "serif", 140, TEXT, tracking=-0.015)
    b += T("Veluru", 58, 312, "serif_i", 140, EMBER, tracking=-0.015)
    # statement
    stmt = "I build AI-powered products end to end: grounded retrieval, LLM pipelines with guardrails, and the product around them."
    for i, ln in enumerate(wrap(stmt, "sans", 21, 372)):
        b += T(ln, 764, 150 + i * 32, "sans", 21, MUTED)
    b += f'<rect x="764" y="106" width="36" height="2" fill="{EMBER}"/>'
    # chart: axis + ticks
    b += f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{HAIR2}"/>'
    for x in range(x0, x1 + 1, 67):
        b += f'<line x1="{x}" y1="{base}" x2="{x}" y2="{base+6}" stroke="{HAIR2}"/>'
    # served / shed
    b += f'<path d="{area}" fill="url(#served)" clip-path="url(#below)"/>'
    b += f'<path d="{area}" fill="url(#hatch)" clip-path="url(#above)"/>'
    b += f'<path d="{curve}" fill="none" stroke="{GLACIER}" stroke-width="2" clip-path="url(#below)"/>'
    b += f'<path d="{curve}" fill="none" stroke="{ROSE}" stroke-width="2" clip-path="url(#above)"/>'
    # limit
    b += f'<line x1="{x0}" y1="{limit}" x2="{x1}" y2="{limit}" stroke="{EMBER}" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/>'
    b += T("RATE LIMIT", x1, limit - 10, "mono_m", 11, EMBER, anchor="end", tracking=0.2)
    # burst tags
    for c, a, w in bursts:
        py = sig(c)
        delay = (c - x0) / (x1 - x0) * period
        inner = (f'<line x1="{c}" y1="{py-26}" x2="{c}" y2="{py-6}" stroke="{ROSE}" stroke-width="1.2"/>'
                 + T("429", c, py - 34, "mono_m", 15, ROSE, anchor="middle", tracking=0.08))
        b += f'<g class="lab" style="animation-delay:{delay:.2f}s">{inner}</g>'
    # scanner (drawn at x0, animated by translateX)
    b += (f'<g class="scan"><rect x="{x0-90}" y="352" width="90" height="{base-352}" fill="url(#trail)"/>'
          f'<rect x="{x0-0.75}" y="352" width="1.5" height="{base-352}" fill="{EMBER}"/>'
          f'<circle cx="{x0}" cy="352" r="3" fill="{EMBER}"/></g>')
    # bottom rail
    b += T("REQUESTS OVER TIME  /  ILLUSTRATIVE", 64, 516, "mono", 11, DIM, tracking=0.18)
    b += f'<rect x="{x1-196}" y="507" width="9" height="9" rx="2" fill="{GLACIER}"/>'
    b += T("SERVED", x1 - 181, 516, "mono", 11, MUTED, tracking=0.18)
    b += f'<rect x="{x1-96}" y="507" width="9" height="9" rx="2" fill="url(#hatch)" stroke="{ROSE}" stroke-opacity=".6"/>'
    b += T("SHED  429", x1 - 81, 516, "mono", 11, MUTED, tracking=0.18)

    desc = ("Banner. Mithun Veluru, AI engineer and product engineer: AI-powered products built end to end, with grounded retrieval, LLM pipelines with guardrails, and the product around them. "
            "An illustrative chart of request traffic over time: a rate limit clips three bursts, the clipped part is shed with a 429, "
            "and a scan line sweeps across the chart.")
    write("header.svg", doc(W, H, b, "Mithun Veluru, AI engineer and product engineer", desc, defs, style, r=24))


# --------------------------------------------------------------------------- nav
def nav():
    for slug, label, primary in (("portfolio", "PORTFOLIO", True), ("linkedin", "LINKEDIN", False),
                                 ("github", "GITHUB", False), ("email", "EMAIL", False)):
        W, H = 240, 64
        fill = EMBER if primary else SURF
        stroke = EMBER if primary else HAIR2
        fg = BG if primary else TEXT
        ac = BG if primary else EMBER
        b = (f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="{H/2}" fill="{fill}" stroke="{stroke}"/>'
             + T(label, 52, 38.5, "sans_sb", 14, fg, tracking=0.16)
             + f'<circle cx="30" cy="{H/2}" r="3.5" fill="{ac}"/>'
             + arrow_ne(W - 34, H / 2, 6.5, ac, 1.9))
        write(f"nav-{slug}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
              f'<title>{label.title()}</title>{b}</svg>\n')


# --------------------------------------------------------------------------- intro
FACTS = [
    ("EDUCATION", ["B.Tech CSE, VIT Vellore", "Class of 2027"]),
    ("EXPERIENCE", ["Hanco Automotive, Jeddah, 2026", "Techvaria, Bangalore, 2025"]),
    ("FOCUS", ["AI products and agentic workflows", "Engineered like production software"]),
    ("WORKS IN", ["Python, TypeScript, Java,", "Rust and SQL"]),
]


def intro():
    W, H = 880, 412
    b = ""
    segs = [[("I like the part of software that", "serif", TEXT)],
            [("starts after the ", "serif", TEXT), ("demo works", "serif_i", EMBER), (".", "serif", TEXT)]]
    for i, line in enumerate(segs):
        x = 48
        for s, face, col in line:
            b += T(s, x, 96 + i * 66, face, 58, col, tracking=-0.01)
            x += TW(s, face, 58, -0.01)
    b += f'<line x1="48" y1="196" x2="{W-48}" y2="196" stroke="{HAIR}"/>'
    for i, (label, vals) in enumerate(FACTS):
        cx, cy = 48 + (i % 2) * 400, 240 + (i // 2) * 92
        b += T(label, cx, cy, "mono_m", 12, EMBER, tracking=0.2)
        for j, v in enumerate(vals):
            b += T(v, cx, cy + 28 + j * 25, "sans", 19, TEXT if j == 0 else MUTED)
    write("intro.svg", doc(W, H, b, "Introduction",
          "I like the part of software that starts after the demo works. Education: B.Tech CSE at VIT Vellore, class of 2027. "
          "Experience: Hanco Automotive in Jeddah (2026) and Techvaria in Bangalore (2025). Focus: backend and distributed systems, "
          "AI as a component, not a crutch. Works in Java, Python, TypeScript, Rust and SQL."))


# --------------------------------------------------------------------------- section headers
def section(slug, idx, title, note):
    W, H = 880, 78
    nw = TW(title, "serif", 44, -0.005)
    b = (T(idx, 4, 52, "mono_m", 13, EMBER, tracking=0.2)
         + T(title, 44, 56, "serif", 44, TEXT, tracking=-0.005)
         + f'<line x1="{44+nw+24}" y1="44" x2="{W-4-TW(note,"mono",11,0.18)-24}" y2="44" stroke="{HAIR}"/>'
         + T(note, W - 4, 48, "mono", 11, DIM, anchor="end", tracking=0.18))
    write(f"h-{slug}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
          f'<title>{escape(title)}</title>{b}</svg>\n')


# --------------------------------------------------------------------------- card glyphs (300 x 220 box)
def lbl(x, y, s, col=DIM, anchor="start"):
    return T(s, x, y, "mono", 11, col, anchor=anchor, tracking=0.14)


def g_traya():
    o = ""
    ys = (34, 90, 146)
    pts = ["0,12 22,9 44,13 66,6 88,11 110,40 132,4", "0,10 22,13 44,8 66,12 88,9 110,12 132,10",
           "0,12 22,8 44,14 66,10 88,26 110,3 132,14"]
    ends = [(132, 4), (132, 10), (132, 14)]
    for i, y in enumerate(ys):
        c = EMBER if i != 1 else DIM
        o += f'<polyline points="{pts[i]}" transform="translate(0 {y})" fill="none" stroke="{c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
        o += f'<circle cx="{ends[i][0]}" cy="{y+ends[i][1]}" r="3.2" fill="{c}"/>'
    for i, ty in enumerate((52, 100, 148)):
        sy = ys[i] + ends[i][1]
        o += f'<path d="M140 {sy} C 170 {sy} 168 {ty+8} 196 {ty+8}" fill="none" stroke="{HAIR2}" stroke-width="1.5"/>'
    for i, (w, c) in enumerate(((92, EMBER), (60, GLACIER), (34, DIM))):
        o += f'<rect x="196" y="{52+i*48}" width="{w}" height="16" rx="5" fill="{c}" opacity="{1 if i==0 else .8}"/>'
        o += lbl(196 + w + 10, 65 + i * 48, f"#{i+1}")
    o += lbl(0, 196, "SIGNALS") + lbl(196, 196, "RANKED CAUSES")
    return o


def g_flux():
    o = f'<path d="M62 30 H208 L184 150 H86 Z" fill="none" stroke="{EMBER}" stroke-width="2" stroke-linejoin="round"/>'
    for cx, cy, a in ((106, 134, 1), (135, 134, 1), (164, 134, 1), (120, 110, 1), (150, 110, .9), (135, 86, .8)):
        o += f'<circle cx="{cx}" cy="{cy}" r="11" fill="{EMBER}" opacity="{a}"/>'
    o += f'<circle cx="135" cy="62" r="11" fill="none" stroke="{EMBER}" stroke-width="1.6" stroke-dasharray="3 4"/>'
    o += f'<path d="M135 150 V176" stroke="{GLACIER}" stroke-width="2"/><circle cx="135" cy="186" r="9" fill="{GLACIER}"/>'
    o += lbl(135, 214, "TRYACQUIRE(KEY)", anchor="middle")
    return o


def g_clause():
    o = f'<rect x="40" y="10" width="150" height="180" rx="10" fill="{SURF2}" stroke="{HAIR2}" stroke-width="1.5"/>'
    for i, w in enumerate((100, 112, 84, 108, 70, 96, 60)):
        y = 36 + i * 22
        if i == 3:
            o += f'<rect x="50" y="{y-9}" width="130" height="18" rx="4" fill="{EMBER}" opacity=".18"/>'
        o += f'<rect x="58" y="{y-3}" width="{w}" height="6" rx="3" fill="{EMBER if i==3 else HAIR2}"/>'
    o += f'<path d="M190 102 H222" stroke="{EMBER}" stroke-width="1.6"/>'
    o += f'<rect x="222" y="86" width="64" height="32" rx="8" fill="none" stroke="{ROSE}" stroke-width="1.6"/>'
    o += T("RISK", 254, 107, "mono_m", 13, ROSE, anchor="middle", tracking=0.12)
    o += lbl(40, 214, "FINDING TO CLAUSE")
    return o


def g_flow():
    # receipt -> vision LLM draft -> explicit confirm
    zig = "M12 10 H92 V150 " + " ".join(f"l-8 8 l-8 -8" for _ in range(5)) + " V10 Z"
    o = f'<path d="M12 10 H92 V142 l-8 8 l-8 -8 l-8 8 l-8 -8 l-8 8 l-8 -8 l-8 8 l-8 -8 Z" fill="{SURF2}" stroke="{HAIR2}" stroke-width="1.5" stroke-linejoin="round"/>'
    for i, w in enumerate((56, 44, 60, 36, 50)):
        o += f'<rect x="24" y="{30+i*20}" width="{w}" height="6" rx="3" fill="{HAIR2}"/>'
    o += f'<path d="M102 80 H128" stroke="{DIM}" stroke-width="1.5"/><path d="M128 80 l-7 -5 v10 z" fill="{DIM}"/>'
    o += lbl(115, 66, "LLM", anchor="middle")
    o += f'<rect x="138" y="24" width="140" height="104" rx="12" fill="none" stroke="{EMBER}" stroke-width="1.6" stroke-dasharray="4 5"/>'
    for i, (w1, w2) in enumerate(((34, 62), (28, 48), (40, 56))):
        y = 44 + i * 28
        o += f'<rect x="152" y="{y}" width="{w1}" height="5" rx="2.5" fill="{DIM}"/><rect x="152" y="{y+10}" width="{w2}" height="8" rx="4" fill="{EMBER}" opacity=".85"/>'
    o += f'<rect x="138" y="144" width="140" height="38" rx="19" fill="{EMBER}"/>'
    o += T("CONFIRM", 208, 168, "sans_sb", 13, BG, anchor="middle", tracking=0.16)
    o += lbl(12, 214, "NOTHING SAVES UNTIL YOU CONFIRM")
    return o


def g_sched():
    o = ""
    cw, ch, gx = 44, 30, 8
    blocks = {(0, 0): EMBER, (1, 1): GLACIER, (2, 0): EMBER, (3, 2): GLACIER, (4, 1): EMBER, (0, 3): GLACIER, (2, 2): EMBER}
    for c in range(5):
        for r in range(4):
            x, y = 8 + c * (cw + gx), 20 + r * (ch + gx)
            o += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="7" fill="none" stroke="{HAIR2}"/>'
            if (c, r) in blocks:
                o += f'<rect x="{x+4}" y="{y+4}" width="{cw-8}" height="{ch-8}" rx="4" fill="{blocks[(c,r)]}" opacity=".85"/>'
    gx1, gx3 = 8 + 1 * (cw + gx) + 4, 8 + 3 * (cw + gx) + 4
    o += f'<rect x="{gx1}" y="24" width="{cw-8}" height="{ch-8}" rx="4" fill="none" stroke="{ROSE}" stroke-dasharray="3 3"/>'
    o += f'<rect x="{gx3}" y="24" width="{cw-8}" height="{ch-8}" rx="4" fill="{ROSE}"/>'
    o += f'<path d="M{gx1+cw-8} 30 C{gx1+80} 4 {gx3-30} 4 {gx3-2} 28" fill="none" stroke="{ROSE}" stroke-width="1.6"/><path d="M{gx3-2} 28 l-9 -2 l5 -7 z" fill="{ROSE}"/>'
    o += lbl(8, 214, "MOVE, CHECK, THEN WRITE")
    return o


def g_filelens():
    o = ""
    tiers = ((250, "SIZE", 28, DIM), (170, "SAMPLED 3 x 64 KB", 15, GLACIER), (96, "FULL HASH", 6, EMBER))
    y = 6
    for w, name, n, col in tiers:
        x = (280 - w) / 2 + 10
        o += f'<rect x="{x:.1f}" y="{y}" width="{w}" height="46" rx="11" fill="{SURF2}" stroke="{col}" stroke-width="1.5"/>'
        per = max(1, min(n, int((w - 24) / 12)))
        k = 0
        for r in range(math.ceil(n / per)):
            for c in range(per):
                if k >= n:
                    break
                o += f'<circle cx="{x+16+c*12:.1f}" cy="{y+14+r*12}" r="3" fill="{col}" opacity=".9"/>'
                k += 1
        o += T(name, x + w - 12, y + 38, "mono", 10, col, anchor="end", tracking=0.12)
        y += 66
    o += f'<path d="M145 54 V70 M145 120 V136" stroke="{DIM}" stroke-width="1.5"/>'
    o += lbl(10, 214, "MOST FILES NEVER FULLY READ")
    return o


CARDS = [
    dict(slug="clearclause", n="01", cat="AI DOCUMENT INTELLIGENCE", name="ClearClause", glyph=g_clause,
         tag="An AI product that reads loan and rental agreements and cites the clause behind every risk it flags.",
         specs=[("DOC TYPES", "26"), ("BACKEND TESTS", "130"), ("RETRIEVAL", "BM25 + vector, RRF")],
         stack="Python  /  FastAPI  /  Celery  /  Qdrant  /  Next.js",
         alt="ClearClause: an AI product that reads loan, rental and credit card agreements and cites the clause behind every risk it flags. The rule engine produces findings and the LLM sits downstream. 26 document types, 130 backend tests, hybrid retrieval. Python, FastAPI, Celery, Qdrant, Next.js."),
    dict(slug="flowsight", n="02", cat="AI-ASSISTED FINANCE", name="FlowSight", glyph=g_flow,
         tag="Turns receipts and bank exports into forecastable spending. A vision LLM reads, you confirm, no bank is linked.",
         specs=[("RECEIPT OCR", "vision LLM"), ("FALLBACK", "on-device Tesseract"), ("BANK LINK", "none")],
         stack="Java  /  Spring Boot  /  PostgreSQL  /  Next.js  /  Tauri",
         alt="FlowSight: personal finance analysis from bank exports and receipt photos. A vision LLM extracts receipts with an on-device Tesseract fallback, nothing is saved until you confirm, and no bank account is ever connected. Java, Spring Boot, PostgreSQL, Next.js, Tauri."),
    dict(slug="schedora", n="03", cat="NATURAL LANGUAGE SCHEDULING", name="Schedora", glyph=g_sched,
         tag="Turns \"move the standup to after lunch\" into a conflict-checked event, synced with Google Calendar.",
         specs=[("ENGINE TESTS", "152"), ("RECURRENCE", "RFC 5545"), ("CALENDAR SYNC", "two-way")],
         stack="Next.js  /  TypeScript  /  Turborepo  /  Supabase  /  Tauri",
         alt="Schedora: natural language scheduling that becomes a conflict-checked event, with Google Calendar sync. 152 engine tests, RFC 5545 recurrence. Next.js, TypeScript, Turborepo, Supabase, Tauri."),
    dict(slug="traya", n="04", cat="OBSERVABILITY AND INCIDENT INTELLIGENCE", name="Traya", glyph=g_traya, scale=0.78,
         tag="Turns OpenTelemetry signals into ranked, evidence-backed root causes, not another dashboard.",
         specs=[("LOAD TEST", "115,482 req / 50 s"), ("SHED WITH 429", "62,029"), ("FAILED", "0.00%")],
         stack="Java 21  /  Kafka  /  ClickHouse  /  PostgreSQL  /  Redis",
         alt="Traya: observability and incident intelligence. Turns OpenTelemetry signals into ranked, evidence-backed root causes. k6 load test: 115,482 requests in 50 seconds, 62,029 shed with 429, 0.00% failures. Java 21, Kafka, ClickHouse, PostgreSQL, Redis."),
    dict(slug="fluxlimit", n="05", cat="DEVELOPER TOOLING", name="FluxLimit", glyph=g_flux,
         tag="A rate limiting library published on Maven Central. The same API on one JVM or a Redis-backed fleet.",
         specs=[("IN-MEMORY", "~4.9M checks/s"), ("PER CHECK", "1 Lua script"), ("PUBLISHED", "Maven Central")],
         stack="Java 21  /  Redis  /  Lua  /  Spring Boot  /  JMH",
         alt="FluxLimit: a rate limiting library for Java, published on Maven Central. About 4.9 million checks per second in memory, one atomic Lua script per distributed check. Java 21, Redis, Lua, Spring Boot."),
    dict(slug="filelens", n="06", cat="DESKTOP FILE CLEANER", name="FileLens", glyph=g_filelens,
         tag="Shows what is filling a folder and changes nothing on disk until you have previewed and approved it.",
         specs=[("DUPLICATE TIERS", "3"), ("HASH", "BLAKE3"), ("DELETE", "to trash")],
         stack="Rust  /  Tauri 2  /  React  /  TypeScript  /  SQLite",
         alt="FileLens: a desktop file cleaner with three-tier duplicate detection using BLAKE3, previews before every change, and deletes go to the trash. Rust, Tauri 2, React, TypeScript, SQLite."),
]


def cards():
    W, H = 880, 316
    for i, c in enumerate(CARDS):
        glyph_left = i % 2 == 1
        tx = 372 if glyph_left else 44          # text column start
        gx = 36 if glyph_left else 580          # glyph box start
        tw = 464
        defs = (f'<linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{SURF2}"/>'
                f'<stop offset="1" stop-color="{BG}"/></linearGradient>')
        b = f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="22" fill="url(#cg)"/>'
        vx = 356 if glyph_left else 564
        b += f'<line x1="{vx}" y1="40" x2="{vx}" y2="{H-40}" stroke="{HAIR}"/>'
        sc = c.get("scale", 0.9)
        b += f'<g transform="translate({gx} {48 + (1-sc)*40:.1f}) scale({sc})">{c["glyph"]()}</g>'
        b += T(c["n"], tx, 56, "serif_i", 24, EMBER) + T(c["cat"], tx + 34, 55, "mono", 11, DIM, tracking=0.2)
        b += T(c["name"], tx - 2, 122, "serif", 62, TEXT, tracking=-0.01)
        tsize = 17
        while len(wrap(c["tag"], "sans", tsize, tw)) > 2 and tsize > 14:
            tsize -= 1
        for j, ln in enumerate(wrap(c["tag"], "sans", tsize, tw)):
            b += T(ln, tx, 158 + j * 25, "sans", tsize, MUTED)
        b += f'<line x1="{tx}" y1="216" x2="{tx+tw}" y2="216" stroke="{HAIR}"/>'
        cw = tw / 3
        for k, (lab, val) in enumerate(c["specs"]):
            sx = tx + k * cw
            if k:
                b += f'<line x1="{sx-14}" y1="230" x2="{sx-14}" y2="268" stroke="{HAIR}"/>'
            b += T(lab, sx, 240, "mono", 10, DIM, tracking=0.18)
            size = 18
            while TW(val, "sans_m", size) > cw - 20 and size > 13:
                size -= 1
            b += T(val, sx, 264, "sans_m", size, TEXT)
        b += T(c["stack"], tx, 296, "mono", 11, DIM, tracking=0.04)
        ax = W - 52
        b += f'<circle cx="{ax}" cy="46" r="17" fill="none" stroke="{HAIR2}"/>' + arrow_ne(ax, 46, 5.5, EMBER, 1.7)
        write(f"build-{c['slug']}.svg", doc(W, H, b, c["name"], c["alt"], defs, r=22, glow=False))


# --------------------------------------------------------------------------- stack
STACK = [
    ("INTELLIGENCE", ["RAG", "Hybrid search", "LLM apps", "Vision OCR", "Agents, MCP"]),
    ("INTERFACE", ["Next.js", "React", "Tailwind CSS", "Tauri"]),
    ("SERVICES", ["FastAPI", "Spring Boot", "Celery", "REST", "WebSockets"]),
    ("DATA", ["PostgreSQL", "Qdrant", "Redis", "ClickHouse", "Kafka", "SQLite"]),
    ("PLATFORM", ["Docker", "GitHub Actions", "AWS", "Vercel", "Supabase", "OpenTelemetry"]),
    ("LANGUAGES", ["Python", "TypeScript", "Java", "Rust", "C++", "SQL"]),
]


def stack():
    W, row = 880, 66
    H = 28 + len(STACK) * row
    b = ""
    x_start, x_end = 232, W - 44
    size, sep = 20, 30
    while size > 13 and any(sum(TW(t, "sans_m", size) for t in it) + sep * (len(it) - 1) > x_end - x_start for _, it in STACK):
        size -= 1
    for i, (name, items) in enumerate(STACK):
        y = 24 + i * row
        if i:
            b += f'<line x1="44" y1="{y}" x2="{W-44}" y2="{y}" stroke="{HAIR}"/>'
        b += f'<circle cx="52" cy="{y+row/2}" r="3" fill="{EMBER}"/>'
        b += T(name, 68, y + row / 2 + 4, "mono_m", 12, MUTED, tracking=0.2)
        x = x_start
        for k, t in enumerate(items):
            b += T(t, x, y + row / 2 + size * 0.35, "sans_m", size, TEXT)
            x += TW(t, "sans_m", size)
            if k < len(items) - 1:
                b += f'<line x1="{x+sep/2-4:.1f}" y1="{y+row/2+6}" x2="{x+sep/2+4:.1f}" y2="{y+row/2-6}" stroke="{HAIR2}" stroke-width="1.5"/>'
                x += sep
    alt = "Tech stack, by layer. " + " ".join(f"{n.title()}: {', '.join(v)}." for n, v in STACK)
    write("stack.svg", doc(W, H, b, "Tech stack", alt))


# --------------------------------------------------------------------------- exploring
def exploring():
    items = ["AI agents and MCP", "Production-oriented LLM applications",
             "Distributed systems and backend architecture", "Cloud infrastructure and developer tooling"]
    W, row = 880, 76
    H = 24 + len(items) * row
    b = ""
    for i, t in enumerate(items):
        y = 12 + i * row
        if i:
            b += f'<line x1="44" y1="{y}" x2="{W-44}" y2="{y}" stroke="{HAIR}"/>'
        b += T(f"0{i+1}", 48, y + row / 2 + 5, "mono_m", 13, EMBER, tracking=0.2)
        b += T(t, 104, y + row / 2 + 12, "serif", 36, TEXT, tracking=-0.005)
        b += f'<path d="M{W-72} {y+row/2} H{W-48} M{W-56} {y+row/2-8} L{W-48} {y+row/2} L{W-56} {y+row/2+8}" fill="none" stroke="{HAIR2}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    write("exploring.svg", doc(W, H, b, "Currently exploring", "Currently exploring: " + "; ".join(items) + "."))


# --------------------------------------------------------------------------- footer
def footer():
    W, H = 880, 170
    b = (T("Say hello.", 48, 92, "serif_i", 64, EMBER, tracking=-0.01)
         + T("mithunveluru7@gmail.com", 48, 132, "mono", 15, MUTED, tracking=0.06)
         + f'<circle cx="{W-76}" cy="{H/2}" r="30" fill="{EMBER}"/>' + arrow_ne(W - 76, H / 2, 10, BG, 2.4))
    write("footer.svg", doc(W, H, b, "Say hello", "Say hello. mithunveluru7@gmail.com"))


if __name__ == "__main__":
    header()
    nav()
    intro()
    section("builds", "01", "Selected builds", "SIX PUBLIC REPOSITORIES")
    section("stack", "02", "Stack", "TOP TO BOTTOM")
    section("exploring", "03", "Exploring", "WHAT I AM LEARNING NEXT")
    section("activity", "04", "Activity", "PUBLIC CONTRIBUTIONS")
    cards()
    stack()
    exploring()
    footer()
    import importlib.util
    spec = importlib.util.spec_from_file_location("ua", os.path.join(HERE, "update_activity.py"))
    ua = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ua)
    if not os.path.exists(os.path.join(OUT, "activity.svg")):
        with open(os.path.join(OUT, "activity.svg"), "w", encoding="utf-8") as f:
            f.write(ua.render(None))
        print("wrote activity.svg (placeholder)")
