# Profile asset scripts

Everything in `assets/` is generated.

| Script | What it does |
|---|---|
| `build_assets.py` | Rebuilds pages 1 and 2 and the link tabs. Edit `ABSTRACT`, `WORK`, `TOOLKIT` and `HISTORY` or the colours, then run `python3 scripts/build_assets.py`. |
| `update_activity.py` | Renders `assets/activity.svg` from the public GitHub contribution calendar. Run daily by `.github/workflows/activity.yml`. |
| `textpath.py` | Draws text as SVG paths from `glyph_data.py`, so the artwork never depends on installed fonts. |
| `make_glyphs.py` | Regenerates `glyph_data.py` from the font files. Only needed to change fonts or characters. |

Type outlines come from Computer Modern Unicode, all licensed under the SIL Open Font License 1.1.
