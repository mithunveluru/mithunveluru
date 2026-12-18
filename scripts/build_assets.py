#!/usr/bin/env python3
"""Generate every SVG in assets/ for the profile README.

Run from anywhere:  python3 scripts/build_assets.py
Edit copy, colours or project data below, re-run, commit.
activity.svg is produced separately by scripts/update_activity.py.
"""
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "assets"))
os.makedirs(OUT, exist_ok=True)

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
BG, PANEL, LINE = "#0b0f14", "#0f1620", "#243041"
TEXT, MUTED, DIM = "#e6edf3", "#8b98a9", "#748195"
TEAL, VIOLET, ROSE, AMBER = "#5eead4", "#a78bfa", "#fb7185", "#fbbf24"


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def frame(w, h, extra_defs="", radius=16):
    return (f'<defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="#1b2430"/></pattern>{extra_defs}</defs>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{radius}" fill="{BG}" stroke="#1f2937"/>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="{radius}" fill="url(#dots)"/>')


def svg(w, h, body, title, desc=None, extra_defs="", style="", radius=16):
    d = f"<desc>{escape(desc)}</desc>" if desc else ""
    st = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img"><title>{escape(title)}</title>{d}{st}{frame(w, h, extra_defs, radius)}{body}</svg>\n')


# --------------------------------------------------------------------------- header
def header():
    W, H = 1200, 440
    lane_y, x0, x1 = 340, 64, 1136
    span = x1 - x0                      # 1072 px travelled per loop
    gate_x = 430
    reach = gate_x - 20 - x0            # packets that get shed stop just before the gate
    period = 9.0
    n = 10
    shed = {2, 3, 6, 8}                 # which packets in the cycle are rejected

    style = f"""
.p,.lab{{animation-duration:{period}s;animation-iteration-count:infinite;animation-timing-function:linear}}
.ok{{animation-name:pass}}
.no{{animation-name:shed}}
.lab{{animation-name:flash;opacity:0}}
@keyframes pass{{0%{{transform:translateX(0);opacity:0}}3%{{opacity:1}}97%{{opacity:1}}100%{{transform:translateX({span}px);opacity:0}}}}
@keyframes shed{{0%{{transform:translate(0,0);opacity:0;fill:{TEAL}}}3%{{opacity:1}}
 32%{{transform:translate({reach}px,0);fill:{TEAL};opacity:1}}
 35%{{transform:translate({reach}px,0);fill:{ROSE};opacity:1}}
 52%{{transform:translate({reach-10}px,58px);fill:{ROSE};opacity:0}}
 100%{{transform:translate({reach-10}px,58px);opacity:0}}}}
@keyframes flash{{0%,33%{{opacity:0}}36%{{opacity:1}}54%{{opacity:1}}62%,100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.p,.lab{{display:none}}}}
"""
    glow = (f'<radialGradient id="glow" cx="70%" cy="80%" r="60%"><stop offset="0" stop-color="{TEAL}" stop-opacity="0.09"/>'
            f'<stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>')

    body = f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="16" fill="url(#glow)"/>'
    # identity
    body += (f'<text x="64" y="86" font-family="{MONO}" font-size="16" letter-spacing="4" fill="{TEAL}">'
             f'BACKEND  /  DISTRIBUTED SYSTEMS  /  AI SYSTEMS</text>'
             f'<rect x="64" y="104" width="56" height="3" rx="1.5" fill="{TEAL}"/>'
             f'<text x="62" y="186" font-family="{SANS}" font-size="84" font-weight="800" letter-spacing="-2" fill="{TEXT}">Mithun Veluru</text>'
             f'<text x="64" y="232" font-family="{SANS}" font-size="24" fill="{MUTED}">I build the parts that have to keep working when traffic gets real.</text>')

    # pipeline (static parts)
    body += f'<line x1="{x0}" y1="{lane_y}" x2="{x1}" y2="{lane_y}" stroke="{LINE}" stroke-width="2" stroke-dasharray="3 7"/>'
    # source
    body += f'<circle cx="{x0}" cy="{lane_y}" r="5" fill="{LINE}"/>'
    # gate
    body += (f'<line x1="{gate_x-7}" y1="{lane_y-38}" x2="{gate_x-7}" y2="{lane_y+38}" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>'
             f'<line x1="{gate_x+7}" y1="{lane_y-38}" x2="{gate_x+7}" y2="{lane_y+38}" stroke="{TEAL}" stroke-width="3" stroke-linecap="round"/>')
    # log: three partitions
    lx = 640
    for dy in (-22, 0, 22):
        body += (f'<rect x="{lx-26}" y="{lane_y+dy-7}" width="52" height="14" rx="4" fill="{PANEL}" stroke="{VIOLET}" stroke-opacity="0.7"/>')
    # services
    sx = 850
    body += (f'<rect x="{sx-20}" y="{lane_y-20}" width="40" height="40" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
             f'<rect x="{sx-8}" y="{lane_y-8}" width="16" height="16" rx="4" fill="{LINE}"/>')
    # store
    tx = 1060
    body += (f'<path d="M{tx-24} {lane_y-18} v36 a24 8 0 0 0 48 0 v-36" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
             f'<ellipse cx="{tx}" cy="{lane_y-18}" rx="24" ry="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
    # labels
    lab = f'font-family="{MONO}" font-size="15" fill="{DIM}" letter-spacing="1"'
    body += (f'<text x="{x0}" y="412" {lab}>traffic</text>'
             f'<text x="{gate_x}" y="412" {lab} text-anchor="middle">rate limit</text>'
             f'<text x="{lx}" y="412" {lab} text-anchor="middle">replayable log</text>'
             f'<text x="{sx}" y="412" {lab} text-anchor="middle">services</text>'
             f'<text x="{tx}" y="412" {lab} text-anchor="middle">store</text>')

    # packets last so they pass over the nodes
    for i in range(n):
        delay = -(i * period / n)
        cls = "no" if i in shed else "ok"
        body += (f'<rect class="p {cls}" x="{x0-6}" y="{lane_y-6}" width="12" height="12" rx="3" fill="{TEAL}" '
                 f'style="animation-delay:{delay:.2f}s;opacity:0"/>')
        if i in shed:
            body += (f'<text class="lab" x="{x0 + reach}" y="{lane_y-52}" font-family="{MONO}" font-size="20" font-weight="700" '
                     f'text-anchor="middle" fill="{ROSE}" style="animation-delay:{delay:.2f}s">429</text>')

    desc = ("Animated banner: small packets travel from traffic through a rate-limit gate, a replayable log, "
            "services and a store. Some packets are rejected at the gate with a 429.")
    write("header.svg", svg(W, H, body, "Mithun Veluru, software engineer", desc, glow, style))


# --------------------------------------------------------------------------- nav buttons
def nav():
    for slug, label, accent in (("portfolio", "PORTFOLIO", TEAL), ("linkedin", "LINKEDIN", VIOLET),
                                ("github", "GITHUB", TEAL), ("email", "EMAIL", VIOLET)):
        W, H = 240, 76
        body = (f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
                f'<rect x="0" y="16" width="6" height="{H-32}" rx="3" fill="{accent}"/>'
                f'<text x="{W/2+4}" y="{H/2+9}" font-family="{MONO}" font-size="25" font-weight="700" letter-spacing="2" '
                f'text-anchor="middle" fill="{TEXT}">{label}</text>')
        write(f"nav-{slug}.svg",
              f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
              f'<title>{label}</title>{body}</svg>\n')


# --------------------------------------------------------------------------- section headers
def section(slug, label, idx):
    W, H = 880, 56
    label_w = len(label) * 16 + 26
    body = (f'<rect x="2" y="23" width="10" height="10" fill="{TEAL}"/>'
            f'<text x="28" y="35" font-family="{MONO}" font-size="20" letter-spacing="4" fill="{TEAL}">{escape(label)}</text>'
            f'<line x1="{label_w+18}" y1="28" x2="{W-48}" y2="28" stroke="url(#fade)" stroke-width="2"/>'
            f'<text x="{W-2}" y="35" font-family="{MONO}" font-size="18" text-anchor="end" fill="{DIM}">{idx}</text>')
    defs = (f'<defs><linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{LINE}"/>'
            f'<stop offset="1" stop-color="{LINE}" stop-opacity="0"/></linearGradient></defs>')
    write(f"h-{slug}.svg",
          f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
          f'<title>{escape(label.title())}</title>{defs}{body}</svg>\n')


# --------------------------------------------------------------------------- project cards
def g_traya():
    out = ""
    for i, (y, pts) in enumerate(((22, "0,14 18,12 36,15 54,10 72,13 90,30 108,8"),
                                  (62, "0,10 18,14 36,9 54,13 72,11 90,12 108,10"),
                                  (102, "0,12 18,10 36,14 54,11 72,24 90,6 108,16"))):
        out += (f'<polyline points="{pts}" transform="translate(0,{y})" fill="none" stroke="{TEAL if i != 1 else DIM}" '
                f'stroke-width="2.5" stroke-linejoin="round"/>')
    out += f'<path d="M122 66 L146 66" stroke="{DIM}" stroke-width="2" marker-end="url(#ar)"/>'
    for i, (w, c) in enumerate(((84, TEAL), (54, VIOLET), (30, DIM))):
        out += f'<rect x="156" y="{34+i*28}" width="{w}" height="14" rx="4" fill="{c}" opacity="{1 if i==0 else .75}"/>'
    out += f'<text x="0" y="160" font-family="{MONO}" font-size="15" fill="{DIM}">signals</text><text x="156" y="160" font-family="{MONO}" font-size="15" fill="{DIM}">causes</text>'
    return out


def g_flux():
    out = (f'<path d="M30 20 L150 20 L132 118 L48 118 Z" fill="none" stroke="{TEAL}" stroke-width="3" stroke-linejoin="round"/>')
    for cx, cy in ((64, 100), (90, 100), (116, 100), (77, 78), (103, 78), (90, 56)):
        out += f'<circle cx="{cx}" cy="{cy}" r="9" fill="{TEAL}" opacity=".85"/>'
    out += (f'<circle cx="90" cy="142" r="9" fill="none" stroke="{TEAL}" stroke-width="2.5" stroke-dasharray="3 4"/>'
            f'<path d="M90 120 V130" stroke="{TEAL}" stroke-width="2.5"/>')
    out += f'<text x="0" y="176" font-family="{MONO}" font-size="15" fill="{DIM}">tryAcquire(key)</text>'
    return out


def g_clause():
    out = f'<rect x="10" y="4" width="116" height="150" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>'
    for i, w in enumerate((84, 90, 70, 88, 60, 80)):
        hl = i == 3
        y = 24 + i * 20
        if hl:
            out += f'<rect x="18" y="{y-8}" width="100" height="16" rx="3" fill="{AMBER}" opacity=".22"/>'
        out += f'<rect x="22" y="{y-3}" width="{w}" height="6" rx="3" fill="{AMBER if hl else LINE}"/>'
    out += (f'<path d="M126 84 H146" stroke="{AMBER}" stroke-width="2"/>'
            f'<rect x="146" y="70" width="64" height="28" rx="6" fill="none" stroke="{ROSE}" stroke-width="2"/>'
            f'<text x="178" y="90" font-family="{MONO}" font-size="15" font-weight="700" text-anchor="middle" fill="{ROSE}">RISK</text>')
    out += f'<text x="0" y="184" font-family="{MONO}" font-size="15" fill="{DIM}">finding to clause</text>'
    return out


def g_flowsight():
    def chip(y, label, stroke, fg, dash="", strike=False):
        s = f'<rect x="0" y="{y}" width="170" height="38" rx="9" fill="{PANEL}" stroke="{stroke}" stroke-width="2" {dash}/>'
        s += f'<text x="14" y="{y+25}" font-family="{MONO}" font-size="16" fill="{fg}">{label}</text>'
        if strike:
            s += f'<line x1="10" y1="{y+19}" x2="160" y2="{y+19}" stroke="{ROSE}" stroke-width="2"/>'
        return s
    out = chip(10, "refresh #1", ROSE, DIM, strike=True)
    out += chip(62, "refresh #2", TEAL, TEXT)
    out += chip(114, "refresh #3", LINE, DIM, dash='stroke-dasharray="4 4"')
    out += (f'<path d="M184 29 C214 29 214 81 190 81" fill="none" stroke="{DIM}" stroke-width="2" marker-end="url(#ar)"/>')
    out += f'<text x="0" y="176" font-family="{MONO}" font-size="15" fill="{DIM}">reuse = revoke all</text>'
    return out


def g_schedora():
    out = ""
    cw, ch, gx = 34, 26, 6
    blocks = {(0, 0): TEAL, (1, 1): VIOLET, (2, 0): TEAL, (3, 2): VIOLET, (4, 1): TEAL, (0, 3): VIOLET, (2, 2): TEAL}
    for c in range(5):
        for r in range(4):
            x, y = c * (cw + gx), 8 + r * (ch + gx)
            out += f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="5" fill="none" stroke="{LINE}"/>'
            if (c, r) in blocks:
                out += f'<rect x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="3" fill="{blocks[(c,r)]}" opacity=".85"/>'
    out += (f'<rect x="{1*(cw+gx)+3}" y="{8+0*(ch+gx)+3}" width="{cw-6}" height="{ch-6}" rx="3" fill="none" stroke="{AMBER}" stroke-dasharray="3 3"/>'
            f'<rect x="{3*(cw+gx)+3}" y="{8+0*(ch+gx)+3}" width="{cw-6}" height="{ch-6}" rx="3" fill="{AMBER}"/>'
            f'<path d="M{1*(cw+gx)+cw-2} {8+13} C{2*(cw+gx)+20} -2 {3*(cw+gx)-6} -2 {3*(cw+gx)+8} {8+3}" fill="none" stroke="{AMBER}" stroke-width="2" marker-end="url(#ar)"/>')
    out += f'<text x="0" y="176" font-family="{MONO}" font-size="15" fill="{DIM}">move, then check</text>'
    return out


def g_filelens():
    out = ""
    rows = ((200, "size", 40, MUTED), (140, "sampled", 22, VIOLET), (96, "full hash", 9, TEAL))
    y = 10
    for w, label, dots, col in rows:
        x = (200 - w) / 2
        out += f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="8" fill="{PANEL}" stroke="{col}" stroke-width="2"/>'
        out += f'<text x="100" y="{y+22}" font-family="{MONO}" font-size="14" text-anchor="middle" fill="{TEXT if w > 100 else TEAL}">{label if w>100 else "full hash"}</text>'
        y += 56
    out += (f'<path d="M100 46 V62 M100 102 V118" stroke="{DIM}" stroke-width="2" marker-end="url(#ar)"/>')
    out += f'<text x="0" y="190" font-family="{MONO}" font-size="15" fill="{DIM}">few are fully read</text>'
    return out


CARDS = [
    dict(slug="traya", name="Traya", eyebrow="OBSERVABILITY", glyph=g_traya,
         tag=("Turns OpenTelemetry signals into", "ranked, evidence-backed root causes."),
         stat="115,482 req / 50 s  /  0.00% failed", stack="Java 21  Kafka  ClickHouse  PostgreSQL  Redis",
         alt="Traya: observability and incident intelligence. 115,482 requests in a 50 second k6 run, 0.00% failures. Java, Kafka, ClickHouse, PostgreSQL, Redis."),
    dict(slug="fluxlimit", name="FluxLimit", eyebrow="DISTRIBUTED RATE LIMITING", glyph=g_flux,
         tag=("One atomic Lua script per check.", "On Maven Central as 0.1.0."),
         stat="~4.9M checks/s in-memory  /  JMH", stack="Java 21  Redis  Lua  Spring Boot",
         alt="FluxLimit: distributed rate limiting for Java, one atomic Lua script per check, published on Maven Central. About 4.9 million checks per second in memory. Java, Redis, Lua, Spring Boot."),
    dict(slug="clearclause", name="ClearClause", eyebrow="DOCUMENT RISK INTELLIGENCE", glyph=g_clause,
         tag=("Finds the risky clause in a loan or", "rental agreement and points to it."),
         stat="26 document types  /  130 backend tests", stack="Python  FastAPI  Celery  Qdrant  Next.js",
         alt="ClearClause: finds risky clauses in loan, rental and credit card agreements and traces each finding to its clause. 26 document types, 130 backend tests. Python, FastAPI, Celery, Qdrant, Next.js."),
    dict(slug="flowsight", name="FlowSight", eyebrow="PERSONAL FINANCE", glyph=g_flowsight,
         tag=("Spending analysis that never", "connects to a bank."),
         stat="15-min JWT  /  rotating refresh tokens", stack="Java  Spring Boot  PostgreSQL  Next.js  Tauri",
         alt="FlowSight: personal finance analysis that never connects to a bank. Fifteen minute access tokens, rotating refresh tokens, reuse revokes all sessions. Java, Spring Boot, PostgreSQL, Next.js, Tauri."),
    dict(slug="schedora", name="Schedora", eyebrow="NATURAL LANGUAGE SCHEDULING", glyph=g_schedora,
         tag=("\"Move the standup to after lunch\"", "becomes a conflict-checked event."),
         stat="152 engine tests  /  RFC 5545", stack="Next.js  TypeScript  Turborepo  Supabase  Tauri",
         alt="Schedora: natural language scheduling with a conflict-checked engine, RFC 5545 recurrence and two-way Google Calendar sync. 152 engine tests. Next.js, TypeScript, Turborepo, Supabase, Tauri."),
    dict(slug="filelens", name="FileLens", eyebrow="DESKTOP FILE CLEANER", glyph=g_filelens,
         tag=("Changes nothing on disk until", "you have previewed and approved it."),
         stat="3-tier duplicate detection  /  BLAKE3", stack="Rust  Tauri 2  React  SQLite",
         alt="FileLens: a desktop file cleaner with three-tier duplicate detection using BLAKE3, previews before every change, and trash instead of permanent delete. Rust, Tauri 2, React, SQLite."),
]


def cards():
    W, H = 880, 280
    marker = (f'<marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
              f'<path d="M0 0 L10 5 L0 10 z" fill="{DIM}"/></marker>')
    for c in CARDS:
        body = f'<rect x="0" y="30" width="6" height="{H-60}" rx="3" fill="{TEAL}"/>'
        body += f'<g transform="translate(60,48)">{c["glyph"]()}</g>'
        body += f'<line x1="300" y1="40" x2="300" y2="{H-40}" stroke="{LINE}"/>'
        x = 332
        body += (f'<text x="{x}" y="64" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{TEAL}">{escape(c["eyebrow"])}</text>'
                 f'<text x="{W-34}" y="64" font-family="{MONO}" font-size="13" letter-spacing="1" text-anchor="end" fill="{DIM}">PUBLIC REPO</text>'
                 f'<text x="{x-2}" y="118" font-family="{SANS}" font-size="46" font-weight="800" letter-spacing="-1" fill="{TEXT}">{escape(c["name"])}</text>'
                 f'<text x="{x}" y="156" font-family="{SANS}" font-size="20" fill="{MUTED}">{escape(c["tag"][0])}</text>'
                 f'<text x="{x}" y="182" font-family="{SANS}" font-size="20" fill="{MUTED}">{escape(c["tag"][1])}</text>'
                 f'<text x="{x}" y="222" font-family="{MONO}" font-size="16" fill="{TEAL}">{escape(c["stat"])}</text>'
                 f'<text x="{x}" y="248" font-family="{MONO}" font-size="14" fill="{DIM}">{escape(c["stack"])}</text>')
        write(f"build-{c['slug']}.svg", svg(W, H, body, c["name"], c["alt"], marker))


# --------------------------------------------------------------------------- stack
def stack():
    layers = [
        ("INTERFACE", ["Next.js", "React", "Tailwind CSS", "Tauri"], TEAL),
        ("SERVICES", ["Spring Boot", "FastAPI", "Celery", "REST", "WebSockets"], TEAL),
        ("DATA", ["Kafka", "PostgreSQL", "Redis", "ClickHouse", "Qdrant", "SQLite"], VIOLET),
        ("INTELLIGENCE", ["RAG", "hybrid retrieval", "LLM integration", "vision OCR"], VIOLET),
        ("PLATFORM", ["Docker", "GitHub Actions", "AWS", "Vercel", "Supabase", "OpenTelemetry"], TEAL),
        ("LANGUAGES", ["Java", "Python", "TypeScript", "Rust", "C++", "SQL"], VIOLET),
    ]
    W, row = 880, 66
    H = 36 + len(layers) * row
    body = ""
    for i, (name, items, col) in enumerate(layers):
        y = 28 + i * row
        body += (f'<rect x="28" y="{y}" width="160" height="50" rx="10" fill="{PANEL}" stroke="{col}" stroke-opacity=".7"/>'
                 f'<text x="108" y="{y+31}" font-family="{MONO}" font-size="14" letter-spacing="2" text-anchor="middle" fill="{col}">{name}</text>')
        x = 208
        for it in items:
            w = len(it) * 9.0 + 22
            body += (f'<rect x="{x:.1f}" y="{y+7}" width="{w:.1f}" height="36" rx="9" fill="{PANEL}" stroke="{LINE}"/>'
                     f'<text x="{x+w/2:.1f}" y="{y+31}" font-family="{MONO}" font-size="15" text-anchor="middle" fill="{TEXT}">{escape(it)}</text>')
            x += w + 9
        if i < len(layers) - 1:
            body += f'<line x1="108" y1="{y+50}" x2="108" y2="{y+row}" stroke="{LINE}" stroke-width="2" stroke-dasharray="2 4"/>'
    alt = ("Tech stack as layers. Interface: Next.js, React, Tailwind CSS, Tauri. Services: Spring Boot, FastAPI, Celery, REST, WebSockets. "
           "Data: Kafka, PostgreSQL, Redis, ClickHouse, Qdrant, SQLite. Intelligence: RAG, hybrid retrieval, LLM integration, vision OCR. "
           "Platform: Docker, GitHub Actions, AWS, Vercel, Supabase, OpenTelemetry. Languages: Java, Python, TypeScript, Rust, C++, SQL.")
    write("stack.svg", svg(W, H, body, "Tech stack", alt))


# --------------------------------------------------------------------------- exploring
def exploring():
    items = ["AI agents and MCP", "Production-oriented LLM applications",
             "Distributed systems and backend architecture", "Cloud infrastructure and developer tooling"]
    W, row = 880, 58
    H = 28 + len(items) * row
    body = ""
    for i, t in enumerate(items):
        y = 18 + i * row
        body += (f'<rect x="28" y="{y}" width="{W-56}" height="46" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-dasharray="5 5"/>'
                 f'<circle cx="62" cy="{y+23}" r="7" fill="none" stroke="{TEAL}" stroke-width="2.5"/>'
                 f'<circle cx="62" cy="{y+23}" r="2.5" fill="{TEAL}"/>'
                 f'<text x="92" y="{y+31}" font-family="{SANS}" font-size="22" fill="{TEXT}">{escape(t)}</text>'
                 f'<text x="{W-52}" y="{y+29}" font-family="{MONO}" font-size="14" text-anchor="end" fill="{DIM}">0{i+1}</text>')
    write("exploring.svg", svg(W, H, body, "Currently exploring", "Currently exploring: " + "; ".join(items) + "."))


if __name__ == "__main__":
    header()
    nav()
    for slug, label, idx in (("builds", "SELECTED BUILDS", "01"), ("stack", "STACK", "02"),
                             ("exploring", "CURRENTLY EXPLORING", "03"), ("activity", "ACTIVITY", "04")):
        section(slug, label, idx)
    cards()
    stack()
    exploring()
    # activity.svg placeholder (overwritten daily by the workflow)
    import importlib.util
    spec = importlib.util.spec_from_file_location("ua", os.path.join(HERE, "update_activity.py"))
    ua = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ua)
    if not os.path.exists(os.path.join(OUT, "activity.svg")):
        with open(os.path.join(OUT, "activity.svg"), "w", encoding="utf-8") as f:
            f.write(ua.render(None))
        print("wrote activity.svg (placeholder)")
