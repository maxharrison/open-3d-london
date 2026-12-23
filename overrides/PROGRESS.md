# Modeller: progress

The next task is first.

- [ ] Redraw the 22 street layouts in `aldersgate-rotunda/`, `bank/`, `camomile/`, `gresham/` and `minories/` from OSM kerbs, LiDAR and other sources whose terms allow it. Leave those pending and do not approve them. Show the user each new layout. Skip St Paul's, which is for local testing only.
- [ ] Try two ways to model the same building and compare them: detailed overrides (`building:part` shapes, heights, roofs and `map:` tags) and a hand-made 3D model. Compare likeness from the same camera angles, effort, file size, triangles, frame time, and how each survives an OSM or generator update. Recommend which level of detail suits which method. The user chose the City of London Club (plain) and Broadgate Tower (complex). Keep the 3D models as a local experiment, and record the source and licence of every image.
- [ ] Agree how a hand-made model replaces a generated building: file format, position, and which footprint it hides. Use the results of the trial. Generator and Engine both need changes for this.
- [ ] Model Tower Bridge as the first landmark. Its deck depends on the levels work in Generator.
- [ ] Agree a priority list of London buildings and areas with the user, to model from mapping data and images.

## Done

Newest first.

### 2026-12-23: Applied the first 10 approvals

The user approved the 9 building heights below and the removal of a traffic island at Bank, `way/256565615`, and set `reviewed` to `true` on them. There are 36 pending overrides left.

Checked with a City build without a preview, which reports 10 approved and 36 pending. `check.py` gives the same results as before. Views of all 10 places before and after look right. One problem is left: removing the island shows a notch in the south pavement, where Mansion House Place meets Mansion House Street. Fix it when redrawing the Bank layout.

### 2026-12-23: Reviewed the building heights with the user

The user reviewed the 11 height edits outside St Paul's and approved 9. Four of those have new values: City of London Club 17 m, 100 Bishopsgate podium 37 m, 30 Gresham Street 34.5 m and 5 Aldermanbury Square 71 m. The old values came from a likely temporary roof or from roof plant. The two Broadgate Tower edits were deleted, because a [2020 photo](https://commons.wikimedia.org/wiki/File:Broadgate_Tower_20.09.2020_(1).jpg) shows the OSM height of the shorter shaft is right.

Checked by measuring each one again with `heights.py`, building a City preview of each folder and comparing views before and after. Problems left: 30 Gresham Street and Gibson Hall have stepped roofs that need `building:part` shapes. No record confirms the temporary roof on the City of London Club.

### 2026-12-23: Starting point

There are 48 pending overrides and none approved, so none affect the map. They cover Aldersgate, Bank, Bishopsgate, Broadgate, Camomile Street, Gresham Street, Leadenhall, Minories and St Paul's.
