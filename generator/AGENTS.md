# Generator instructions

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Write rules that work anywhere. Never special-case a street, building or OSM ID. Send one-off fixes to [Modeller](../overrides/README.md).
- Use OSM for what exists and where. Use LiDAR for heights.
- When a tag is missing, estimate from nearby data and describe it under [what the map estimates](README.md#what-the-map-estimates).
- When the data is wrong, leave the generator alone and propose an override.
- Keep rebuilds of the same download identical.

## Check a change

1. Run `./scripts/build.sh`. Try a change on a [small test area](README.md#changing-the-area) first. Use `AREA=central` when the change affects something the City lacks, such as parks or long viaducts.
2. Run `uv run --locked generator/src/check.py` before and after. It exits with 1 whenever it finds a problem, and some already exist, so compare the counts.
3. Run `uv run --locked generator/src/shots.py before` before the change and with `after` once it is made, and look at the pictures that changed.
4. Open `out/map.html` and look at the places that changed, plus at least one that should not have.
