# 3D model format

A hand-made model is a GLB file, the script that makes it and an entry in `models.geojson`. It does one of three things:

- A full model replaces one or more generated buildings, such as the City of London Club.
- An add-on sits on a generated building and hides nothing, such as the steel frame on Broadgate Tower.
- A [bridge model](#bridges) gives a generated road deck its arches, piers, towers and parapets, or makes a whole foot or railway bridge.

The format suits hundreds of models, not every building. Most buildings use detailed overrides instead.

## Files

| Path | Contents |
| --- | --- |
| `overrides/kit.py` | Helpers shared by all model scripts |
| `overrides/<area>/models.geojson` | One entry per model |
| `overrides/<area>/models/<name>.py` | The script. Edit this, never the GLB. |
| `overrides/<area>/models/<name>.glb` | The script's output, committed with it |

`PYTHONPATH=overrides uv run --locked overrides/<area>/models/<name>.py` writes the GLB beside the script. The same script always gives the same bytes. The map build does not run the scripts.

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
    "reason": "Ornate front on a street people drive along",
    "reviewed": false
  }
}
```

| Field | Rule |
| --- | --- |
| `id` | `local:model-<name>`, unique across all override files |
| `geometry` | The model's origin in British National Grid. Use whole metres, in or beside the building. The file needs the same `crs` as other files with geometry. |
| `action` | Always `add` |
| `file` | Path from the area folder |
| `sha256` | Hash of the GLB. The build stops if it differs, so an approved model cannot change without a new review. |
| `replaces` | OSM IDs and versions of the buildings to hide. List an outline and all its parts. It hides buildings only, never a bridge deck. |
| `on` | OSM IDs and versions of the buildings an add-on sits on. Use `replaces` or `on`, never both. |
| `ground` | Optional. The OSM ID that sets the ground level, from `replaces` or `on`. Without it, the largest outline does. |
| `landmark` | Optional. `true` allows the landmark limits below. Set it only on a full model the user has agreed to as a landmark. |
| `barriers` | Solid lines outside the building's outline, such as a front wall. `base` and `height` are the bottom and top in metres above the model's ground. `base` is 0 if left out. See [collisions](#collisions). |
| `source`, `reason`, `reviewed` | As in every override |
| `photos` | Every photo used as a reference, with its page, author, date and licence |

A building can be in the `replaces` list of one model only. It can also have an entry in `buildings.geojson`, because the generated building is still used from a distance and for collisions.

## GLB

- glTF 2.0 binary, in one file, with no extensions, textures, animations, lights or cameras.
- Metres, at true scale. `+X` is east, `+Y` is up and `+Z` is south. The viewer uses the same axes.
- The point `(0, 0, 0)` is the entry's position at ground level. Nodes have no position, rotation or scale.
- Indexed triangles, facing outwards and single-sided. Leave out normals for flat faces. The loader then shades each face flat.
- Walls reach at least 1 m below the lowest corner of the outline, so a slope never shows a gap. The build reports the depth needed.
- Up to 8 materials, with one mesh part each. Set only the base colour, metalness and roughness. Each material is a separate draw call.
- A material named `glass` uses the map's own glass, tinted by its base colour.

No textures means no photo is copied into the map. Photos are used only to see shapes and colours.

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

A model with no building, such as a statue, is not covered yet. Bridges have [their own rules](#bridges).

## Review and preview

- `reviewed: true` puts the model in the map and hides what it replaces.
- `reviewed: false` leaves the generated building in place.
- `MAP_PREVIEW=<folder>` includes that folder's pending models, as it does for other overrides.
- Every entry is checked in every City or central build, including pending ones.
- Any change to the GLB needs a new `sha256` and sets `reviewed` back to `false`.

## Checks

The build stops, and names the entry, when:

- the GLB is missing, does not match `sha256`, or breaks a rule or limit above
- the GLB's walls do not go deep enough below ground
- an ID in `replaces` or `on` is missing from the OSM extract or has another version
- a listed building is not drawn, or `replaces` leaves out a part of an outline that it lists, using Generator's own matching of parts to outlines
- two models replace the same building
- less than 90% of a full model's footprint overlaps the buildings it replaces.

The overlap is the area the two footprints share, divided by the area they cover together. It uses only the part of the GLB more than 3 m above ground, so front walls and steps do not count. The trial models score 0.96 and 0.945. Moved by 1.8 m, they score 0.81 and 0.88. Turning them by 10 degrees gives 0.85 or less. An add-on has no overlap check, so look at its position in the preview.

After an OSM update, compare the new outline with the model. If it still fits, update the version. If not, change the script, make the GLB again and ask for a new review. An OSM node can move without changing the way's version. The overlap check catches a large move but not a small one.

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
| Full, `<name>.glb` | 40,000 triangles, 800 KB | Drawn within about 1 km |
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
| `on`, `ground`, `landmark`, `barriers` | Not used. The simple file is the solid shape. |

Heights are above sea level. `y = 0` in both files is 0 m above Ordnance Datum. The model does not depend on the ground beside it, and its piers reach down to -6 m or lower.

### The deck

Generator keeps the road, pavements, kerbs and markings of a road bridge, with their height and width. Where a bridge model is shown, it leaves out the deck's own piers, their stone bases, its sides and its parapets.

- Nothing in either file rises above the road surface inside the edge of the deck. Stay at least 0.1 m below it.
- The parapets stand on or outside that edge, and both files have them. The simple one is solid from below the deck to the top of the parapet, or people and cars fall off.
- A foot or railway bridge has no deck. Its floor is the top of the simple file. This waits for Engine to confirm that people can walk on it.

### The simple file

Engine turns its upright faces into walls, its undersides into ceilings and its tops into floors. So it needs the real openings: the arches, the gaps through towers, and the space under walkways.

- Keep upright faces exactly upright, and leave out chains, rods, lamps and railings above the parapet.
- An arch is a few straight pieces.
- Its outline matches the full file, so that the change at 1 km does not show.

### Tiles

Generator marks the entry in `models.js` as a bridge, and writes the simple file as `model_<name>_far.js` beside `model_<name>.js`.

## Building it

- `models.geojson` and the code that reads it must reach `main` together, because the build stops on override files it does not know.
- The trial models need changes before they become entries. The club needs barriers for its front wall and door hood. The Broadgate Tower frame needs barriers around its foot, where the steel stands up to 1 m outside the building. Both need their position moved to match the coordinate fix, and their wall depth checked.
