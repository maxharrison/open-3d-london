# 3D model format

**Draft for Generator and Engine to check. Nothing here is built yet.**

A hand-made model is a GLB file, the script that makes it and an entry in `models.geojson`. It does one of two things:

- A full model replaces one or more generated buildings, such as the City of London Club.
- An add-on sits on a generated building and hides nothing, such as the steel frame on Broadgate Tower.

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
    "barriers": [{ "line": [[532981.9, 181298.6], [532991.4, 181307.7]], "height": 2.6 }],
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
| `replaces` | OSM IDs and versions of the buildings to hide. List an outline and all its parts. |
| `on` | OSM IDs and versions of the buildings an add-on sits on. Use `replaces` or `on`, never both. |
| `barriers` | Optional. Lines the car cannot cross, with a height in metres above the model's ground. Use them for solid things outside the building's outline, such as a front wall. |
| `source`, `reason`, `reviewed` | As in every override |
| `photos` | Every photo used as a reference, with its page, author, date and licence |

A building can be in the `replaces` list of one model only. It can also have an entry in `buildings.geojson`, because the generated building is still used from a distance and for collisions.

## GLB

- glTF 2.0 binary, in one file, with no extensions, textures, animations, lights or cameras.
- Metres, at true scale. `+X` is east, `+Y` is up and `+Z` is south. The viewer uses the same axes.
- The point `(0, 0, 0)` is the entry's position at ground level. Nodes have no position, rotation or scale.
- Indexed triangles, facing outwards and single-sided. Leave out normals for flat faces. The loader then shades each face flat.
- Walls start 1 m below ground, so a slope never shows a gap.
- Up to 8 materials, with one mesh part each. Set only the base colour, metalness and roughness. Each material is a separate draw call.

No textures means no photo is copied into the map. Photos are used only to see shapes and colours.

## Limits

| Kind | Triangles | File size |
| --- | --- | --- |
| Add-on | 5,000 | 100 KB |
| Full model | 15,000 | 300 KB |
| Landmark, agreed with the user first | 40,000 | 800 KB |

The trial's two full models had about 8,600 triangles and 124 to 136 KB each. The add-on had 3,376 triangles and 45 KB. At that size, 100 full models are about 13 MB in Git. Each new version of a GLB adds its size again.

## Ground height

Generator sets the height. It uses the level it already works out for a generated building, the median of the smoothed terrain around its outline. A part uses the level of the outline it belongs to. If the list holds several outlines, the first one counts. The GLB never contains a height above sea level.

A model with no building, such as a statue or a bridge, is not covered yet. Add a field for its level when the first one needs it.

## Review and preview

- `reviewed: true` puts the model in the map and hides what it replaces.
- `reviewed: false` leaves the generated building in place.
- `MAP_PREVIEW=<folder>` includes that folder's pending models, as it does for other overrides.
- Every entry is checked in every City or central build, including pending ones.
- Any change to the GLB needs a new `sha256` and sets `reviewed` back to `false`.

## Checks

The build stops, and names the entry, when:

- the GLB is missing, does not match `sha256`, or breaks a rule or limit above
- an ID in `replaces` or `on` is missing from the OSM extract or has another version
- `replaces` leaves out a part of an outline that it lists
- two models replace the same building
- the model reaches more than 5 m outside the buildings it names, which usually means a wrong origin.

After an OSM update, compare the new outline with the model. If it still fits, update the version. If not, change the script, make the GLB again and ask for a new review. An OSM node can move without changing the way's version, so the 5 m check does not catch a small shift.

Small test areas skip a model when its origin or any building it names is outside the area. The City and central builds do not skip any inside their boundary.

## Tiles

Generator writes two kinds of file. Both use the viewer's local coordinates, like `buildings.js`.

`out/tiles/models.js` lists every model:

```js
document.currentScript.loadLayer([
  [name, x, y, z, radius, standIn, barriers]
])
```

| Value | Meaning |
| --- | --- |
| `name` | Names the model's own file |
| `x`, `y`, `z` | Position of the GLB origin, with `y` the ground level |
| `radius` | Distance in metres from the origin to the farthest point of the model |
| `standIn` | The replaced buildings as `[styles, blocks, plant]`, exactly as in `buildings.js`, or `null` for an add-on |
| `barriers` | Wall lines as `[x0, z0, x1, z1, bottom, top]`, or an empty list |

`out/tiles/model_<name>.js` holds the GLB, gzipped and in base64 like the terrain tiles:

```js
document.currentScript.model("H4sI...")
```

Generator leaves replaced buildings out of `buildings.js`, so nothing is drawn twice. An add-on changes nothing in `buildings.js`.

## Drawing

- Engine draws each stand-in with the same code as other buildings.
- When the camera comes near, Engine loads the GLB and swaps it for the stand-in. Far away it swaps back.
- An add-on appears and disappears by the same rule.
- If a GLB fails to load, the stand-in stays.
- The **Buildings** switch also controls models.
- Engine picks the loading distance. A tower needs a longer one than a house, so base it on `radius`.

## Collisions

| Model | The car hits |
| --- | --- |
| Full model | The walls of the stand-in, which are the generated walls of the replaced buildings, even while the GLB is shown |
| Add-on | The generated building underneath. The add-on itself is not solid. |
| Either, with `barriers` | Those lines as well |

The car never tests against the GLB. This keeps driving fast and gives detailed and plain buildings the same feel. Openings that Generator cuts for `tunnel=building_passage` stay open in the stand-in, so the GLB must leave the same gap.

## Questions

For Generator:

1. Can the building code return the blocks for chosen IDs, so that `standIn` reuses it?
2. Is it right that the ground level comes from the outline, even when only a part is replaced?

For Engine:

1. Does a stand-in per model fit the way buildings are now grouped into cells?
2. Is swapping by distance cheap enough, and what distance suits a 20 m front and a 165 m tower?
3. The trial's glass looked duller than the map's own windows. Can a material named `glass` use the map's glass?
