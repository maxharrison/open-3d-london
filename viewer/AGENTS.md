# Engine instructions

Read @README.md first for how this folder works.

Open and finished work is in [PROGRESS.md](PROGRESS.md).

## Instructions

- Draw what the tiles contain. Fix wrong shapes in [Generator](../generator/README.md), not here.
- The page must work offline from a `file://` URL, with no server. `build.py` bundles the modules into one script for this reason.
- Keep the building shader within 16 texture units. Above that, walls do not draw.
- Wrap hex colours in `linear(...)`.

## Check a change

1. Run `./scripts/viewer.sh`. It rebuilds the page in seconds and reuses the existing tiles.
2. Open `out/map.html` and check that the browser console has no errors.
3. For driving changes, drive on a road, over a kerb, into a wall and across Holborn Viaduct. Try the keyboard and a controller. Say so if you had no real controller.
4. For graphics or speed changes, compare frame times before and after, in the whole-city view and while driving.
