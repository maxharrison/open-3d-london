# Local map corrections

Use this directory to correct geographic data for the local map. Keep rendering fixes in the generator or viewer. The build never edits the original OSM download or publishes changes to OpenStreetMap.

## Workflow for people and agents

1. Run `./scripts/build.sh` from the repository root once to create the unmodified layers in `data/build/osm/`. Inspect those files, including `other_tags`. Check the downloaded OSM element and its neighbours before proposing a change.
2. Find the typed ID and version. For example, `osmium getid data/raw/london.osm.pbf w320247388 -f opl` prints the way and its version as `v5` in the current extract. Use `n` for nodes and `r` for relations. Match by ID, never by name alone.
3. Search this directory for the ID. Keep one correction per element across all files. Put related features in `overrides/<area>/<layer>.geojson`, for example `overrides/bank/roads.geojson`. Assign a feature crossing an area boundary to one area only.
4. Record the evidence and set `reviewed` to `false`. Agents must leave their own proposals pending. If the evidence is inconclusive, report the issue without making up a value.
5. Run `uv run --locked generator/overrides.py --check`. Report the ID, previous and proposed values, source, uncertainty and validation result.
6. A human reviewer checks the evidence and sets `reviewed` to `true` to include the change. Run `./scripts/build.sh` and inspect the affected area in the viewer. Revert the entry and rebuild to undo a correction.

## Preview a layout

Run `MAP_PREVIEW=st-pauls ./scripts/build.sh` to include pending changes from [st-pauls/areas.geojson](st-pauls/areas.geojson) in the local outputs. Replace `st-pauls` with another override folder to preview its pending entries. Approval status stays unchanged. Run `./scripts/build.sh` again to restore the normal map.

The St Paul’s example approximates the junction. The approaches were aligned visually to the surrounding streets. Use it for local testing only. Do not approve it as a current layout or upload it to OSM.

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

## Evidence and reuse

Give a traceable `source` and explain the method in `reason`. For imagery, record provider, capture date when known, permitted uses and alignment checks. Keep review history in Git. Local approval does not establish permission to contribute to OSM.

- Measure [road width](https://wiki.openstreetmap.org/wiki/Key%3Awidth) across the carriageway, perpendicular to its direction. Check several points away from junctions. Exclude pavements and separate cycle tracks. Avoid applying one width to a way that changes substantially.
- Check whether a height describes the whole building, a part, the roof or an elevation above sea level. The project's bare-earth LiDAR cannot establish roof height. Do not treat model defaults as measurements.
- Keep unsupported rendering features separate from bad source data. A missing bridge deck in the viewer can be a generator bug even when OSM is correct.

Do not upload these files to OSM. Any future contribution needs a fresh review of the live elements, [source permissions](https://www.openstreetmap.org/copyright) and the [automated edits code of conduct](https://wiki.openstreetmap.org/wiki/Automated_Edits_code_of_conduct).
