# Contributing

Issues are open to everyone: questions, mistakes, wrong readings in a language, ideas. Pull requests are open to
collaborators only, so put a suggested change into an issue.

## For collaborators

- Branches are named `type/what`, for example `fix/dates`. Update a branch by rebasing it onto `master`.
- Commit and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org): `fix: a short
  summary`. Pull requests are squashed into one commit.
- Comments only where the code cannot say it: a workaround, an outside constraint, a measured number.
- Code about one language belongs in `src/mimvox_normalizer/languages/<code>/`, never in the program: data in
  `additions.json`, and what data cannot hold in `rules.py`, as a subclass of `Rules`.

## Release a model

A release is made from `master` and carries one model for each language, in 8 bits, named
`normox-<language>.safetensors`. Its tag appears together with them, and CI uploads each model to its language's folder
of `tarpetos/normox` on Hugging Face if it still reads the test sentences. The release
also starts the workflow that puts the new models into the demo.

Start the workflow **Release** with the new number. It writes the number into `pyproject.toml` and `uv.lock` on `master`
and makes a draft of the release with the models of the latest one. Put the new models into the draft, write the notes
and publish it. The models of all languages stay in it, the unchanged ones too, because the demo takes only those of the
latest release. A language with `"needs_model": false` has none.

```bash
gh workflow run release.yml -f version=0.2.0
uv run --no-sync normalizer shrink runs/<name>/normox.safetensors normox-uk.safetensors --bits 8
gh release upload v0.2.0 normox-uk.safetensors --clobber
gh release edit v0.2.0 --notes-file notes.md --draft=false
```

## Checks

The same as in CI:

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync pytest
```
