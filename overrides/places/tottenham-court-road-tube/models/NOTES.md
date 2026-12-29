# Tottenham Court Road

Run station.py with overrides/tools on PYTHONPATH, refresh the hashes in models.geojson and run check.py. Positions are metres east and north from 529800, 181400 in EPSG:27700. Heights are relative to 25.5 m ODN, between the two Environment Agency terrain samples. Geometry is original. Photos inform shape and colour only.

## Centre Point entrances and ticket hall

The two pavilions replace OSM way 628699078 v7 and its three parts, including plaza slab 1149508484 v1, in a single correction. Entrances 3 and 4 follow nodes 5461196611 v6 and 5461199022 v8. Ways 1149508486 v2 and 1149508485 v1 give heights of 9 and 15 m and opposite roof falls of 6 and 10 m. The model straightens the folded footprints, uses transparent glazing over solid collision faces and omits the signs. It approximates the mullions, roof edges and lower entrance screens. See the [street entrance](https://commons.wikimedia.org/?curid=153088921), N Chadwick, 2019-11-28, CC BY-SA 2.0, and [view across the junction](https://commons.wikimedia.org/?curid=135724076), Christopher Hilton, 2016-12-22, CC BY-SA 2.0.

OSM ways 567293535, 567293538, 567293460, 567293466 and 567293555 v6 inform the stairs, escalators and broad ticket hall. Its 7.6 m depth, rectangular plan, gates, ticket machines and lighting grid are estimates. The [entrance interior](https://commons.wikimedia.org/?curid=128558374), Matt Harrop, 2015-03-22, CC BY-SA 2.0, guides finishes only. Original fields of upright and inclined black bars stand in for the wall artwork. Lifts, the other street exits and back rooms are omitted.

Both fixed stairs, all four moving lanes and the gates passed 17,598 walk samples. The minimum clearance was 3.14 m. Both model sets intercepted all 1,024 rays from 162 viewpoints with only the street doors masked.

Chrome walked from both pavements down the fixed stairs to 17.90 m ODN with a clean console. The central handrails divide the escalator lanes at the top.

## Northern line

Ways 567293143 v12 and 567293141 v11 locate platforms 3 northbound and 4 southbound. The model straightens them and extends their usable length to the shared 134 m stopping length. The centre is 529844.00, 181290.86. TfL's [station depths](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) give 94.3 in both directions, or −5.70 m ODN. Estimated rail height is −6.68 m ODN. The centre lines are 17 m apart at the station. Blending the cap tangents back to OSM 110283008 and 230065330 at 1 m intervals over the first 50 m leaves at least 5.65 m.

The access simplifies escalators 567293493, 567293496 and 567293500 and the intermediate circulation into a straight 38 m bank between the vaults. Three level passages replace the short stairs around 567293424, 567293425 and 567293426. The model omits the small changes in platform curvature, additional north-end links, signs and temporary displays. The colour fields in the passage are an original arrangement of small rectangles. No artwork was traced or sampled.

- [Northern platform](https://commons.wikimedia.org/?curid=143939670), Sunil060902, 2024-01-12, CC BY-SA 4.0.
- [Colour reference](https://commons.wikimedia.org/?curid=138153325), Matt Brown, 2023-09-20, CC BY 2.0.
- [Tiled passage](https://commons.wikimedia.org/?curid=160699757), Bryn Holmes, 2020-10-12, CC BY-SA 2.0. This is a finish reference, not a location match.

The Northern-only check before shortening the bank covered 55,706 samples across 1.2 m strips with at least 3.14 m headroom and at most 74 mm rise. Both meshes intercepted all 2,048 rays from each of 544 viewpoints, including the tracks. The platform model has 30,530 triangles and its solid has 552.

Chrome walked the full bank from the ticket hall to −5.70 m ODN. The two platform views and the passage reached that floor level. The real platform photo shows more curvature and a tighter lighting grid. The model has flat sign panels, a straight vault and a rectangular connecting passage.

## Central line

OSM platforms 567293144 v9 and 567293142 v6 and running ways 110285552 and 150893505 give the heading and position. The model uses a straight pair and five short cross passages. TfL gives 100.2 in both directions, or 0.2 m ODN. The rails are at −0.78 m ODN. A 50 m blend back to OSM leaves 11.96 m between the approaches and 5.90 m vertically at the Northern crossings.

The turn from the ticket gates and single 36 m bank combine the separate landings and escalators on ways 567293568, 567293575 and 567293582. There is no direct lower-level shortcut between lines. The white vault and green tile bands take their colours from the [westbound platform looking east](https://commons.wikimedia.org/?curid=4428106), Sunil060902, 2008-07-22, CC BY-SA 3.0. This predates the rebuild and is a finish reference only. The rectangular colour fields in the cross passages are new.

The combined routes passed 94,157 walk samples with 3.14 m minimum clearance and 74 mm maximum rise. The ray check sampled 931 positions on both meshes.

## Elizabeth line

OSM 1465435092 v2 and 1465435093 v2 place A eastbound and B westbound. The two 216 m faces follow the average directions of tracks 1300523921 to 1300523924. The straighter east end of A sits about 5 m south of the map so its approach clears the Northern bank. The shared temporary tunnel profile and black caps remain at each end. Platform height 5.30 m ODN is an estimate. The TfL table predates these platforms. The model uses the relative order of OSM levels and the mapped escalator runs. This is a simplified railway section with Tube-sized approach bores. The glass screens are fixed, with estimated spacing.

The new hall replaces way 1208105511 v2. Its door faces east at node 9041881190 v3, 529570.2, 181308.5. The 26 m ODN floor and 33.6 m roof follow Environment Agency terrain and surface samples. Its dark fins, door width, simplified rectangular footprint and service ducts are estimates. The available Dean Street photos look up the escalators, so they do not establish the outside elevation. Ways 1465431948, 1465431976, 1465431980 and 1465431956 inform the two banks. The long gallery and ten cross passages simplify ways 1465431946, 1465431953, 1465431955, 1465431972 and 1465431978. The model uses the paid hall for interchange with the Northern line and omits the secondary links to the south end.

- [Platform A](https://commons.wikimedia.org/?curid=133412901), ShoreditchHighStreet, 2022-05-24, CC BY-SA 4.0.
- [Dean Street looking up](https://commons.wikimedia.org/?curid=151749640), Matt Brown, 2024-08-21, CC BY 2.0.
- [Exit bank](https://commons.wikimedia.org/?curid=146026529), Matt Brown, 2024-02-28, CC BY 2.0.
- [Escalators](https://commons.wikimedia.org/?curid=158124653), Roy Katzenberg, 2023-04-21, CC BY 2.0.
- [Rounded lining](https://commons.wikimedia.org/?curid=168239929), Jeremy Bolwell, 2024-06-17, CC BY-SA 2.0.

The full walk after shortening the Northern bank covered 201,404 samples with 92 mm maximum rise and 3.14 m minimum clearance. Both ray checks passed at 1,883 viewpoints with 1,024 directions. Track checks over the 50 m blended approaches gave 5.65 m minimum lateral separation for level pairs and 5.90 m vertically at crossings. The eastbound extension passes above the shortened Northern bank. The extension heights and blending are estimates.

The Dean Street hall already replaces way 1208105511 v2. There is no
ordinary building to cut at that entrance.
