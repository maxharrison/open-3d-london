# Real fronts of ordinary houses

How to give the houses of a street their real fronts, from street photos to the map. An agent that knows nothing of the trials can start here. Lamb's Conduit Street was the first street, in January 2027.

The maintainer chose a mix, first for Soho. Houses with a shop sign and houses on a corner are modelled by hand, by an agent that writes a script for each. Plain houses are read by an agent and built by a program. Sonnet 5.6 at low effort does both. Ask the maintainer before each new area, and agree on the money first.

## What you need

- A finished build of the area, with `data/raw/`, in your own worktree. A build allows 12 materials in a model.
- A Mapillary token in `data/mapillary-token`. Git ignores it. Only the programs read it. Never print it, and never give it to another agent.
- Google Chrome, for the pictures of the modellers.

Use no other street photos than those of Mapillary and Wikimedia Commons. Never use Google, Apple or Bing, not even to look something up.

## From photo to map

The commands run in the root of the repository, in `nix develop`. `soho-frith` is the name of a block. Everything that they write goes to `data/fronts/soho-frith/`, which Git ignores.

1. Prepare the block. This lists the houses, fetches the photos, puts them in their true place, and lays each front flat with a ruler. It takes 5 to 30 minutes and no agent.

   ```sh
   uv run --locked overrides/tools/fronts/prepare.py soho-frith --block overrides/tools/fronts/blocks/soho-frith.geojson \
     --streets "Old Compton Street" "Frith Street" "Greek Street" "Dean Street" "Bateman Street"
   ```

   The block is a polygon in British National Grid, along the middle of the streets round it. `--list` stops before it fetches anything. The result is `houses.json`, `facts.md`, `pictures/` and a table. Each house is `by hand` or `by program`, and each front is sure, doubtful or without a photo.

2. Look at all pictures once. Most doubtful fronts are right, and only no second photo confirms them. Leave out what shows nothing. `by hand` goes by the names in OSM, and OSM does not know every shop. So give a house with a board to the modellers, even if the table says `by program`.

3. Let an agent read the plain houses. Give it [READ.md](../tools/fronts/READ.md), the folder of the block, the keys of about 20 fronts, and the path `lists/<name>.json` for its answer. It runs this check and corrects its list once:

   ```sh
   uv run --locked overrides/tools/fronts/check_list.py soho-frith data/fronts/soho-frith/lists/plain.json
   ```

4. Let agents model the other houses, about four in a session. This makes a folder with all they need, and the brief [MODEL.md](../tools/fronts/MODEL.md) is in it:

   ```sh
   uv run --locked overrides/tools/fronts/hand.py soho-frith one 05 09 18 23
   ```

   `./look.sh 05` in that folder checks a house and shows it beside its photos and in the map.

5. Build the plain houses, and collect the others, into a place of the map:

   ```sh
   uv run --locked overrides/tools/fronts/build.py soho-frith --place soho-frith
   ```

6. Compare each house with its photo. This needs no agent, and a tenth of a second for a house:

   ```sh
   uv run --locked overrides/tools/fronts/compare.py soho-frith
   ```

   Look at `compare.jpg`, which starts with the worst. Send a house below 50 back once, with its two pictures, unless a tree hides it. In a test the score put 7 in 10 wrong houses below 50, and 1 in 20 right ones. So look over the rest of the sheet too.

7. Build the map, run `generator/src/check.py`, and walk along each street with [check.py](MODELS.md#check-places-of-a-finished-map). Show the maintainer a sheet with photo, live map and new map from the same place.

## What is in the files

| File | Contents |
| --- | --- |
| `houses.json` | For each house the plan and number from OSM, the names there, its fronts from the longest to the shortest, the level of the pavement, heights, roofs and chimneys from the survey, and the doubts about its photos |
| `lists/*.json` | What agents read, in the form of READ.md |
| `hand/*/` | One folder for each modelling session |
| `models/` | A copy of each finished house, for the comparison |
| `overrides/places/<place>/models/` | What goes into Git: the GLB files, the scripts of the modellers, and `fronts.json` with the lists. It is CC BY-SA 4.0. `houses.json` there holds plans from OSM and is ODbL. |

The entries in `models.geojson` name the photos and their authors. Never commit a photo or a flat picture. Once such a house is live, the page needs the Mapillary logo with a link.

## How well it works

| | Read and built | Modelled by hand |
| --- | --- | --- |
| Agent, for a house | $0.04 | $0.41 with two houses in a session. More houses in one session are not tried yet. |
| Time of the agent | 6 seconds | 2 to 3 minutes |
| Size | 25 KB, 1,000 to 1,500 triangles | 45 KB, 1,900 to 3,000 triangles |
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
- Corners, bay windows and curved fronts come out flat from the program. That is why corners are modelled by hand.
