"""Draw text as SVG paths from pre-generated outlines (see make_glyphs.py).

    text("Hello", x, y, "serif", size=64, fill="#fff", anchor="middle", tracking=0.02)

x, y is the baseline origin. size is the font size in px; tracking is in em.
Pure Python, no font files needed, so it also runs inside GitHub Actions.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glyph_data import FACES  # noqa: E402


def width(s, face, size, tracking=0.0):
    f = FACES[face]
    w, prev = 0.0, None
    for ch in s:
        g = f["glyphs"].get(ch) or f["glyphs"].get("?")
        w += g[0] + (f["kern"].get(prev + ch, 0) if prev else 0) + tracking * 1000
        prev = ch
    return (w - tracking * 1000 * (1 if s else 0)) * size / 1000.0


def text(s, x, y, face, size, fill, anchor="start", tracking=0.0, opacity=None, extra=""):
    f = FACES[face]
    total = width(s, face, size, tracking)
    if anchor == "middle":
        x -= total / 2
    elif anchor == "end":
        x -= total
    sc = size / 1000.0
    parts, pen, prev = [], 0.0, None
    for ch in s:
        g = f["glyphs"].get(ch) or f["glyphs"].get("?")
        if prev:
            pen += f["kern"].get(prev + ch, 0)
        if g[1]:
            parts.append(f'<path transform="translate({pen:.1f} 0)" d="{g[1]}"/>')
        pen += g[0] + tracking * 1000
        prev = ch
    op = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({sc:.5f})" fill="{fill}"{op} {extra}>'
            + "".join(parts) + "</g>")
