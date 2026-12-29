# Bank Underground

The shared origin is E532700 N181100. The junction uses 13.55 m OD and the Cannon Street mesh uses 14.50 m OD. The road at the door fixes Cannon Street. The 10.24 m terrain sample was in the construction pit. The junction stairs share a level despite local variation of about a metre. The subway floor is 4.10 m down. Northern edges are 29.15 m below the junction and 30.10 m below Cannon Street. The 49 m escalator run has 174 fixed treads.

## Evidence and estimates

- OpenStreetMap contributors, ODbL, station n1637578440 v48. Junction stair heads in cut order are nodes 2622404466 v5, 2622404476 v5, 4861365382 v6, 5473274907 v5, 2622210364 v8, 291913900 v9, 5473274996 v4, 5473275002 v4, 5473274720 v4, 5473274739 v3, 5473274971 v4, 2869062009 v11, 1733389358 v7 and 560717337 v9. Stair runs are straightened and extended to fit 23 risers. Widths, rails and the flat entrance surround are estimates. The stair at exit 3 needs a clear 2.48 by 3.1 m opening. Host facades are outside this model.
- Cannon Street n10699155991 v4 and single-storey station w1017960348 v3. Only the public hall is represented. The irregular service footprint, side doors and roof plant are omitted. Its front and gate line are simplified.
- Northern w110364396 v20 and w467581521 v8 fix travel direction. The straightened rails pass through n5183300153 v4 and n5183300152 v6. Their lateral separation is 65.33 m. This gives unusually long links. The former platform concourse, Lombard Street approach, cross passages, gate banks, stop centres and exact platform lengths are estimates. Lifts and service corridors are omitted.
- [Upgrade chronology](https://en.wikipedia.org/wiki/Bank_and_Monument_stations). The replacement southbound platform and former platform concourse opened in May 2022, the Central interchange in October and Cannon Street on 27 February 2023. No old Northern drawing was used.
- [TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv). Subtract 100 m from LU datum. Both Northern entries are 84.4. The southbound value is provisional since the June 2022 table can reflect the earlier platform. Rail tops are estimated 0.98 m below the edge.

## Central line and interchange

- The Central platform edges are 20.05 m below the junction (93.5 LU datum). The tracks follow w42366122 v29 westbound and w150893513 v14 eastbound. Stop nodes n1655439947 v4 and n3076573909 v3 are retained. The geometry uses mitred sections. The curves are eased apart where following the linework exactly would overlap the platforms. Maximum distances from exported centre points to the mapped ways, including running ends, are 8.22 m westbound, 2.86 m eastbound, 1.86 m northbound and 4.46 m southbound. Join new tunnels to tracks.json.
- [Platform numbers and directions](https://app.tfluke.uk/tfl/stop/940GZZDLBNK) give Northern south 3 and north 4, Central west 5 and east 6. The door side is inferred from the common passage between each pair, facing in the direction of travel. The Central line photos predate the rebuild.
- OSM includes the junction escalators w308702547 v5 and w569024988 v1. Their exact runs, the lower interchange alignment, the three cross passages and the two fixed travelator belts are estimates. The east end meets the Northern platforms. Both belts rise 3.20 m over 52 m to a level deck at -12.40 m OD. The Central escalator meets this higher landing. [The tunnelling designer](https://www.dr-sauer.com/news/bank-station-capacity-upgrade-tunnelling-completes) confirms the southbound diversion and moving walks. OSM w467581521 v8 puts the diverted route under the west end of the modelled passage. No surveyed walkway profile was available. The grade is a clearance adjustment. The deck reaches full height over 13 m before the swept crossing. Even allowing 0.12 m for the floor, the gap to the tube crown at -13.18 m OD is 0.66 m. The passage ceiling at -9.20 m is below the Central invert at -8.08 m. The gate and escalator positions are adjusted to fit the accessible space.
- check.py compares conservative envelopes extending from 2.02 m outside the track to 5.42 m on the passenger side. The smallest horizontal gap is 0.401 m for Central and 54.493 m for Northern. Between levels the enclosing height ranges have 2.95 m clear. A separate check found no other part in the 2.68 m train path between 0.08 and 2.70 m above rail in either mesh.

## Waterloo & City

The 94.0 m LU datum gives a platform height of -6.0 m OD, 19.55 m below the junction. OSM edges w308698029 v7 and w308698034 v7 and tracks w569024606 v12, w569024601 v14, w1568837668 v2 and w1568837669 v2 set the alignment. Both rows describe departures towards Waterloo. The stops are estimated centres of 72 m platforms. The north-east ends have buffer stops. Do not extend trains past them.

The inclined walkways follow the direction of w310456642 v4 and w569025030 v3. The model shifts the upper landing west to clear exit 8. The paired belts are fixed, with a walking strip between. This combines the separate subway and moving walkways into one passage. The Walbrook route is omitted.

## Central tunnel clearance

The projected triangles of the detailed GLBs come closest at E532756.421 N181142.077 and E532756.231 N181142.430. The gap between their outsides is 0.4011 m. Engine revision 9ff8455 draws a single skin of radius 1.91 m with ribs inside. Sweeping this radius down both station centrelines leaves at least 7.43 m between those skins. The western and eastern mouth pairs have 9.14 and 11.80 m between their radial bounds. This check stops at the caps.

The approach audit checked 150 m along OSM at all 18 running ends. The two Waterloo & City buffer ends have no continuing track. Blending from each cap to the point 40 m along the mapped way cleared both exported meshes. Snapping back after 8 m instead clipped the adjacent Central and Monument shells. The DLR reversing track merges. Waterloo & City and District pairs locally narrow to 3.00 and 2.33 m between mapped centres. The page needs shared linings or separation there. These same-level pairs cannot use independent 3.82 m bores on the raw lines. The smallest vertical separation at a crossing between different lines was 9.20 m.

## Docklands Light Railway

OSM level -6, edges w308700674 v11 and w308700672 v11, stops n3153651162 v8 and n3153753719 v7. Tracks w308900853 v14, w308900857 v16 and w700180397/398 v5 give the direction and alignment. P10 is for arrivals, P9 for departures, as shown on the 2024 sign. Train centres are estimates using 88 m platforms. The end stubs represent overruns and approaches, not the full reversing track.

The TfL table has no DLR column. The estimated platform level is -24.80 m OD, 38.35 m below the junction. This leaves 3.05 m between the Northern and DLR vertical envelopes. The transfer escalator and three cross passages are schematic. The model uses the shared tunnel mouths and track kit. DLR rolling stock clearances and electrification need their own review before trains run.

## Monument

The District and Circle lines share two tracks, one station chamber and both platforms. Each physical track appears once per service in tracks.json. Deduplicate by station and platform when laying track. [TfL departures](https://tfl.gov.uk/tube/stop/940GZZLUMMT/monument-underground-station/) give eastbound P1 and westbound P2.

- OSM station n3076574237 v38, stops n1725359916 v8 and n18395697 v29, ways w569024797 and w569024798 v7. The shared centre curve follows the mapped pair. The centres are spaced 4.32 m apart so that the separate running linings have 0.50 m clear. The model does not reproduce full-size subsurface rolling stock or its loading gauge. The shared mouth profile is for the current page.
- The depth table gives 106.2 LU datum, or 6.20 m OD at both edges. The subway at 9.90 m OD, the lower passage at 0.60 m OD and all stair runs are estimates. Both decks have stairs to the subway and to the lower passage. The Bank link follows the sequence of w310021134 v6, w310021135 v3, w308700676 v5, w569024768 v1 and w308700673 v4. Its turns and flights are simplified.
- Street heads B1, B2, C, D1 and D2 are n2378843902 v8, n5473273382 v5, n2378843911 v7, n2378843912 v10 and n5473273447 v6. The common 13.55 m street plane, straight flights and parapets are estimates. The stair heads are open. Adjacent buildings are retained.
- check.py extends every rail by 50 m along the end tangent. It requires at least 4.40 m rail separation wherever the swept 1.91 m radius tubes overlap in plan. The extended Monument pair passes the Northern line with 21.80 m vertical separation and the DLR with 31.00 m. The test covers straight extensions. Curves added by the page need checking separately.

## Commons references

Shape and colour only. Each link opens the file page.

- [Clockwise](https://commons.wikimedia.org/?curid=4906005) and [anticlockwise](https://commons.wikimedia.org/?curid=4906008), Sunil060902, 2008-10-01, CC BY-SA 3.0.
- [Monument wall and bench](https://commons.wikimedia.org/?curid=151236186), Amanda Slater, 2024-08-04, CC BY-SA 2.0.

- [DLR 9](https://commons.wikimedia.org/?curid=4728260), Sunil060902, 2008-09-05, CC BY-SA 3.0.
- [DLR 10](https://commons.wikimedia.org/?curid=143515478), Tom Page, 2024-01-02, CC BY-SA 2.0.
- [DLR links](https://commons.wikimedia.org/?curid=129159381), TheFrog001, 2023-02-28, CC0.

- [Inclined walkways](https://commons.wikimedia.org/?curid=424124), Chris McKenna, 2005-10-24, CC BY-SA 4.0.
- [Waterloo & City platform](https://commons.wikimedia.org/?curid=4428271), Sunil060902, 2008-07-22, CC BY-SA 3.0.

- [Eastbound](https://commons.wikimedia.org/?curid=4309812), Sunil060902, 2008-07-01, CC BY-SA 3.0.
- [Westbound](https://commons.wikimedia.org/?curid=4582091), Sunil060902, 2008-08-17, CC BY-SA 3.0.
- [Travelators](https://commons.wikimedia.org/?curid=143836190), Sunil060902, 2023-02-28, CC BY-SA 4.0.

- [Cannon Street](https://commons.wikimedia.org/?curid=143836177), Sunil060902, 2023-02-28, CC BY-SA 4.0.
- [Gate line](https://commons.wikimedia.org/?curid=129160011), [southbound platform](https://commons.wikimedia.org/?curid=129160034) and [old platform concourse](https://commons.wikimedia.org/?curid=129160050), TheFrog001, 2023-02-28, CC0.
- [Threadneedle Street](https://commons.wikimedia.org/?curid=187764335), Bex Walton, 2026-03-14, CC BY 4.0.

Run station.py and check.py with uv run --locked in the Nix shell with PYTHONPATH=overrides/tools. The walk uses the exported solid ramps. It checks each entrance and samples connected routes to each platform edge. The detailed stairs use risers under 0.18 m.

- No 1 Poultry from [Bank junction](https://commons.wikimedia.org/?curid=18526851), Freepenguin, 2011-12-04, CC BY-SA 3.0. [Queen Victoria Street](https://commons.wikimedia.org/?curid=61842487) and [corner](https://commons.wikimedia.org/?curid=110837939), Txllxt TxllxT, 2009-01-23, CC BY-SA 4.0. [Clock tower](https://commons.wikimedia.org/?curid=201917933), Oleg Yunakov, 2026-06-22, CC BY-SA 4.0.

## Building interiors

The Cannon Street room sits in 10 King William Street w1580299729 v2, which stays. It follows the concave lobby and the head of the escalators. It allows 6.46 m over the lobby for the modelled fascia and roof slab. The 16.14 m street slot at n10699155991 is 4.46 m high, extends 0.36 m outwards and follows the broad opening between the two stone piers in the Cannon Street photo. The ground cut follows the actual lobby edges instead of spanning the space to either side of the escalators.

For No 1 Poultry keep w143412191 v16 and its roof part w485034272 v5. The stair rooms cover the balustrades with 3.15 m clear above junction level. G connects to Poultry beside n560717337 and the mapped footway w569025176 v3. Exit 9 at n1733389358 is inside the footprint. The entrance under the clock is centred on the short east face at E532627.21 N181111.67. The approach from the arch runs along the north side of the stair and turns around its head. The interior turn and width are estimates. The second opening on Poultry follows the mapped footway rather than the arch. The stone approach to the east clock door falls from 13.55 to 12.70 m OD. The north landing meets Poultry at 12.90 m OD and stair G has 20 risers down to the subway. The cuts follow the floors with a 45 mm inset.

## Openings

Exact EPSG:27700 cut vertices in metres, in ring order. Close back to the first point. Junction and Monument cuts use 13.55 m OD except for the two Poultry approaches with explicit corner heights in models.geojson, Cannon Street uses 14.50 m OD.

- 1a  532687.500, 181118.000 / 532687.500, 181120.480 / 532694.600, 181120.480 / 532694.600, 181118.000
- 1b  532692.043, 181127.736 / 532694.197, 181128.964 / 532697.713, 181122.796 / 532695.559, 181121.568
- 2a  532711.690, 181134.580 / 532714.170, 181134.580 / 532714.170, 181127.480 / 532711.690, 181127.480
- 2b  532705.480, 181136.760 / 532707.960, 181136.760 / 532707.960, 181129.660 / 532705.480, 181129.660
- 3  532758.273, 181139.312 / 532759.327, 181137.068 / 532752.902, 181134.048 / 532751.847, 181136.292
- 4  532762.300, 181123.200 / 532762.300, 181120.720 / 532755.200, 181120.720 / 532755.200, 181123.200
- 5a  532725.380, 181097.310 / 532725.380, 181094.830 / 532718.280, 181094.830 / 532718.280, 181097.310
- 5b  532726.000, 181108.190 / 532726.000, 181105.710 / 532718.900, 181105.710 / 532718.900, 181108.190
- 6  532753.546, 181073.350 / 532752.194, 181071.270 / 532746.241, 181075.140 / 532747.593, 181077.219
- P  532760.749, 181048.935 / 532758.531, 181047.825 / 532755.356, 181054.176 / 532757.574, 181055.285
- 7  532694.921, 181086.802 / 532692.559, 181087.558 / 532694.723, 181094.320 / 532697.085, 181093.564
- 8  532646.231, 181087.231 / 532644.049, 181088.409 / 532647.422, 181094.657 / 532649.605, 181093.478
- 9  532617.925, 181108.485 / 532614.045, 181108.485 / 532614.045, 181113.925 / 532623.895, 181113.925 / 532627.438, 181113.054 / 532627.569, 181110.337 / 532624.808, 181111.285 / 532617.925, 181111.285 / 532617.925, 181110.945 / 532625.025, 181110.945 / 532625.025, 181108.555 / 532617.925, 181108.555
- G  532613.356, 181119.980 / 532620.244, 181118.258 / 532619.665, 181115.940 / 532612.777, 181117.662 / 532612.755, 181117.574 / 532609.155, 181118.474 / 532609.779, 181120.967 / 532613.378, 181120.068
- Cannon  532777.331, 180882.311 / 532780.728, 180892.721 / 532789.520, 180893.175 / 532790.373, 180893.628 / 532789.501, 180895.271 / 532788.741, 180894.868 / 532786.330, 180899.407 / 532790.658, 180901.705 / 532793.069, 180897.166 / 532792.309, 180896.763 / 532793.182, 180895.120 / 532794.005, 180895.557 / 532799.686, 180886.541 / 532796.287, 180876.126
- B1  532879.761, 180821.031 / 532878.839, 180818.729 / 532872.851, 180821.124 / 532873.772, 180823.427
- B2  532890.161, 180829.811 / 532889.239, 180827.509 / 532883.251, 180829.904 / 532884.172, 180832.207
- C  532849.889, 180843.039 / 532850.811, 180845.341 / 532856.799, 180842.946 / 532855.878, 180840.643
- D1  532885.039, 180848.891 / 532887.341, 180847.969 / 532884.946, 180841.981 / 532882.643, 180842.902
- D2  532871.019, 180852.461 / 532873.321, 180851.539 / 532870.926, 180845.551 / 532868.623, 180846.472

## Running ends

First and last points in tracks.json follow travel. On the plane normal to each end segment, the crown is a semicircle of radius 1.91 m above the centres below. Vertical sides continue down 1.83 m to a flat invert. The mesh uses 20 arc chords, 10 at distance. Remove the black faces from tube.tunnel_caps when continuing. Heights are metres OD. Stop means train centre.

- P4 northbound, 532842.559, 180885.448 and 532752.964, 181054.130, spring centre -15.12, rail -16.58, platform -15.60.
- P3 southbound, 532705.831, 181003.592 and 532795.426, 180834.910, spring centre -15.12, rail -16.58, platform -15.60.
- P5 westbound, 532784.339, 181147.369 and 532610.416, 181113.369, spring centre -6.02, rail -7.48, platform -6.50.
- P6 eastbound, 532610.623, 181126.322 and 532788.417, 181162.446, spring centre -6.02, rail -7.48, platform -6.50.
- P7 westbound, 532575.966, 181059.586 and 532465.817, 181007.134, spring centre -5.52, rail -6.98, platform -6.00.
- P8 westbound, 532570.097, 181071.910 and 532459.948, 181019.458, spring centre -5.52, rail -6.98, platform -6.00.
- P9 outbound, 532761.169, 181012.064 and 532825.903, 180890.188, spring centre -24.32, rail -25.78, platform -24.80.
- P10 inbound, 532805.041, 180879.108 and 532740.308, 181000.983, spring centre -24.32, rail -25.78, platform -24.80.
- P1 eastbound, 532823.788, 180860.811 and 533006.391, 180818.036, spring centre 6.68, rail 5.22, platform 6.20.
- P2 westbound, 533006.446, 180813.716 and 532822.184, 180856.800, spring centre 6.68, rail 5.22, platform 6.20.
