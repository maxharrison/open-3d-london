# Modeller: progress

The next task is first.

- [ ] Check the fitted models again when Generator corrects the ground beside buildings, also in central. The survey guesses the ground under a building, and the guess spills out beside it. Then take back the terrace floor of Flamsteed House, which covers ground that is 2.8 m too low, and its raised steps. Look also at Newfoundland and at the west colonnade of the Queen's House.
- [ ] Give the platform steps and the white lift tower at the north end to the Poplar footbridge, once the station there is no longer a solid block. The generated station and lifts fill their space now.
- [ ] Model the white covered footbridge on the south side of Crossrail Place (way/704503449), later. Photos 13 and 35 of the place show it.
- [ ] Correct what Engine finds in the East. Nobody has walked, driven, sailed or flown there yet. The narrow places are the arches in the towers of the Blue Bridge (1.34 m wide), the footway beside Newfoundland (0.18 m to spare) and the stairs of the Royal Victoria Dock Bridge (1.5 m wide).

Start nothing below without asking.

- [ ] Open the parapet at the north-west stairs of Waterloo Bridge again, once Generator opens the passage through Brettenham House for them (way/1348379526). The stations are in a comment in `waterloo-bridge.py`.
- [ ] Open the mapped passages in the models of 39, 13 to 22 and 65 to 67 Cornhill. Barriers block them now.
- [ ] Add the gold crowns to the far version of the Tower Bridge towers, with the next change to them.

The user paused everything below. Do not start any of it without asking.

- [ ] Decide what to do with the 43 pending entries in `places/cornhill/`. The user reviewed them and did not approve them, because they look too basic.
- [ ] Model the rest of Cornhill to the standard of the three detailed fronts.
- [ ] Cover the rest of the City in the agreed order in [the City plan](docs/CITY.md), a street at a time.
- [ ] Redraw the Aldersgate layout from the 700 m of mapped OSM kerbs, once Generator's new road edges are in. Show the user before and after pictures. Part of its mapped kerb looks newer than the LiDAR, so trust the kerb there.
- [ ] Correct Camomile Street and Minories once Generator finds kerbs in LiDAR. Trace the south of Gresham Street by hand.
- [ ] Redraw Bank when there is a source for the new layout that we can use. Until then it stays as generated.
- [ ] Model the rest of the landmarks in [the ordered list](docs/LANDMARKS.md).
- [ ] Give the houses of the 1980s a look of their own, such as at Beckton, in Rotherhithe and on the Isle of Dogs. The first two have the plain look of `semi` until then.
- [ ] Model the places in [the rest of London](docs/LANDMARKS.md#the-rest-of-london), by piece. The user has not seen the list yet.

## Done

Newest first.

### 2026-12-26: The suburbs: semi-detached houses and a list of landmarks

- [FACADES.md](docs/FACADES.md#semi-detached-houses) has a new type, `semi`, with five looks. 10% of its walls are red. Generator writes the code.
- [LANDMARKS.md](docs/LANDMARKS.md#the-rest-of-london) lists 107 rows for the pieces outside central and the East, 36 full and 71 simple.

Checked the rule for `semi` on districts of known age, with outlines from OSM and heights from the survey in the East. A home that is not clearly from between the wars stays Victorian. On average the rule finds 75% of the pairs in seven districts from that time, and takes 17% in nine older ones. All 125 OSM IDs in the list exist and lie in their piece. Test houses in a copy of the Greenwich tiles show the look, with bay windows as ordinary rows and no change to the format or the viewer. Generator's build round Kew has it on real streets, with one door for each home in all 645 pairs and rows, and the user approved it. The tiles of detached houses are brown now and no longer orange. Problems left: the looks and descriptions come from general knowledge, and pairs from the 1980s have no look of their own yet.

### 2026-12-26: Sorted the folder

The notes are in `docs/`, the looks and districts in `rules/`, `kit.py` and `preview.py` in `tools/`, and every place in `places/`. `MAP_PREVIEW` takes `places/<area>` now, or `rules` for the stucco districts.

Checked with builds of Bishopsgate and Chelsea Bridge before and after: all tiles and the page are the same byte for byte, and the GIS files differ only in their time stamps. All 91 model scripts write the same files. No problems left.

### 2026-12-26: Pictures of a model without a build

`preview.py` runs the script of a model and photographs it in a finished map, in about 7 seconds instead of 55. [MODELS.md](docs/MODELS.md#look-at-a-model-while-you-work-on-it) says how to use it and when a real build is still needed.

Checked against real builds from the same four views: the Altazimuth Pavilion and the Queen's House have no different pixel, also in a map that never had the pavilion, and Grosvenor Bridge differs only in the moving water. Two previews at once from the same map work and leave its files as they were. Now and then two pictures of the same real build differ along fine edges, probably because the viewer drops effects when it is slow. Problems left: a tree can stand in the way of a fixed view, so add one with `--view`.

### 2026-12-25: Two groups of landmarks in the East, on the real ground

All twelve places are modelled, in 22 models: the O2, the Thames Barrier, the cable car, Canary Wharf, Greenwich, the Blue Bridge, three footbridges, the Royal Observatory, Crossrail Place and 14 dock cranes. They were made from open photos and OSM, and then fitted to the 1 m LiDAR survey.

Checked with a real build of all ten areas, with Generator's code for the bigger map and Engine's new viewer, and in pictures beside the photos. Problems left: the survey misses the cranes, masts, cables and the mirrored cone of the planetarium, so their heights come from photos.

### 2026-12-25: Moved Grosvenor Bridge by 1.7 m

Its sizes came from OSM outlines that were converted without the Ordnance Survey grid file, so the whole bridge lay 1.7 m too far east. It overlaps its mapped outline by 99% now, and by 93% before.

Checked all 16 bridge folders and the palace gates against outlines converted with the grid. The other bridges and the railings are in place. The area builds with all three models. Problems left: Engine has not walked under the moved bridge.

### 2026-12-25: The Thames bridges and the palace area are in `main`

`main` 5d44899 shows all 71 models. New in this milestone are all Thames bridges from Tower Bridge to Battersea Bridge in 34 models, the 18 models of the palace area and the two station towers at Cannon Street in one model. The user looked at the central build and said that all looks good.

The last changes:

- The Cannon Street towers replace only their own ten parts. The rest of the station stays generated. They have 7,900 triangles and overlap by 0.949.
- The four towers of Albert Bridge stand on the pavement, where LiDAR shows them. The strips leave about 1.5 m to the road at the south-west tower and at least 2.9 m at the others. A small change at the south-west tower can stop the build.
- The far railing of Chelsea Bridge is as dark as the detailed one. It turned pale at 723 m.

Checked with builds of Albert Bridge, Chelsea Bridge and Cannon Street, with photos, and with the coordinator's central build. Engine passed the Cannon Street towers, Albert Bridge, the north-east stairs at Waterloo Bridge and the south-west stairs at Tower Bridge. Problems left: the north-west stairs at Waterloo Bridge end inside Brettenham House, so the parapet is closed there again. The backs of the Cannon Street towers are estimated, and a plane hits the open arches at their top, because the solid shape is the generated tower.

### 2026-12-24: Opened Waterloo Bridge and Tower Bridge at their stairs

The parapet is open at both north stairs of Waterloo Bridge and at the south-west stairs of Tower Bridge. Each opening is 0.2 m longer at both ends than the break in `decks.json`, because a person needs about 0.8 m.

Checked with a build of each area and in pictures. All models fit the deck. Engine passed two of the three. The north-west opening at Waterloo is closed again, because those stairs run through Brettenham House, which is solid.

### 2026-12-24: Approved the bridges and the palace area

33 bridge models and the 18 models of the palace area are in the map. The user then dropped approval for models. [AGENTS.md](AGENTS.md) has the new rule. Other overrides still need the user.

Checked that both commits changed only the flags. Blackfriars Bridge followed when Generator had put its deck edge back in 7fa3e3e.

### 2026-12-24: Modelled 14 more Thames bridges

Westminster, Waterloo, London, Southwark, Lambeth, Albert, Vauxhall, Battersea, Millennium, Hungerford with both Golden Jubilee footbridges, Blackfriars, Blackfriars Railway with the old red piers, Cannon Street and Grosvenor. Chelsea has its towers on `on_deck` strips. The parapet of Southwark is open at three stairs.

Checked with a build of each bridge's area, with the new river banks and with photos. Engine drove, walked and flew through most of them. Later it passed Blackfriars, Chelsea, and the changed ends of London, Southwark, Millennium and Hungerford.

### 2026-12-24: Modelled Tower Bridge

Four models in `places/tower-bridge/`: the towers, the middle, and the north and south spans. Each has a simple file for far views and for collisions.

Checked with a real build of the `tower-bridge` area from `generator-roofs` a6c9172. All four fit the deck. Compared with 8 photos, and looked at from the river, the road and 1.1 km away with Engine's `engine-roofs`. Engine drove, walked and flew through an earlier version (1165a20). It later passed the changed ends too.

### 2026-12-24: Modelled the barracks, St James's Palace and its neighbours

Five models: Wellington Barracks and the Guards Chapel in `places/wellington-barracks/`, and St James's Palace, Lancaster House and Clarence House in `places/st-james/`.

Checked by building the whole palace group of 18 models together from `generator-roofs`. Overlaps are 0.904, 0.921, 0.985, 0.958 and 0.938 in that order. Compared 16 views with photos. No wall blocks a mapped road or path beside the five, and the arcade on Marlborough Road is open with 2.4 m of height. Problems left: nobody has walked or driven it, and hidden sides are estimated.

### 2026-12-24: Modelled Buckingham Palace, the Victoria Memorial and the gates

13 models in `places/buckingham-palace/`, `places/victoria-memorial/` and `places/palace-gates/`. Gates that a mapped road or path goes through are open. The two gates on Buckingham Gate stay generated, because no open photo shows them well.

Checked by building all 13 together with `generator-bridges`, which has the overlap rule that the memorial needs. The palace scores 0.949, the memorial 0.917 and the piers 0.964. Compared 25 views with photos. In a plan of all barriers, people and cars reach The Mall, the forecourt and Constitution Hill, and no barrier comes within 1 m of the middle of a mapped road. Problems left: nobody has walked or driven it, and the garden steps of the palace are blocked, because models are solid.

### 2026-12-23: The user approved the landmarks, stucco areas and corrections

22 entries are now in the map: the 11 landmark models with the Shard's raised entrance, Ten Trinity Square, the path under the Bloody Tower, the Cornhill pavement, the seven stucco areas and the colour of C. Hoare and Company. The user set the flags.

Checked that only the flags changed, that `overrides.py --check` counts 44 approved entries on the central layers, and that the City builds. Problems left: no central build, walking or driving test.

### 2026-12-23: Chose the brick for the backs of buildings

Plain brick backs drew in #907d5e, which looked more yellow than the fronts. `building_types.json` now has a `back` colour of #7b7161, the palest Georgian terrace brick. It shows as about #94846c in the sun.

Checked beside #907d5e and #857966 in five views of the City and Pimlico, in sun and shade. Problems left: Generator's code needs this key from now on, so the two must merge together.

### 2026-12-23: Gave fewer buildings a garage door

Central had about 12,500 garage doors, because the share was per bay and covered every shed. Now only buildings tagged as garages have a door in every bay, and other outbuildings have none. A mews house has one at most, in 60% of cases. [FACADES.md](docs/FACADES.md) also has Generator's rules for tall buildings and parts, fronts on paths, and the final format of doors.

The 60% comes from 68 houses in open photos of 16 mews streets, counted by eye. OSM has only 24 mapped garage entrances on central buildings, and none on a mews house, so it cannot settle the share. Generator built central with this: 4,051 garage doors, about 2,600 on garages and carports and 1,440 on mews houses.

### 2026-12-23: Tuned the brick and concrete colours in the viewer

Sunlit brick showed brighter and more orange than the approved styles page, and concrete 18 to 30 levels brighter. All 19 brick and 8 concrete wall colours in `building_types.json` are now darker, so that a wall in the sun shows within 2 levels of the page. A pending entry in `places/fleet-street/` removes a lemon colour from C. Hoare and Company, which drew as lime yellow. The seven stucco areas are here too, all pending.

Checked with colours measured in one City view, before and after pictures of the City and Pimlico, and builds of both with the pending entries. Stone was already within 12 levels of the page. Problems left: colours mapped in OSM and Generator's own brick colours still show too bright, and Generator has to change those. Shaded brick is very dark. No central build.

### 2026-12-23: Modelled Ten Trinity Square and lifted the Shard's entrance

Ten Trinity Square has a full model with 39,958 triangles and 684 KB. A subagent made it from open photos, OSM and LiDAR in 24 minutes over two passes. Its tower top matches LiDAR at 67.4 m. The Shard's north entrance moves up 8.3 m to the station square, and its canopy to the 23.2 m that LiDAR shows.

Checked beside the photos, with previews on the current code and on Generator's raised square, and with plans of the walls and barriers. Problems left: no walking or driving test. Nobody can walk in between the columns of Ten Trinity Square. Its courtyard is a guess from LiDAR, because no open photo shows it.

### 2026-12-23: Modelled five landmarks

The Shard, 30 St Mary Axe, Elizabeth Tower and the Royal Exchange have one model each, and the Tower of London has seven. They have 19,596 to 39,692 triangles and 434 to 775 KB, inside the new landmark limit. A subagent made each one from open photos, OSM and LiDAR in 15 to 26 minutes.

Checked beside the photos from the street and the air, with a preview build of each area and a normal City build. Problems left: no central build, walking or driving test, or frame rate. Nobody can walk between the legs of 30 St Mary Axe. Three gates of the Tower are shut because no path is mapped through them.

### 2026-12-23: Designed the building styles, stucco areas and construction sites

- [FACADES.md](docs/FACADES.md) gives every building one of 25 types, with rules to pick it, and [building_types.json](rules/building_types.json) holds the looks. The rules were run on 67,634 mapped buildings in the central area. The types were not checked against streets.
- Seven stucco areas are drawn round named streets, for about 3,200 buildings. One open photo was checked in each.
- [SITES.md](docs/SITES.md) fills construction sites with buildings at five stages. The rules were run on all 222 sites, and a prototype drew two of them.

### 2026-12-23: Blocked closed passages in the Cornhill models

OSM maps passages through 39, 13 to 22 and 65 to 67 Cornhill, so their stand-ins are open where the models are solid. Barriers now close them. The user approved them. Checked with a preview build and a plan of each model.

### 2026-12-23: The user approved the six models and the Broadgate cladding

All 12 entries are in the map, and the user tested them.

### 2026-12-23: Listed the bridges and landmarks worth modelling

[LANDMARKS.md](docs/LANDMARKS.md) gives 20 entries for bridges and 30 for landmarks in order, each with what it needs and a rough size. Lengths and part counts were measured from the OSM data. The descriptions are from general knowledge and were not checked against photos.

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
