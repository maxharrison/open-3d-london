# Oval

Load station and platform together with both matching solids. The shared origin is E531200 N177500, street level 4.50 m ODN. Axes are east, up and south. The four files carry underground in asset extras. Only the lights use lamp.

| Surface | From street (m) | ODN (m) |
|---|---:|---:|
| Corner parapet | 6.65 | 11.15 |
| Rooflights | 5.82 | 10.32 |
| Main roof | 5.12 | 9.62 |
| Ticket hall | 0 | 4.50 |
| Lower hall and platform 1 | -14.60 | -10.10 |
| Platform 2 | -17.80 | -13.30 |
| Underpasses | -18.90 | -14.40 |
| Northbound rail | -15.58 | -11.08 |
| Southbound rail | -18.78 | -14.28 |

The [EA 1 m composite DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gives 4.499 m at E531154 N177581. The [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) gives 9.41 to 10.31 m on the roof. © Environment Agency 2022, OGL v3.

[TfL depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 89.9 northbound and 86.7 southbound. Subtract 100 m to convert London Underground Datum to ODN. The notes discuss rail wear and variations. The model assigns the table values to the platform edges and estimates the rail top 0.98 m below each edge.

## Plan and estimates

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium versions from the London extract. GDAL transformed the points to EPSG:27700 using OSTN15.

- Station n21507733 v47, entrance n1964240596 v7 and building w185755086 v4. Two intermediate points are straightened along the long facade. Roofs w225127271 v1 and w225127272 v1 and canopy w225127278 v4 are included in the replacement. The raised corner parapet follows the 2008 and 2020 photos. Its height is estimated. The canopy uses a solid light surface in place of glass. The second entrance position, doorway widths, fittings and finishes inside the hall are estimates.
- The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-nopqrs-14715/) supplies the connections only. OSM gives no indoor route. Two static escalators descend about 29 degrees to the north end of platform 1. Both ways to platform 2 descend 24 steps, run beneath the upper track and rise six steps to the lower platform. The extra 1.10 m dip is a clearance allowance in this model. The flights, intermediate heights, passage lengths and turns are inferred. The auxiliary shaft and non-public rooms are omitted.
- Platform lines w689156474 v3 and w689156473 v7 are only about 47 m long. The model extends them to 134 m and staggers their centres by 56 m. This leaves room for the two links and follows the relative position in the diagram. Both platforms lie on the northwest side of the running rails. The one-way track directions come from w689129020 v34 through stop n6464495252 v3 and w689129018 v43 through n6464495261 v3. The platform numbers follow the diagram. Stop nodes locate the tracks, not surveyed train stopping marks.

## Ground cut

Use this single ring from the station entry. Close back to the first point. The 0.20 m inset leaves pavement across both thresholds.

```
531125.860 177590.947
531129.929 177593.297
531128.069 177595.464
531135.983 177603.899
531154.805 177578.697
531155.217 177573.215
531151.215 177564.173
531143.986 177569.213
531142.306 177570.423
531139.001 177572.745
531137.611 177574.599
531131.192 177583.447
```

## Train connections

The points in tracks.json give BNG easting, northing and rail top ODN in travel order. Stops are estimated train midpoints. The platform edge is 1.55 m to the indicated side as seen by the driver.

| Platform | Direction | Doors | Entry cap E, N | Exit cap E, N | Arch centre ODN |
|---|---|---|---|---|---:|
| 1 | Northbound | Left | 531096.138, 177439.822 | 531184.902, 177608.943 | -9.62 |
| 2 | Southbound | Right | 531220.667, 177653.416 | 531131.903, 177484.295 | -12.82 |

All four planes are normal to the horizontal BNG vector (21.96, 41.84). Use a semicircle of radius 1.91 m centred at the listed height with 20 equal angular segments from 0 to π, 10 for collision. Continue vertically down 1.83 m on each side to the flat invert. Width 3.82 m, height 3.74 m. The running tunnels extend 25 m beyond the vault, which includes seven extra metres at its southwest end. Remove the corresponding black faces in tube.tunnel_caps when connecting each tunnel.

## Commons photographs

Used for form and colour only. No photographs, lettering or logos are embedded.

- [Front](https://commons.wikimedia.org/?curid=92275830), TheFrog001, 2020-07-05, CC0.
- [Building](https://commons.wikimedia.org/?curid=5343066), Sunil060902, 2008-11-29, CC BY-SA 3.0.
- [Escalators](https://commons.wikimedia.org/?curid=159349787), Mark Hillary, 2007-09-06, CC BY 2.0.
- [Northbound](https://commons.wikimedia.org/?curid=4768198) and [southbound](https://commons.wikimedia.org/?curid=4768211), Sunil060902, 2008-09-11, CC BY-SA 3.0.

## Checks

Run from the repository root in the Nix shell.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/oval-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

The solids passed 20,251 samples across 1.2 m strips from the two entrances to platform 1 and from the landing through both lower links to platform 2. Minimum headroom was 2.50 m and maximum sampled rise was 42 mm. The lamps in the low links leave 2.41 m. With just the street openings masked, 16,384 directions at each of 881 positions gave no escaping rays in either set. Both floors cover the cut. The street join and train clearances still need a map test.
