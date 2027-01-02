# Real fronts of ordinary houses

How to give the houses of a street their real fronts, from street photos to the map. An agent that knows nothing of the trials can start here. Lamb's Conduit Street was the first street, in January 2027.

The maintainer chose a mix, first for Soho. Houses with a shop sign and houses on a corner are modelled by hand, by an agent that writes a script for each. Plain houses are read by an agent. Where their windows stand in even rows, they become a few numbers and need no model. A program builds the others. All models of a square of 96 m go into one file, see [PIECES.md](../../generator/PIECES.md#packs). The first block in Soho is `places/soho-frith`. Sonnet 5.6 at low effort does both. Use a stronger model, such as Opus 5.6, for curved and rich fronts, for several houses in one outline, and for a house that is still wrong after one correction. Ask the maintainer before each new area.

## What you need

- A finished build of the area, with `data/raw/`, in your own worktree. A build allows 12 materials in a model.
- A Mapillary token in `data/mapillary-token`. Git ignores it. Only the programs read it. Never print it, and never give it to another agent.
- Google Chrome, for the pictures of the modellers.

Use no other street photos than those of Mapillary and Wikimedia Commons. Never use Google, Apple or Bing, not even to look something up.

## From photo to map

The commands run in the root of the repository, in `nix develop`. `soho-frith` is the name of a block. Everything that they write goes to `data/fronts/soho-frith/`, which Git ignores.

1. Prepare the block. This lists the houses, fetches the photos, puts them in their true place, and lays each front flat with a ruler. It takes 5 to 30 minutes and no agent.

   ```sh
   uv run --locked overrides/tools/fronts/prepare.py soho-frith --block overrides/tools/fronts/blocks/soho-frith.json \
     --streets "Old Compton Street" "Frith Street" "Greek Street" "Dean Street" "Bateman Street"
   ```

   The block is a polygon in British National Grid, along the middle of the streets round it. `--list` stops before it fetches anything. The result is `houses.json`, `facts.md`, `pictures/` and a table. Each house is `by hand` or `by program`, and each front is sure, doubtful or without a photo.

2. Look at all pictures once. Most doubtful fronts are right, and only no second photo confirms them. Leave out what shows nothing. `by hand` goes by the names in OSM, and OSM does not know every shop. So give a house with a board to the modellers, even if the table says `by program`.

3. Let an agent read the plain houses. Give it [READ.md](../tools/fronts/READ.md), the folder of the block, the keys of about 20 fronts, and the path `lists/<name>.json` for its answer. It runs this check and corrects its list once:

   ```sh
   uv run --locked overrides/tools/fronts/check_list.py soho-frith data/fronts/soho-frith/lists/plain.json
   ```

4. Let agents model the other houses, six to ten in a session. This makes a folder with all they need, and the brief [MODEL.md](../tools/fronts/MODEL.md) is in it:

   ```sh
   uv run --locked overrides/tools/fronts/hand.py soho-frith one 05 09 18 23 --most 1500
   ```

   `--most` is the most triangles for a house. Copy `common.py` of an earlier session and one of its houses into the folder, and say so in the task. Read nothing else with the agent: the start of a session costs about $0.50.

   `./look.sh 05` in that folder checks a house and shows it beside its photos and in the map.

5. Build the plain houses, and collect the others, into a place of the map. It says for each plain house whether it is a row or a model, and why. `boards.json` in the folder of the block corrects names:

   ```sh
   uv run --locked overrides/tools/fronts/build.py soho-frith --place soho-frith
   ```

6. Compare each house with its photo. This needs no agent, and a tenth of a second for a house:

   ```sh
   uv run --locked overrides/tools/fronts/compare.py soho-frith
   ```

   Look at `compare.jpg`, which starts with the worst. Send a house below 50 back once, with its two pictures, unless a tree hides it. In a test the score put 7 in 10 wrong houses below 50, and 1 in 20 right ones. So look over the rest of the sheet too.

7. Put the houses into a finished map. Run this in the folder above its `out/`. It takes seconds, needs no build, and the same houses give the same files:

   ```sh
   uv run --project <repo> --locked <repo>/generator/src/packs.py
   uv run --project <repo> --locked <repo>/generator/src/shops.py data/raw/london.osm.pbf --all
   ```

   The second line takes the names of OSM away where a model has its own. To take a house back to what it was, begin from a map without it. Then walk along each street with [check.py](MODELS.md#check-places-of-a-finished-map). Show the maintainer a sheet with photo, live map and new map from the same place.

## What is in the files

| File | Contents |
| --- | --- |
| `houses.json` | For each house the plan and number from OSM, the names there, its fronts from the longest to the shortest, the level of the pavement, heights, roofs and chimneys from the survey, and the doubts about its photos |
| `lists/*.json` | What agents read, in the form of READ.md |
| `hand/*/` | One folder for each modelling session |
| `models/` | A copy of each finished house, for the comparison |
| `overrides/places/<place>/houses.json` | What goes into the map: for each house its plan, its level, its photos with their authors, its model, and under `front` its height, colours, floors and windows. It holds plans from OSM and is ODbL. |
| `overrides/places/<place>/models/` | The GLB files, the scripts of the modellers with the helpers of their session, and `fronts.json` with the lists. It is CC BY-SA 4.0. The scripts also need `<key>.json` of their session. |

`houses.json` names the photos and their authors. Never commit a photo or a flat picture. Once such a house is live, the page needs the Mapillary logo with a link.

## How well it works

| | Read and built | Modelled by hand |
| --- | --- | --- |
| Agent, for a house | $0.10 with 8 houses in a session, about $0.05 with 20 | $0.21 with 6 to 10 houses in a session, and $0.41 with two. 1,500 or 3,000 triangles cost the same. |
| Time of the agent | 6 seconds | 2 to 3 minutes |
| Size | A row: nothing but its numbers. A model: 1,000 to 5,000 triangles. | In a pack 12 KB and 0.08 MB on the graphics chip with 1,500 triangles, and 20 KB and 0.15 MB with 3,000 |
| Windows are off by | 3 to 10 cm | 10 to 30 cm, mostly in height |

- Opus 5.6 at low effort cost about 3.5 times as much for reading. It had 1 of 19 fronts to correct, and Sonnet had 10. The form and the check now ask for most of what Sonnet missed.
- More effort cost more and hardly changed a result.
- Nearly all of the cost of a small session is its start, so give one agent many houses.
- The place of a photo was 0.25 m off on average where the program was sure, and 1.2 m at most, on two streets. In the two Soho blocks no sure front is off by more than about 1 m, going by a look at the pictures.

## What went wrong, and how to avoid it

- Photos one house off. A house is about as wide as its neighbour, so a wrong picture looks right. Six pictures in the first trial showed the neighbour. Opus noticed it from the names. Both briefs now ask first if it is the right house.
- OSM and the survey lie apart, by up to 2 m, in another direction in each street. The program measures it. Photos are laid flat on the walls of the survey, and the models stand on the plan of OSM, so they fit the map.
- Wrong heights. The ruler of a picture can be a fifth wrong. The height of a house comes from the survey and its width from OSM.
- Missing floors behind trees. `check_list.py` compares the floors with the survey. It found both fronts where Sonnet had left one out, and no other in that list.
- Missing doors. Sonnet left out or misplaced the shop door in 4 of 19 fronts, and drew the window across it. The form asks for each door with its kind, and the check looks for it.
- Dark shop windows. A flat dark pane looks worse than the fronts that the map invents. A shop needs `clear` glass with a light room, shelves and goods behind it.
- Lost details. What the form does not name, nobody writes down: blind arches, cornices, keystones, dark glazing bars.
- Old names. On Lamb's Conduit Street, 5 of the 28 names of OSM that one could read had changed. The board counts.
- Photos from too close. When the photographer walked along a wall, that side of the street has no usable photo. In the Soho block that is 8 houses of 47.
- Trees. Another pass from another month or side often shows the front. The program takes the photo with the fewest leaves from all passes.
- Passages. A mapped way through a house has to stay open. Write `"passage": [from, to]` in metres into the front in `houses.json`, and leave the door there away.
- Two outlines for one house. 39 in the Frith Street block lies inside the outline of 38, and both are one building. Model the outer one, and leave the other out.
- Several houses in one outline, such as 12 and 13 there. The program gives them one wall of one colour. Model them by hand, or split the outline in OSM.
- Logos. Modellers drew plain rings and squares for them, and slogans. Look through the scripts for text before you put the houses into the map.
- The survey reads a low wing for the front, as at 06 and 10. Compare with the photo.
- A ground floor whose windows do not stand under those above. A row has one spacing for all floors, and leaves a window out where a door is in its way.
- Brick came out too dark and too red, and paint did not. `packs.py` corrects all brick in one place, `GAIN`, `FALL`, `GREY` and `ORANGE`. So keep the colours of brick as the guides ask, and do not correct them in a model as well.
- Blank backs. Modellers only draw the fronts in the photos. `packs.py` puts plain windows on the other walls, at the height of the floors, but not on walls shared with a neighbour, on corners beside a front, or where the model has something. Each has 6 triangles. So leave the backs plain.
- Ground that the survey has too low, as at Meard Street. `prepare.py` takes the level from the map where the two differ by more than 0.4 m.
- A mapped way through a house that the modeller puts in another place. `build.py` cuts it where the map has it, so leave the opening out of the model.
- Tilted photos. At 134 the modeller copied the tilt, and the cornice and the top windows went up like stairs. Give all windows of a floor one height.
- Signs across the pavement. The letters were the wrong way round from one side. Write them on both sides, and look from both.
- A front behind a van. The modeller left 15 m of blank wall. Draw what shows between the piers, and say what is a guess.
- A row of small shops whose photos all show the next one, as in St Anne's Court. The boards give it away. Move the pictures by one house in `houses.json`.
- Names that a modeller reads from a blurred sign. Two were guesses. Leave such a board blank.
- A front that is missed. `prepare.py` finds one wall for each house and street, and goes on only over walls in nearly the same direction. At 52 in `soho-3` it found 3 m of a front of 44 m, and at the Sondheim Theatre nothing of the 50 m on Wardour Street. At the Café Royal it missed the 72 m on Regent Street. So compare the outline of a large house with its fronts before you start.
- A way through a house that was blocked. At 62 in `soho-2` the program took the wrong direction and put a wall across Chapone Place. `cut.py` now gives a wall only to the edges where the house stands behind. Look through each passage from both ends, and walk through it.
- An overhang, as at 23 in `soho-3`. `build.py` opens the space below it, so draw the shop front at its back.
- A narrow street hides its fronts from a camera that stands 50 m away. Cut the picture off closer to the front.
- Corners, bay windows and curved fronts come out flat from the program. That is why corners are modelled by hand.
