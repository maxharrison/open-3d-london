# Stockwell

Load station, northbound and southbound together, with the corresponding three solids. The shared origin is E530500 N176500 at 6.93 m ODN. GLB axes are east, up and south. All six assets have underground set in asset extras. Only lights use lamp.

## Levels

| Surface | From street (m) | ODN (m) |
|---|---:|---:|
| Corner parapet | 9.65 | 16.58 |
| Main roof | 8.90 | 15.83 |
| Hall | 0 | 6.93 |
| Intermediate passage | -10.73 | -3.80 |
| Platforms 1 and 2 | -14.73 | -7.80 |
| Platforms 3 and 4 | -14.53 | -7.60 |
| Northbound rail | -15.71 | -8.78 |
| Southbound rail | -15.51 | -8.58 |

The [EA 1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gives 6.927 m at E530476 N176486. © Environment Agency 2022, OGL v3. The [TfL depths table, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 92.2 and 92.4 m for each line. Subtract 100 m for ODN. The notes mention rail levels and small variations. This model uses the published levels for the platform edges and estimates the rail tops at 0.98 m lower.

## Plan and evidence

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium IDs and versions from the London extract. GDAL used OSTN15 for EPSG:27700.

- Station n181662604 v52, entrance n3279462723 v3 and building w171296972 v5. The front wall straightens two intermediate points. The doorway widths, second opening, roof, window heights, shops and hall fittings are estimates.
- The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-nopqrs-14715/) informs the connections only. The direct bank leads to the northbound interchange. A second bank leads to a passage over the tracks with stairs to platform 2 and two flights to the southbound pair. The mapped banks w1331108737 v1 and w1331108750 v2 are shortened and shifted to keep the slopes near 28 and 29 degrees. The direct bank has mixed conveying tags. Both lanes use static treads. Stairs w1331108762 and w1331108765 v1 guide the southbound connections. The intermediate landing and third flight are inferred. Corridor ways in the 1331108731 to 1331108764 group locate the interchange openings.
- Platforms 1 to 4 use w1331108734 v3, w1331108758 v2, w1331108738 v3 and w1331108754 v2. Stops n4264061864 v6, n6464495263 v3, n7223822385 v2 and n4264061863 v5 help identify tracks. Northern ways w689129020 v34 and w689129018 v43 and Victoria ways w1461848578 v3 and w17542118 v18 give bearings. Direction follows the platform names and track order. The tracks are straightened and spaced for clearance. The 134 m stopping lengths, seven metres of extra vault at one end, train midpoint stops, rail offset and tunnel sections are model choices. Cross passages align in pairs where mapped openings differ slightly.

## Ground opening

Replace way 171296972. Cut the following single BNG ring from the station entry, closing back to the first point. It is inset 0.22 m from the model walls. The threshold and floor overlap the pavement.

```
530445.956 176516.485
530482.159 176498.056
530470.763 176477.021
530468.437 176478.322
530466.197 176479.562
530458.788 176483.663
530456.425 176484.436
530454.578 176481.073
530452.224 176481.640
530452.733 176478.251
530447.230 176476.759
530444.732 176485.197
530442.545 176479.773
530429.230 176486.406
530433.986 176498.268
```

## Train connections

Each row in tracks.json runs in travel order. Points give easting, northing and rail top ODN in metres. The stop is the train midpoint. Doors are relative to the driver. The edge is 1.55 m from the track centre on that side.

| Platform | Line | Doors | Entry cap E, N | Exit cap E, N | Arch centre ODN |
|---|---|---|---|---|---:|
| 1 | Victoria | right | 530364.544, 176316.550 | 530469.594, 176476.067 | -7.32 |
| 2 | Northern | left | 530400.971, 176336.864 | 530506.021, 176496.380 | -7.32 |
| 3 | Northern | left | 530513.629, 176499.751 | 530408.579, 176340.235 | -7.12 |
| 4 | Victoria | right | 530525.856, 176483.318 | 530420.806, 176323.801 | -7.12 |

All eight end planes are perpendicular to the BNG unit vector (0.55, sqrt(1 - 0.55²)). At each listed centre use the same 1.91 m radius semicircle as Clapham, sampled at 20 equal angles from 0 to π (10 in the solid). Continue vertically down 1.83 m to a flat invert. Width 3.82 m, height 3.74 m. Running tunnels extend 25 m at each end. Remove the corresponding black faces in tube.tunnel_caps when joining the next section.

## Wikimedia Commons references

Used for shape and colour only. No photos, signs with text or logos are embedded.

- [Building](https://commons.wikimedia.org/?curid=92202233), TheFrog001, 2020-07-05, CC0.
- [Corner](https://commons.wikimedia.org/?curid=5376322), Sunil060902, 2008-12-01, CC BY-SA 3.0.
- [Escalators](https://commons.wikimedia.org/?curid=110725118), Robin Sones, 2011-11-29, CC BY-SA 2.0.
- [Northern northbound](https://commons.wikimedia.org/?curid=4605671), [Northern southbound](https://commons.wikimedia.org/?curid=4605643) and [Victoria northbound](https://commons.wikimedia.org/?curid=4605666), Sunil060902, 2008-08-21, CC BY-SA 3.0.

## Rebuild and check

From the repository root in the Nix shell, run the following.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/stockwell-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

The combined solids passed 47,257 samples along 1.2 m strips from both doorways to the four edges, through the five direct links and down the additional platform 2 flight. Minimum overhead clearance was 3.092 m and maximum sampled rise was 43 mm. A separate visibility scan tested 16,384 directions from each of 1,228 positions with just the street doors masked. No rays escaped either set. Both floors cover the ground cut. These are standalone checks. The pavement join and train clearances still need a test in the map.
