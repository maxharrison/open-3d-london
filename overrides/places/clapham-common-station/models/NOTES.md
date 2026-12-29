# Clapham Common

This is a walkable approximation. The station and platform pairs share BNG (529400, 175300) at 22.00 m ODN. GLB axes are east, up and south. `models.geojson` replaces ways 453592544 and 453592545 and opens the street with `opens`. Engine walked the first version in a test map. All four files carry `asset.extras.underground = true`. Only ceiling lights use the `lamp` material.

| Level | From street (m) | ODN (m) |
|---|---:|---:|
| Dome finial | 4.90 | 26.90 |
| East canopy | 2.82 | 24.82 |
| West landing | -1.44 | 20.56 |
| Hall | -3.96 | 18.04 |
| Lower passage | -17.24 | 4.76 |
| Platform edges | -21.20 | 0.80 |
| Running rail tops | -22.18 | -0.18 |
| Track bed | -22.55 | -0.55 |

[TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 100.8 m for both platforms. Subtract 100 m to convert London Underground Datum to ODN. The notes discuss rail levels, settlement and wear. This model assigns the published level to the platform edge by convention and places the rail top an estimated 0.98 m below it. Keep the terrain-derived street level. The [TfL station diagram via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-cdefg-14651/) informed the route connections only. Dimensions and finishes are inferred unless specified.

[EA 1 m composite DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc), © Environment Agency 2022, OGL v3. Samples at (529424,175294), (529429,175288) and (529446,175272) gave 21.525, 21.969 and 22.122 m ODN. The intermediate levels are estimates. The 25.2 m escalator run at about 28° gives a 13.28 m drop. The other drops use 180 mm risers.

Load `station.glb` for both entrances, the hall, escalators and final stairs. Load `platform.glb` for the island, tracks and tunnels. Use both matching `-far.glb` files for collision. Apply the same transform to all four files.

## Ground cuts

Close each ring below. Union the first two for the west building. Its two opposing street stairs meet under the dome. The third ring is the east stair. Coordinates are BNG metres rounded to 1 mm.

```
West  529428.271 175287.393, 529430.088 175288.803, 529425.429 175294.807, 529423.612 175293.397
Turn  529428.464 175290.896, 529430.794 175292.705, 529429.384 175294.522, 529427.054 175292.714
East  529447.663 175270.851, 529451.450 175276.134, 529448.525 175278.231, 529444.737 175272.949
```

The curved frontage and three decorative outside steps need no extra cut. To avoid a rounding seam, use one west polygon in this order (one-based vertex numbers)

`West 1, West 2, Turn 1, Turn 2, Turn 3, Turn 4, West 3, West 4, West 1`.

The outlines in `models.geojson` end 0.2 m behind these edges at the three doors, so that the pavement overlaps the top steps.

## Train alignment

Each row runs southwest to northeast. Track rows include both 25 m running tunnels. Edge rows span the usable island only. The distance from each centre to its edge is 1.55 m. The space between inside rail faces is 1.435 m. Continue the alignment beyond the ends before adding trains.

| BNG line | Start | End |
|---|---|---|
| 1 centre | 529452.957 175305.453 | 529622.805 175392.819 |
| 1 edge | 529482.122 175318.712 | 529601.283 175380.005 |
| 2 centre | 529455.930 175299.673 | 529625.778 175387.038 |
| 2 edge | 529483.678 175315.688 | 529602.838 175376.982 |

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium versions from the London extract. GDAL used OSTN15. The first corner of way 4718588 matched the generated building at (540646.720,175955.286).

- Entrances n4503057018 v4, n4503057019 v4 and n4503057076 v5. Buildings w453592544 v8 and w453592545 v14. Stairs w453592523 v4, w453592524 v4 and w453592534 v3.
- Passages w453592532 v3 and w453592533 v8. Escalator w453592535 v10. Lower paths w453592536 v3 and w453592537 v1. Final stair w453592538 v1.
- Platforms w453592539 v7 and w1385981775 v1 share a boundary. Track ways w689129020 v34 and w689129018 v43 show the orientation. Their mapped spacing leaves too little train clearance. I used parallel tracks 6.5 m apart along the platform bearing and extended the mapped 35 m island to an estimated 134 m by 3.4 m. Real curves, stopping points and tunnel sections need survey data.
- The west frontage follows an estimated curve between the doorways. The rear stair enclosure and east canopy are squared off. The hall, gates, paired escalators, dimensions of the split lower passage and furnishings are inferred. No reference confirmed a fixed stair beside the escalators. A tiled core divides the lower routes before they rejoin at the island stair. The blind side branch has an estimated length and purpose. The east connecting passage opens into a wider hall here than in the diagram. The building next to the dome is outside this model.

## Train stops and tunnel connections

`tracks.json` gives [easting, northing, rail top ODN] in metres, in travel order. Each line goes from the entry cap to the near platform end, the far platform end and the exit cap. The estimated `stop` is the **train midpoint** at the middle of the 134 m island. The lengths, straight alignments, elevations and stops are model choices. The stops are not surveyed stopping marks.

OSM ways 689129020 v34 and 689129018 v43 both have `oneway=yes`. The first runs northeast beside platform 1 (northbound). The second runs southwest beside platform 2 (southbound). The island is on the right for both drivers. Door sides follow from this geometry.

The extension planes are perpendicular to the horizontal vector (31.3, 16.1) in BNG, facing southwest at the first end and northeast at the other. The arch centres below are 1.46 m above rail level, at **1.28 m ODN** (-20.72 m from street). Coordinates are rounded to 1 mm.

| Platform | Southwest centre E, N | Northeast centre E, N |
|---|---|---|
| 1 | 529452.957, 175305.453 | 529622.805, 175392.819 |
| 2 | 529455.930, 175299.673 | 529625.778, 175387.038 |

Each opening has a semicircular crown of radius 1.91 m over vertical sides 1.83 m high. The flat invert is at -0.55 m ODN. Width is 3.82 m, total height 3.74 m and the crown reaches 3.19 m ODN. For an exact join, use the unit transverse vector (-16.1, 31.3) divided by its length. From each centre offset by -1.91 cos(t) along that vector and +1.91 sin(t) vertically for t from 0 to π in 20 equal segments (10 in the solid). Continue both ends straight down to the bed. A circular continuation needs a transition below the arch centre. Remove the call to `tunnel_caps` when connecting the next section.

## Commons references

Only shapes and colours were used. No image is embedded.

- [West entrance](https://commons.wikimedia.org/?curid=5680764) and [east entrance](https://commons.wikimedia.org/?curid=5680773), Sunil060902, 2009-01-01, CC BY-SA 3.0.
- [Interior](https://commons.wikimedia.org/?curid=92084808), TheFrog001, 2020-07-05, CC0.
- [Ceiling window](https://commons.wikimedia.org/?curid=151324024), Robin Sones, 2019-09-18, CC BY-SA 2.0.
- [Island platform](https://commons.wikimedia.org/?curid=117713133), Simon from London, 2021-10-26, CC BY 2.0.
- [Looking south](https://commons.wikimedia.org/?curid=4768313), Sunil060902, 2008-09-11, CC BY-SA 3.0.

## Reproduce

From the root in the Nix shell, run the following commands.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/clapham-common-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

The two solids together use ramps over the visible steps. Seven lines across 1.2 m sampled every 75 mm or less from all three entrances through one gate and escalator to the island, then within 10 mm of both edges. 24,017 samples passed. Minimum headroom was 2.457 m and the largest sampled height change was 46 mm. This checks the combined solids in isolation. The revised files still need an Engine retest and train clearance check.

A standalone visibility check placed cameras 1.62 m above the floor at 413 positions on the stairs, in the halls, on the island and along both tracks. It cast 16,384 directions around each camera against front faces. Only the three street exits were masked. No sampled ray escaped either the detailed or the solid pair.
