#!/usr/bin/env python3
"""Generate every SVG in assets/ for the profile README.

    python3 scripts/build_assets.py

Concept: the profile is typeset like the first pages of a research paper.
Cream paper, black ink, one hyperref-blue accent, Computer Modern throughout,
booktabs rules for the table, a plotted Figure 1. All type is drawn as
outlines (see textpath.py), so nothing depends on fonts on the viewer's device.

Edit ABSTRACT / WORK / TOOLKIT / HISTORY below, re-run, commit.
activity.svg (page 3) is refreshed daily by scripts/update_activity.py.
"""
import glob
import math
import os
import random
import sys
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from textpath import text as T, width as TW  # noqa: E402

OUT = os.path.normpath(os.path.join(HERE, "..", "assets"))
os.makedirs(OUT, exist_ok=True)

PAPER, EDGE = "#fbfaf6", "#e2ded4"
INK, GRAY, LIGHT, FAINT = "#171717", "#5c5c5c", "#a3a29d", "#dcd9d0"
BLUE = "#2747c9"

W = 1200
L, R = 120, 1080          # text block
TEXTW = R - L


def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def page(h, body, title, desc="", style="", number=None):
    """A sheet of paper floating on a transparent background."""
    defs = ('<filter id="sh" x="-5%" y="-5%" width="110%" height="110%">'
            '<feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#000" flood-opacity="0.22"/></filter>')
    top = T("Profile README", L, 74, "cm_i", 15, GRAY)
    top += T("github.com/mithunveluru", R, 74, "cm_tt", 15, GRAY, anchor="end")
    top += f'<line x1="{L}" y1="88" x2="{R}" y2="88" stroke="{INK}" stroke-width="0.8"/>'
    if number is not None:
        top += T(str(number), W / 2, h - 52, "cm", 16, GRAY, anchor="middle")
    d = f"<desc>{escape(desc)}</desc>" if desc else ""
    st = f"<style>{style}</style>" if style else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img">'
            f'<title>{escape(title)}</title>{d}{st}<defs>{defs}</defs>'
            f'<rect x="18" y="12" width="{W-36}" height="{h-36}" rx="3" fill="{PAPER}" stroke="{EDGE}" filter="url(#sh)"/>'
            f'{top}{body}</svg>\n')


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


def justify(s, x, y, face, size, maxw, lead, fill=INK):
    """Justified paragraph, last line ragged, like LaTeX."""
    lines, cur = [], []
    for wd in s.split():
        if cur and TW(" ".join(cur + [wd]), face, size) > maxw:
            lines.append(cur)
            cur = [wd]
        else:
            cur.append(wd)
    if cur:
        lines.append(cur)
    sp = TW(" ", face, size)
    out = ""
    for i, ln in enumerate(lines):
        ws = [TW(w_, face, size) for w_ in ln]
        last = i == len(lines) - 1 or len(ln) == 1
        gap = sp if last else (maxw - sum(ws)) / (len(ln) - 1)
        cx = x
        for w_, wd in zip(ws, ln):
            out += T(wd, cx, y + i * lead, face, size, fill)
            cx += w_ + gap
    return out, len(lines)


def runs(parts, x, y, size):
    """Inline runs [(text, face, fill)] on one baseline."""
    o = ""
    for s, face, fill in parts:
        o += T(s, x, y, face, size, fill)
        x += TW(s, face, size)
    return o, x


# --------------------------------------------------------------------------- page 1
TITLE = ("Building AI Products That Hold Up", "After the Demo Works")
ABSTRACT = ("I build AI-powered products end to end: grounded retrieval, LLM pipelines with guardrails, "
            "and the product around them. Most of my work starts after the demo works, with two questions: "
            "how does this fail, and how would I know? This page summarises six public systems, from "
            "document intelligence to developer tooling, along with the evidence each one ships with. "
            "I am currently exploring agents, the Model Context Protocol and tool calling.")
KEYWORDS = "retrieval-augmented generation, LLM guardrails, agents, MCP, product engineering"
FIG1 = "A query retrieving its six nearest neighbours in an embedding space. Illustrative, not real data."


def figure1(top):
    """Scatter of an embedding space: a query and its six nearest neighbours."""
    px0, px1 = 330, 870
    py0, py1 = top, top + 300
    rnd = random.Random(5)
    clusters = [(0.22, 0.30), (0.70, 0.24), (0.80, 0.72), (0.28, 0.74), (0.50, 0.50)]
    pts = []
    for cx, cy in clusters:
        for _ in range(16):
            x = cx + rnd.gauss(0, 0.075)
            y = cy + rnd.gauss(0, 0.075)
            if 0.03 < x < 0.97 and 0.04 < y < 0.96 and not (x > 0.68 and y < 0.34):
                pts.append((px0 + x * (px1 - px0), py0 + y * (py1 - py0)))
    q = (px0 + 0.56 * (px1 - px0), py0 + 0.46 * (py1 - py0))
    nn = sorted(range(len(pts)), key=lambda i: math.dist(pts[i], q))[:6]
    kr = math.dist(pts[nn[-1]], q) + 10

    o = f'<path d="M{px0} {py0-6} V{py1} H{px1+6}" fill="none" stroke="{INK}" stroke-width="1"/>'
    labels = ["\u22122", "\u22121", "0", "1", "2"]
    for i in range(5):
        tx = px0 + i * (px1 - px0) / 4
        ty = py1 - i * (py1 - py0) / 4
        o += f'<line x1="{tx:.1f}" y1="{py1}" x2="{tx:.1f}" y2="{py1+6}" stroke="{INK}"/>'
        o += T(labels[i], tx, py1 + 26, "cm", 14, GRAY, anchor="middle")
        o += f'<line x1="{px0-6}" y1="{ty:.1f}" x2="{px0}" y2="{ty:.1f}" stroke="{INK}"/>'
        o += T(labels[i], px0 - 12, ty + 5, "cm", 14, GRAY, anchor="end")
    o += T("embedding dimension 1", (px0 + px1) / 2, py1 + 54, "cm_i", 15, GRAY, anchor="middle")
    o += (f'<g transform="translate({px0-46} {(py0+py1)/2}) rotate(-90)">'
          + T("embedding dimension 2", 0, 0, "cm_i", 15, GRAY, anchor="middle") + "</g>")

    for i, p in enumerate(pts):
        if i not in nn:
            o += f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="3" fill="{LIGHT}"/>'
    o += (f'<circle class="scope" cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="{kr:.1f}" fill="none" stroke="{BLUE}" '
          f'stroke-width="1" stroke-dasharray="3 4" stroke-opacity="0.7"/>')
    for n, i in enumerate(sorted(nn, key=lambda i: math.atan2(pts[i][1] - q[1], pts[i][0] - q[0]))):
        p = pts[i]
        d = f"{n*0.15:.2f}s"
        o += (f'<line class="ln" pathLength="1" style="animation-delay:{d}" x1="{q[0]:.1f}" y1="{q[1]:.1f}" '
              f'x2="{p[0]:.1f}" y2="{p[1]:.1f}" stroke="{BLUE}" stroke-width="1.2"/>')
        o += (f'<circle class="nb" style="animation-delay:{d}" cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="5" '
              f'fill="{PAPER}" stroke="{BLUE}" stroke-width="1.6"/>')
    o += (f'<rect x="{q[0]-6:.1f}" y="{q[1]-6:.1f}" width="12" height="12" fill="{BLUE}" '
          f'transform="rotate(45 {q[0]:.1f} {q[1]:.1f})"/>')

    lx, ly = px1 - 168, py0 + 6
    o += f'<rect x="{lx}" y="{ly}" width="168" height="86" fill="{PAPER}" stroke="{INK}" stroke-width="0.8"/>'
    o += f'<rect x="{lx+16}" y="{ly+18}" width="9" height="9" fill="{BLUE}" transform="rotate(45 {lx+20.5} {ly+22.5})"/>'
    o += T("query", lx + 36, ly + 28, "cm", 15, INK)
    o += f'<circle cx="{lx+20.5}" cy="{ly+46}" r="4.5" fill="{PAPER}" stroke="{BLUE}" stroke-width="1.5"/>'
    o += T("top-6 neighbours", lx + 36, ly + 51, "cm", 15, INK)
    o += f'<circle cx="{lx+20.5}" cy="{ly+68}" r="3" fill="{LIGHT}"/>'
    o += T("corpus", lx + 36, ly + 73, "cm", 15, INK)
    return o, py1 + 54


def page1():
    b = T(TITLE[0], W / 2, 180, "cm", 46, INK, anchor="middle")
    b += T(TITLE[1], W / 2, 238, "cm", 46, INK, anchor="middle")
    b += T("Mithun Veluru", W / 2, 314, "cm", 25, INK, anchor="middle")
    b += T("AI Engineer and Product Engineer", W / 2, 344, "cm_i", 18, GRAY, anchor="middle")
    b += T("mithunveluru.is-a.dev     mithunveluru7@gmail.com", W / 2, 374, "cm_tt", 16, BLUE, anchor="middle")
    b += T("December 2026", W / 2, 412, "cm", 17, INK, anchor="middle")

    b += T("Abstract", W / 2, 480, "cm_b", 18, INK, anchor="middle")
    ax0, ax1 = L + 80, R - 80
    o, n = justify(ABSTRACT, ax0, 512, "cm", 18, ax1 - ax0, 27)
    b += o
    ky = 512 + n * 27 + 14
    o, _ = runs([("Keywords: ", "cm_b", INK), (KEYWORDS, "cm", INK)], ax0, ky, 17)
    b += o

    o, fend = figure1(ky + 76)
    b += o
    cy = fend + 54
    capw = TW("Figure 1: ", "cm_b", 16) + TW(FIG1, "cm", 16)
    o, _ = runs([("Figure 1: ", "cm_b", INK), (FIG1, "cm", INK)], (W - capw) / 2, cy, 16)
    b += o
    H = int(cy + 112)

    style = ("@keyframes draw{0%{stroke-dashoffset:1;opacity:0}6%{opacity:1}26%{stroke-dashoffset:0}"
             "84%{stroke-dashoffset:0;opacity:1}96%,100%{stroke-dashoffset:0;opacity:0}}"
             ".ln{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 7s cubic-bezier(.4,0,.2,1) infinite}"
             "@keyframes lit{0%,20%{fill:#fbfaf6}32%,84%{fill:#dfe5fa}96%,100%{fill:#fbfaf6}}"
             ".nb{animation:lit 7s ease-in-out infinite}"
             "@keyframes spin{to{transform:rotate(360deg)}}"
             ".scope{transform-box:fill-box;transform-origin:center;animation:spin 60s linear infinite}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}.ln{stroke-dashoffset:0}}")
    desc = (f"Page 1. {TITLE[0]} {TITLE[1]}. Mithun Veluru, AI engineer and product engineer. "
            f"Abstract: {ABSTRACT} Keywords: {KEYWORDS}. Figure 1: {FIG1}")
    write("page-1.svg", page(H, b, "Mithun Veluru, AI engineer and product engineer", desc, style=style, number=1))


# --------------------------------------------------------------------------- page 2
WORK = [
    ("ClearClause", "clearclause", "AI document intelligence. Reads loan and rental agreements and cites the clause behind every risk it flags.",
     "26 document types; 130 backend tests; BM25 + vector retrieval", "Python, FastAPI, Qdrant, Next.js"),
    ("FlowSight", "flowsight", "AI-assisted finance. A vision LLM reads receipt photos and bank exports; nothing saves until you confirm.",
     "On-device Tesseract fallback; no bank connection", "Java, Spring Boot, PostgreSQL, Next.js"),
    ("Schedora", "schedora", "Natural language scheduling. A sentence becomes a conflict-checked event, synced with Google Calendar.",
     "152 engine tests; RFC 5545 recurrence", "Next.js, TypeScript, Supabase, Tauri"),
    ("Traya", "traya", "Incident intelligence. Turns OpenTelemetry signals into ranked, evidence-backed root causes.",
     "115,482 requests in 50 s; 62,029 shed with 429; 0.00% failed", "Java 21, Kafka, ClickHouse, Redis"),
    ("FluxLimit", "fluxlimit", "Developer tooling. Rate limiting for Java on one JVM or a Redis-backed fleet; on Maven Central.",
     "About 4.9M in-memory checks/s; one Lua script per distributed check", "Java 21, Redis, Lua, JMH"),
    ("FileLens", "FileLens", "Desktop app. Shows what fills a folder and changes nothing until you preview and approve.",
     "Three-tier duplicate detection; BLAKE3; deletes go to trash", "Rust, Tauri 2, React, SQLite"),
]
TOOLKIT = [
    ("AI", "RAG, hybrid search, LLM applications, vision OCR, agents, MCP"),
    ("Product", "Next.js, React, TypeScript, Tailwind CSS, Tauri"),
    ("Backend", "FastAPI, Spring Boot, PostgreSQL, Qdrant, Redis, Kafka"),
    ("Infrastructure", "Docker, GitHub Actions, AWS, Vercel, OpenTelemetry"),
    ("Languages", "Python, TypeScript, Java, Rust, SQL"),
]
HISTORY = [
    ("Hanco Automotive, Jeddah", "Software Engineer Intern", "2026"),
    ("Techvaria, Bangalore", "Software Engineer Intern", "2025"),
    ("Vellore Institute of Technology", "B.Tech, Computer Science and Engineering", "2023\u20132027"),
]


def heading(num, title, y):
    return T(num, L, y, "cm_b", 24, INK) + T(title, L + 40, y, "cm_b", 24, INK)


def page2():
    b = heading("1", "Selected work", 162)
    intro = ("Table 1 lists six public systems. Every number in it comes from that repository's own README, "
             "and references [1]\u2013[6] below this page link to each one.")
    o, n = justify(intro, L, 204, "cm", 18, TEXTW, 27)
    b += o
    y = 204 + n * 27 + 34
    o, _ = runs([("Table 1: ", "cm_b", INK), ("Six public systems, ordered from AI products to supporting infrastructure.", "cm", INK)], L, y, 16)
    b += o
    y += 20
    cols = [(L, 38, ""), (L + 44, 130, "System"), (L + 180, 352, "What it does"), (L + 556, 218, "Evidence"), (L + 798, 162, "Stack")]
    b += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{INK}" stroke-width="1.6"/>'
    y += 27
    for x, _, h in cols:
        b += T(h, x, y, "cm_b", 16, INK)
    y += 13
    b += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{INK}" stroke-width="0.8"/>'
    y += 30
    fs, lead = 15.5, 21
    for i, (name, _slug, what, ev, stack) in enumerate(WORK, 1):
        cells = [
            [(f"[{i}]", "cm", BLUE)],
            [(name, "cm_b", INK)],
            [(ln, "cm", INK) for ln in wrap(what, "cm", fs, cols[2][1])],
            [(ln, "cm", INK) for ln in wrap(ev, "cm", fs, cols[3][1])],
            [(ln, "cm_i", GRAY) for ln in wrap(stack, "cm_i", fs, cols[4][1])],
        ]
        rows = max(len(c) for c in cells)
        for (x, _, _), cell in zip(cols, cells):
            for j, (s, face, fill) in enumerate(cell):
                b += T(s, x, y + j * lead, face, fs, fill)
        y += (rows - 1) * lead
        if i < len(WORK):
            b += f'<line x1="{L}" y1="{y+16}" x2="{R}" y2="{y+16}" stroke="{FAINT}" stroke-width="0.8"/>'
            y += 44
    y += 18
    b += f'<line x1="{L}" y1="{y}" x2="{R}" y2="{y}" stroke="{INK}" stroke-width="1.6"/>'

    y += 82
    b += heading("2", "Toolkit", y)
    y += 44
    for k, v in TOOLKIT:
        o, _ = runs([(k + ".", "cm_b", INK), ("  " + v, "cm", INK)], L, y, 18)
        b += o
        y += 30

    y += 52
    b += heading("3", "Experience and education", y)
    y += 44
    for org, role, when in HISTORY:
        b += T(org, L, y, "cm_b", 18, INK)
        b += T(role, L + 330, y, "cm_i", 18, INK)
        b += T(when, R, y, "cm", 18, INK, anchor="end")
        y += 30
    H = int(y + 96)

    desc = ("Page 2. Section 1, Selected work. Table 1: " +
            " ".join(f"[{i}] {n}: {w} Evidence: {e}. Stack: {s}." for i, (n, _, w, e, s) in enumerate(WORK, 1)) +
            " Section 2, Toolkit. " + " ".join(f"{k}: {v}." for k, v in TOOLKIT) +
            " Section 3, Experience and education. " + " ".join(f"{o}, {r}, {w}." for o, r, w in HISTORY))
    write("page-2.svg", page(H, b, "Selected work, toolkit, experience and education", desc, number=2))


# --------------------------------------------------------------------------- tabs: the clickable links
def tab(slug, w, mark, label, sub):
    h = 84
    o = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
         f'<title>{escape(label)}: {escape(sub)}</title>'
         f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="3" fill="{PAPER}" stroke="{EDGE}"/>')
    x = 24
    if mark:
        o += T(mark, x, 38, "cm", 19, BLUE)
        x += TW(mark, "cm", 19) + 10
    o += T(label, x, 38, "cm_b", 19, INK)
    o += T(sub, 24, 62, "cm_tt", 13.5, GRAY)
    ax, ay = w - 34, 40
    o += (f'<path d="M{ax-7} {ay+7} L{ax+7} {ay-7} M{ax-3} {ay-7} H{ax+7} V{ay+3}" fill="none" stroke="{BLUE}" '
          f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>\n')
    write(f"tab-{slug}.svg", o)


def tabs():
    for slug, label, sub in (("portfolio", "Portfolio", "mithunveluru.is-a.dev"),
                             ("linkedin", "LinkedIn", "in/mithunveluru"),
                             ("github", "GitHub", "@mithunveluru"),
                             ("email", "Email", "mithunveluru7@gmail.com")):
        tab(slug, 290, "", label, sub)
    for i, (name, slug, *_r) in enumerate(WORK, 1):
        tab(slug.lower(), 390, f"[{i}]", name, f"github.com/mithunveluru/{slug}")


if __name__ == "__main__":
    for f in glob.glob(os.path.join(OUT, "*.svg")):
        if os.path.basename(f) != "activity.svg":
            os.remove(f)
    page1()
    page2()
    tabs()
