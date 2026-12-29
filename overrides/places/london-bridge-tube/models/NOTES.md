# London Bridge Underground

All GLBs share E532700 N180200 at 4.45 m ODN except the west stair pair at 5.25 m ODN, axes east, up and south. Load the parts together. Each has underground in asset extras, a matching walkable solid and a separate lamp material in the detailed model. No national rail building or street shelter is included.

## Openings for the host models

Dimensions are metres. Each centre below is on the threshold. The width runs across the stated inward direction. Reserve 3.20 m clear above the floor for each opening. The model fits a plain 2.87 m high lintel inside. Widths and jamb directions are estimates. Buildings stay in place. Their walls need these openings before map integration.

| Entrance and OSM node | Host way | Easting | Northing | Inward | Width | Floor ODN |
|---|---|---:|---:|---|---:|---:|
| A Tooley Street 12228351762 v4 | 140152277 v26 | 532863.14 | 180280.82 | south | 4.00 | 5.93 |
| B 4779511335 v4 | 140152277 v26 | 532888.84 | 180249.73 | west | 4.30 | 4.45 |
| C 12228351777 v1 | 140152277 v26 | 532888.73 | 180237.38 | west | 4.00 | 4.45 |
| D 2869216633 v5 | Joiner Street 140081197 v16 | 532885.46 | 180230.08 | north | 3.60 | 4.45 |
| Shard Arcade 2869215804 v5 | bus deck 282348817 v7 | 532859.81 | 180235.83 | north | 4.00 | 4.45 |
| K Borough High Street East 3134220947 v11 | 90650957 v8 | 532689.36 | 180180.64 | (0.754315, −0.656513) | 3.88 | 5.30 |

A to C are in railway building part w1380025088 v4. B and C are internal openings. D is on Joiner Street w140081197 v16 outside the mapped railway footprint. OSM describes it as under the bus station but supplies no enclosing building way there. The arcade follows w282998378 v6. Keep those pedestrian routes open. The plain railway gate spans E532871.56 to E532875.56 at N180203.54, floor 4.45 ODN. Remove the barrier at the south end of the Tube model and the wall behind it to join the 4.00 m wide, 3.20 m high passage. The gate is under the bus deck w282348817 v7. The railway route w607928765 v6 continues southeast from this crossing. Modeller owns the route from there.

L is the open stair w1367092360 v2 from E532649.76 N180174.09 towards E532659.79 N180179.61. The clear width is 3.60 m. The upper 6.90 m is open to the sky. No host facade is required. The sill is 5.25 m ODN against pavement at 5.20 to 5.30 m. The 38 risers descend 6.40 m to the unchanged hall at −1.15 m ODN. The flight extends 0.80 m into the landing.

## Evidence and decisions

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Extracted with osmium and transformed with OSTN15 to EPSG:27700. Tube station n5182456569 v10. [EA 1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc), © Environment Agency 2022, OGL v3. Main doors sample 4.40 to 4.51 m, A 5.93 m and K 5.17 m. A and K rise 1.48 and 0.75 m above the main floor.

The [TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-hijklm-14683/) supplies connections only. The [depth table FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 80.4 Northern and 76.8 Jubilee above LU datum. Subtract 100 for ODN. The notes discuss rail level variations. By project convention these set the edges and the rail tops are estimated 0.98 m lower. [TfL monitoring report, table 1](https://tfl.gov.uk/api/document/stationdustmonitoring1.file?id=84cfce7f-03ce-419e-bb8e-d55e97e835a7&type=document#page=6) supplies platform directions.

The main hall follows w1321475440 v3 and w1321475439 v3. Gates and columns are estimated. The west hall is −5.60 m relative (−1.15 ODN), served by w1321481670 v7 and w1321481671 v8. Escalators w1321481672 v5, w1321481673 v4 and w1321481674 v7 lead to the upper Northern passages at −18.60 m (−14.15 ODN). The runs combine plausible slopes and flat approaches. Service rooms, working lifts and emergency exits are omitted.

The old platform forms a 7.40 m wide concourse. Three pairs of mapped connections w1321481677 v2, w1321481678 v2 and w1321488212 v4 inform six cross passages on each side. Their spacing is estimated. Platforms 1 and 2 are w1321481686 and w1321481663 v7, with position warnings. Bank branch tracks w310021136 v12 and w139434393 v23, stops n13411781738 v1 and n1612769161 v10. The parallel model axes approximate the mapped alignments. Train stops are berth midpoints, not surveyed marks. Blend the capped ends into the mapped curves.

## Jubilee line

The main escalator w1321483926 v3 descends from the Joiner Street end of the ticket hall to a landing 14.60 m below street (−10.15 ODN). A second bank follows w1321483935 v3 towards the platforms. The western escalator w1321483937 v6 runs directly from the Borough High Street hall. The interchange branches off the inward Northern approach at −14.15 ODN. A 17.60 m flight drops to the Jubilee level. Mapped w1321483938 v4 and w1321483939 v3 and the layout inform the connection. Its position, turns and the number of intermediate flights are simplified. The lift fronts are closed. The upper and lower lift lobbies do not represent a working lift shaft.

Platform 3 westbound uses w1321492347 v5 with stop n1274099221 v10. Platform 4 eastbound uses w1321492346 v6 with stop n8895043623 v2. OSM marks the track geometry as interpolated. The model uses parallel axes 19 m apart and moves the berth centres east to separate the vaults at the Northern crossing. The western running tunnels end before the crossing. The Jubilee edges are deliberately 0.80 m below the table value of -23.20 m OD. The final approaches absorb the difference. The western extensions cross the northbound Northern track near E532711 N180195 and E532698 N180176. Rails at -24.98 m and -20.58 m OD give 4.40 m separation at both crossings.

The closed screens adapt the Waterloo door bays with 35 pairs of leaves across 141 m. Their pitch, seat positions and equipment widths are estimates. The map supplies the glass shader. The solid has a continuous barrier at the screen. Before boarding, match door positions to the train and open the barrier and visible leaves together.

## Commons references

Used for form and colour only. No photos, logos or lettering are embedded.

- [Tooley Street](https://commons.wikimedia.org/?curid=4581999), [northbound looking south](https://commons.wikimedia.org/?curid=4582065) and [southbound looking north](https://commons.wikimedia.org/?curid=4582058), Sunil060902, 2008-08-17, CC BY-SA 3.0.
- [Borough High Street](https://commons.wikimedia.org/?curid=4734243), Sunil060902, 2008-09-06, CC BY-SA 3.0. [East exit](https://commons.wikimedia.org/?curid=157090588), julietkemp, 2007-07-09, CC BY 2.0.
- [Under the viaduct](https://commons.wikimedia.org/?curid=106158126), N Chadwick, 2010-08-25, CC BY-SA 2.0. [Escalators](https://commons.wikimedia.org/?curid=122412070), N Chadwick, 2013-07-07, CC BY-SA 2.0.
- [Concourse](https://commons.wikimedia.org/?curid=139112183), Ben Brooksbank, 2009-10-12, CC BY-SA 2.0.

- [Westbound looking east](https://commons.wikimedia.org/?curid=4852418) and [eastbound looking west](https://commons.wikimedia.org/?curid=4852412), Sunil060902, 2008-09-23, CC BY-SA 3.0.
- [Screen doors](https://commons.wikimedia.org/?curid=133594544), Tom Page, 2011-03-26, CC BY-SA 2.0. [Subterranean passage](https://commons.wikimedia.org/?curid=139111264), Ben Brooksbank, 2009-10-12, CC BY-SA 2.0.

The black Jubilee sign faces are stored in the interchange mesh to leave the eighth platform material for the removable tunnel caps. Their positions and colour are unchanged.

## Track connections

Each tracks.json point is easting, northing and rail top ODN in travel order. Doors are relative to the driver. The edge lies 1.55 m on that side.

| Platform | Doors | Edge from street / ODN | Rail ODN | Entry E, N | Exit E, N | Arch centre ODN |
|---|---|---|---|---|---|---|
| 1 | left | -24.05 / -19.60 | -20.58 | 532697.487, 180176.540 | 532806.325, 180333.496 | -19.12 |
| 2 | left | -24.05 / -19.60 | -20.58 | 532772.513, 180365.460 | 532663.675, 180208.504 | -19.12 |
| 3 | right | -28.45 / -24.00 | -24.98 | 532910.000, 180176.500 | 532719.000, 180176.500 | -23.52 |
| 4 | right | -28.45 / -24.00 | -24.98 | 532719.000, 180195.500 | 532910.000, 180195.500 | -23.52 |

The capped ends lie 25 m past the platform vaults, perpendicular to the last track segment at each end. Centre a semicircle of radius 1.91 m on the listed cap position at arch centre height. Use 20 equal angular segments (10 for solids), vertical legs of 1.83 m and a flat invert. Width 3.82 m and height 3.74 m. Remove the black faces in tube.tunnel_caps when connecting tunnels. Blend the approaches back into the mapped bends.

## Borough High Street room

Keep w90650957 v8. The door room extends 0.33 m beyond the wall at node 3134220947, centred between the two display windows in the East exit photograph. The clear area is 3.98 m wide. The 4.28 m room accommodates the raised threshold and ceiling. The floor falls 0.85 m over 5.10 m from the street at 5.30 m OD to the landing at 4.45 m OD. A separate area follows the sloping soffit until it clears the underside of the building. No room cuts apply to the railway station.

The Tooley Street stair rises above the ticket hall level, so its upper end keeps the ground below it. The Borough High Street cut includes the hall and escalator head with a 35 mm inset. Its third coordinate gives the ground height in metres OD. The escalator cuts widen only below the raised skirtings.

## Ground cuts

Use these EPSG:27700 rings from models.geojson. Close each back to its first point.

models/ticket.glb

```
532875.420 180207.532
532875.420 180203.680
532871.700 180203.680
532871.700 180208.468
532878.140 180220.468
532878.140 180230.220
532876.140 180230.220
532876.140 180235.970
532873.060 180235.970
532873.060 180227.120
532864.140 180227.120
532864.140 180235.970
532843.140 180235.970
532843.140 180253.860
532855.140 180253.860
532855.140 180268.860
532867.860 180268.860
532867.860 180253.860
532885.860 180253.860
532885.860 180252.860
532888.700 180252.860
532888.700 180240.140
532888.590 180240.140
532888.590 180230.220
532881.860 180230.220
532881.860 180219.532
```

models/ticket.glb

```
532842.800 180242.350
532840.700 180242.350
532840.700 180242.480
532835.000 180242.480
532835.000 180237.520
532840.700 180237.520
532840.700 180237.650
532842.800 180237.650
```

models/ticket.glb

```
532842.800 180249.620
532840.700 180249.620
532840.700 180250.480
532835.000 180250.480
532835.000 180245.520
532840.700 180245.520
532840.700 180246.380
532842.800 180246.380
```

models/borough.glb

```
532690.637 180182.054 5.294
532698.902 180174.861 4.450
532701.061 180169.504 4.450
532699.463 180167.028 4.450
532696.506 180162.917 4.450
532693.640 180164.978 4.450
532694.183 180165.733 4.450
532690.635 180168.284 4.450
532690.133 180167.586 4.450
532685.562 180170.873 4.709
532688.417 180174.843 4.784
532692.988 180171.556 4.450
532692.486 180170.858 4.450
532696.034 180168.306 4.450
532696.611 180169.109 4.450
532692.639 180175.261 4.450
532688.136 180179.180 5.294
```

models/west.glb

```
532650.609 180172.548
532648.911 180175.632
532654.956 180178.959
532656.654 180175.875
```

models/jubilee-hall.glb

```
532866.270 180226.780
532866.270 180224.680
532866.140 180224.680
532866.140 180218.980
532871.100 180218.980
532871.100 180224.680
532870.970 180224.680
532870.970 180226.780
```

## Rebuild and walk

From the project root in the Nix shell run

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/london-bridge-tube/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

The brick arch at A and shopfront bays at K are shallow surrounds. The host buildings retain the viaduct and upper floors. Both main hall ceilings are estimated at 4.15 m.
