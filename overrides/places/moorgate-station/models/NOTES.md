# Moorgate

OSM contributors, ODbL. Origin E532721.05 N181688.15 on the British National Grid using OSTN15. Add 14 m to local heights for Ordnance Datum. The EA 1 m DTM gives 13.80 to 14.25 m across the older doorways. The entrances share a level for the page.

## Northern line

OSM n5702714876 v44, tracks w15719008 v33 and w711992759 v11, platforms w1328222011 v9 and w1328222000 v7. The alignment follows interpolated sections through the OSM tracks. The southern ends ease apart for the tunnels towards Bank. OSM stops n1288249468 v9 and n12288848442 v2 lie near the south ends. The train stops in tracks.json are estimated centres, with door sides facing the inner cross passages.

[TfL depths](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) minus 100 give the platform heights. Rails are estimated 0.98 m below them. The ticket hall at 10.40 m OD and intermediate landing at -5.30 m OD are estimates. The descent follows w1327955688 v2, w1328222006 v3, w1328222004 v4 and w1328222015 v4. The two fixed flights are shifted towards the centre of the pair for clearance. The third cross passage follows w1328222016 v4. Widths, vault sections and finishes are estimates. No emergency spiral or working lifts.

## Entrance hosts

Keep both buildings. The three rooms on the entrances entry clear each 3.30 m stair through the street face at 14.00 m OD with 3.20 m headroom. The cuts include the stair walls and reach at least 0.30 m onto the pavement. At w139941712 v48 use n3027323675 v28 on Moorfields and n1288249464 v31 on Moorgate. At w31235522 v10 use n3027323674 v26 on the opposite side. The stone and shallow blue canopy treatment comes from the older frontage. The same treatment on the east side is an estimate.

## Shallow lines and Moorfields

The [new hall handover](https://www.laingorourke.com/company/news/2021/liverpool-street-elizabeth-line-station-handed-over-to-transport-for-london/) preceded the 2022 Elizabeth line opening. Keep 21 Moorfields w962005583 v9. Doors 4 and 5 represent n8898783675 v27 and n12286248187 v3. Both have plain dark frames within the existing building. The Moorfields entry clears both 4.80 m doorways to 3.20 m high. A shared 5.35 m room preserves the 5.20 m hall ceiling and joins both doors to the same escalator opening through w962005583 and parts w1489661578, w1489661582, w1489661584 and w1489661585. The cuts stop clear of adjacent buildings. Both frontage designs and the internal gate position are estimates. The [interchange information](https://www.london.gov.uk/who-we-are/what-london-assembly-does/questions-mayor/find-an-answer/signage-elizabeth-line-moorgate) confirms an additional connection below ground. This model ends at the new hall gate. The Elizabeth escalators, separate deep connection and platforms belong to Liverpool Street.

P1 eastbound and P2 westbound carry the Circle, Hammersmith & City and Metropolitan services. Deduplicate tracks by platform. Ways w22780521 v29, w355004972 v10, w160470298 v15 and w355004980 v12 anchor the alignment. P1 and P2 are w1327982762 v6 and w1327982761 v9. The centre spacing is adjusted to 4.32 m for the common tunnels. P3 and P4 are the Metropolitan terminating bays w1356776925 v5 and w1356776923 v3. Tracks are listed for westbound departures. The east ends have buffers. The disused Thameslink bays P5 and P6 are omitted. All four use TfL's Metropolitan edge at 8.50 m OD. The underpass at 2.10 m OD, paired stair flights and bay centres are estimates. The small tube profile is for the page and does not represent full-size rail vehicle clearance.

## Great Northern and the transfer

The Northern City Line ends at P9 and P10. OSM w1328237250 v5, w1328237251 v4, platforms w1328222021 and w1328222020 v5 and stops n1288249465 v9 and n12288788881 v2 set their order and orientation. Both point north in tracks.json for departures. The platform tracks have been eased apart and the stops centred. The OSM stop nodes are near the southern buffers. The running ends face Old Street.

The estimated edge is 1.70 m OD, between the shallow and deep lines. TfL gives no Great Northern level. The escalator follows w1327955685 v3. The tiled links use w1328222010 v3, w1328222001 and w1328222018 v4 as references. One fixed stair represents the transfer to the Northern line shown by w1328222019 v3 and the adjacent flights. Its position, rise and length are estimates. The station uses the project's common rail and tunnel kit, including its simplified electrification. It is not a clearance model for full-size Great Northern trains.

## Approach to Bank

The mapped tracks swap sides at E532653.207 N181250.960. A straight interpolation of rail height between stations would collide. The following is a **proposed** page profile, not measured railway levels. No inter-station tunnel is included in these files.

Distances start at the Bank cap and run towards Moorgate on each line. Join each cap to OSM 40 m beyond its nearest projected point. Use w110364396, w537699415 and w15719008 for P4 to P7, and w467581521, w1328242375 and w711992759 for P3 to P8. Interpolate heights between the points below. If the page eases the curves, keep the two 40 m plateaux centred on its actual crossing.

| Bank to Moorgate | Distance in metres from Bank | Rail height in metres OD |
| --- | --- | --- |
| P4 to P7 | 0, 60, 200.964, 240.964, 651.793 | -16.58, -16.58, -14.28, -14.28, -12.28 |
| P3 to P8 | 0, 150, 237.099, 277.099, 683.317 | -16.58, -16.58, -18.88, -18.88, -12.18 |

The two swept tubes have 4.60 m rail separation wherever the 1.91 m radii overlap. Maximum grade is 2.641%. This keeps the first 150 m of the southbound approach at Bank level below the walkway. The nearest vertical crossing in the Moorgate 50 m tangent checks is 6.80 m, including hypothetical extensions through the buffers. P2 and P3 share a single island. The through and bay pairs are at least 4.30 m apart horizontally.

Run station.py and check.py with overrides/tools on PYTHONPATH inside the Nix shell using uv run --locked. The walking test uses solid ramps beneath the visible treads. The removable caps are in tube.tunnel_caps and the local cap function.

## Wikimedia Commons references

Shape and colour only.

- [Entrance](https://commons.wikimedia.org/?curid=152043039), Till Westermayer, 2024-08-13, CC BY-SA 2.0.
- [Exterior](https://commons.wikimedia.org/?curid=198055402), k7hpn, 2026-08-19, CC BY 4.0.
- [Escalator](https://commons.wikimedia.org/?curid=134459148), Tom Page, 2022-06-16, CC BY-SA 2.0.
- [Northbound](https://commons.wikimedia.org/?curid=4724059), Sunil060902, 2008-09-03, CC BY-SA 3.0.

- [Through tracks](https://commons.wikimedia.org/?curid=4724041), Sunil060902, 2008-09-03, CC BY-SA 3.0.
- [Metropolitan bays](https://commons.wikimedia.org/?curid=4474306), Sunil060902, 2008-07-29, CC BY-SA 3.0.
- [Elizabeth interchange](https://commons.wikimedia.org/?curid=119485643), The wub, 2022-06-07, CC BY-SA 4.0.
- [New escalators](https://commons.wikimedia.org/?curid=157620883), Chris Morgan, 2022-05-26, CC BY-SA 2.0.
- [Moor Place](https://commons.wikimedia.org/?curid=198055401), k7hpn, 2026-08-19, CC BY 4.0.

- [Great Northern 9](https://commons.wikimedia.org/?curid=4724271), Sunil060902, 2008-09-03, CC BY-SA 3.0.
- [Great Northern 10](https://commons.wikimedia.org/?curid=4565047), Sunil060902, 2008-08-13, CC BY-SA 3.0.
- [Passage](https://commons.wikimedia.org/?curid=126361209), Tom Page, 2021-11-19, CC BY-SA 2.0.

## Interfaces

- Door 1 centre 532721.050, 181688.150, 3.30 m wide, 3.20 m high, sill 14 m OD.
- Door 2 centre 532739.649, 181682.612, 3.30 m wide, 3.20 m high, sill 14 m OD.
- Door 3 centre 532759.673, 181675.117, 3.30 m wide, 3.20 m high, sill 14 m OD.
- Door 4 centre 532698.064, 181654.296, 4.80 m wide, 3.20 m high, sill 14 m OD.
- Door 5 centre 532691.907, 181636.319, 4.80 m wide, 3.20 m high, sill 14 m OD.

Exact ground cuts, in ring order, closed back to the first point.

- Gate to Liverpool Street centre 532669.555, 181639.691, 5.60 m wide, 3.20 m high, sill 14 m OD facing west along the local axis.
- entrances 532720.540, 181686.581 / 532721.560, 181689.719 / 532728.217, 181687.556 / 532727.198, 181684.418
- entrances 532740.159, 181684.181 / 532739.139, 181681.042 / 532732.482, 181683.205 / 532733.501, 181686.344
- entrances 532759.163, 181673.548 / 532760.183, 181676.686 / 532766.840, 181674.523 / 532765.820, 181671.385
- moorfields 532675.057, 181643.034 / 532676.579, 181642.540 / 532676.313, 181641.722 / 532685.063, 181638.879 / 532686.596, 181643.596 / 532677.846, 181646.439 / 532677.580, 181645.621 / 532676.059, 181646.116

The first and last points follow travel. Mouths follow the local section at the end. The first point for P3, P4, P9 and P10 is a buffer. The crown is a 1.91 m radius semicircle above the spring centre, 20 chords in detail and 10 at distance. Vertical sides continue 1.83 m to a flat invert. Remove tube.tunnel_caps when extending. All heights below are metres OD unless marked local.

- P7 northbound, 532736.268, 181670.588 and 532784.883, 181855.621, spring centre -10.82, rail -12.28, edge -11.30 (-25.30 local).
- P8 southbound, 532809.753, 181847.540 and 532754.974, 181664.510, spring centre -10.72, rail -12.18, edge -11.20 (-25.20 local).
- P1 eastbound, 532540.409, 181730.867 and 532718.462, 181660.770, spring centre 8.98, rail 7.52, edge 8.50 (-5.50 local).
- P2 westbound, 532717.127, 181656.661 and 532539.074, 181726.758, spring centre 8.98, rail 7.52, edge 8.50 (-5.50 local).
- P3 westbound, 532690.075, 181654.305 and 532535.798, 181716.677, spring centre 8.98, rail 7.52, edge 8.50 (-5.50 local).
- P4 westbound, 532688.740, 181650.197 and 532534.464, 181712.569, spring centre 8.98, rail 7.52, edge 8.50 (-5.50 local).
- P9 northbound, 532751.649, 181691.877 and 532796.932, 181851.706, spring centre 2.18, rail 0.72, edge 1.70 (-12.30 local).
- P10 northbound, 532766.581, 181687.025 and 532810.419, 181847.324, spring centre 2.18, rail 0.72, edge 1.70 (-12.30 local).

### Platform 8 curve

A natural spline through the mapped control points gives a minimum fitted radius of 275 m. The platform edge, track and vault use chords within 26 mm of that curve. The train takes a point every 1.99 m. The tunnel mouth locations and heights stay fixed. The approach check uses the bends towards Bank and Old Street for 155 m on each side. Projecting the southern tangents straight would make them cross before the real junction.

With P8 rebuilt, Generator 05e6b67 gives at least 3.15 m from the roof of the Liverpool Street passage to the southbound tunnel, and 3.72 m to the northbound tunnel. These figures supersede the earlier trial with the old P8 tangent.
