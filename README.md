# git-pokemon

**A creature that evolves with your GitHub contributions.**

[![ci](https://github.com/dachanh/git-pokemon/actions/workflows/ci.yml/badge.svg)](https://github.com/dachanh/git-pokemon/actions/workflows/ci.yml)
[![license](https://img.shields.io/github/license/dachanh/git-pokemon?style=flat-square)](LICENSE)
![python](https://img.shields.io/badge/python-3.10%2B-blue?style=flat-square)
![dependencies](https://img.shields.io/badge/dependencies-none-brightgreen?style=flat-square)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/dachanh/dachanh/main/assets/pokemon-dark.svg">
    <img src="https://raw.githubusercontent.com/dachanh/dachanh/main/assets/pokemon-light.svg" width="760" alt="A creature two stages into its evolution line, drawn by this action" />
  </picture>
</p>

A GitHub Action that reads your contribution calendar, works out how far along an
evolution line you have come, and draws it as an SVG for your profile README. It
runs on a schedule, so the picture moves as you do.

No API key. No account anywhere. No server of mine between you and your profile —
the action runs in *your* repository and writes into it.

---

## Quick start

Put this in `.github/workflows/git-pokemon.yml` of your profile repository — the one
named after you:

```yaml
name: git-pokemon

on:
  schedule: [{ cron: "17 4 * * *" }]
  workflow_dispatch:

jobs:
  draw:
    runs-on: ubuntu-latest
    permissions: { contents: write }
    steps:
      - uses: actions/checkout@v4
      - uses: dachanh/git-pokemon@v1
        with:
          out: assets
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add assets
          git diff --staged --quiet || { git commit -m "git-pokemon"; git push; }
```

Then put it in your `README.md`:

```markdown
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/pokemon-dark.svg">
  <img src="assets/pokemon-paper.svg" width="100%" alt="my git-pokemon">
</picture>
```

Run it once by hand from the **Actions** tab. If the commit step fails, turn on
*Settings → Actions → General → Workflow permissions → Read and write*.

## How it decides

**Your contributions pick the stage.** The action reads the rolling year that GitHub
already shows on your profile, and compares the total against the thresholds for your
line. A three-stage line defaults to `0 / 1300 / 4000`; a four-stage line to
`0 / 650 / 1950 / 4000`. Set your own with `thresholds: "0 500 2000"`.

**Your username picks the creature.** With `species: auto` the line is derived from a
hash of your login, so you always get the same one and it is probably not your
neighbour's. Name a line instead if you have a favourite.

**It evolves on camera.** The plate is not a still: it cross-fades through every form
you have already earned, with a flash between each, and holds on the one you are now.
A creature at stage one has nothing to show yet, so it stands still. Pass
`animate: "false"` if you would rather it always did.

**Shiny is rare, deterministic and permanent.** Every ten contributions buys one roll
at 1/8192, exactly as the games do it, seeded from your username. The answer cannot
change between runs, so a shiny can be found but never refreshed away. At 3,700
contributions the odds of having found one are about 4.4%.

## Inputs

| input | default | what it does |
| :-- | :-- | :-- |
| `user` | the repository owner | whose calendar to read |
| `species` | `auto` | a built-in line, or `auto` to derive one from the username |
| `species-file` | — | JSON file of your own stages, instead of a built-in line |
| `ascend` | — | append a Mega, Primal or Gigantamax form; `true`, or a word like `"mega y"` |
| `animate` | `true` | animate the evolution; `false` draws a still plate |
| `thresholds` | — | contributions per stage, e.g. `"0 1500 4000"` |
| `theme` | `auto` | `auto` writes a light file and a dark one; or `paper`, `dark`, `moss`, `slate` |
| `out` | `dist` | directory to write into |
| `name` | `pokemon` | base filename, before the theme suffix |
| `odds` | `8192` | shiny odds, one in N per roll |
| `roll-every` | `10` | contributions per shiny roll |
| `seed` | the username | shiny seed |
| `sprite-template` | PokeAPI mirror | URL template with `{id}` and `{shiny}` |
| `python-version` | `3.12` | Python to run on |

## Outputs

`species`, `form`, `stage`, `stages`, `shiny`, `contributions`, `label` — so you can do
things like `echo "Today you are a ${{ steps.draw.outputs.form }}."`

## What you can be

**59 evolution lines** — every starter from all nine generations, the
pseudo-legendaries, and the classics:

```
  abra · aron · bagon · beldum · bulbasaur · caterpie · charmander
  chespin · chikorita · chimchar · cyndaquil · deino · dratini · dreepy
  duskull · fennekin · frigibax · froakie · fuecoco · gastly · geodude
  gible · goomy · grookey · jangmo-o · larvesta · larvitar · litten
  litwick · machop · magikarp · magnemite · mudkip · oshawott · pichu
  pidgey · piplup · popplio · quaxly · riolu · roggenrola · rowlet
  sandile · scorbunny · shinx · snivy · sobble · sprigatito · squirtle
  starly · swinub · tepig · torchic · totodile · trapinch · treecko
  turtwig · tympole · weedle
```

**54 legends and mythicals.** These do not evolve, so they do not get a
line — they get an *awakening*. Ask for one and you are a **Ditto** until you have
earned it: 6,000 contributions for a legendary, 9,000 for a mythical.

```yaml
with:
  species: rayquaza     # or mewtwo, mew, arceus, lugia, giratina, zacian, ...
```

**33 lines have a form beyond their final stage** — Mega, Primal and
Gigantamax. `ascend` bolts one on as a fourth stage, and pushes the top out to
6,000:

```yaml
with:
  species: charmander
  ascend: "mega y"      # or just true, to take the first form going
```

The tables are generated from PokeAPI by
[`tools/refresh_species.py`](tools/refresh_species.py), so dex numbers and typings are
not anybody's recollection. Adding a line is one name in that file's `LINES` list.

## Creatures of your own

A line is data, not code:

```json
[
  { "id": "seedling", "name": "Seedling", "types": "PLANT" },
  { "id": "sapling",  "name": "Sapling",  "types": "PLANT / WOOD" },
  { "id": "elder",    "name": "Elder",    "types": "WOOD" }
]
```

```yaml
- uses: dachanh/git-pokemon@v1
  with:
    species-file: .github/my-creature.json
    sprite-template: https://raw.githubusercontent.com/me/me/main/sprites/{id}.png
```

The `id` is substituted into the template, so it can be a number or a word.

## Running it locally

```bash
git clone https://github.com/dachanh/git-pokemon
cd git-pokemon
python3 src/gitpokemon/cli.py --user YOUR_LOGIN --out dist
```

Stdlib only — nothing to install. Tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Where the data comes from

The calendar is read from `github.com/users/<login>/contributions`, the fragment GitHub
already serves to any visitor. That means no token, no rate limit worth worrying about,
and no third party — but also that it shows **public** contributions only. To include
private ones, turn on *Settings → Profile → Contributions → Include private
contributions on my profile*; the count on your profile page is the count here.

Sprites have to be embedded as base64 rather than linked, because GitHub proxies every
image in a README and blocks whatever that image tries to fetch. A linked sprite renders
as an empty box.

## A note on the name

The repository is `git-pokemon`; the action calls itself **Contribution Companion**.
That is the name a GitHub Marketplace listing would carry, and it deliberately does not
borrow a trademark it has no claim to. `uses:` takes the repository path either way:

```yaml
- uses: dachanh/git-pokemon@v1
```

## Notice

**This repository contains no Pokémon artwork.** Sprites are fetched at run time from the
community [PokeAPI/sprites](https://github.com/PokeAPI/sprites) mirror and embedded in the
file written into *your* repository. Pokémon and all related names and artwork are
trademarks of Nintendo, Creatures Inc. and GAME FREAK Inc.; this is an unofficial fan
project, not affiliated with or endorsed by any of them. See [NOTICE.md](NOTICE.md), and
use `species-file` if you would rather not reproduce their work at all.

## Thanks

The idea of growing something out of a commit history is not mine: it comes from
[git-bonsai](https://github.com/egorthinks/git-bonsai), which grows a procedural pixel
bonsai from the same raw material. Go and look at it.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New evolution lines, new themes and better
drawing are all welcome.

MIT licensed.
