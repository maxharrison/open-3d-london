# Kennington

Load station, spiral, passage, northbound and southbound together with their five matching solids. They share E531600 N178300 at 3.57 m ODN. GLB axes are east, up and south. All files have underground in asset extras. Only lights use lamp.

## Heights

| Surface | From street (m) | ODN (m) |
|---|---:|---:|
| Lantern | 13.30 | 16.87 |
| Roof | 4.48 | 8.05 |
| Hall | 0 | 3.57 |
| Lower lift hall and bridge | -11.20 | -7.63 |
| 1 Charing Cross northbound | -16.67 | -13.10 |
| 3 Bank northbound | -16.47 | -12.90 |
| 2 Charing Cross southbound | -18.97 | -15.40 |
| 4 Bank southbound | -19.17 | -15.60 |

The [EA 1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gives 3.566 m at E531614 N178291. The [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) places the lantern near 17 m and the roof near 8 m ODN. © Environment Agency 2022, OGL v3.

[TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 87.1 and 84.4 for the City branch and 86.9 and 84.6 for Charing Cross. Subtract 100 m from London Underground Datum for ODN. The notes discuss variations in rail level. By project convention those values set platform edges and the rails are estimated 0.98 m below.

## Evidence and decisions

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium IDs and versions from the London extract. GDAL used OSTN15 for EPSG:27700.

- Station n21507827 v90, entrance n13177004081 v2, building w79414085 v6 and lift n13177004080 v2. The mapped lift has a warning about missing platform connections. The corner entrance is straightened. The rear yard is left open where the DSM shows ground level. The lantern, ribs, entrance arch, window bays and brickwork are approximations from photos and roof heights.
- The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-hijklm-14683/) gives the route connections only. The model uses a shared lift lobby, a bridge above both groups of tracks and four flights to five interchange links per pair. The count and placement of links, ticket hall, gate line, flights, closed lift fronts and spiral position are estimates. Auxiliary rooms and the separate service route are omitted.
- The clockwise stair drops 11.2 m in 70 treads over 3½ turns around a one metre radius core. The solid is a faceted helical ramp. Each lower flight joins an interchange midway between the two platform levels, with a 100 mm threshold on each side.
- Mapped platforms 1, 2, 3 and 4 are w110677400 v8, w110677410 v10, w110677405 v8 and w110677414 v8. Stop nodes are n1996939243 v5, n1996939224 v6, n1263322349 v8 and n1263322336 v8 respectively. Straight parallel tracks leave space for two separate platform vaults and an interchange. Actual curves, clearances, train lengths and stopping marks need checking. The model uses a 134 m stopping length and an extra seven metres of vault at one end.

## Branches and loop

The branch and direction assignments agree with the layout, OSM track names and platform photos. Doors are relative to the driver. Each tracks.json row has points in travel order, with easting, northing and rail top ODN. The estimated stop is the train midpoint. Offset the centre 1.55 m towards the indicated door side for the edge.

- Platform 1 faces Waterloo on the Charing Cross branch, w984132111 v4 and w1494625124 v1. Platform 2 receives trains from Waterloo on w329109628 v16 and w984132110 v3.
- Platforms 3 and 4 run towards and from Elephant & Castle on the Bank branch, w110677409 v14 and w110677408 v12.
- The optional loop runs from 2 to 1. From n1996931141 take w78897362 v24 to n1996931132. The one-way Kennington Loop w109851966 v17 joins n1996931161. Return on w303279101 v27 via n1996931168 to w984132111. These are OSM connections, not a service schedule. The loop field describes connectivity only. Tracks stop at the caps. The loop, turnback siding, Battersea extension and junctions are left for the page. The model straightens the approaches past some mapped junctions, so the page needs to blend the alignments before branching.

## Tunnel connections

| Platform | Doors | Entry cap E, N | Exit cap E, N | Rail ODN | Arch centre ODN |
|---|---|---|---|---:|---:|
| 1 | right | 531525.451, 178204.477 | 531620.951, 178369.888 | -14.08 | -12.62 |
| 2 | right | 531646.289, 178347.176 | 531550.789, 178181.765 | -16.38 | -14.92 |
| 3 | left | 531534.075, 178191.415 | 531629.575, 178356.826 | -13.88 | -12.42 |
| 4 | left | 531637.665, 178360.238 | 531542.165, 178194.827 | -16.58 | -15.12 |

Each cap is perpendicular to the BNG vector (0.5, sqrt(0.75)). The semicircle above each listed centre has radius 1.91 m, with 20 equal angular segments from 0 to π, 10 in the solid. Continue down 1.83 m on each side to the flat invert. Width 3.82 m, height 3.74 m. The end tunnels extend 25 m beyond the vault. Remove the corresponding black faces in tube.tunnel_caps when joining tracks.

## Ground cut

Replace w79414085. Use this single BNG ring from the station entry, inset 0.20 m. Close it back to the first point. Both the station and spiral must load for floor coverage.

```
531646.375 178283.982
531644.609 178281.058
531633.478 178287.484
531630.080 178281.608
531624.995 178284.720
531624.195 178283.259
531614.632 178289.024
531613.950 178293.021
531618.558 178300.803
531622.607 178298.299
531624.168 178297.388
531631.587 178292.869
531635.667 178290.429

```

## Commons references

Shape and colour only. No photographs, logos or lettering are embedded.

- [Building](https://commons.wikimedia.org/?curid=5322822), Sunil060902, 2008-11-22, CC BY-SA 3.0.
- [Front](https://commons.wikimedia.org/?curid=92297743), TheFrog001, 2020-07-05, CC0.
- [Charing Cross northbound](https://commons.wikimedia.org/?curid=4533706) and [Bank northbound](https://commons.wikimedia.org/?curid=4533720), Sunil060902, 2008-08-09, CC BY-SA 3.0.
- [Charing Cross southbound](https://commons.wikimedia.org/?curid=4868795) and [Bank southbound](https://commons.wikimedia.org/?curid=4868806), Sunil060902, 2008-09-26, CC BY-SA 3.0.

## Checks

From the repository root in the Nix shell, run the following.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/kennington-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

The walk tested the shared street approach, spiral, bridge, four flights to the platform edges and all ten cross passages. The five solids passed 26,040 samples across 1.2 m strips. Minimum headroom was 2.410 m and the largest sampled rise was 100 mm. A separate scan cast 16,384 directions from each of 1,341 positions with just the entrance masked. No rays escaped either set. The pavement join, spiral controls and train clearance still need a walk and ride in the map.
