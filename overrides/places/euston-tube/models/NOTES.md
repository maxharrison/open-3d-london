# Euston Underground

Shared origin E529500 N182700, EPSG:27700 with OSTN15. Add 24.40 m to local heights for Ordnance Datum. The Environment Agency 1 m terrain model gives 24.39 m at the piazza threshold. The railway building w4960746 v52 and the HS2 site are outside this model.

## Access and handover

- [HS2 works update](https://www.hs2.org.uk/work-items/update-on-works-in-euston/) maintains pedestrian access to the station with diversions. [Network Rail](https://www.networkrail.co.uk/communities/passengers/our-stations/london-euston/) confirms the lift to the ticket hall. The [published entrance description](https://mindspace.fi/mind/retro/lul/euston/findplatformfromentrance.html), OSM and photos support a piazza approach to the escalators. No current notice was found closing it. Individual doors were not verified on site. The old Melton Street structure w111506029 v9 is disused. No entrance is modelled there or at Euston Square.
- OpenStreetMap contributors, ODbL. Station n3663368461 v24. The front uses n8018471586 v2 and the slope follows w330197778 v4. The two bays sit within the existing frontage. Preserve the fascia above the opening. The railway and Underground models will need coordinated floor cuts. The railway hall at 463ca0e falls from 24.50 to 24.40 at the main gate.
- The mainline gate represents n3091088222 v4. The suburban gate at n3091088264 v6 is 3 m below street by agreement. Both gates remain closed until the models are joined. The lift near n3371499072 v2 and n3371499070 v3 is represented by closed doors in the lower hall.
- Ticket hall floor -7.60 m local, 16.80 m OD. Intermediate floor -15.20 m local, 9.20 m OD. Hall shapes, gate widths, passage lengths, stair runs and finishes are estimates. The station is simplified, particularly the approach to the suburban platforms.

## Third concourse gate

OSM n3371499084 v1 has its own route. Follow w330197772 v3 to the descending steps w330197777 v3. The intermediate path w330197780 v3 joins the lower steps w330197785 v9 at n3371499076. They lead to n3371499073 on w330197779 v3, which joins the escalator approach at n3357569155. The route also branches to the street via w330197784. The nearby w681419344 and w681556305 stairs serve levels 0 and 1.

The approach w330197782 v5 was surface-checked in February 2025. The intermediate and lower paths were edited in June 2026 and have no mapped closure. [National Rail](https://railmap.nationalrail.co.uk/backend/public/station/EUS) describes access by stairs and escalators but does not identify this particular door. Open status is inferred. The two flights and short landing simplify the longer mapped passage and join the existing ticket hall clear of the main escalators.

The railway model still needs a recess for the landing from E529593.60 to 529596.28, N182656.60 to 182659.87. Leave 3.20 m clear above 24.50. Continue the opening west over the stairs to E529586.60 between N182656.60 and 182659.00. Allow for the side walls outside this width. Remove the gate and its backing wall only when the floors are joined.

## Platforms

- [TfL depths FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) minus 100 m give the platform edges. The rail tops are estimated 0.98 m lower. The [TfL drawing via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-cdefg-14651/) and [station description](https://mindspace.fi/mind/retro/lul/euston/generaldescription.html) inform connections only.
- P1 and P2 follow w110643741 v9 and w230065330 v23, through stops n1794145729 v6 and n1263067940 v12. Both edges use 103.6 LU datum. The fitted curves turn north towards E529548 N182829. The northern link bends with the platforms. End positions are estimated. The vault and platform use chords of the same curves sampled for the train. Train stops in tracks.json denote train centres. Doors are described in travel direction.
- P3 northbound and P6 southbound on the Bank branch use w110643749 v12 at n1263113387 v9 and w110643748 v10 at n1263113388 v9. P3 is raised 1.98 m above the TfL value of -8.10 to -6.12 m OD (rail -7.10) for clearance. P6 stays at -7.40 m OD. The P3 curve starts 47 m east of its stop, 20 m before the end of the boarding area. OSM marks the southbound alignment as a guess.
- P4 northbound and P5 southbound on the Victoria line use w110653544 v10 at n1263113381 v11 and w110653546 v18 at n1263113380 v11. Both edges are -7.50 m OD. P4 to P6 run straight through their OSM stops. The two shared corridors take the Victoria level. Short slopes lead to the Northern line. The three connections per pair and door sides are inferred.

## Changing trains

Two 3.30 m wide passages with two transverse links meet the intermediate landings at 9.20 m OD. Their plan and widths are estimates based on the interchange description. Both directions are walkable. The escalators have fixed treads over smooth collision ramps. The emergency spiral stair, secondary stairs, working lifts and passenger flow restrictions are omitted.

Run check.py with overrides/tools on PYTHONPATH after building. It samples 1.20 m wide routes on the solid exports and checks pairs of tunnel envelopes. The check extends each track by 150 m with sampled approaches, including OSM for the northern continuation of the Charing Cross branch. The west crossings of P3 above P4 and P5 have 6.13 and 6.00 m between rails in the network trial. The least at either end was 4.96 m, or 4.88 m using the coarser samples in check.py. Approach gradients depend on the adjacent stations. Here the 25 m running stubs rise by 0.85 m on P3 and drop by 0.85 m on P4 and P5, towards both ends. The bearing and gradient after each mouth are estimates. Keep the graded heights in tracks.json when joining tunnels.

## Wikimedia Commons references

Shape and colour only.

- [Bank northbound](https://commons.wikimedia.org/?curid=4358170), Sunil060902, 2008-07-10, CC BY-SA 3.0.
- [Bank southbound](https://commons.wikimedia.org/?curid=4439862) and [Victoria southbound](https://commons.wikimedia.org/?curid=4439887), Sunil060902, 2008-07-24, CC BY-SA 3.0.
- [Escalators](https://commons.wikimedia.org/?curid=173703597), N Chadwick, 2009-12-20, CC BY-SA 2.0.
- [Front](https://commons.wikimedia.org/?curid=158967664), Amanda Slater, 2025-01-31, CC BY-SA 2.0.
- [South entrance](https://commons.wikimedia.org/?curid=20139922), Sunil060902, 2012-07-04, CC BY-SA 3.0.
- [Descent](https://commons.wikimedia.org/?curid=113306174), N Chadwick, 2011-12-18, CC BY-SA 2.0.
- [Charing Cross northbound](https://commons.wikimedia.org/?curid=4358162), Sunil060902, 2008-07-10, CC BY-SA 3.0.

## Interfaces

- Piazza centre 529611.361, 182649.183, 11.6 m wide by 3.2 m high, sill 24.40 m OD.
- Mainline centre 529606.886, 182661.246, 4.8 m wide by 3.2 m high, sill 24.40 m OD.
- Third gate centre 529594.940, 182659.870, facing north, 2.40 m wide by 3.20 m high, sill 24.50 m OD (+0.10 local).
- Suburban centre 529533.200, 182721.510, 3.72 m wide by 3.2 m high, sill 21.40 m OD.

Exact ground cuts, in ring order, closed back to the first point.

- piazza 529606.177, 182655.600 / 529604.810, 182654.676 / 529604.328, 182655.388 / 529599.896, 182652.391 / 529602.675, 182648.283 / 529607.107, 182651.279 / 529606.625, 182651.992 / 529607.992, 182652.916
- ticket 529593.380, 182658.950 / 529593.380, 182656.650 / 529586.610, 182656.650 / 529586.610, 182658.950
- suburban 529531.542, 182720.391 / 529534.858, 182722.629 / 529540.451, 182714.339 / 529537.135, 182712.102

The first and last points follow travel. The P1 and P2 mouth sections are parallel to the cross passages. P3 to P6 use the transverse axis of the interchange. The crown is a 1.91 m radius semicircle above the spring centre, 20 chords in detail and 10 at distance. Vertical sides continue 1.83 m to a flat invert. Remove tube.tunnel_caps when extending. All heights below are metres OD unless marked local.

- P1 northbound, 529470.029, 182640.926 and 529547.052, 182817.649, spring centre 4.08, mouth rail 2.62, edge 3.60 (-20.80 local).
- P2 southbound, 529556.866, 182786.195 and 529463.138, 182619.644, spring centre 4.08, mouth rail 2.62, edge 3.60 (-20.80 local).
- P3 northbound, 529758.026, 182756.971 and 529592.019, 182662.261, spring centre -4.79, mouth rail -6.25, edge -6.12 (-30.52 local).
- P4 northbound, 529578.630, 182680.588 and 529747.831, 182769.199, spring centre -7.87, mouth rail -9.33, edge -7.50 (-31.90 local).
- P5 southbound, 529701.990, 182754.022 and 529532.789, 182665.411, spring centre -7.87, mouth rail -9.33, edge -7.50 (-31.90 local).
- P6 southbound, 529559.410, 182707.208 and 529728.611, 182795.819, spring centre -6.92, mouth rail -8.38, edge -7.40 (-31.80 local).
