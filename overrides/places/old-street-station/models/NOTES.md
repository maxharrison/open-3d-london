# Old Street

Shared origin E532700 N182500. All plan coordinates use EPSG:27700 with OSTN15. Local zero is 17.30 m OD. The EA 1 m DTM samples vary from 16.40 m at Cowper Street to 17.99 m on the peninsula. The three stair heads use one level. Match the pavement to the thresholds when integrating the cuts.

## After the roundabout works

[The July 2024 TfL board report](https://board.tfl.gov.uk/documents/g862/Public%20reports%20pack%20Wednesday%2024-Jul-2024%2010.00%20Board.pdf#page=119) confirms completion of the main entrance and two passenger lifts. [Local works notices](https://www.oldstreetdistrict.london/old-street-roundabout-redevelopment-update/) identify Cowper Street and the retained City Road north steps. The [TfL access plan](https://content.tfl.gov.uk/old-street-plan.pdf) predates completion. The current OSM extract and the later photos guide the model. Temporary day-to-day closures were not verified on site.

OpenStreetMap contributors, ODbL. The three pedestrian approaches are as follows.

- Peninsula. The mapped station node n70804547 v67 is separate from n9980862189 v3, an entrance marked for a position check. The head is 1.6 m west and 1.2 m north of the latter node, like the arches and the vents of the plaza, which the LiDAR shows there. The run follows w1091350764 v3 and w1091350766 v1 to the arcade. The canopy is shifted 2.4 m across the stair axis to clear retained building w157247473 v8. The front is 12.3 m wide and 3.7 m high, the roof is one slope that rises to 7.95 m at the back, and it is 13.9 m deep. Three photos, solved together against outlines of OSM, give the shape, and eight people in them give the scale. The width is good to about 0.5 m. No photo shows the back, so its open frame is a guess.
- Cowper Street. Use n6155015831 v11 and w657140110 v14 with its 22 steps. The cover replaces w971973854 v2 within the mapped footprint. The finishes and canopy section are estimates.
- City Road north. Use n295818161 v13, w971980202 v6 and w227387818 v6. The stepped approach is straightened between its endpoints. The former ramp is omitted.

Old passages w157247492 v4 and w157247481 v3 are marked access=no. They remain closed. The arcade follows w657140109 v9, w688357717 v3 and w993722218 v3, with simplified shopfronts and turns. The two lifts are represented by closed doors. There is no lift route to the trains.

## Below the arcade

[TfL's earlier layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-nopqrs-14715/) and the [written exit directions](https://mindspace.fi/mind/retro/lul/oldstreet/findexitfromplatform.html) inform the connections. The older street layout is superseded. A short stair joins the arcade to the ticket hall. Both the escalator and the seven half-turns of the spiral reach the intermediate landing. From there stairs go down to P1 and P2 or up to P3 and P4. The plan simplifies turns and combines some flights. The shaft location and the depths of the arcade, ticket hall, spiral head and intermediate landing are estimates, respectively 13.56, 12.20, 10.84 and -2.50 m OD.

[TfL's depth table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 92.0 m LU datum for both Northern platforms, or -8.00 m OD. The Great Northern platforms at 3.70 m OD are estimated. Both use rail tops 0.98 m below the edge. The common tunnel section and electrification are simplified for the page.

- P1 northbound follows w15719008 v33 near n12288848451 v2. P2 southbound follows w711992759 v11 near n7792603765 v1.
- P3 northbound follows w975850174 v11 near n4255760642 v3. P4 southbound follows w118985848 v46 near n12292810617 v2.
- Track pairs open out to fit the platform walls and stairs. Both Northern alignments use natural splines with minimum radius 177 m. The northern mouths move 2.60 m west to lead into the turn towards Angel. The mesh chords follow the fitted rails within 34 mm. The generated approaches have minimum radii of 121 m on P1 and 118 m on P2. Stops are estimated train centres. All doors open to the right in travel direction.

The checks compare the vault bounds, then the running sections to 150 m beyond each cap. The vertical separation at crossings is 11.70 m. A separate check towards Moorgate joined the cap centres to OSM 40 m beyond each projected end. The Northern and Great Northern pairs left 2.71 m and 2.18 m between their outer skins respectively. Even comparing the lowest Great Northern rail to the highest Northern rail leaves 9.70 m. No inter-station tunnel is included.

Run station.py and check.py in the Nix shell with uv run --locked and overrides/tools on PYTHONPATH. The walk uses the solid ramps beneath the visible treads.

## Wikimedia Commons references

Shape and colour only. No textures, text, roundels or advertisements.

- [Main entrance](https://commons.wikimedia.org/?curid=161412780), Matt Brown, 2025-02-28, CC BY 2.0.
- [Side of the roof](https://commons.wikimedia.org/wiki/File:Old_Street_railway_station,_London_-_geograph.org.uk_-_8034212.jpg), Nigel Thompson, 2025-04-28, CC BY-SA 2.0.
- [Roof across the plaza](https://commons.wikimedia.org/wiki/File:Old_Street_station_-_geograph.org.uk_-_7957300.jpg), DS Pugh, 2025-01-07, CC BY-SA 2.0.
- [Roof and supports](https://commons.wikimedia.org/?curid=163291966), Tom Page, 2025-04-03, CC BY-SA 2.0.
- [Northern platform](https://commons.wikimedia.org/?curid=4804048) and [Great Northern platform](https://commons.wikimedia.org/?curid=4804064), Sunil060902, 2008-09-16, CC BY-SA 3.0.

- [Ticket hall approach](https://commons.wikimedia.org/?curid=34475491), Chris McKenna, 2014-07-01, CC BY-SA 4.0. Used for the arcade interior only.
- [Passage](https://commons.wikimedia.org/?curid=146284567), Tom Page, 2024-03-07, CC BY-SA 2.0.
- [Curved lining](https://commons.wikimedia.org/?curid=170364968), Keith Page, 2025-07-14, CC BY-SA 4.0.
- [Spiral stair](https://commons.wikimedia.org/?curid=195735445), gruntzooki, 2026-07-14, CC BY-SA 4.0.

## Interfaces

Exact cuts in EPSG:27700. Close each ring to its first point. The first two points form the top edge.

- Peninsula 532754.187, 182490.205 / 532752.193, 182496.915 / 532760.033, 182499.245 / 532762.027, 182492.535
- Cowper Street 532813.294, 182450.927 / 532813.526, 182446.493 / 532804.506, 182446.023 / 532804.274, 182450.457
- City Road north 532738.161, 182520.906 / 532741.159, 182518.914 / 532734.829, 182509.384 / 532731.831, 182511.376

Tunnel mouths follow the local transverse sections, parallel to the easting axis. The crown is a 1.91 m radius semicircle with 20 chords in detail and 10 at distance. The sides extend 1.83 m below the spring centre to a flat invert. The temporary black faces come from tube.tunnel_caps. Endpoints are in travel order. All heights in metres OD.

- P1 northbound, 532766.000, 182349.500 and 532740.500, 182540.500, spring centre -7.52, rail -8.98, edge -8.00 (-25.30 local).
- P2 southbound, 532755.500, 182540.500 and 532781.000, 182349.500, spring centre -7.52, rail -8.98, edge -8.00 (-25.30 local).
- P3 northbound, 532765.000, 182349.500 and 532748.000, 182540.500, spring centre 4.18, rail 2.72, edge 3.70 (-13.60 local).
- P4 southbound, 532763.300, 182540.500 and 532780.300, 182349.500, spring centre 4.18, rail 2.72, edge 3.70 (-13.60 local).
