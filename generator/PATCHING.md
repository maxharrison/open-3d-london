# Put places into the live map

A full build of London takes hours and changes every file, so visitors have to load everything again. A patch changes only the files round a place. It takes 3 to 8 minutes for each place.

A patch is right for models, for corrections of buildings and areas in `overrides/places/`, and for openings in the ground. A change of streets, of a bridge deck or of the format needs a build of the piece, see [LONDON.md](LONDON.md).

## What you need

- A worktree of its own, with `data/raw` and `data/materials` linked from an older one. Never work in the folder of somebody else, and never in the main checkout.
- The live map: a folder with `tiles/` and `built.json`. The coordinator has it. Check that it is the live one: download three files that changed last, such as `models.js`, from `https://open-3d-london.maxharrison.me/<version>/tiles/`, and compare them.
- `data/raw/london.osm.pbf` from the same day as the live map. Another extract moves buildings, and then nothing fits.
- The branch with the places, merged into a branch from `origin/main`. Every place has to be committed.

`built.json` names the commit of the code that built each piece, and the commit of each place that came later. The branch `live-map-code` keeps the code. Do not delete it, or no patch is possible.

## The steps

Run all of it in `nix develop`, from the root of the worktree. `MAP` is the folder of the live map.

1. Patch the places. Put them in any order, but those that touch each other one after the other.

   ```sh
   PYTHON_CPU_COUNT=4 nice ./scripts/patch.sh MAP data/new/places palace-theatre foyles
   ```

   Each place gets a folder and a log. After a stop, run the same line again, and it goes on with the first place that is not done. On a Mac, put `caffeinate -ims` in front of a long run.

2. Finish the map. This writes the houses in packs and as rows, which a patch can lose, the tracks, the search and the names of the shops again, compares the map with the live one and collects the files to upload.

   ```sh
   ./scripts/release.sh data/new/places/02-foyles MAP data/new/release
   ```

   `data/new/release/out` is the whole map and `data/new/release/changed` has the files that differ, their list and `built.json`.

3. Where a place has `opens`, walk down. All large floors have to be in the list, and no hole.

   ```sh
   cd data/new/release && uv run --project ../../.. --locked ../../../generator/src/walk.py goodge-street-tube
   ```

4. Look at it in the page, beside the live map. `places.json` is a list of views and walks, and `overrides/tools/check.py` says how to write it.

   ```sh
   ./scripts/page.sh data/new/release/out/tiles data/new/page origin/main
   ./scripts/page.sh MAP/tiles data/new/page-live origin/main
   uv run --locked overrides/tools/check.py data/new/page/out places.json --live data/new/page-live/out
   ```

   Look at `sheet.jpg` yourself. A program does not see that a board is blank or that a wall has the wrong colour.

5. Report the folder `changed`, the branch, the date of the OSM extract, what the checks say and every fault that you know. Say what you did not check. Do not push or deploy.

## What goes wrong, and how you notice it

| What you see | The cause | What to do |
| --- | --- | --- |
| `release.py`: a building shows again in a model | The patch cut that building, and the new row lost its mark as hidden. | A fault of `patch.py`. Correct `gone` in `main`, and patch again. |
| `release.py`: a model has no file | Several things share one file, such as lamps, or the file went to another piece. | A fault of `patch.py`. Look at the rows in `data/patch/after/out/tiles/patch/piece.json`. |
| `release.py`: a file or a model is gone | The patch began from an older map. | Begin again from the live one. |
| A patch stops: "The code does not give the ground of the map" | The small block and the map cut the same ground into other triangles. The cause is often a neighbour that came later, or a building site. | Compare the two builds in `data/patch` with the map, kind by kind. Small leftovers are fine, a gap is not. Change the rule in `patch.py`, then run it with `--again`, which uses the same builds. |
| A patch stops: "The build failed" | Most often the check of a model, such as its depth below the ground or a wrong hash. | Read the end of `data/patch/after/build.log`. The cure is in the place, not in the generator. |
| `walk.py`: somebody gets down by less than 1 m, with large floors at no height | The ground covers the top of the stair, or an ordinary building fills the hall. | Put the whole stair into `opens`, and the hall into `rooms`. |
| A walk of `check.py` begins "at another height" | The start of the walk lies under or on something new. | Most often the list is old. Move the start. |
| A view in `check.py` is empty or grey | The picture came before the tiles. | Take it again with `--pages 1`. |
| A view is slower than the live map | Other work on the computer | Measure again. Believe it only the second time. |
| The names of shops do not show | The page is older than the names. | Build the page from a commit that has them. |
| A name on a wrong house, or an old name | OSM | The ID is in the row. Names change only with a new extract. |
| A car cuts the wall of a tunnel, or sky shows at a mouth | A station ends its tunnel in a curve, or square to a track that leaves at an angle. | `rails[n].ends` in the `station.py` of the place, see `LAP` in `overrides/tools/tube_link.py` |

Believe a check only after it has found a fault. When you change one, run it on a map with a known fault first.

## A fix of the generator in a patch

A patch builds the block twice with the old code, so a new rule of the generator never comes in by itself. That is wanted: a rule changes the whole map, and a patch must not do that in one corner only. Where a place needs a fix at once:

1. Commit the fix on your branch, and the same change on a branch from `live-map-code`.
2. Patch that place with `uv run --locked generator/src/patch.py PLACE MAP NEW --ground --fix COMMIT`. The block with the place then has the fix, and the one without does not.
3. Write into [PROGRESS.md](PROGRESS.md) that the rest of the map still waits for it.

When the next full build is done, all of this comes in, and `built.json` begins anew.
