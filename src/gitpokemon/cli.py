"""Command line entry point: python -m gitpokemon --user <login>"""
from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys

if __package__ in (None, ""):            # allow `python3 src/gitpokemon/cli.py`
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
    __package__ = "gitpokemon"

from . import __version__, calendar, render, shiny, species, sprites


def build(args) -> dict:
    stats = calendar.fetch(args.user)
    line = species.load(args.species, args.user, args.species_file, args.ascend)
    stages, name = line["stages"], line["key"]
    marks = species.thresholds(stages, args.thresholds, line["top"])
    stage = species.stage_for(stats["total"], marks)

    seed = args.seed or args.user
    sparkle = shiny.is_shiny(seed, stages[stage]["id"], stats["total"],
                             args.odds, args.roll_every)
    pngs = [sprites.fetch(s["id"], sparkle, args.sprite_template) for s in stages]

    out = pathlib.Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix, theme in render.themes_for(args.theme):
        svg = render.plate(theme, stages, pngs, stage, marks, stats["total"],
                           sparkle, stats["streak"], line["label"],
                           animate=not args.no_animate)
        path = out / f"{args.name}-{suffix}.svg"
        path.write_text(svg, encoding="utf-8")
        written.append(str(path))

    return {"species": name, "stage": stage + 1, "stages": len(stages),
            "form": stages[stage]["name"], "shiny": sparkle,
            "contributions": stats["total"], "streak": stats["streak"],
            "next": None if stage + 1 >= len(stages) else marks[stage + 1],
            "label": line["label"],
            "files": written}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(
        prog="gitpokemon",
        description="Draw a creature that evolves with your GitHub contributions.")
    p.add_argument("--user", required=True, help="GitHub login to read the calendar of")
    p.add_argument("--species", default="auto",
                   help="a built-in line, or 'auto' to derive one from the username")
    p.add_argument("--species-file", default=None,
                   help="JSON file with your own stages, instead of a built-in line")
    p.add_argument("--ascend", nargs="?", const="auto", default="",
                   help="append a Mega, Primal or Gigantamax form as a final stage; "
                        "pass a word such as 'mega y' to choose between them")
    p.add_argument("--no-animate", action="store_true",
                   help="draw a still plate instead of animating the evolution")
    p.add_argument("--thresholds", default="",
                   help="contributions per stage, e.g. '0 1500 4000'")
    p.add_argument("--theme", default="auto",
                   help="auto (writes light and dark), or one of: "
                        + ", ".join(render.THEMES))
    p.add_argument("--out", default="dist", help="directory to write into")
    p.add_argument("--name", default="pokemon", help="base filename")
    p.add_argument("--odds", type=int, default=shiny.DEFAULT_ODDS,
                   help="shiny odds, one in N per roll")
    p.add_argument("--roll-every", type=int, default=shiny.ROLL_EVERY,
                   help="contributions per shiny roll")
    p.add_argument("--seed", default=None,
                   help="shiny seed; defaults to the username")
    p.add_argument("--sprite-template", default=sprites.MIRROR,
                   help="URL template with {id} and {shiny}")
    p.add_argument("--github-output", action="store_true",
                   help="append key=value lines to $GITHUB_OUTPUT")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    p.add_argument("--version", action="version", version=f"git-pokemon {__version__}")
    args = p.parse_args(argv)

    if args.roll_every < 1:
        p.error("--roll-every must be at least 1")

    result = build(args)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        tail = "" if result["next"] is None else f", next at {result['next']:,}"
        print(f"{result['contributions']:,} contributions -> {result['form']}"
              f"{' (shiny)' if result['shiny'] else ''} "
              f"[{result['stage']}/{result['stages']}{tail}]")
        for f in result["files"]:
            print(f"  wrote {f}")

    path = os.environ.get("GITHUB_OUTPUT")
    if args.github_output and path:
        with open(path, "a", encoding="utf-8") as fh:
            for k in ("species", "form", "stage", "stages", "shiny", "contributions", "label"):
                fh.write(f"{k}={str(result[k]).lower() if isinstance(result[k], bool) else result[k]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
