"""Evolution lines.

A line is plain data: an ordered list of stages, each one a sprite id, a display
name and a typing. Nothing here is Pokémon-specific except the preset table —
point `load()` at a JSON file and you can run the whole thing on creatures you
drew yourself.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

Stage = dict  # {"id": int|str, "name": str, "types": str}


def _line(*stages) -> list[Stage]:
    return [{"id": i, "name": n, "types": t} for i, n, t in stages]


#: Built-in lines, keyed by the name of their first stage.
PRESETS: dict[str, list[Stage]] = {
    "bulbasaur": _line((1, "Bulbasaur", "GRASS / POISON"),
                       (2, "Ivysaur", "GRASS / POISON"),
                       (3, "Venusaur", "GRASS / POISON")),
    "charmander": _line((4, "Charmander", "FIRE"),
                        (5, "Charmeleon", "FIRE"),
                        (6, "Charizard", "FIRE / FLYING")),
    "squirtle": _line((7, "Squirtle", "WATER"),
                      (8, "Wartortle", "WATER"),
                      (9, "Blastoise", "WATER")),
    "abra": _line((63, "Abra", "PSYCHIC"),
                  (64, "Kadabra", "PSYCHIC"),
                  (65, "Alakazam", "PSYCHIC")),
    "machop": _line((66, "Machop", "FIGHTING"),
                    (67, "Machoke", "FIGHTING"),
                    (68, "Machamp", "FIGHTING")),
    "magnemite": _line((81, "Magnemite", "ELECTRIC / STEEL"),
                       (82, "Magneton", "ELECTRIC / STEEL"),
                       (462, "Magnezone", "ELECTRIC / STEEL")),
    "gastly": _line((92, "Gastly", "GHOST / POISON"),
                    (93, "Haunter", "GHOST / POISON"),
                    (94, "Gengar", "GHOST / POISON")),
    "magikarp": _line((129, "Magikarp", "WATER"),
                      (130, "Gyarados", "WATER / FLYING")),
    "dratini": _line((147, "Dratini", "DRAGON"),
                     (148, "Dragonair", "DRAGON"),
                     (149, "Dragonite", "DRAGON / FLYING")),
    "pichu": _line((172, "Pichu", "ELECTRIC"),
                   (25, "Pikachu", "ELECTRIC"),
                   (26, "Raichu", "ELECTRIC")),
    "larvitar": _line((246, "Larvitar", "ROCK / GROUND"),
                      (247, "Pupitar", "ROCK / GROUND"),
                      (248, "Tyranitar", "ROCK / DARK")),
    "ralts": _line((280, "Ralts", "PSYCHIC / FAIRY"),
                   (281, "Kirlia", "PSYCHIC / FAIRY"),
                   (282, "Gardevoir", "PSYCHIC / FAIRY")),
    "trapinch": _line((328, "Trapinch", "GROUND"),
                      (329, "Vibrava", "GROUND / DRAGON"),
                      (330, "Flygon", "GROUND / DRAGON")),
    "bagon": _line((371, "Bagon", "DRAGON"),
                   (372, "Shelgon", "DRAGON"),
                   (373, "Salamence", "DRAGON / FLYING")),
    "beldum": _line((374, "Beldum", "STEEL / PSYCHIC"),
                    (375, "Metang", "STEEL / PSYCHIC"),
                    (376, "Metagross", "STEEL / PSYCHIC")),
    "gible": _line((443, "Gible", "DRAGON / GROUND"),
                   (444, "Gabite", "DRAGON / GROUND"),
                   (445, "Garchomp", "DRAGON / GROUND")),
}


def pick(login: str) -> str:
    """Choose a line for someone, the same way every time.

    The username is the seed, so a person always gets their own creature and
    never somebody else's.
    """
    names = sorted(PRESETS)
    digest = hashlib.sha256(f"git-pokemon:{login.lower()}".encode()).digest()
    return names[int.from_bytes(digest[:4], "big") % len(names)]


def load(species: str, login: str, path: str | None = None) -> tuple[str, list[Stage]]:
    """Resolve a species argument to (name, stages)."""
    if path:
        stages = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
        if not isinstance(stages, list) or not stages:
            raise SystemExit(f"{path}: expected a non-empty list of stages")
        for s in stages:
            missing = {"id", "name", "types"} - set(s)
            if missing:
                raise SystemExit(f"{path}: a stage is missing {sorted(missing)}")
        return species or "custom", stages

    key = (species or "auto").strip().lower()
    if key in ("", "auto", "random"):
        key = pick(login)
    if key not in PRESETS:
        known = ", ".join(sorted(PRESETS))
        raise SystemExit(f"unknown species {key!r}. Known lines: {known}")
    return key, PRESETS[key]


def thresholds(stages: list[Stage], spec: str = "") -> list[int]:
    """Contributions needed to reach each stage.

    An empty spec spreads the default curve over however many stages the line
    has, so a two-stage line and a four-stage line both feel reasonable.
    """
    n = len(stages)
    if spec.strip():
        want = [int(x) for x in spec.replace(",", " ").split()]
        if len(want) == n - 1:
            want = [0] + want
        if len(want) != n:
            raise SystemExit(
                f"expected {n} or {n - 1} thresholds for a {n}-stage line, got {len(want)}")
        if want[0] != 0:
            raise SystemExit("the first threshold must be 0")
        if any(b <= a for a, b in zip(want, want[1:])):
            raise SystemExit("thresholds must increase")
        return want
    if n == 1:
        return [0]
    top = 4000
    return [0] + [round(top * ((i + 1) / (n - 1)) ** 1.6 / 50) * 50 for i in range(n - 1)]


def stage_for(total: int, marks: list[int]) -> int:
    reached = 0
    for i, mark in enumerate(marks):
        if total >= mark:
            reached = i
    return reached
