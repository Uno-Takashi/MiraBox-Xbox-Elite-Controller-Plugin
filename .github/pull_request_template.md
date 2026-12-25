## What and why

## Checks

- [ ] `uv run pytest -q` (branch coverage at least 90 %; no test reads a real controller)
- [ ] `uv run ruff check .` and `uv run ruff format --check .`
- [ ] Pictures regenerated (`scripts/screenshots.py`) if the drawing changed; icons re-exported from `design/final` if they changed
- [ ] `CHANGELOG.md` updated for user-visible changes
- [ ] Still read-only: every operation used to read a controller is in `specs/*/contracts/controller.md` (`tests/test_read_only.py`)
- [ ] Reads only while a control is visible
- [ ] `uv run python scripts/scan_public.py --commits origin/main..HEAD --allow-git-identity` finds nothing personal
- [ ] The Spec Kit documents (`specs/`) still match the code
