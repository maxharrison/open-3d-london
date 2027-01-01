# 3D model format

A hand-made model is a GLB file, the script that makes it and an entry in `models.geojson`. It does one of four things:

- A full model replaces one or more generated buildings, such as the City of London Club.
- An add-on sits on a generated building and hides nothing, such as the steel frame on 201 Bishopsgate.
- A [bridge model](#bridges) gives a generated road deck its arches, piers, towers and parapets, or makes a whole foot or railway bridge.
- A model that [stands on its own](#models-that-stand-on-their-own), such as a cable car, a flood barrier or a dock crane.

The format suits hundreds of models, not every building. Most buildings use detailed overrides instead.

## Files

| Path | Contents |
| --- | --- |
| `overrides/tools/kit.py` | Helpers shared by all model scripts |
| `overrides/tools/outline.py` | Prints the outline of a building, and its IDs and versions for `replaces` |
| `overrides/tools/preview.py` | Shows a model without a build |
| `overrides/tools/check.py` | Checks places of a finished map and compares them with the live map. [How to use it](#check-places-of-a-finished-map) |
| `overrides/tools/review.py` | Checks a pull request. [REVIEWING.md](REVIEWING.md) explains it. |
| `overrides/tools/model.sb` | What a script may do when `preview.py` runs it on macOS |
| `overrides/places/<area>/models.geojson` | One entry per model |
| `overrides/places/<area>/models/<name>.py` | The script. Edit this, never the GLB. |
| `overrides/places/<area>/models/<name>.glb` | The script's output, committed with it |

`PYTHONPATH=overrides/tools uv run --locked overrides/places/<area>/models/<name>.py` writes the GLB beside the script. The same script always gives the same bytes. The map build does not run the scripts.

## Entry

```json
{
  "type": "Feature",
  "id": "local:model-city-of-london-club",
  "geometry": { "type": "Point", "coordinates": [533000, 181300] },
  "properties": {
    "action": "add",
    "file": "models/city-of-london-club.glb",
    "sha256": "<hash of the GLB>",
    "replaces": { "way/166431071": 4 },
    "barriers": [{ "line": [[532981.9, 181298.6], [532991.4, 181307.7]], "base": 0, "height": 2.6 }],
    "source": "OSM way/166431071 v4, and the photos listed",
    "photos": [
      { "page": "https://commons.wikimedia.org/wiki/File:...", "author": "The wub", "date": "2022-06-03", "licence": "CC BY-SA 4.0" }
    ],
    "reason": "Ornate front on a street people drive along"
  }
}
```

| Field | Rule |
| --- | --- |
| `id` | `local:model-<name>`, unique across all override files |
| `geometry` | The model's origin in British National Grid. Use whole metres, in or beside the building. The file needs the same `crs` as other files with geometry, `urn:ogc:def:crs:EPSG::27700`. |
| `action` | Always `add` |
| `file` | Path from the area folder |
| `sha256` | Hash of the GLB. The build stops if it differs. |
| `far`, `far_sha256` | Optional. Path and hash of a [simple file](#the-simple-file). With it, the model shows at every distance, the simple file is its solid shape, and the generated building is left out. `barriers` are then not used. |
| `replaces` | OSM IDs and versions of the buildings to hide. List an outline and all its parts. It hides buildings only, never a bridge deck. |
| `on` | OSM IDs and versions of the buildings an add-on sits on. Use `replaces` or `on`, never both. |
| `ground` | Optional. The OSM ID that sets the ground level, from `replaces` or `on`. Without it, the largest outline does. |
| `landmark` | Optional. `true` allows the landmark limits below. Set it only on a full model that the maintainer has agreed to as a landmark. |
| `tracks` | Only for a station or a railway bridge with its own platforms and tracks. `area` is a list of outlines where the build draws no platform and no track. `ends` has the middle of each track where it leaves the model, as easting, northing and the height of the ballast above sea level. `rails` is `true` when the model has its own rails. A station with platforms only has no `ends`. |
| `barriers` | Solid lines outside the building's outline, such as a front wall. `base` and `height` are the bottom and top in metres above the model's ground. `base` is 0 if left out. See [collisions](#collisions). |
| `source`, `reason` | As in every override. A model has no `reviewed`. |
| `photos` | Every photo used as a reference, with its page, author, date and licence |

A building can be in the `replaces` list of one model only. It can also have an entry in `buildings.geojson`, because the generated building is still used from a distance and for collisions.

## GLB

- glTF 2.0 binary, in one file, with no extensions, textures, animations, lights or cameras.
- Metres, at true scale. `+X` is east, `+Y` is up and `+Z` is south. The viewer uses the same axes.
- The point `(0, 0, 0)` is the entry's position at ground level. Nodes have no position, rotation or scale.
- Indexed triangles, facing outwards and single-sided. Leave out normals for flat faces. The loader then shades each face flat.
- Walls reach at least 1 m below the lowest corner of the outline, so a slope never shows a gap. The build reports the depth needed.
- Up to 12 materials, with one mesh part each. Set only the base colour, metalness and roughness. The page joins them into one mesh, so more of them cost no time.
- A material named `glass` uses the map's own glass, tinted by its base colour. One named `clear` is glass to look through, for shop windows and balustrades.

No textures means no photo is copied into the map. Photos are used only to see shapes and colours.

## Parts that turn, and water

The names of the materials say what moves. Everything else stands still. `london-eye.py` is the example.

| Name | What the page does with it |
| --- | --- |
| `turn-` and a name, such as `turn-white` | Turns with the wheel |
| `ride-` and a name, such as `ride-glass` | The cabins. They move along the circle and stay upright. |
| `water` | Gets waves and reflections. It has to be flat and level. Its base colour is what older pages show. |

The part of the name after the prefix keeps its meaning, so `ride-glass` looks like `glass`.

The full and the simple file both say how the wheel turns, inside `asset`, because the build refuses other new keys:

```json
"asset": { "version": "2.0", "extras": { "turn": { "point": [0, 69, 0], "axis": [0.9945, 0, 0.1045], "seconds": 1800, "riders": 32 } } }
```

- `point` and `axis` use the coordinates of the model. `axis` has length 1. With the right thumb along it, the fingers show the direction of turning.
- `riders` is the number of cabins. In each `ride-` part, all triangles of the first cabin come first, then all of the second, in the direction of turning. All cabins have to be alike, because the page draws the first one again for each.
- `kit.py` sorts and joins vertices, so the script needs its own way to save such a file.
- The solid shape does not turn. Keep everything that stands still out of the path of the wheel.

## Coordinates

OSM uses longitude and latitude, and the map uses British National Grid. The conversion needs the OSTN15 grid of the Ordnance Survey. Without it, GDAL gives no error, but everything from OSM lies about 1.7 m too far east and 0.2 m too far north, and the model stands beside its building.

- Best take coordinates from files that the build has already converted: `outline.py`, or the GeoJSON files in `data/build/osm/`.
- To convert something yourself, get the grid once with `./scripts/grid.sh`. Then set these two variables in the same shell, from the root of the repository. With the second one, GDAL stops when the grid is missing.

```sh
export PROJ_USER_WRITABLE_DIRECTORY="$PWD/data/raw/proj" PROJ_ONLY_BEST_DEFAULT=YES
ogr2ogr -f GeoJSON -t_srs EPSG:27700 mine-bng.geojson mine.geojson
```

- In Python, import `grid` from `generator/src/` before you start a GDAL command. Do not convert with rasterio, because it brings a PROJ of its own that does not see the grid.
- Check yourself: the walls in the survey and the outline from OSM should agree within about 1 m. If the survey seems to lie 1.7 m to the west everywhere, the conversion is wrong and the survey is right. Never move the survey to fit.

## Limits

| Kind | Triangles | File size |
| --- | --- | --- |
| Add-on | 5,000 | 100 KB |
| Full model | 15,000 | 300 KB |
| Full model with `landmark` | 40,000 | 800 KB |

Aim for about 5,000 triangles in an ordinary full model. The table gives the most allowed.

The trial's two full models had about 8,600 triangles and 124 to 136 KB each. The add-on had 3,376 triangles and 45 KB. At that size, 100 full models are about 13 MB in Git. Each new version of a GLB adds its size again.

## Ground height

Generator sets the height. It uses the level it already works out for a generated building, the median of the smoothed terrain around its outline.

- The largest outline in the list sets the level, unless `ground` names another. The order of the IDs does not matter.
- A part uses the level of the outline it belongs to. A part in no outline uses its own.
- The GLB never contains a height above sea level.

Bridges have [their own rules](#bridges).

## Models that stand on their own

| Field | Rule |
| --- | --- |
| `alone` | `true`. An entry has exactly one of `alone`, `on`, `bridge`, and `replaces` by itself. |
| `replaces` | Optional with `alone`. What the model takes the place of: buildings, their parts, and piers (`man_made=pier`, or the feet of a bridge). They are not drawn at all, so `far` is needed. There is no overlap check. |
| `level` | Where `y = 0` of the GLB lies. `"ground"` is the ground at the point, and the default. `"sea"` is 0 m above Ordnance Datum. A number is a height above it. |
| `opens` | Optional. Outlines where people walk down from the street into the model. See [the way down](#the-way-down). |
| `places` | Optional. A list of `[easting, northing, turn]`, to draw one file many times. `turn` is in degrees clockwise seen from above. The entry's point is then not used. |

The limits are those of a landmark. A model with many places stays under 15,000 triangles and 300 KB, because many can be in view at once. The lowest point reaches at least 1 m below the ground, or 6 m below sea level where a part stands in water.

Use `alone` with `replaces` for a full model that cannot reach an overlap of 0.90 for a good reason, such as a ship with masts, or a building with open colonnades.

### The way down

The street is closed above a model that lies below it, such as an Underground station. `opens` cuts it open where the stairs are. `clapham-common-station` is the example.

```json
"alone": true,
"level": 22.0,
"opens": [[[529447.78, 175271.014], [529451.45, 175276.134], [529448.525, 175278.231], [529444.854, 175273.112]]]
```

- Each outline is a list of corners in British National Grid. It is closed by itself and cannot cross itself. Join two stairs that meet in one outline.
- `level` has to be a number, the height of the street at the top step. The ground round an outline goes to that height over 2 m, and blends into the land up to 6 m away. The roads stay as they are.
- Where people walk in, end the outline 0.2 m behind the edge of the top step, so that the pavement overlaps the stair. Any gap stops a person.
- On the other sides, end it inside the walls of the model. The model needs a floor or a stair below the whole outline.
- The model brings its own stairs. The build leaves out mapped stairs that cross an outline, and keeps trees and street furniture 3 m away.
- From afar the street stays closed.
- Cut only what is open to the sky or lies under the model's own roof. A hall or a platform below the street needs no outline.

## Look at a model while you work on it

```sh
uv run --locked overrides/tools/preview.py overrides/places/<area>/models/<name>.py --map <folder with a finished out/ and data/raw/>
```

It runs the script, writes the new hashes into `models.geojson` and photographs the model in the finished map. On macOS the script runs in a [sandbox](REVIEWING.md#3-run-it-in-the-sandbox). It can only read `overrides/` and write GLB files in its own place. This takes about 7 seconds. A build of one cell takes about 55. The sheet `data/preview/<name>/sheet.jpg` shows the front, the back, the view from above and the view from the street.

- The entry must exist first. Give each hash of a new entry a word of its own, such as `new-1`.
- `--front 90` says that the front looks east. South is the default.
- The front, the back and the street leave out buildings and models that stand between the camera and the model. The view from above and your own views show everything.
- `--view "easting,northing,height,east,up,south"` adds a picture. The first three numbers are the point to look at, the last three are the way from there to the camera, in metres.
- `--far` shows the simple file from close by.
- Without a script, it photographs the map as it is, from each `--view`.
- The finished map is only read, so several agents can use one at the same time, each from its own worktree.
- It uses Google Chrome without a window. Set `CHROME` if it is somewhere else.

The pictures match those of a real build. Only moving water and fine edges can differ, as they do between two pictures of the same build. A real build is still needed:

- once for every model before it goes in, because only the build runs the [checks](#checks), such as the overlap, the depth of the walls and the hashes
- for a road bridge, after every change to its deck, strips or parapets, because only the build fits the road to it
- after a change to an override that is not a model, or to the generator
- for the plain building that stands in for a model without a simple file from afar.

## Check places of a finished map

```sh
uv run --locked overrides/tools/check.py <folder of map.html> places.json --live <folder of the live map.html>
```

It opens the published page as it is, takes the views and walks the routes of `places.json`, and ends with PASS, or with FAIL and the reasons. Twelve views on both maps and ten walks take about 40 seconds. An address such as `http://127.0.0.1:8000/map.html` works in place of a folder.

```json
[{"name": "Tate Modern", "view": "531990,180500,25,30,45,-230", "route": [[531868, 180450, 4.7], [531908, 180450, 3.2]]}]
```

- `view` is what stands behind the `#` in the address of the page. `route` has the easting, northing and height of the feet at each point. Only the first point needs its height, but with a height at the others the check also finds a wrong floor.
- A person runs in straight lines from point to point and steps round what is narrower than about 2 m, such as a post. So put a point at each corner and in the middle of each door.
- It finds errors, files that are missing, places where the person falls or gets stuck, and views that take 1.5 times as long to draw as in the live map.
- `data/check/sheet.jpg` shows the views that differ from the live map, the live one on the left, and then the places where a walk went wrong. Look at this one picture. No picture means that all views are the same.
- All views are on Low, 1000 by 700 pixels. It does not cycle, drive or fly, and it tests only the routes that you give, not every place that a person can reach.

## Finish a model

A model has no `reviewed` flag. It is finished when it matches its photos, builds and has passed Engine's test. Every entry is in the map, so keep an unfinished model on its own branch.

- `./scripts/build.sh` shows a new model at once. Leave out `MAP_PREVIEW`, which stops for a folder that has only models.
- Every entry is checked in every City or central build.
- Any change to the GLB needs a new `sha256`.

## Checks

The build stops, and names the entry, when:

- the GLB is missing, does not match `sha256`, or breaks a rule or limit above
- the GLB's walls do not go deep enough below ground
- an ID in `replaces` or `on` is missing from the OSM extract or has another version
- a listed building is not drawn, or `replaces` leaves out a part of an outline that it lists, using Generator's own matching of parts to outlines
- two models replace the same building
- less than 90% of a full model's footprint overlaps the buildings it replaces.

The overlap is the area the two footprints share, divided by the area they cover together. It uses only the part of the GLB more than 3 m above ground, so front walls and steps do not count. The trial models score 0.96 and 0.945. Moved by 1.8 m, they score 0.81 and 0.88. Turning them by 10 degrees gives 0.85 or less. An add-on has no overlap check, so look at its position in the preview.

A monument gets narrower as it rises, so the rule is different where Generator draws every building that the model replaces as a plain monument. The part of the model more than 0.3 m above ground covers at least 90% of the outlines, and at least 90% of the part above 3 m is inside them. The Victoria Memorial scores 0.917. Moved by 2 m, it scores 0.77.

After an OSM update, compare the new outline with the model. If it still fits, update the version. If not, change the script and make the GLB again. An OSM node can move without changing the way's version. The overlap check catches a large move but not a small one.

Small test areas skip a model when its origin or any building it names is outside the area. The City and central builds do not skip any inside their boundary.

## Tiles

Generator writes two kinds of file. Both use the viewer's local coordinates, like `buildings.js`.

`out/tiles/models.js` lists every model. Generator always writes it, with an empty list if there are none.

```js
document.currentScript.loadLayer([
  [name, x, y, z, radius, rows, barriers]
])
```

| Value | Meaning |
| --- | --- |
| `name` | Names the model's own file |
| `x`, `y`, `z` | Position of the GLB origin. `y` is the final height above sea level. |
| `radius` | Distance in metres from the origin to the farthest point of the model |
| `rows` | Row numbers in `buildings.js` of the buildings it replaces. Empty for an add-on. |
| `barriers` | Wall lines as `[x0, z0, x1, z1, bottom, top]`, or an empty list |

`out/tiles/model_<name>.js` holds the GLB, gzipped and in base64 like the terrain tiles:

```js
document.currentScript.model("H4sI...")
```

Replaced buildings stay in `buildings.js`, so its format does not change. They are the model's stand-in.

## Drawing

- Engine draws the stand-in like any other building.
- When the camera comes near, Engine loads the GLB, shows it and hides the stand-in's rows. Far away it swaps back.
- An add-on appears and disappears by the same rule.
- If a GLB fails to load, the stand-in stays.
- The **Buildings** switch also controls models.
- Engine picks the loading distance. A tower needs a longer one than a house, so base it on `radius`.

## Collisions

| Model | The car hits |
| --- | --- |
| Full model | The walls of the stand-in, even while the GLB is shown |
| Add-on | The generated building underneath |
| Either, with `barriers` | Those lines as well |

The car and the driving camera never test against the GLB. This keeps driving fast and gives detailed and plain buildings the same feel.

- Any part more than 0.15 m outside the outline and below 6 m needs a barrier. This includes add-ons.
- Give a canopy or door hood a `base`. It then stops the camera but lets the car pass underneath.
- Arcades and recesses stay blocked by the plain wall behind them.
- Openings that Generator cuts for `tunnel=building_passage` stay open in the stand-in, so the GLB must leave the same gap.

## Bridges

A bridge has two GLBs, because its model is also its solid shape and has to look right from far away.

| File | Limit | Use |
| --- | --- | --- |
| Full, `<name>.glb` | 40,000 triangles, 800 KB | Drawn near the camera |
| Simple, `<name>-far.glb` | 2,000 triangles | Drawn from further away, and always the solid shape |

The same script writes both. One bridge can have several models, and each has both files.

### Entry

```json
"bridge": { "way/378541210": 12 },
"replaces": { "way/367652753": 5 },
"file": "models/tower-bridge-towers.glb",
"sha256": "<hash of the full file>",
"far": "models/tower-bridge-towers-far.glb",
"far_sha256": "<hash of the simple file>"
```

| Field | Rule |
| --- | --- |
| `bridge` | OSM ID and version of the bridge's outline, tagged `man_made=bridge` |
| `replaces` | Optional here. The OSM buildings on the bridge that the model replaces, such as its towers. The overlap check does not run. |
| `far`, `far_sha256` | Path and hash of the simple file |
| `on_deck` | Optional. Strips where the model may stand on the deck, such as towers and cables between the road and the footway. See below. |
| `on`, `ground`, `landmark`, `barriers` | Not used. The simple file is the solid shape. |

Heights are above sea level. `y = 0` in both files is 0 m above Ordnance Datum. The model does not depend on the ground beside it. Both files reach down to -6 m or lower.

### The deck

Generator keeps the road, pavements, kerbs and markings of a road bridge, with their height and width. Where a bridge model is shown, it leaves out the piers, their stone bases, the parapets, the sides and the underside along the whole bridge. The models give all of those.

Every build writes `data/build/decks.json`. It lists each road bridge by the OSM ID of its outline, with eastings, northings and the height of the road above sea level. The pavement is 0.14 m higher.

- `sections`: every 5 m along the bridge, `[left edge, middle, right edge]`.
- `edges`: the true edges, with a point at least every 5 m. Put the parapets on these, because the width can change between two sections.

### Parts that stand on the deck

Nothing may stand on the deck, except inside the strips of `on_deck`. Each has a line in British National Grid and a width in metres:

```json
"on_deck": [{"line": [[528571.3, 177692.9], [528543.5, 177889.9]], "width": 1.2}]
```

Inside a strip, both files may stand on the deck at any height. The build stops when a strip touches the road, a bus lane or a cycle track, or is wider than 3 m. It also stops when less than 1.5 m stays free on both sides, towards the edge of the deck and towards the road. One free side is enough. A strip is not a parapet, so the edge still needs its own. Use it only for parts that really stand there.

### The simple file

It loads at the start and is always the solid shape, also while the full file shows. It is drawn from further away than 250 m plus four times the model's radius.

- Faces steeper than 60 degrees become walls. Flatter ones that face down become ceilings, and flatter ones that face up become floors that people and planes stand on.
- Use closed shapes that face outwards, with the real openings: the arches, the gaps through towers and the space under walkways. An arch is a few straight pieces.
- Leave out anything thinner than 0.5 m. Draw chains as bands 0.5 to 0.8 m thick, or they do not show from 1 km.
- Keep it to about 500 triangles where a bridge has several models, because all simple files are always loaded.
- Its outline matches the full file, so that the change between them does not show.

In the full file, rods and rails are at least 0.1 m thick and chains at least 0.2 m, or they flicker.

### Foot and railway bridges

They have no generated deck. The top of the simple file is the floor. It meets the ground within 0.3 m at both ends, with no wall across, and has at least 1.5 m between its parapets.

### Checks

The build stops, and gives the place, when:

- something in either file is between 0.1 m below the road and 2.4 m above it, inside the edge of the deck. The face of a parapet may lean in by 0.15 m. Leave at least 4.8 m over the road itself for buses, which is not checked.
- the simple files of all the models on a bridge together have no upright wall within 0.8 m of the edge, from the road or lower to at least 0.8 m above it. The ends where the road runs on are left out.
- either file stops above -6 m
- the simple file has more than 2,000 triangles or 100 KB.

A bridge that the edge of the map cuts is skipped.

### Tiles

Generator writes the simple file as `model_<name>_far.js` beside `model_<name>.js`. A bridge has an eighth value in its row of `models.js`: `[name, x, y, z, radius, rows, [], 1]`.

## Building it

- `models.geojson` and the code that reads it must reach `main` together, because the build stops on override files it does not know.
- The trial models need changes before they become entries. The club needs barriers for its front wall and door hood. The Broadgate Tower frame needs barriers around its foot, where the steel stands up to 1 m outside the building. Both need their position moved to match the coordinate fix, and their wall depth checked.
