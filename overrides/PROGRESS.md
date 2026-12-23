# Modeller: progress

The next task is first.

- [ ] Get the user's approval of the six detailed models and six Broadgate buildings on the branch `modeller-models`. The page is `data/archive/cornhill/models.html`, which Git ignores. The branch needs Generator's model reader and Engine's loader, so merge the three together.

The user paused everything below on 2026-12-23. Do not start any of it without asking.

- [ ] Decide what to do with the 45 pending entries in `cornhill/`. The user reviewed them and did not approve them, because they look too basic. The detailed models replace `local:cornhill-15-front` and `local:cornhill-65`, so remove those two before previewing `cornhill` on `modeller-models`.
- [ ] Model the rest of Cornhill to the standard of the three detailed fronts.
- [ ] Finish [the facade styles draft](FACADES.md) and get it checked by Generator and Engine.
- [ ] Design a style for each building type: pub, corner shop, café, bank, high street shop, Georgian and Victorian terrace, mansion block, council block, post-war office, glass tower, warehouse, church, school, hospital, hotel, theatre and station. For each, give the OSM tags that identify it, the look, the fallback and the number in central London.
- [ ] Cover the rest of the City in the agreed order in [the City plan](CITY.md), a street at a time.
- [ ] Redraw the Aldersgate layout from the 700 m of mapped OSM kerbs, once Generator's new road edges are in. Show the user before and after pictures. Part of its mapped kerb looks newer than the LiDAR, so trust the kerb there.
- [ ] Correct Camomile Street and Minories once Generator finds kerbs in LiDAR. Trace the south of Gresham Street by hand.
- [ ] Redraw Bank when there is a source for the new layout that we can use. Until then it stays as generated.
- [ ] Model the bridges and landmarks in [the ordered list](LANDMARKS.md). The bridges wait for Generator's new decks and a field for the deck level in `MODELS.md`.

## Done

Newest first.

### 2026-12-23: Listed the bridges and landmarks worth modelling

[LANDMARKS.md](LANDMARKS.md) gives 20 entries for bridges and 30 for landmarks in order, each with what it needs and a rough size. Lengths and part counts were measured from the OSM data. The descriptions are from general knowledge and were not checked against photos.

### 2026-12-23: Tried detailed models on Cornhill and improved Broadgate and the club

The work is on the branch `modeller-models`, with every entry pending.

- 39, 13 to 22 and 65 to 67 Cornhill each have a full model. They took 5 to 14 minutes each once the photos were found, and have 12,382 to 14,982 triangles and 187 to 262 KB. `kit.py` holds the shared parts.
- A photo texture on 65 to 67 Cornhill added 360 KB and doubled the edges close up. The plain model is the better choice.
- City of London Club has a corrected cream colour. Broadgate Tower has grey panels and greyer glass, and 201 Bishopsgate has its own frame.

Checked with City previews in a scratch branch that also had the Generator and Engine model work, beside openly licensed photos. The four full models overlap their outlines by 96% to 99%, and every file matches its hash. Problems left:

- The branch has not been built on its own, and nobody has driven past the models.
- The club's last colour change was viewed by swapping its tile, without a full rebuild.
- Two centimetres of 39 Cornhill's front stick out past the 0.15 m barrier limit at four points. It has no barrier.
- About a third of the buildings on Cornhill have no open photo good enough for a detailed front.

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
