# Contributing

Issues are open to everyone: questions, mistakes, wrong forms in a language, ideas. Pull requests are open to
collaborators only, so put a suggested change into an issue.

## For collaborators

- Branches are named `type/what`, for example `fix/dates`. Update a branch by rebasing it onto `master`.
- Commit and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org): `fix: a short
  summary`. Pull requests are squashed into one commit.
- Comments only where the code cannot say it: a workaround, an outside constraint, a measured number.
- Code about one language belongs in `languages/<code>/`, never in the program.

## Release a model

A release is made from `master` and carries one model for each language, in 8 bits, named
`normox-<language>.safetensors`. Its tag appears together with them, and CI uploads each model to its language's folder
of `tarpetos/normox` on Hugging Face if it still reads the test sentences:

```bash
uv run --no-sync normalizer shrink runs/<name>/normox.safetensors normox-uk.safetensors --bits 8
gh release create v0.1.0 normox-uk.safetensors --target master --title "Normox 0.1.0" --generate-notes
```

## Checks

The same as in CI:

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync pytest
```
