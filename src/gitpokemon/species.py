"""Evolution lines, legends and alternate forms.

All three tables are data, generated from PokeAPI by tools/refresh_species.py so
that dex numbers and typings are not somebody's recollection. A line is an
ordered list of stages; nothing here is Pokemon-specific except the tables, and
`load()` will read a line of your own from JSON instead.
"""
from __future__ import annotations

import hashlib
import json
import pathlib

Stage = dict  # {"id": int|str, "name": str, "types": str}

#: Stands in for a legend that has not shown itself yet.
DISGUISE: Stage = {"id": 132, "name": "Ditto", "types": "NORMAL"}

#: Contributions at which the last stage of a line is reached.
TOP_EVOLUTION = 4000
TOP_ASCENSION = 6000
TOP_LEGENDARY = 6000
TOP_MYTHICAL = 9000


def _line(*stages) -> list[Stage]:
    return [{"id": i, "name": n, "types": t} for i, n, t in stages]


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
    "chikorita": _line((152, "Chikorita", "GRASS"),
                             (153, "Bayleef", "GRASS"),
                             (154, "Meganium", "GRASS")),
    "cyndaquil": _line((155, "Cyndaquil", "FIRE"),
                             (156, "Quilava", "FIRE"),
                             (157, "Typhlosion", "FIRE")),
    "totodile": _line((158, "Totodile", "WATER"),
                            (159, "Croconaw", "WATER"),
                            (160, "Feraligatr", "WATER")),
    "treecko": _line((252, "Treecko", "GRASS"),
                           (253, "Grovyle", "GRASS"),
                           (254, "Sceptile", "GRASS")),
    "torchic": _line((255, "Torchic", "FIRE"),
                           (256, "Combusken", "FIRE / FIGHTING"),
                           (257, "Blaziken", "FIRE / FIGHTING")),
    "mudkip": _line((258, "Mudkip", "WATER"),
                          (259, "Marshtomp", "WATER / GROUND"),
                          (260, "Swampert", "WATER / GROUND")),
    "turtwig": _line((387, "Turtwig", "GRASS"),
                           (388, "Grotle", "GRASS"),
                           (389, "Torterra", "GRASS / GROUND")),
    "chimchar": _line((390, "Chimchar", "FIRE"),
                            (391, "Monferno", "FIRE / FIGHTING"),
                            (392, "Infernape", "FIRE / FIGHTING")),
    "piplup": _line((393, "Piplup", "WATER"),
                          (394, "Prinplup", "WATER"),
                          (395, "Empoleon", "WATER / STEEL")),
    "snivy": _line((495, "Snivy", "GRASS"),
                         (496, "Servine", "GRASS"),
                         (497, "Serperior", "GRASS")),
    "tepig": _line((498, "Tepig", "FIRE"),
                         (499, "Pignite", "FIRE / FIGHTING"),
                         (500, "Emboar", "FIRE / FIGHTING")),
    "oshawott": _line((501, "Oshawott", "WATER"),
                            (502, "Dewott", "WATER"),
                            (503, "Samurott", "WATER")),
    "chespin": _line((650, "Chespin", "GRASS"),
                           (651, "Quilladin", "GRASS"),
                           (652, "Chesnaught", "GRASS / FIGHTING")),
    "fennekin": _line((653, "Fennekin", "FIRE"),
                            (654, "Braixen", "FIRE"),
                            (655, "Delphox", "FIRE / PSYCHIC")),
    "froakie": _line((656, "Froakie", "WATER"),
                           (657, "Frogadier", "WATER"),
                           (658, "Greninja", "WATER / DARK")),
    "rowlet": _line((722, "Rowlet", "GRASS / FLYING"),
                          (723, "Dartrix", "GRASS / FLYING"),
                          (724, "Decidueye", "GRASS / GHOST")),
    "litten": _line((725, "Litten", "FIRE"),
                          (726, "Torracat", "FIRE"),
                          (727, "Incineroar", "FIRE / DARK")),
    "popplio": _line((728, "Popplio", "WATER"),
                           (729, "Brionne", "WATER"),
                           (730, "Primarina", "WATER / FAIRY")),
    "grookey": _line((810, "Grookey", "GRASS"),
                           (811, "Thwackey", "GRASS"),
                           (812, "Rillaboom", "GRASS")),
    "scorbunny": _line((813, "Scorbunny", "FIRE"),
                             (814, "Raboot", "FIRE"),
                             (815, "Cinderace", "FIRE")),
    "sobble": _line((816, "Sobble", "WATER"),
                          (817, "Drizzile", "WATER"),
                          (818, "Inteleon", "WATER")),
    "sprigatito": _line((906, "Sprigatito", "GRASS"),
                              (907, "Floragato", "GRASS"),
                              (908, "Meowscarada", "GRASS / DARK")),
    "fuecoco": _line((909, "Fuecoco", "FIRE"),
                           (910, "Crocalor", "FIRE"),
                           (911, "Skeledirge", "FIRE / GHOST")),
    "quaxly": _line((912, "Quaxly", "WATER"),
                          (913, "Quaxwell", "WATER"),
                          (914, "Quaquaval", "WATER / FIGHTING")),
    "dratini": _line((147, "Dratini", "DRAGON"),
                           (148, "Dragonair", "DRAGON"),
                           (149, "Dragonite", "DRAGON / FLYING")),
    "larvitar": _line((246, "Larvitar", "ROCK / GROUND"),
                            (247, "Pupitar", "ROCK / GROUND"),
                            (248, "Tyranitar", "ROCK / DARK")),
    "bagon": _line((371, "Bagon", "DRAGON"),
                         (372, "Shelgon", "DRAGON"),
                         (373, "Salamence", "DRAGON / FLYING")),
    "beldum": _line((374, "Beldum", "STEEL / PSYCHIC"),
                          (375, "Metang", "STEEL / PSYCHIC"),
                          (376, "Metagross", "STEEL / PSYCHIC")),
    "gible": _line((443, "Gible", "DRAGON / GROUND"),
                         (444, "Gabite", "DRAGON / GROUND"),
                         (445, "Garchomp", "DRAGON / GROUND")),
    "deino": _line((633, "Deino", "DARK / DRAGON"),
                         (634, "Zweilous", "DARK / DRAGON"),
                         (635, "Hydreigon", "DARK / DRAGON")),
    "goomy": _line((704, "Goomy", "DRAGON"),
                         (705, "Sliggoo", "DRAGON"),
                         (706, "Goodra", "DRAGON")),
    "jangmo-o": _line((782, "Jangmo-o", "DRAGON"),
                            (783, "Hakamo-o", "DRAGON / FIGHTING"),
                            (784, "Kommo-o", "DRAGON / FIGHTING")),
    "dreepy": _line((885, "Dreepy", "DRAGON / GHOST"),
                          (886, "Drakloak", "DRAGON / GHOST"),
                          (887, "Dragapult", "DRAGON / GHOST")),
    "frigibax": _line((996, "Frigibax", "DRAGON / ICE"),
                            (997, "Arctibax", "DRAGON / ICE"),
                            (998, "Baxcalibur", "DRAGON / ICE")),
    "pichu": _line((172, "Pichu", "ELECTRIC"),
                         (25, "Pikachu", "ELECTRIC"),
                         (26, "Raichu", "ELECTRIC")),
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
    "trapinch": _line((328, "Trapinch", "GROUND"),
                            (329, "Vibrava", "GROUND / DRAGON"),
                            (330, "Flygon", "GROUND / DRAGON")),
    "caterpie": _line((10, "Caterpie", "BUG"),
                            (11, "Metapod", "BUG"),
                            (12, "Butterfree", "BUG / FLYING")),
    "weedle": _line((13, "Weedle", "BUG / POISON"),
                          (14, "Kakuna", "BUG / POISON"),
                          (15, "Beedrill", "BUG / POISON")),
    "pidgey": _line((16, "Pidgey", "NORMAL / FLYING"),
                          (17, "Pidgeotto", "NORMAL / FLYING"),
                          (18, "Pidgeot", "NORMAL / FLYING")),
    "geodude": _line((74, "Geodude", "ROCK / GROUND"),
                           (75, "Graveler", "ROCK / GROUND"),
                           (76, "Golem", "ROCK / GROUND")),
    "aron": _line((304, "Aron", "STEEL / ROCK"),
                        (305, "Lairon", "STEEL / ROCK"),
                        (306, "Aggron", "STEEL / ROCK")),
    "swinub": _line((220, "Swinub", "ICE / GROUND"),
                          (221, "Piloswine", "ICE / GROUND"),
                          (473, "Mamoswine", "ICE / GROUND")),
    "duskull": _line((355, "Duskull", "GHOST"),
                           (356, "Dusclops", "GHOST"),
                           (477, "Dusknoir", "GHOST")),
    "shinx": _line((403, "Shinx", "ELECTRIC"),
                         (404, "Luxio", "ELECTRIC"),
                         (405, "Luxray", "ELECTRIC")),
    "starly": _line((396, "Starly", "NORMAL / FLYING"),
                          (397, "Staravia", "NORMAL / FLYING"),
                          (398, "Staraptor", "NORMAL / FLYING")),
    "riolu": _line((447, "Riolu", "FIGHTING"),
                         (448, "Lucario", "FIGHTING / STEEL")),
    "larvesta": _line((636, "Larvesta", "BUG / FIRE"),
                            (637, "Volcarona", "BUG / FIRE")),
    "litwick": _line((607, "Litwick", "GHOST / FIRE"),
                           (608, "Lampent", "GHOST / FIRE"),
                           (609, "Chandelure", "GHOST / FIRE")),
    "roggenrola": _line((524, "Roggenrola", "ROCK"),
                              (525, "Boldore", "ROCK"),
                              (526, "Gigalith", "ROCK")),
    "tympole": _line((535, "Tympole", "WATER"),
                           (536, "Palpitoad", "WATER / GROUND"),
                           (537, "Seismitoad", "WATER / GROUND")),
    "sandile": _line((551, "Sandile", "GROUND / DARK"),
                           (552, "Krokorok", "GROUND / DARK"),
                           (553, "Krookodile", "GROUND / DARK")),
}

LEGENDS: dict[str, tuple] = {
    "articuno": (144, "Articuno", "ICE / FLYING", "legendary"),
    "zapdos": (145, "Zapdos", "ELECTRIC / FLYING", "legendary"),
    "moltres": (146, "Moltres", "FIRE / FLYING", "legendary"),
    "mewtwo": (150, "Mewtwo", "PSYCHIC", "legendary"),
    "mew": (151, "Mew", "PSYCHIC", "mythical"),
    "raikou": (243, "Raikou", "ELECTRIC", "legendary"),
    "entei": (244, "Entei", "FIRE", "legendary"),
    "suicune": (245, "Suicune", "WATER", "legendary"),
    "lugia": (249, "Lugia", "PSYCHIC / FLYING", "legendary"),
    "ho-oh": (250, "Ho-oh", "FIRE / FLYING", "legendary"),
    "celebi": (251, "Celebi", "PSYCHIC / GRASS", "mythical"),
    "regirock": (377, "Regirock", "ROCK", "legendary"),
    "regice": (378, "Regice", "ICE", "legendary"),
    "registeel": (379, "Registeel", "STEEL", "legendary"),
    "latias": (380, "Latias", "DRAGON / PSYCHIC", "legendary"),
    "latios": (381, "Latios", "DRAGON / PSYCHIC", "legendary"),
    "kyogre": (382, "Kyogre", "WATER", "legendary"),
    "groudon": (383, "Groudon", "GROUND", "legendary"),
    "rayquaza": (384, "Rayquaza", "DRAGON / FLYING", "legendary"),
    "jirachi": (385, "Jirachi", "STEEL / PSYCHIC", "mythical"),
    "deoxys": (386, "Deoxys", "PSYCHIC", "mythical"),
    "dialga": (483, "Dialga", "STEEL / DRAGON", "legendary"),
    "palkia": (484, "Palkia", "WATER / DRAGON", "legendary"),
    "giratina": (487, "Giratina", "GHOST / DRAGON", "legendary"),
    "heatran": (485, "Heatran", "FIRE / STEEL", "legendary"),
    "regigigas": (486, "Regigigas", "NORMAL", "legendary"),
    "cresselia": (488, "Cresselia", "PSYCHIC", "legendary"),
    "darkrai": (491, "Darkrai", "DARK", "mythical"),
    "shaymin": (492, "Shaymin", "GRASS", "mythical"),
    "arceus": (493, "Arceus", "NORMAL", "mythical"),
    "reshiram": (643, "Reshiram", "DRAGON / FIRE", "legendary"),
    "zekrom": (644, "Zekrom", "DRAGON / ELECTRIC", "legendary"),
    "kyurem": (646, "Kyurem", "DRAGON / ICE", "legendary"),
    "victini": (494, "Victini", "PSYCHIC / FIRE", "mythical"),
    "genesect": (649, "Genesect", "BUG / STEEL", "mythical"),
    "meloetta": (648, "Meloetta", "NORMAL / PSYCHIC", "mythical"),
    "xerneas": (716, "Xerneas", "FAIRY", "legendary"),
    "yveltal": (717, "Yveltal", "DARK / FLYING", "legendary"),
    "zygarde": (718, "Zygarde", "DRAGON / GROUND", "legendary"),
    "diancie": (719, "Diancie", "ROCK / FAIRY", "mythical"),
    "hoopa": (720, "Hoopa", "PSYCHIC / GHOST", "mythical"),
    "volcanion": (721, "Volcanion", "FIRE / WATER", "mythical"),
    "solgaleo": (791, "Solgaleo", "PSYCHIC / STEEL", "legendary"),
    "lunala": (792, "Lunala", "PSYCHIC / GHOST", "legendary"),
    "necrozma": (800, "Necrozma", "PSYCHIC", "legendary"),
    "magearna": (801, "Magearna", "STEEL / FAIRY", "mythical"),
    "marshadow": (802, "Marshadow", "FIGHTING / GHOST", "mythical"),
    "zeraora": (807, "Zeraora", "ELECTRIC", "mythical"),
    "zacian": (888, "Zacian", "FAIRY", "legendary"),
    "zamazenta": (889, "Zamazenta", "FIGHTING", "legendary"),
    "eternatus": (890, "Eternatus", "POISON / DRAGON", "legendary"),
    "calyrex": (898, "Calyrex", "PSYCHIC / GRASS", "legendary"),
    "koraidon": (1007, "Koraidon", "FIGHTING / DRAGON", "legendary"),
    "miraidon": (1008, "Miraidon", "ELECTRIC / DRAGON", "legendary"),
}

FORMS: dict[str, list[tuple]] = {
    "aggron": [(10053, "Aggron Mega", "STEEL")],
    "alakazam": [(10037, "Alakazam Mega", "PSYCHIC")],
    "baxcalibur": [(10325, "Baxcalibur Mega", "DRAGON / ICE")],
    "beedrill": [(10090, "Beedrill Mega", "BUG / POISON")],
    "blastoise": [(10036, "Blastoise Mega", "WATER"), (10197, "Blastoise Gmax", "WATER")],
    "blaziken": [(10050, "Blaziken Mega", "FIRE / FIGHTING")],
    "butterfree": [(10198, "Butterfree Gmax", "BUG / FLYING")],
    "chandelure": [(10291, "Chandelure Mega", "GHOST / FIRE")],
    "charizard": [(10034, "Charizard Mega X", "FIRE / DRAGON"), (10035, "Charizard Mega Y", "FIRE / FLYING"), (10196, "Charizard Gmax", "FIRE / FLYING")],
    "chesnaught": [(10292, "Chesnaught Mega", "GRASS / FIGHTING")],
    "cinderace": [(10210, "Cinderace Gmax", "FIRE")],
    "delphox": [(10293, "Delphox Mega", "FIRE / PSYCHIC")],
    "dragonite": [(10281, "Dragonite Mega", "DRAGON / FLYING")],
    "emboar": [(10286, "Emboar Mega", "FIRE / FIGHTING")],
    "feraligatr": [(10283, "Feraligatr Mega", "WATER / DRAGON")],
    "garchomp": [(10058, "Garchomp Mega", "DRAGON / GROUND"), (10309, "Garchomp Mega Z", "DRAGON")],
    "gengar": [(10038, "Gengar Mega", "GHOST / POISON"), (10202, "Gengar Gmax", "GHOST / POISON")],
    "greninja": [(10294, "Greninja Mega", "WATER / DARK")],
    "gyarados": [(10041, "Gyarados Mega", "WATER / DARK")],
    "inteleon": [(10211, "Inteleon Gmax", "WATER")],
    "lucario": [(10059, "Lucario Mega", "FIGHTING / STEEL"), (10310, "Lucario Mega Z", "FIGHTING / STEEL")],
    "machamp": [(10201, "Machamp Gmax", "FIGHTING")],
    "meganium": [(10282, "Meganium Mega", "GRASS / FAIRY")],
    "metagross": [(10076, "Metagross Mega", "STEEL / PSYCHIC")],
    "pidgeot": [(10073, "Pidgeot Mega", "NORMAL / FLYING")],
    "raichu": [(10304, "Raichu Mega X", "ELECTRIC"), (10305, "Raichu Mega Y", "ELECTRIC")],
    "rillaboom": [(10209, "Rillaboom Gmax", "GRASS")],
    "salamence": [(10089, "Salamence Mega", "DRAGON / FLYING")],
    "sceptile": [(10065, "Sceptile Mega", "GRASS / DRAGON")],
    "staraptor": [(10308, "Staraptor Mega", "FIGHTING / FLYING")],
    "swampert": [(10064, "Swampert Mega", "WATER / GROUND")],
    "tyranitar": [(10049, "Tyranitar Mega", "ROCK / DARK")],
    "venusaur": [(10033, "Venusaur Mega", "GRASS / POISON"), (10195, "Venusaur Gmax", "GRASS / POISON")],
}


def pick(login: str) -> str:
    """Choose a line for someone, the same way every time.

    The username is the seed, so a person always gets their own creature and
    never somebody else's. Legends are never handed out this way: they are
    asked for.
    """
    names = sorted(PRESETS)
    digest = hashlib.sha256(f"git-pokemon:{login.lower()}".encode()).digest()
    return names[int.from_bytes(digest[:4], "big") % len(names)]


def _from_file(path: str, key: str) -> dict:
    stages = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if not isinstance(stages, list) or not stages:
        raise SystemExit(f"{path}: expected a non-empty list of stages")
    for s in stages:
        missing = {"id", "name", "types"} - set(s)
        if missing:
            raise SystemExit(f"{path}: a stage is missing {sorted(missing)}")
    return {"key": key or "custom", "stages": stages,
            "label": "EVOLUTION LINE", "top": TOP_EVOLUTION}


def _legend(key: str) -> dict:
    sid, name, types, rank = LEGENDS[key]
    return {"key": key,
            "stages": [dict(DISGUISE), {"id": sid, "name": name, "types": types}],
            "label": "AWAKENING",
            "top": TOP_MYTHICAL if rank == "mythical" else TOP_LEGENDARY,
            "rank": rank}


def forms_for(stages: list[Stage]) -> list[tuple]:
    """The Mega, Primal and Gigantamax forms of a line's final stage."""
    return FORMS.get(str(stages[-1]["name"]).lower(), [])


def load(species: str, login: str, path: str | None = None,
         ascend: bool | str = False) -> dict:
    """Resolve the species arguments into a line ready to draw.

    Returns a dict with the line's key, its stages, the heading to print over
    the strip of sprites, and the contribution count its last stage sits at.
    """
    key = (species or "auto").strip().lower()
    if path:
        line = _from_file(path, key)
    elif key in LEGENDS:
        line = _legend(key)
    else:
        if key in ("", "auto", "random"):
            key = pick(login)
        if key not in PRESETS:
            raise SystemExit(
                f"unknown species {key!r}.\n"
                f"  lines:   {', '.join(sorted(PRESETS))}\n"
                f"  legends: {', '.join(sorted(LEGENDS))}")
        line = {"key": key, "stages": list(PRESETS[key]),
                "label": "EVOLUTION LINE", "top": TOP_EVOLUTION}

    if ascend:
        extra = forms_for(line["stages"])
        if not extra:
            raise SystemExit(
                f"{line['stages'][-1]['name']} has no Mega, Primal or Gigantamax form")
        wanted = str(ascend).strip().lower()
        chosen = extra[0]
        if wanted not in ("1", "true", "yes", "auto", ""):
            matches = [f for f in extra if wanted in f[1].lower()]
            if not matches:
                raise SystemExit(
                    f"no form of {line['stages'][-1]['name']} matches {wanted!r}. "
                    f"Known: {', '.join(f[1] for f in extra)}")
            chosen = matches[0]
        line["stages"].append({"id": chosen[0], "name": chosen[1], "types": chosen[2]})
        line["top"] = max(line["top"], TOP_ASCENSION)
        line["label"] = "ASCENSION"
    return line


def thresholds(stages: list[Stage], spec: str = "", top: int = TOP_EVOLUTION) -> list[int]:
    """Contributions needed to reach each stage.

    An empty spec spreads a curve over however many stages the line has, so a
    two-stage line and a four-stage line both feel earned rather than arbitrary.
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
    return [0] + [round(top * ((i + 1) / (n - 1)) ** 1.6 / 50) * 50 for i in range(n - 1)]


def stage_for(total: int, marks: list[int]) -> int:
    reached = 0
    for i, mark in enumerate(marks):
        if total >= mark:
            reached = i
    return reached
