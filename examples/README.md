# Examples

| file | what it is |
| :-- | :-- |
| `workflow.yml` | the whole thing, ready to drop into a profile repository |
| `custom-species.json` | a line of your own, so no Pokémon artwork is fetched at all |

Using your own creatures:

```yaml
- uses: dachanh/git-pokemon@v1
  with:
    species-file: .github/my-creature.json
    sprite-template: https://raw.githubusercontent.com/me/me/main/sprites/{id}.png
```

Each stage needs `id`, `name` and `types`. The `id` is substituted into the sprite
URL template, so it can be a number or a word — whatever names your own files.
