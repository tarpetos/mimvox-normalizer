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

A release is made from `master` and carries the model. Its tag appears together with it, and CI uploads the model to
`tarpetos/normox` on Hugging Face if it still reads the test sentences:

```bash
gh release create v0.1.0 runs/<name>/normox.safetensors --target master --title "Normox 0.1.0" --generate-notes
```

## Checks

The same as in CI:

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync pytest
```
