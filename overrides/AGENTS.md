# Modeller instructions

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Fix a street or building with an override first. Model it by hand only when tags and shapes cannot describe it.
- If the same problem appears in many places, add it to the [Generator](../generator/README.md) list.
- Leave your own proposals at `reviewed: false`. Only the user approves them.
- Models need no approval and have no `reviewed`. Keep a model on its own branch until it matches its photos, builds and has passed Engine's test. Then send its pictures to the coordinator, who merges it.
- Hand-made models follow [MODELS.md](MODELS.md).

## Check a change

1. Run `uv run --locked generator/src/overrides.py --check`.
2. Preview the pending changes with `MAP_PREVIEW=<folder> ./scripts/build.sh`, using the override folder's name. Leave `MAP_PREVIEW` out for models. Look at a model with [preview.py](MODELS.md#look-at-a-model-while-you-work-on-it) while you work on it.
3. Open `out/map.html`, look at the affected area, then rebuild without `MAP_PREVIEW`.
