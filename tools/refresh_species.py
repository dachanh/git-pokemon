#!/usr/bin/env python3
"""Developer tool: regenerate the species tables in src/gitpokemon/species.py.

Not used at run time and not shipped with the action — it exists so that dex
numbers and typings come from PokeAPI rather than from somebody's memory.

    python3 tools/refresh_species.py            # print the tables
    python3 tools/refresh_species.py --write    # splice them into species.py

Responses are cached under .cache/ so a rerun costs nothing.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"
API = "https://pokeapi.co/api/v2"
UA = "git-pokemon-dev (+https://github.com/dachanh/git-pokemon)"

# First stage of each line we want to offer. Branching chains are skipped with
# a warning: a line has to be a single path for "the next stage" to mean anything.
LINES = [
    "bulbasaur", "charmander", "squirtle",
    "chikorita", "cyndaquil", "totodile",
    "treecko", "torchic", "mudkip",
    "turtwig", "chimchar", "piplup",
    "snivy", "tepig", "oshawott",
    "chespin", "fennekin", "froakie",
    "rowlet", "litten", "popplio",
    "grookey", "scorbunny", "sobble",
    "sprigatito", "fuecoco", "quaxly",
    "dratini", "larvitar", "bagon", "beldum", "gible",
    "deino", "goomy", "jangmo-o", "dreepy", "frigibax",
    "pichu", "abra", "machop", "magnemite", "gastly", "magikarp",
    "ralts", "trapinch", "caterpie", "weedle", "pidgey", "geodude",
    "aron", "swinub", "duskull", "shinx", "starly", "riolu",
    "larvesta", "litwick", "roggenrola", "tympole", "sandile",
]

# Legendaries and mythicals do not evolve, so they are not lines. They are
# offered as a late reward instead: see species.legend_line().
LEGENDS = [
    "articuno", "zapdos", "moltres", "mewtwo", "mew",
    "raikou", "entei", "suicune", "lugia", "ho-oh", "celebi",
    "regirock", "regice", "registeel", "latias", "latios",
    "kyogre", "groudon", "rayquaza", "jirachi", "deoxys",
    "dialga", "palkia", "giratina", "heatran", "regigigas",
    "cresselia", "darkrai", "shaymin", "arceus",
    "reshiram", "zekrom", "kyurem", "victini", "genesect", "meloetta",
    "xerneas", "yveltal", "zygarde", "diancie", "hoopa", "volcanion",
    "solgaleo", "lunala", "necrozma", "magearna", "marshadow", "zeraora",
    "zacian", "zamazenta", "eternatus", "calyrex", "koraidon", "miraidon",
]


FORMS_FOUND: dict[str, list[dict]] = {}


def get(path: str) -> dict:
    CACHE.mkdir(exist_ok=True)
    key = CACHE / (re.sub(r"[^a-z0-9]+", "_", path.lower()).strip("_") + ".json")
    if key.exists():
        return json.loads(key.read_text(encoding="utf-8"))
    req = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    key.write_text(json.dumps(data), encoding="utf-8")
    time.sleep(0.12)
    return data


def default_variety(species: str) -> str:
    """A species is not a Pokemon: Deoxys has four forms and no plain one."""
    for v in get(f"pokemon-species/{species}")["varieties"]:
        if v["is_default"]:
            return v["pokemon"]["name"]
    return species


def typing(name: str) -> str:
    types = get(f"pokemon/{name}")["types"]
    types.sort(key=lambda t: t["slot"])
    return " / ".join(t["type"]["name"].upper() for t in types)


def dex(name: str) -> int:
    return get(f"pokemon-species/{name}")["id"]


def pretty(name: str) -> str:
    """charizard-mega-y -> Charizard Mega Y"""
    return " ".join(w.upper() if len(w) == 1 else w.title() for w in name.split("-"))


def alt_forms(species: str) -> list[dict]:
    """Mega, Primal and Gigantamax forms, which are a reward rather than a stage."""
    out = []
    for v in get(f"pokemon-species/{species}")["varieties"]:
        name = v["pokemon"]["name"]
        if v["is_default"] or not any(k in name for k in ("-mega", "-primal", "-gmax")):
            continue
        mon = get(f"pokemon/{name}")
        out.append({"id": mon["id"], "name": pretty(name), "types": typing(name)})
    return out


def walk(node) -> list[str] | None:
    """Follow a chain while it has exactly one way forward."""
    names = [node["species"]["name"]]
    while node["evolves_to"]:
        if len(node["evolves_to"]) > 1:
            return None
        node = node["evolves_to"][0]
        names.append(node["species"]["name"])
    return names


def build_lines() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for start in LINES:
        try:
            species = get(f"pokemon-species/{start}")
            chain_id = species["evolution_chain"]["url"].rstrip("/").rsplit("/", 1)[-1]
            names = walk(get(f"evolution-chain/{chain_id}")["chain"])
        except urllib.error.HTTPError as e:
            print(f"  ! {start}: HTTP {e.code}", file=sys.stderr)
            continue
        if names is None:
            print(f"  ! {start}: branching chain, skipped", file=sys.stderr)
            continue
        if names[0] != start:
            print(f"  ! {start}: chain starts at {names[0]}, skipped", file=sys.stderr)
            continue
        if len(names) < 2:
            print(f"  ! {start}: does not evolve, skipped", file=sys.stderr)
            continue
        out[start] = [{"id": dex(n), "name": n[:1].upper() + n[1:],
                       "types": typing(default_variety(n))} for n in names]
        forms = alt_forms(names[-1])
        if forms:
            FORMS_FOUND[names[-1]] = forms
    return out


def build_legends() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for name in LEGENDS:
        try:
            s = get(f"pokemon-species/{name}")
        except urllib.error.HTTPError as e:
            print(f"  ! {name}: HTTP {e.code}", file=sys.stderr)
            continue
        if not (s["is_legendary"] or s["is_mythical"]):
            print(f"  ! {name}: PokeAPI says it is neither legendary nor mythical",
                  file=sys.stderr)
            continue
        out[name] = {"id": s["id"], "name": name[:1].upper() + name[1:],
                     "types": typing(default_variety(name)),
                     "rank": "mythical" if s["is_mythical"] else "legendary"}
    return out


def render_lines(lines) -> str:
    rows = []
    for key, stages in lines.items():
        body = ",\n".join(f'{" " * (len(key) + 20)}({s["id"]}, "{s["name"]}", "{s["types"]}")'
                          for s in stages)
        rows.append(f'    "{key}": _line({body.lstrip()}),')
    return "PRESETS: dict[str, list[Stage]] = {\n" + "\n".join(rows) + "\n}"


def render_legends(legends) -> str:
    rows = [f'    "{k}": ({v["id"]}, "{v["name"]}", "{v["types"]}", "{v["rank"]}"),'
            for k, v in legends.items()]
    return "LEGENDS: dict[str, tuple] = {\n" + "\n".join(rows) + "\n}"


def render_forms(forms) -> str:
    rows = []
    for key, variants in sorted(forms.items()):
        body = ", ".join(f'({v["id"]}, "{v["name"]}", "{v["types"]}")' for v in variants)
        rows.append(f'    "{key}": [{body}],')
    return "FORMS: dict[str, list[tuple]] = {\n" + "\n".join(rows) + "\n}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true",
                    help="splice the tables into src/gitpokemon/species.py")
    args = ap.parse_args()

    print(f"fetching {len(LINES)} lines and {len(LEGENDS)} legends...", file=sys.stderr)
    lines, legends = build_lines(), build_legends()
    print(f"kept {len(lines)} lines, {len(legends)} legends", file=sys.stderr)
    print(f"and {len(FORMS_FOUND)} lines with alternate forms", file=sys.stderr)
    blocks = render_lines(lines), render_legends(legends), render_forms(FORMS_FOUND)

    if not args.write:
        print("\n\n".join(blocks))
        return 0

    path = ROOT / "src" / "gitpokemon" / "species.py"
    text = path.read_text(encoding="utf-8")
    for marker, block in zip(("PRESETS", "LEGENDS", "FORMS"), blocks):
        pattern = rf"^{marker}:[^=]*= \{{.*?^\}}"
        new, n = re.subn(pattern, block.replace("\\", "\\\\"), text,
                         count=1, flags=re.S | re.M)
        if n != 1:
            raise SystemExit(f"could not find the {marker} table to replace")
        text = new
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
