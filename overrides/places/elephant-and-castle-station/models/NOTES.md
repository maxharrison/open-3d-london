# Elephant & Castle

All parts share E532000 N179100 at 3.45 m ODN. Axes are east, up and south. Load each hall together with its spiral for continuous floor coverage. All GLBs carry underground in asset extras. The lamp material is reserved for lights. The lifts have closed doors.

## Northern line

The two B entrances serve the existing glazed building. The model follows the rounded street end, blue canopy and stepped roof. The adjacent redevelopment and proposed replacement entrance are omitted. [TfL’s 2026 plan, page 46](https://content.tfl.gov.uk/2026-business-plan-acc.pdf#page=46) describes the new passenger tunnels as future work.

The [EA DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gives 3.37 and 3.26 m at the street doors. The [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) gives 14.90 m over the plant room. © Environment Agency 2022, OGL v3. The model uses one compromise threshold across the site. The lower roof is 6.48 m above street (9.93 ODN), upper parapet 11.67 m (15.12 ODN).

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium IDs and versions from the London extract, transformed with OSTN15 to EPSG:27700.

- Station n3660623413 v53, building w80631765 v12, B entrances n5455869571 v7 and n5455869579 v6, lift nodes n13017719337 and n13017719347 v1.
- The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-cdefg-14651/) supplies connectivity only. Mapped paths include w566551287 v2, w566551290 v2 and w566551393 v2. The model simplifies the two winding stair sections into one clockwise 70-step spiral in the footprint. It uses a helical ramp in the solid. The lower lobby and both bridges are 13.50 m below street (−10.05 ODN). Stair dimensions, gate lines, finishes and rooms are estimates. Both bridges run above the tracks for clearance. The mapped north interchange runs lower.
- Bank branch w110677409 v14 northbound and w566551284 v8 southbound, stops n5455868949 v5 and n1691713664 v10. The tracks are straightened and separated to 7 m so the vaults clear one another. The platform faces are outside the pair. The north bridge continues to the Bakerloo interchange.
- [Street](https://commons.wikimedia.org/?curid=4502979), [northbound looking south](https://commons.wikimedia.org/?curid=4502935) and [southbound looking north](https://commons.wikimedia.org/?curid=4502946), Sunil060902, 2008-08-04, CC BY-SA 3.0. [Redevelopment](https://commons.wikimedia.org/?curid=137859836), BORNTHISWAYMEDIA, 2023-09-20, CC BY-SA 4.0. Commons photos inform shape and colour only.

## Bakerloo line and interchange

- Building w89833584 v11, entrances A n5455870244, n5455870246 and n5455870529 v4. The street samples are 3.66 and 3.76 m ODN. The DSM gives 19.92 m over the central roof and 21.75 m near the southern facade. The model roof is 16.55 m above street (20.00 ODN), with twin pediments reaching 18.30 m (21.75 ODN). The arch spacing, projecting bays, shutter and window surrounds approximate the photos. Upper floors are solid.
- Lift nodes n5455870239 v2, n5455870240 and n5455870241 v1. The three closed doors are grouped along the east wall to keep the routes clear. The model widens and moves the spiral a few metres east from steps w566551452 through w566551458. As in the south hall, 70 steps drop to −10.05 ODN. The stair to each island-side landing drops another 9.75 m in 53 steps.
- Paths w566551390 v2, w566551406 v2 and w566551435 v2 inform the junctions. Two separate passages cross between platforms. The north one leads to the Bakerloo ticket hall. The south one reaches either Northern platform via the north bridge. The two long stair flights, bridge elevation and passage bends are estimates. The layout simplifies the short flights at the interchange.
- Stop 3 n1691713663 v12 lies on the west alignment w893849906 v5 and w184920600 v12. Stop 4 n2356332643 v7 lies on the east alignment w566551425 v7 and w893849905 v5. Both platforms dispatch north to Lambeth North. The door sides refer to departures. Reverse the order and sides for arrivals. The southeast tunnels end at black caps. No through service, points or sidings are modelled. The straight 134 m berths shift the train midpoints roughly 20 to 30 m northwest of the stop nodes to clear the Northern vaults. Check train lengths and stopping positions in the page.
- [Street](https://commons.wikimedia.org/?curid=172963877) and [platform](https://commons.wikimedia.org/?curid=172963969), N Chadwick, 2024-06-09, CC BY-SA 2.0. [Entrance detail](https://commons.wikimedia.org/?curid=197975908), Anthony Foster, 2026-07-19, CC BY-SA 2.0. [East looking north](https://commons.wikimedia.org/?curid=4728105) and [west looking south](https://commons.wikimedia.org/?curid=4728126), Sunil060902, 2008-09-05, CC BY-SA 3.0.

## Tracks and tunnel mouths

[TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) lists 84.6 and 84.7 for Northern and 80.2 for Bakerloo. Subtract 100 m for ODN. The notes discuss rail level variation. By project convention the listed levels set platform edges. Estimate rails 0.98 m below. The points in tracks.json are easting, northing and rail top ODN in travel order. Stops are estimated train midpoints. Offset the axis 1.55 m towards the doors for the edge.

| Platform | Doors | Edge from street / ODN | Rail ODN | Entry E, N | Exit E, N | Arch centre ODN |
|---|---|---|---|---|---|---|
| 1 | left | -18.85 / -15.40 | -16.38 | 531949.000, 178947.000 | 531949.000, 179138.000 | -14.92 |
| 2 | left | -18.75 / -15.30 | -16.28 | 531956.000, 179138.000 | 531956.000, 178947.000 | -14.82 |
| 3 | right | -23.25 / -19.80 | -20.78 | 531945.667, 179083.103 | 531823.392, 179229.833 | -19.32 |
| 4 | left | -23.25 / -19.80 | -20.78 | 531957.959, 179093.346 | 531835.683, 179240.076 | -19.32 |

The capped ends lie 25 m past the platform vaults, perpendicular to the last track segment at each end. Centre a semicircle of radius 1.91 m on the listed cap position at arch centre height. Use 20 equal angular segments (10 for solids), vertical legs of 1.83 m and a flat invert. Width 3.82 m and height 3.74 m. Remove the black faces in tube.tunnel_caps when connecting tunnels. Blend the approaches back into the mapped bends.

## Ground cuts

Use these EPSG:27700 rings from models.geojson. Close each back to its first point.

Replace way/80631765.

```
531962.970 178989.829
531962.970 179008.459
531963.176 179010.572
531963.722 179012.121
531964.511 179013.592
531967.959 179017.416
531969.477 179018.543
531971.235 179019.446
531972.919 179019.998
531974.756 179020.423
531976.948 179020.649
531978.269 179020.486
531978.191 178991.487
531968.242 178990.867
531968.192 178990.042
```

Replace way/89833584.

```
531924.660 179149.999
531925.177 179152.948
531926.092 179153.370
531930.877 179155.582
531930.804 179157.111
531936.872 179155.523
531937.281 179156.939
531944.664 179154.876
531944.273 179153.343
531948.515 179152.215
531946.515 179145.426
531947.603 179145.134
531945.898 179138.419
531944.215 179137.358
531941.498 179138.105
531934.187 179131.131
531926.046 179139.631
531927.526 179144.898
```

## Rebuild and walk

From the project root in the Nix shell run

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/elephant-and-castle-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```
