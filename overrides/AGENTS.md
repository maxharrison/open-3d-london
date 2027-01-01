# Modeller instructions

If you help someone from outside to model a place, follow [CONTRIBUTING.md](../CONTRIBUTING.md) instead of this file.

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Fix a street or building with an override first. Model it by hand only when tags and shapes cannot describe it.
- If the same problem appears in many places, add it to the [Generator](../generator/README.md) list.
- Leave your own proposals at `reviewed: false`. Only the maintainer approves them.
- Models need no approval and have no `reviewed`. Keep a model on its own branch until it matches its photos, builds and passes [check.py](docs/MODELS.md#check-places-of-a-finished-map). Then show its pictures to the maintainer, who merges it.
- Hand-made models follow [MODELS.md](docs/MODELS.md).
- To give ordinary houses their real fronts from street photos, follow [FRONTS.md](docs/FRONTS.md). Its tools are in `tools/fronts/`, with a brief for each kind of agent.

## Check a change

1. Run `uv run --locked generator/src/overrides.py --check`.
2. Preview the pending changes with `MAP_PREVIEW=places/<area> ./scripts/build.sh`. Leave `MAP_PREVIEW` out for models. Look at a model with [preview.py](docs/MODELS.md#look-at-a-model-while-you-work-on-it) while you work on it.
3. For a landmark that only adds a model, `check.py` with a view and a route to each side is enough. Stations, tunnels and all that cuts the ground also need a test of every place that a person can reach.
4. Open `out/map.html`, look at the affected area, then rebuild without `MAP_PREVIEW`.
