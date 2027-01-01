# Modeller

Make specific places right, by correcting their data or modelling them directly. This stream owns `overrides/`.

| Folder | Contents |
| --- | --- |
| `docs/` | [MODELS.md](docs/MODELS.md), [FACADES.md](docs/FACADES.md), [FRONTS.md](docs/FRONTS.md) and [REVIEWING.md](docs/REVIEWING.md) are the guides. [LANDMARKS.md](docs/LANDMARKS.md), [TOWERS.md](docs/TOWERS.md) and [SITES.md](docs/SITES.md) are plans. |
| `rules/` | The look of each type of building, the stucco districts, `trains.json` with the trains in the open and how often they run, and `names.json` with names for the search that OSM does not have |
| `tools/` | The helpers for model scripts, `preview.py`, and `fronts/` for the real fronts of ordinary houses |
| `places/` | A folder for each place, with its models and corrections |

## Local map corrections

Use this directory to correct geographic data for the local map. Keep rendering fixes in the generator or viewer. The build never edits the original OSM download or publishes changes to OpenStreetMap.

## Workflow for people and agents

1. Run `./scripts/build.sh` from the repository root once to create the unmodified layers in `data/build/osm/`. Inspect those files, including `other_tags`. Check the downloaded OSM element and its neighbours before proposing a change.
2. Find the typed ID and version. For example, `osmium getid data/raw/london.osm.pbf w320247388 -f opl` prints the way and its version as `v5` in the current extract. Use `n` for nodes and `r` for relations. Match by ID, never by name alone.
3. Search this directory for the ID. Keep one correction per element across all files. Put related features in `overrides/places/<area>/<layer>.geojson`, for example `overrides/places/bank/roads.geojson`. Assign a feature crossing an area boundary to one area only.
4. Record the evidence and set `reviewed` to `false`. Agents must leave their own proposals pending. If the evidence is inconclusive, report the issue without making up a value.
5. Run `uv run --locked generator/src/overrides.py --check`. Report the ID, previous and proposed values, source, uncertainty and validation result.
6. A human reviewer checks the evidence and sets `reviewed` to `true` to include the change. [Models](docs/MODELS.md) do not need this step. Run `./scripts/build.sh` and inspect the affected area in the viewer. Revert the entry and rebuild to undo a correction.

## Preview pending changes

Run `MAP_PREVIEW=places/st-pauls ./scripts/build.sh` to include pending changes from [st-pauls/buildings.geojson](places/st-pauls/buildings.geojson) in the local outputs. They correct the height of the two sides of Temple Bar. Replace `places/st-pauls` with another folder to preview its pending entries. Approval status stays unchanged. Run `./scripts/build.sh` again to restore the normal map.

On local area additions, `map:replace=yes` cuts away generated street surfaces inside the supplied polygons. Road markings and crossings stay and are clipped to the final carriageway. Draw adjoining polygons with shared edges. Road centrelines and routing tags stay unchanged.

## Files and IDs

Each file is a GeoJSON FeatureCollection. The filename selects the input layer. Use a short lowercase area name with hyphens.

| Filename | Original file in `data/build/osm/` | Target and geometry |
| --- | --- | --- |
| `roads.geojson` | `ways.geojson` | `way/<osm_id>` for roads, footways and cycleways. Lines with `highway`. |
| `kerbs.geojson` | `kerbs.geojson` | `way/<osm_id>`. Lines with `barrier=kerb`. |
| `trees.geojson` | `trees.geojson` | `node/<osm_id>`. Points with `natural=tree`. |
| `buildings.geojson` | `buildings.geojson` | Polygons with `building` or `building:part`. Check the parts before correcting an outline. |
| `areas.geojson` | `areas.geojson` | Polygons for land cover, public spaces and other mapped areas. |
| `river.geojson` | `river.geojson` | Polygons with `water=river`. |

For polygon layers, use `way/<osm_way_id>` when that field exists. Otherwise use `relation/<osm_id>`. A multipolygon can have several outer rings and courtyard holes. Preserve all of them when replacing geometry.

## Example

This illustrates a pending tag edit. The width is fictional. Do not apply it.

```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "id": "way/320247388",
      "geometry": null,
      "properties": {
        "action": "update",
        "version": 5,
        "expect": { "name": "White Lion Hill", "width": null },
        "tags": { "width": "5.5" },
        "source": "Example only",
        "reason": "Illustrate a missing width",
        "reviewed": false
      }
    }
  ]
}
```

- `update` merges `tags` into the original feature. Use strings for OSM values, metres without units for dimensions and `null` to delete a tag. Set `geometry` to `null` to retain the original shape or supply the full replacement geometry.
- `remove` excludes the target from this layer. Use `geometry: null` and omit `tags`.
- `add` requires a unique ID such as `local:bank-east-path`, geometry and tags. Omit `version`. Use the layer's existing tag conventions.
- Existing targets require the integer OSM `version`. Use `expect` to check relevant original tags, including `null` for a missing tag. Check geometry separately because a node can move without changing the way version.

For geometry edits, match the extracted files. Use British National Grid coordinates in metres, ordered east then north, and include `"crs": {"type":"name","properties":{"name":"urn:ogc:def:crs:EPSG::27700"}}` on the collection. Supply valid 2D points, lines or polygons inside the boundary. Lines and polygons can be multipart. These edits replace clipped features locally and do not move shared OSM nodes. Check adjoining ways for gaps.

The build validates all proposals, including pending ones. Missing targets, version or tag mismatches and duplicates stop the build. Recheck stale evidence against the new extract before changing the version. Only reviewed corrections reach `data/build/*.geojson`, before terrain processing and GIS export. Removing a correction restores the source on the next build.

## Building appearance

Edit `properties.tags` in `buildings.geojson`. Use the outline for shared defaults and a part for an exception. A class supplies missing values. It never changes the footprint, height, floor count or roof shape. Keep these local `map:` keys out of OSM. Use strings, metres without units and `null` to remove a value.

| Key | Supported values |
| --- | --- |
| `map:building:class` | A type: `victorian`, `terrace`, `period`, `shop`, `office`, `cafe`, `mews`, `estate`, `mansion`, `house`, `stucco`, `flats`, `pub`, `school`, `hotel`, `church`, `glass`, `hospital`, `corner_shop`, `tower_flats`, `theatre`, `bank`, `warehouse`, `station`, `outbuilding`. Older values still work: `plain`, `stone`, `brick`, `mixed`, `monument`. See [the list of types](docs/FACADES.md). |
| `map:brick:type` | `red`, `stock`, `brown` |
| `map:window:pattern` | `none`, `punched`, `curtain`, `sash`, `arch`, `ribbon`, `multi`, `clerestory` |
| `map:bay:width` | 0.5 to 20 m. The viewer fits whole bays between corners. |
| `map:window:ratio` | 0 to 1. Target glazed fraction of an ordinary bay before frames. |
| `map:storey:height` | 1 to 20 m. Used for window rows when levels are missing. |
| `map:base:type` | `plain`, `plinth`, `rusticated`, `shopfront`, `lobby`, `loading`, `pubfront` |
| `map:top:type` | `none`, `parapet`, `cornice`, `fascia`, `cap` |
| `map:base:height`, `map:top:height` | 0 to 20 m. Bands fit inside the wall. Raised parts omit the base. |
| `map:window:lit_fraction` | 0 to 1. Reserved for night lighting. It has no effect in this viewer. |

Use `building:material`, `building:colour`, `roof:material` and `roof:colour` for mapped finishes. Colours accept six-digit hex or [palette names](../generator/src/building_styles.py) such as `lightgrey` and `brick_red`. A colour takes precedence over its material tint. A part with a different material gets its own tint. The generator also reads `building:facade:material`, `building:facade:colour` and `roof:surface` as fallbacks.

`window=no` or pattern `none` suppresses glazing. Roof pieces and columns stay solid. The viewer treats window tags on a polygon as a template for repeated openings. Use `window:panes` such as `2x2` (columns by rows, 1 to 9 each), `window:width`, `window:height`, `window:breast` (sill height), `window:colour` and `window:frame:colour`. Use `window:shape=circle` for round openings or `window:top:shape=arc` or `semicircular` for arched heads.

## Evidence and reuse

Give a traceable `source` and explain the method in `reason`. For imagery, record provider, capture date when known, permitted uses and alignment checks. Keep review history in Git. Local approval does not establish permission to contribute to OSM.

- Measure [road width](https://wiki.openstreetmap.org/wiki/Key%3Awidth) across the carriageway, perpendicular to its direction. Check several points away from junctions. Exclude pavements and separate cycle tracks. Avoid applying one width to a way that changes substantially.
- Check whether a height describes the whole building, a part, the roof or an elevation above sea level. The bare-earth DTM cannot establish roof height. Use the [LiDAR height check](#lidar-building-heights). Do not treat model defaults as measurements.
- Keep unsupported rendering features separate from bad source data.

## TfL Cycling Infrastructure Database

`generator/src/cid.py` compares the TfL [Cycling Infrastructure Database](https://cycling.data.tfl.gov.uk/#!CyclingInfrastructure%2F) (CID) with the OSM extract. The first run downloads the cycle lanes and tracks, crossings, advanced stop lines, restricted routes and points, cycle signals and traffic calming to `data/raw/tfl-cid/`. It clips them to `data/build/city.gpkg` in EPSG:27700. Run it after `./scripts/build.sh`.

```sh
uv run --locked generator/src/cid.py 532741 181107 50   # CID within 50 m of a point
uv run --locked generator/src/cid.py --way 183555208     # CID along a way and likely mismatches
uv run --locked generator/src/cid.py --report            # City-wide mismatches to data/raw/tfl-cid/mismatches.csv
```

Each row gives the CID feature ID and survey date. Cite both in `source`, for example `TfL CID RWG066406, surveyed 2017-06-30`. CID was surveyed between 2017 and 2019. Schemes built since then, such as Bank and the St Paul's gyratory, differ from it. A mismatch is a lead to check against current imagery or a site visit. It is not proof on its own.

CID is released under the TfL Transport Data Service terms, based on the Open Government Licence. Credit it as "Powered by TfL Open Data". CID geometry is derived from Ordnance Survey data, so also include "Contains OS data © Crown copyright and database rights 2016" and "Geomni UK Map data © and database rights [2019]". Do not use TfL branding or suggest TfL endorses the map. CID is not an OSM-compatible source. Do not copy it into OSM. A missing bridge deck in the viewer can be a generator bug even when OSM is correct.

## LiDAR building heights

`generator/src/heights.py` compares building heights with the Environment Agency 1 m first return DSM in `data/raw/lidar-dsm/dsm.tif`, which `./scripts/download.sh` fetches. It reads `data/build/buildings.geojson`, so run it after `./scripts/build.sh`.

```sh
uv run --locked generator/src/heights.py way/369161987          # one building or part
uv run --locked generator/src/heights.py 531979 181236          # everything drawn at a point, and a 2 m radius
uv run --locked generator/src/heights.py --all heights.csv      # every building, largest disagreement first
uv run --locked generator/src/heights.py --all heights.csv --bbox 531900 181100 532200 181400
```

It prints the OSM height tags, the height the generator uses and the surface height above the ground ring 0 to 3 m outside the outline. It measures 1 m inside the footprint, and skips area under taller drawn parts. The suggested height is usually the 98th percentile. Cite it as `EA LiDAR Composite First Return DSM 1m (2022), p98 above ground`.

The City was flown in December 2017 to January 2018 and on 12 December 2020. Buildings finished or demolished since then disagree, and sites under construction can read below ground. The 1 m grid misses thin spires, crosses and columns: the top of St Paul's reads 102 m, not the 111 m of the cross. Skillion and sloped roofs read below their `height`. Treat a disagreement as a lead to check, not proof.

Do not upload these files to OSM. Any future contribution needs a fresh review of the live elements, [source permissions](https://www.openstreetmap.org/copyright) and the [automated edits code of conduct](https://wiki.openstreetmap.org/wiki/Automated_Edits_code_of_conduct).
