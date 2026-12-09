# Contributing

Thanks for looking. The project is small on purpose: standard library only, one package,
one composite action.

## Getting set up

```bash
git clone https://github.com/dachanh/git-pokemon
cd git-pokemon
PYTHONPATH=src python3 -m unittest discover -s tests -v
python3 src/gitpokemon/cli.py --user YOUR_LOGIN --out dist
```

There is nothing to install and no build step.

## The shape of it

| file | what lives there |
| :-- | :-- |
| `src/gitpokemon/calendar.py` | reading GitHub's public contribution fragment |
| `src/gitpokemon/species.py` | evolution lines and the threshold curve |
| `src/gitpokemon/shiny.py` | the deterministic shiny roll |
| `src/gitpokemon/sprites.py` | fetching a sprite and embedding it |
| `src/gitpokemon/render.py` | drawing the plate |
| `src/gitpokemon/cli.py` | argument parsing, wiring, action outputs |
| `action.yml` | the composite action |

## House rules

- **No runtime dependencies.** The action should keep working on a bare runner years
  from now. Test-only helpers are fine; a package the action imports is not.
- **No artwork in this repository.** Sprites are fetched at run time, never committed.
  See [NOTICE.md](NOTICE.md) — this is the one rule that is not negotiable.
- **Determinism.** The same login and the same contribution count must always produce
  the same picture. Nothing may depend on the clock or on random state.
- **Tests must not reach the network.** `calendar.parse` and `render.plate` take data
  and return data for exactly this reason; add a fixture rather than a live call.
- Keep inputs out of shell interpolation in `action.yml`: pass them as environment
  variables, as the existing step does.

## Adding an evolution line

Three lines of data in `species.py`:

```python
"gible": _line((443, "Gible", "DRAGON / GROUND"),
               (444, "Gabite", "DRAGON / GROUND"),
               (445, "Garchomp", "DRAGON / GROUND")),
```

The key must be the lowercase name of the first stage — a test enforces it. Check the
typing against the current generation, and check every sprite id resolves:

```bash
python3 src/gitpokemon/cli.py --user YOUR_LOGIN --species gible --out /tmp/check
```

## Adding a theme

A palette in `render.THEMES` needs every key the others have; a test enforces that too.
Check it in both GitHub themes — a theme that is invisible on one of them is a bug.

## Pull requests

Say what you changed and why, run the tests, and include a rendered example if you
touched the drawing. Small and focused beats large and sweeping.
