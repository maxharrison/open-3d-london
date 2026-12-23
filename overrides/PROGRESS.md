# Modeller: progress

The next task is first.

- [ ] Get the user's approval of [the 3D model format](MODELS.md). Generator and Engine have checked it. Once it is built, the trial's City of London Club and Broadgate Tower frame become the first entries, with the changes listed at the end of the format.
- [ ] Redraw the Aldersgate layout from the 700 m of mapped OSM kerbs, after the coordinate fix and Generator's new road edges are in. Show the user before and after pictures. Part of its mapped kerb looks newer than the LiDAR, so trust the kerb there.
- [ ] Get the user's review of Cornhill, 45 pending entries for 25 buildings in `cornhill/`. The review page is `data/archive/cornhill/review.html`, which Git ignores. It needs Generator's LiDAR heights for buildings with a floor count, because the entries leave those heights out.
- [ ] Draft the exact tags and tile format for override options 1 to 5: different sides, floor-by-floor windows, doors with steps and porches, better shopfronts, and cornices with depth. Use what Cornhill shows is missing. Generator and Engine check it.
- [ ] Cover the rest of the City in the agreed order, a street at a time.
- [ ] Correct Camomile Street and Minories once Generator finds kerbs in LiDAR. Trace the south of Gresham Street by hand.
- [ ] Redraw Bank when there is a source for the new layout that we can use. Until then it stays as generated.
- [ ] Model Tower Bridge as the first landmark. Its deck depends on the levels work in Generator.

## Done

Newest first.

### 2026-12-23: Matched the overrides to the coordinate fix

The 29 pending shapes moved 1.79 m west and 0.22 m south with Generator's coordinate fix. The 9 approved heights were then measured again with `heights.py`. The LiDAR figure behind each one changed by 0.5 m at most, so none was edited. Checked with a City build, which reports 10 approved and 36 pending.

### 2026-12-23: Compared overrides with 3D models

City of London Club and Broadgate Tower were each modelled with detailed overrides and as a 3D model. Broadgate Tower was also tried as a mix: overrides for the building and a small 3D model for its steel frame.

- Overrides get the floors, bays, windows and colours right for about 4 KB across both buildings. They cannot draw diagonals or carved detail.
- The 3D models look closest at street level. They have about 8,600 triangles and 124 to 136 KB each. Together they added 0.6 ms at most to a frame.
- The mix looked best for the tower. The frame has 3,376 triangles and 45 KB.
- An OSM update stops the build for both methods until someone checks the entry. Extra shapes and 3D models do not move with a changed outline. Both kept working when `main` brought in generator and viewer changes, but only generated buildings gain from such changes.

Recommendation: use the generator with corrected heights for most buildings, detailed overrides for priority streets and named buildings, a mix for buildings known for one feature, and full 3D models for landmarks and ornate fronts.

Checked with City builds of each version in a separate copy, with the same camera views next to openly licensed photos. The trial is in `data/archive/experiments/model-trial/`, which Git ignores. Open `compare.html` there. Problems left: the car drives through 3D models, each model adds about 12 draw calls per frame, and its ground height is fixed when it is placed. No photo shows the sides or back of the club. The effort for each method was not timed.

### 2026-12-23: Applied the first 10 approvals

The user approved the 9 building heights below and the removal of a traffic island at Bank, `way/256565615`, and set `reviewed` to `true` on them. There are 36 pending overrides left.

Checked with a City build without a preview, which reports 10 approved and 36 pending. `check.py` gives the same results as before. Views of all 10 places before and after look right. One problem is left: removing the island shows a notch in the south pavement, where Mansion House Place meets Mansion House Street. Fix it when redrawing the Bank layout.

### 2026-12-23: Reviewed the building heights with the user

The user reviewed the 11 height edits outside St Paul's and approved 9. Four of those have new values: City of London Club 17 m, 100 Bishopsgate podium 37 m, 30 Gresham Street 34.5 m and 5 Aldermanbury Square 71 m. The old values came from a likely temporary roof or from roof plant. The two Broadgate Tower edits were deleted, because a [2020 photo](https://commons.wikimedia.org/wiki/File:Broadgate_Tower_20.09.2020_(1).jpg) shows the OSM height of the shorter shaft is right.

Checked by measuring each one again with `heights.py`, building a City preview of each folder and comparing views before and after. Problems left: 30 Gresham Street and Gibson Hall have stepped roofs that need `building:part` shapes. No record confirms the temporary roof on the City of London Club.

### 2026-12-23: Starting point

There are 48 pending overrides and none approved, so none affect the map. They cover Aldersgate, Bank, Bishopsgate, Broadgate, Camomile Street, Gresham Street, Leadenhall, Minories and St Paul's.
