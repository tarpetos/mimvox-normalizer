# Contributing

Issues are open to everyone: questions, mistakes, wrong forms in a language, ideas. Pull requests are open to
collaborators only, so put a suggested change into an issue.

## For collaborators

- Branches are named `type/what`, for example `fix/dates`. Update a branch by rebasing it onto `master`.
- Commit and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org): `fix: a short
  summary`. Pull requests are squashed into one commit.
- Comments only where the code cannot say it: a workaround, an outside constraint, a measured number.
- Code about one language belongs in `languages/<code>/`, never in the program.

Checks, the same as in CI:

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync pytest
```
