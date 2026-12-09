"""Draw the plate.

Deliberately plain SVG: rectangles, lines and text in generic font families.
GitHub serves README images through a proxy that will not load a web font, so
anything fancier would reach the reader in a fallback face anyway.

Each sprite is defined once in <defs> and referenced twice, which halves the
base64 the file has to carry. The evolution runs as a SMIL cross-fade with a
flash between forms — SMIL survives the proxy, where a stylesheet would not.
"""
from __future__ import annotations

from . import sprites

SERIF = ("Georgia,&apos;Iowan Old Style&apos;,&apos;Palatino Linotype&apos;,"
         "&apos;Times New Roman&apos;,serif")
W, H = 1000, 324
STEP, HOLD, FADE = 1.5, 3.2, 0.35      # seconds per form, final pause, cross-fade

THEMES: dict[str, dict] = {
    "paper": dict(paper="#F5F1E8", inset="#EDE7D9", ink="#1F2420", accent="#1F3147",
                  trim="#A8884C", muted="#7D7566", rule="#CFC6B0", flash="#FFFFFF"),
    "dark": dict(paper="#0D1117", inset="#161B22", ink="#E8E3D7", accent="#7FA3CC",
                 trim="#C9A75A", muted="#8B949E", rule="#30363D", flash="#FFFFFF"),
    "moss": dict(paper="#F2F0E6", inset="#E6E4D5", ink="#1E241F", accent="#2E4635",
                 trim="#A8884C", muted="#71786B", rule="#C8C7B4", flash="#FFFFFF"),
    "slate": dict(paper="#11161C", inset="#1A2027", ink="#E3E8EE", accent="#8FB8D8",
                  trim="#B9A06A", muted="#8A94A1", rule="#2B333C", flash="#FFFFFF"),
}
PAIRS = {"auto": ("paper", "dark")}      # auto writes a light file and a dark one


def esc(s) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _text(s, x, y, size, fill, anchor="start", ls=0):
    if ls and anchor == "middle":
        x += ls / 2
    a = (f'<text x="{x}" y="{y}" font-family="{SERIF}" font-size="{size}" '
         f'fill="{fill}" text-anchor="{anchor}"')
    if ls:
        a += f' letter-spacing="{ls}"'
    return a + f">{esc(s)}</text>"


def _box(x, y, w, h, fill="none", stroke=None, sw=1.0, rx=0, opacity=None):
    a = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
    if rx:
        a += f' rx="{rx}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    return a + "/>"


def _diamond(cx, cy, r, fill):
    return (f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} '
            f'{cx - r},{cy}" fill="{fill}"/>')


def _use(ref, x, y, size, opacity=None):
    o = "" if opacity is None else f' opacity="{opacity}"'
    return f'<use href="#{ref}" x="{x}" y="{y}" width="{size}" height="{size}"{o}/>'


def timeline(n: int, step: float = STEP, hold: float = HOLD):
    """When each of `n` forms takes the stage, and how long the loop runs."""
    total = (n - 1) * step + hold
    return total, [i * step for i in range(n)] + [total]


def _track(points, total, attr="opacity"):
    """A SMIL animation from (time, value) points, kept monotonic in time."""
    pts, last = [], 0.0
    for t, v in points:
        t = min(max(t, last), total)
        pts.append((t, v))
        last = t
    if pts[0][0] > 0:
        pts.insert(0, (0.0, pts[0][1]))
    if pts[-1][0] < total:
        pts.append((total, pts[-1][1]))
    values = ";".join(f"{v:g}" for _, v in pts)
    times = ";".join(f"{t / total:.4f}" for t, _ in pts)
    return (f'<animate attributeName="{attr}" values="{values}" keyTimes="{times}" '
            f'dur="{total:g}s" repeatCount="indefinite"/>')


def _form_track(i, n, marks, total, fade=FADE):
    t_in, t_out = marks[i], marks[i + 1]
    pts = [(0.0, 1.0)] if i == 0 else [(0.0, 0.0), (t_in - fade / 2, 0.0),
                                       (t_in + fade / 2, 1.0)]
    if i == n - 1:
        pts.append((total, 1.0))
    else:
        pts += [(t_out - fade / 2, 1.0), (t_out + fade / 2, 0.0), (total, 0.0)]
    return _track(pts, total)


def _flash_track(marks, n, total):
    pts = [(0.0, 0.0)]
    for t in marks[1:n]:
        pts += [(t - 0.12, 0.0), (t, 0.72), (t + 0.2, 0.0)]
    pts.append((total, 0.0))
    return _track(pts, total)


def plate(theme: dict, stages, pngs, stage: int, marks, total: int,
          shiny: bool = False, streak: int = 0, label: str = "EVOLUTION LINE",
          animate: bool = True) -> str:
    t = theme
    here = stages[stage]
    last = stage == len(stages) - 1
    reached = stage + 1
    moving = animate and reached > 1

    defs = "".join(
        f'<symbol id="f{i}" viewBox="0 0 96 96">'
        f'<image width="96" height="96" '
        f'style="image-rendering:pixelated;image-rendering:crisp-edges" '
        f'href="{sprites.data_uri(png)}"/></symbol>'
        for i, png in enumerate(pngs))

    o = [f"<defs>{defs}</defs>",
         _box(0, 0, W, H, t["paper"]),
         _box(14.5, 14.5, W - 29, H - 29, "none", t["ink"], 1.3),
         _box(22.5, 22.5, W - 45, H - 45, "none", t["rule"], 0.8)]
    for cx, cy in ((22.5, 22.5), (W - 22.5, 22.5), (22.5, H - 22.5), (W - 22.5, H - 22.5)):
        o.append(_diamond(cx, cy, 3.4, t["trim"]))

    # the specimen, evolving through the forms already earned
    o.append(_box(56, 62, 200, 200, t["inset"], t["rule"], 1, rx=2))
    if moving:
        span, mk = timeline(reached)
        for i in range(reached):
            o.append(f'<g opacity="0">{_form_track(i, reached, mk, span)}'
                     f'{_use(f"f{i}", 76, 82, 160)}</g>')
        o.append(f'<g opacity="0">{_flash_track(mk, reached, span)}'
                 f'{_box(57, 63, 198, 198, t["flash"], rx=2)}</g>')
    else:
        o.append(_use(f"f{stage}", 76, 82, 160))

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

    # the line itself, windowed so the current form is always in view
    o.append(_text(label, 944, 78, 10, t["muted"], anchor="end", ls=3))
    span = min(len(stages), 4)
    first = 0 if len(stages) <= span else max(0, min(stage - span + 2, len(stages) - span))
    start = 944 - span * 64 + 4
    for slot in range(span):
        i = first + slot
        x = start + slot * 64
        o.append(_box(x, 92, 60, 60, t["inset"] if i <= stage else "none",
                      t["accent"] if i == stage else t["rule"], 1.1, rx=2))
        o.append(_use(f"f{i}", x + 6, 98, 48, opacity=None if i <= stage else 0.22))

    aria = f"{here['name']}, stage {stage + 1} of {len(stages)}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}" role="img" aria-label="{esc(aria)}">'
            f"<title>{esc(aria)}</title>" + "".join(o) + "</svg>\n")


def themes_for(name: str) -> list[tuple[str, dict]]:
    key = (name or "auto").strip().lower()
    if key in PAIRS:
        return [(k, THEMES[k]) for k in PAIRS[key]]
    if key not in THEMES:
        raise SystemExit(f"unknown theme {key!r}. Known: auto, " + ", ".join(THEMES))
    return [(key, THEMES[key])]
