"""Draw the plate.

Deliberately plain SVG: rectangles, lines and text in generic font families.
GitHub serves README images through a proxy that will not load a web font, so
anything fancier would arrive at the reader in a fallback face anyway.
"""
from __future__ import annotations

from . import sprites

SERIF = ("Georgia,&apos;Iowan Old Style&apos;,&apos;Palatino Linotype&apos;,"
         "&apos;Times New Roman&apos;,serif")
W, H = 1000, 324

THEMES: dict[str, dict] = {
    "paper": dict(paper="#F5F1E8", inset="#EDE7D9", ink="#1F2420", accent="#1F3147",
                  trim="#A8884C", muted="#7D7566", rule="#CFC6B0"),
    "dark": dict(paper="#0D1117", inset="#161B22", ink="#E8E3D7", accent="#7FA3CC",
                 trim="#C9A75A", muted="#8B949E", rule="#30363D"),
    "moss": dict(paper="#F2F0E6", inset="#E6E4D5", ink="#1E241F", accent="#2E4635",
                 trim="#A8884C", muted="#71786B", rule="#C8C7B4"),
    "slate": dict(paper="#11161C", inset="#1A2027", ink="#E3E8EE", accent="#8FB8D8",
                  trim="#B9A06A", muted="#8A94A1", rule="#2B333C"),
}
PAIRS = {"auto": ("paper", "dark")}      # auto writes a light file and a dark one


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(s, x, y, size, fill, anchor="start", ls=0):
    if ls and anchor == "middle":
        x += ls / 2
    a = (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" '
         f'fill="{fill}" text-anchor="{anchor}"')
    if ls:
        a += f' letter-spacing="{ls}"'
    return a + f">{esc(str(s))}</text>"


def _box(x, y, w, h, fill="none", stroke=None, sw=1.0, rx=0):
    a = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
    if rx:
        a += f' rx="{rx}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    return a + "/>"


def _sprite(png, x, y, size, opacity=None):
    o = "" if opacity is None else f' opacity="{opacity}"'
    return (f'<image x="{x}" y="{y}" width="{size}" height="{size}"{o} '
            f'style="image-rendering:pixelated;image-rendering:crisp-edges" '
            f'href="{sprites.data_uri(png)}"/>')


def _diamond(cx, cy, r, fill):
    return (f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} '
            f'{cx - r},{cy}" fill="{fill}"/>')


def plate(theme: dict, stages, pngs, stage: int, marks, total: int,
          shiny: bool = False, streak: int = 0) -> str:
    t = theme
    here = stages[stage]
    last = stage == len(stages) - 1
    o = [_box(0, 0, W, H, t["paper"]),
         _box(14.5, 14.5, W - 29, H - 29, "none", t["ink"], 1.3),
         _box(22.5, 22.5, W - 45, H - 45, "none", t["rule"], 0.8)]
    for cx, cy in ((22.5, 22.5), (W - 22.5, 22.5), (22.5, H - 22.5), (W - 22.5, H - 22.5)):
        o.append(_diamond(cx, cy, 3.4, t["trim"]))

    o.append(_box(56, 62, 200, 200, t["inset"], t["rule"], 1, rx=2))
    o.append(_sprite(pngs[stage], 76, 82, 160))

    o.append(_text(str(here["name"]).upper(), 296, 124, 38, t["accent"], ls=7))
    ident = f"No. {here['id']:03d}" if isinstance(here["id"], int) else str(here["id"])
    o.append(_text(f"{ident}  ·  {here['types']}", 296, 150, 12, t["muted"], ls=3))
    if shiny:
        o.append(_box(296, 166, 74, 20, "none", t["trim"], 1, rx=2))
        o.append(_text("SHINY", 333, 180, 11, t["trim"], anchor="middle", ls=3))

    bx, bw, by = 296, 400, 212
    if last:
        pct, caption = 1.0, "FULLY EVOLVED"
    else:
        need, base = marks[stage + 1], marks[stage]
        pct = 0.0 if need == base else max(0.0, min(1.0, (total - base) / (need - base)))
        caption = f"{need - total:,} TO {str(stages[stage + 1]['name']).upper()}"
    o.append(_text(f"{total:,} CONTRIBUTIONS", bx, by - 10, 12, t["muted"], ls=3))
    o.append(_text(caption, bx + bw, by - 10, 12, t["trim"], anchor="end", ls=3))
    o.append(_box(bx, by, bw, 7, t["inset"], t["rule"], 0.8, rx=3.5))
    o.append(_box(bx, by, max(7, bw * pct), 7, t["accent"], rx=3.5))
    tail = f" · longest streak {streak} days" if streak else ""
    o.append(_text(f"Stage {stage + 1} of {len(stages)} · the rolling year{tail}",
                   bx, by + 30, 13, t["muted"]))

    o.append(_text("EVOLUTION LINE", 944, 78, 10, t["muted"], anchor="end", ls=3))
    span = min(len(stages), 4)
    start = 944 - span * 64 + 4
    for i in range(span):
        png, reached = pngs[i], i <= stage
        x = start + i * 64
        o.append(_box(x, 92, 60, 60, t["inset"] if reached else "none",
                      t["accent"] if i == stage else t["rule"], 1.1, rx=2))
        o.append(_sprite(png, x + 6, 98, 48, opacity=None if reached else 0.22))

    label = f"{here['name']}, stage {stage + 1} of {len(stages)}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-label="{esc(label)}">'
            f"<title>{esc(label)}</title>" + "".join(o) + "</svg>\n")


def themes_for(name: str) -> list[tuple[str, dict]]:
    """Resolve a --theme argument to the (suffix, palette) pairs to write."""
    key = (name or "auto").strip().lower()
    if key in PAIRS:
        return [(k, THEMES[k]) for k in PAIRS[key]]
    if key not in THEMES:
        raise SystemExit(f"unknown theme {key!r}. Known: auto, " + ", ".join(THEMES))
    return [(key, THEMES[key])]
