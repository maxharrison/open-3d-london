# Modeller: progress

The next task is first.

- [ ] Check the fitted models again when Generator corrects the ground beside buildings. The survey guesses the ground under a building, and the guess spills out beside it. Then take back the terrace floor of Flamsteed House, which covers ground that is 2.8 m too low, and its raised steps. Look also at Newfoundland and at the west colonnade of the Queen's House.
- [ ] Give the platform steps and the white lift tower at the north end to the Poplar footbridge, once the station there is no longer a solid block. The generated station and lifts fill their space now.
- [ ] Model the white covered footbridge on the south side of Crossrail Place (way/704503449).
- [ ] Test the East by walking, driving, sailing and flying. The narrow places are the arches in the towers of the Blue Bridge (1.34 m wide), the footway beside Newfoundland (0.18 m to spare) and the stairs of the Royal Victoria Dock Bridge (1.5 m wide).
- [ ] Open the parapet at the north-west stairs of Waterloo Bridge again, once Generator opens the passage through Brettenham House for them (way/1348379526). The stations are in a comment in `waterloo-bridge.py`.
- [ ] Open the mapped passages in the models of 39, 13 to 22 and 65 to 67 Cornhill. Barriers block them now.
- [ ] Add the gold crowns to the far version of the Tower Bridge towers, with the next change to them.

Ask the maintainer before you start one of these.

- [ ] Model the rest of the landmarks in [the ordered list](docs/LANDMARKS.md).
- [ ] Model the places in [the rest of London](docs/LANDMARKS.md#the-rest-of-london), by piece.
- [ ] Give the houses of the 1980s a look of their own, such as at Beckton, in Rotherhithe and on the Isle of Dogs. The first two have the plain look of `semi` until then.
- [ ] Model the rest of Cornhill to the standard of the three detailed fronts.
- [ ] Draw the Aldersgate layout from the 700 m of mapped OSM kerbs. Part of the mapped kerb looks newer than the LiDAR, so trust the kerb there.
- [ ] Correct Camomile Street, Minories and the south of Gresham Street once Generator finds kerbs in LiDAR.
- [ ] Draw the new layout of Bank when there is an open source for it. Until then it stays as generated.
- [ ] Decide on the two pending heights at Temple Bar, in `places/st-pauls/`.
- [ ] Find out what way/1423007806 is, E529921 N183358, north of St Pancras. OSM has it as `building=yes` since August 2025. The survey is older and shows only the tracks there, at about 23.5 m above sea level. The map draws a block of a guessed height in the way of the tracks. If it is the deck under the tracks, give it their height.
- [ ] Correct the podium of Millbank Tower, way/111633682. The map draws brick walls and about 2 m too little height. The real one has a band of glass between stone edges.
- [ ] The ribs of Euston Tower and the fins of 8 and 100 Bishopsgate shimmer a little at 60 to 330 m. A trial on Euston Tower moved the camera by 30 cm and compared the pictures. Ribs of 0.24 m instead of 0.15 m change nothing. Every second rib, 0.3 m wide, takes away 32% of the shimmer along a side and 6 to 9% from two other places, but looks too coarse from close by. A simpler version for the middle distance would be better, and Engine has offered to look at that.
- [ ] Low priority: give Lloyd's of London its sunken ground floor and the steps down to it. The map's ground is almost level there, so Generator has to lower it first.
- [ ] 1 America Square, way/369604778, stands on the ground across the tracks of Fenchurch Street station. The real offices stand over the tracks.

## Done

Newest first. Git has the details.

- 2026-12-27: Modelled Lloyd's of London with its six service towers, stair drums, barrel roof and blue cranes. The survey puts the plant rooms and stairs up to 7 m outside the outline in OSM, so the entry has `alone` and the build does not check the overlap (0.84). The way that the cranes point, the small pipes and the south-east stair are guessed. The lower ground floor and its steps are missing, and the drums show flat faces from close by.
- 2026-12-27: Kept people on the floors of the stations. The viewer cuts a wall into level strips, so a long edge that slopes lost its top, and people got in below platforms and track beds. In the simple files these edges now stand 0.35 m above the floor, and real gaps have walls. A script that walks like the viewer found people sunk into the floor in 35% of the places at Paddington, 29% at Victoria, 28% at Euston, 24% at King's Cross, 20% at Marylebone, 6% at Stratford and 4% at Cannon Street. All are at 0% now, and the other seven are at 1% or less. The ramp from Praed Street into Paddington is open. The shed has no way in from Eastbourne Terrace yet.
- 2026-12-27: Hid four generated parts that stood inside the model of the BT Tower. OSM maps the shaft and three decks as parts that are wider than the outline of the tower, so they were not in its list. No check of the build finds that. All 156 models of the whole map were compared with the generated buildings, and no other model has this fault.
- 2026-12-27: Modelled ten towers that people know by their shape, batch 5 of [the list](docs/TOWERS.md), such as Strata and the three Barbican towers. All of them build as small areas on Generator's lower ground (a37da18). The ribs of Euston Tower shimmer a little when you look along a side.
- 2026-12-27: Modelled nine more towers of the City, batch 4 of [the list](docs/TOWERS.md). The model of the Broadgate Tower replaces the add-on with its steel frame. The whole cluster builds as one area on Generator's lower ground (a37da18). The fine fins of 8 and 100 Bishopsgate shimmer a little from some angles.
- 2026-12-27: Modelled 14 of the tallest buildings and the 14 largest stations, batches 1 to 3 of [the list](docs/TOWERS.md). People can walk inside the stations. All of them build as small areas on Generator's lower ground (a37da18), and the whole pieces still have to show it. The map's ground is still too high in parts of Paddington, Victoria, Euston, King's Cross and Marylebone, so tracks are missing or platforms stand too high there. Fronts that no open photo shows are guessed, and each script says which.
- 2026-12-27: Added `review.py`, which checks a pull request in the sandbox, builds its area and gives one result. A good model passed, and ten bad examples were stopped, such as a script that reads a file, a photo without an open licence and a file outside the place. It needs a Mac.
- 2026-12-26: Tested the short prompt for AI agents with a fresh agent, up to the first pictures of the clock tower at Clapham Common. It asked before each download and did not start without an open photo. CONTRIBUTING.md now builds the area of a place with `AREA=easting,northing,size`. `preview.py` now also hides the buildings in front of a model that is less than 2 m wide.
- 2026-12-27: Added the clock tower at Clapham Common. An agent made it in a test of the prompt for visitors. One photo shows it from the north-east, so the other sides are guessed to be the same. The height of 7.7 m comes from the photo and can be wrong by 10%. The survey reads 5.4 m, but it can miss a narrow top.
- 2026-12-26: Modelled Wembley Stadium and the Crystal Palace transmitter, each with a simple file for afar. Both build. The deck round the stadium is not in the map, so its wall shows down to the ground. The sliding roof is open, as OSM maps it. In the LiDAR survey it is partly closed. The middle levels of the mast come from photos. `preview.py` now also hides a building with a courtyard.
- 2026-12-26: Removed 78 corrections: 34 street layouts and one traffic island without an open source, and 43 drafts for Cornhill that were too basic. Only the island was in the map.
- 2026-12-26: Added a prompt for AI agents to [CONTRIBUTING.md](../CONTRIBUTING.md), and tested a first wording with a fresh agent and a pub in Bush Lane. `preview.py` now shows the top of a building from the front and the back, hides large buildings from the next cell that stand in the way, and takes pictures without a model. A new agent has not tried the final wording.
- 2026-12-26: Wrote [CONTRIBUTING.md](../CONTRIBUTING.md) and [REVIEWING.md](docs/REVIEWING.md), added `outline.py`, and made `preview.py` run model scripts in a sandbox. Checked by following the guide in a fresh clone. Not tried on Linux yet.
- 2026-12-26: Added the type `semi` for the houses of the suburbs, gave detached houses brown tiles, and listed the landmarks in the rest of London. The rule for `semi` finds 75% of the pairs in seven districts from between the wars, and also takes 17% in nine older ones.
- 2026-12-26: Sorted this folder into `docs/`, `rules/`, `tools/` and `places/`. The tiles stayed the same byte for byte.
- 2026-12-26: Added `preview.py`, which shows a model in a finished map without a build. Its pictures match those of a real build.
- 2026-12-25: Modelled twelve places in the East, in 22 models, and fitted them to the LiDAR survey. Cranes, masts, cables and the cone of the planetarium are missing in the survey, so their heights come from photos.
- 2026-12-25: Modelled the Thames bridges from Tower Bridge to Battersea Bridge, and the two station towers at Cannon Street. The backs of the towers are estimated.
- 2026-12-24: Modelled Buckingham Palace, the Victoria Memorial, the gates and railings, Wellington Barracks, the Guards Chapel, St James's Palace, Lancaster House and Clarence House. Hidden sides are estimated.
- 2026-12-23: Modelled the Shard, 30 St Mary Axe, Elizabeth Tower, the Royal Exchange, the Tower of London and Ten Trinity Square. The courtyard of Ten Trinity Square is a guess from LiDAR.
- 2026-12-23: Designed the 25 building types, the stucco areas and the construction sites. The types were not checked against streets. The construction sites are not built yet.
- 2026-12-23: Modelled three fronts on Cornhill, the City of London Club and the steel frames at Broadgate. No photo shows the sides or the back of the club.
- 2026-12-23: Compared corrections with 3D models. Use the generator with right heights for most buildings, detailed corrections for named buildings, and models for landmarks and ornate fronts. An OSM update stops the build for both until someone checks the entry.
