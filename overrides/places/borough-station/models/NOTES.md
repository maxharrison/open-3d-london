# Borough

Load station, spiral, passage, northbound and southbound together. Their five matching solids carry the walkable floors. Origin E532500 N179700 at 4.43 m ODN, axes east, up and south. Every GLB has underground in asset extras. Only lights use lamp.

## Heights

| Surface | From street (m) | ODN (m) |
|---|---:|---:|
| Drum cap | 9.19 | 13.62 |
| Plant screen | 8.32 | 12.75 |
| Main roof | 5.18 | 9.61 |
| Ticket hall | 0 | 4.43 |
| Lower lift hall and bridge | -13.33 | -8.90 |
| Platform 1 northbound | -16.53 | -12.10 |
| Northbound rail | -17.51 | -13.08 |
| Platform 2 southbound | -19.23 | -14.80 |
| Southbound rail | -20.21 | -15.78 |

The [EA 1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gives 4.431 m at E532422 N179748. The [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) gives 9.771 m there and 12.713 m at E532416 N179754. © Environment Agency 2022, OGL v3.

[TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) lists 87.9 northbound and 85.2 southbound. Subtract 100 m for ODN. The notes describe variations in rail level. By project convention the values set platform edges with rail tops estimated 0.98 m below. The approximate depths printed on the layout put the platforms in the opposite vertical order. The table takes precedence here.

## Evidence and decisions

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. IDs and versions from osmium, EPSG:27700 via OSTN15. Station n6797794418 v37, entrance n1155201774 v2 and building w99929048 v9. The entrance sits at the centre of the short street face. Roof plant, curved drum, ceramic bands, windows and canopy are approximations from the street photo and heights.

The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-ab-14630/) supplies connectivity only. The lift fronts stay closed. The walk descends 70 treads in 3½ turns, crosses the lower lobby and branches to flights of 18 and 33 steps at opposite ends of the staggered platforms. The spiral solid uses a segmented ramp. No interior passages or platform outlines were available in the extract. The gate line, lift placement, spiral dimensions, lower concourse, steps and vault lengths are estimates. Service rooms are omitted.

The Bank branch runs north to London Bridge on w310021136 v12 and south to Elephant & Castle on w139434393 v23. The stop nodes n13410791417 v2 and n1807593699 v39 are only 0.84 m apart in plan by the station entrance. They cannot serve as train midpoints here. The model separates the axes by 7.70 m under the concourse and approximates the mapped bends with 800 m and 300 m radii. These and the 134 m train berths need survey checks. Allow a transition to the mapped lines outside the caps.

Each tracks.json row gives BNG easting, northing and rail top ODN in travel order. The stop is the estimated train midpoint. Offset the centreline 1.55 m towards the doors for the platform edge. Door sides are relative to the driver, based on the platform photos.

## Tunnel connections

| Platform | Doors | Entry cap E, N | Exit cap E, N | Rail ODN | Arch centre ODN |
|---|---|---|---|---:|---:|
| 1 | left | 532308.714, 179627.909 | 532444.723, 179761.501 | -13.08 | -11.62 |
| 2 | right | 532519.534, 179899.023 | 532430.426, 179732.938 | -15.78 | -14.32 |

Each cap is perpendicular to the adjacent end segment of its track in tracks.json. The semicircle above each listed centre has radius 1.91 m, with 20 equal angular segments from 0 to π, 10 in the solid. Continue down 1.83 m on each side to the flat invert. Width 3.82 m, height 3.74 m. The end tunnels extend 25 m beyond the vault. Remove the corresponding black faces in tube.tunnel_caps when joining tracks.

## Ground cut

Replace w99929048. Use this single BNG ring from the station entry, inset 0.20 m. Close it back to the first point. Both the station and spiral must load for floor coverage.

```
532419.941 179744.398
532406.401 179753.314
532410.936 179763.644
532420.534 179759.877
532422.366 179758.248
532423.376 179756.071
532424.338 179753.677
532424.164 179750.935

```

## Commons references

Shape and colour only. No photographs, logos or lettering are embedded.

- [Street](https://commons.wikimedia.org/?curid=4734227) and [southbound looking north](https://commons.wikimedia.org/?curid=4728196), Sunil060902, 2008-09-06, CC BY-SA 3.0.
- [Northbound looking south](https://commons.wikimedia.org/?curid=4728153), Sunil060902, 2008-09-05, CC BY-SA 3.0.
- [Lift lobby](https://commons.wikimedia.org/?curid=500766), Chris McKenna (Thryduulf), 2006-01-06, CC BY-SA 4.0.
- [Stairwell](https://commons.wikimedia.org/?curid=144230483), Rossographer, 2019-05-14, CC BY-SA 2.0.

## Checks

From the repository root in the Nix shell, run the following.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/borough-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```
