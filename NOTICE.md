# Notice

This project contains **no Pokémon artwork**. Not one sprite is committed to this
repository, and none is published with it.

What the action does is fetch a sprite at run time from the community
[PokeAPI/sprites](https://github.com/PokeAPI/sprites) mirror and embed it in the SVG it
writes into *your* repository. The resulting image is yours, and so is the decision to
publish it.

Pokémon and all related names and artwork are trademarks of Nintendo, Creatures Inc.
and GAME FREAK Inc. This project is an unofficial fan work, not affiliated with or
endorsed by any of them.

If you would rather not reproduce their artwork at all, the species line is data, not
code. Point `species` at a custom line whose sprites you drew yourself:

```yaml
species: custom
species-file: .github/my-creature.json
```

See `examples/custom-species.json`. Nothing else has to change.
