# Modeller instructions

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Fix a street or building with an override first. Model it by hand only when tags and shapes cannot describe it.
- If the same problem appears in many places, add it to the [Generator](../generator/README.md) list.
- Leave your own proposals at `reviewed: false`. Only the user approves them.
- Hand-made models have no format yet. Agree one with the user before making the first.

## Check a change

1. Run `uv run --locked generator/src/overrides.py --check`.
2. Preview the pending changes with `MAP_PREVIEW=<folder> ./scripts/build.sh`, using the override folder's name.
3. Open `out/map.html`, look at the affected area, then rebuild without `MAP_PREVIEW`.
