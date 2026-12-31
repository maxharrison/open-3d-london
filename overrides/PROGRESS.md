# Modeller: progress

The next task is first.

- [ ] Free the northern footway of Admiralty Arch. The mapped building site, way/992157125, reaches up to the arch and covers the end of the footway. People get from The Mall through a gap in the hoarding into the site, and no further. Its western edge has to lie about 2 m further east, which needs a source and an approval.
- [ ] Get the 16 heights from the survey approved, on the branch `modeller-tower-styles`. For One Casson Square the survey shows 123 m and the map has 105 m. That height is not in the files, because one building can only have one correction, and its style already has it.
- [ ] Check the fitted models again when Generator corrects the ground beside buildings. The survey guesses the ground under a building, and the guess spills out beside it. Then take back the terrace floor of Flamsteed House, which covers ground that is 2.8 m too low, and its raised steps. Look also at Newfoundland and at the west colonnade of the Queen's House.
- [ ] Give the platform steps and the white lift tower at the north end to the Poplar footbridge, once the station there is no longer a solid block. The generated station and lifts fill their space now.
- [ ] Model the white covered footbridge on the south side of Crossrail Place (way/704503449).
- [ ] Test the East by walking, driving, sailing and flying. The narrow places are the arches in the towers of the Blue Bridge (1.34 m wide), the footway beside Newfoundland (0.18 m to spare) and the stairs of the Royal Victoria Dock Bridge (1.5 m wide).
- [ ] Open the parapet at the north-west stairs of Waterloo Bridge again, once Generator opens the passage through Brettenham House for them (way/1348379526). The stations are in a comment in `waterloo-bridge.py`.
- [ ] Open the mapped passages in the models of 39, 13 to 22 and 65 to 67 Cornhill. Barriers block them now.
- [ ] Add the gold crowns to the far version of the Tower Bridge towers, with the next change to them.
- [ ] Look at the 63 towers in the map once Engine and Generator show their styles, and correct colours that look wrong. The 19 guesses need a photo or a visit. `places/tower-styles/` waits for the maintainer's approval.
- [ ] Finish the junction at Old Street, `places/old-street-junction`. The arches, the vents, the enclosure and the furniture of the plaza are modelled, and two corrections wait for approval: 99 City Road in glass, and the finished building site, way/694572327, which OSM still had in May 2026. So far they were only checked on level ground at 17.3 m, with OSM data from the API, because the survey could not be downloaded. Next, build with the survey and check the heights and the station stairs. Then:
  - Check with the survey how far east the canopy and the furniture stand. They fit each other within about 0.5 m, but the photos leave 2 to 3 m open for the whole group.
  - Check the western foot of the arches, at E532745.6 N182482.3. The photo of 2025-04-28 looks along the walkway beside it and does not show it, so it may stand a few metres too far west or north.
  - Check the height of the Bezier Apartments (terraces at 46.6 m and 40.6 m above the ground) with the survey, and its back with a photo.
  - Check the height of 99 City Road with the survey, and its south side, east side and roof with photos.
  - Approve the height and look of the White Collar Factory, and check its 60 m with the survey.
  - Add the bollards behind the hire bikes.

Ask the maintainer before you start one of these.

- [ ] Model the rest of the landmarks in [the ordered list](docs/LANDMARKS.md).
- [ ] Model the places in [the rest of London](docs/LANDMARKS.md#the-rest-of-london), by piece.
- [ ] Give the houses of the 1980s a look of their own, such as at Beckton, in Rotherhithe and on the Isle of Dogs. The first two have the plain look of `semi` until then.
- [ ] Model the rest of Cornhill to the standard of the three detailed fronts.
- [ ] Draw the Aldersgate layout from the 700 m of mapped OSM kerbs. Part of the mapped kerb looks newer than the LiDAR, so trust the kerb there.
- [ ] Correct Camomile Street, Minories and the south of Gresham Street once Generator finds kerbs in LiDAR.
- [ ] Draw the new layout of Bank when there is an open source for it. Until then it stays as generated.
- [ ] Delete the two pending heights at Temple Bar, in `places/st-pauls/`. They are wrong: they give the side bays 13 m, because the survey reads the taller buildings beside them. The photos show about 6.7 m, and OSM has 7 m.
- [ ] Replace the building site in `places/old-city-hall/` when the new building stands. It shows the state of 2026, and the file says which parts are guessed.
- [ ] Open the side gates of Marble Arch or keep them open. OSM has them locked (node/12786716435 and 436). The model leaves them open, so that people can walk through.
- [ ] Look at the block of "The Arts at Marble Arch", way/1516152878. The map draws five floors of brick, and no source gives its height.
- [ ] Find out what way/1423007806 is, E529921 N183358, north of St Pancras. OSM has it as `building=yes` since August 2025. The survey is older and shows only the tracks there, at about 23.5 m above sea level. The map draws a block of a guessed height in the way of the tracks. If it is the deck under the tracks, give it their height.
- [ ] Correct the podium of Millbank Tower, way/111633682. The map draws brick walls and about 2 m too little height. The real one has a band of glass between stone edges.
- [ ] The ribs of Euston Tower and the fins of 8 and 100 Bishopsgate shimmer a little at 60 to 330 m. A trial on Euston Tower moved the camera by 30 cm and compared the pictures. Ribs of 0.24 m instead of 0.15 m change nothing. Every second rib, 0.3 m wide, takes away 32% of the shimmer along a side and 6 to 9% from two other places, but looks too coarse from close by. A simpler version for the middle distance would be better, and Engine has offered to look at that.
- [ ] Low priority: give Lloyd's of London its sunken ground floor and the steps down to it. The map's ground is almost level there, so Generator has to lower it first.
- [ ] A small place where people stand below a floor. At Crossrail Place, beside the road at E537756 N180442, the road lies 0.6 m below the floor of the model on 2 m², and the page can start a walk there.
- [ ] 1 America Square, way/369604778, stands on the ground across the tracks of Fenchurch Street station. The real offices stand over the tracks.

## Done

- 2026-12-29. Warmed the Barbican brick paving and roofs. Checked the Lakeside Terrace, Beech Gardens and Defoe Place views, 21,459 samples per model set and the overrides. Only the brick colour changed in the 49 GLBs.

Newest first. Git has the details.

- 2026-12-31: Gave the White Collar Factory a height, floors and a look by tags, because OSM has none. A photo solved against its outline gave 60 m, give or take 3 m, and 13 floors above a base of two. The entry waits for approval. A preview build, the street check and a picture from the north were checked, on level ground. The street check still lists the same four tiny faults. Left: the set-back joints between its three blocks and the frame on the roof are not drawn, and the back is a guess.
- 2026-12-31: Modelled 99 City Road: the blue glass box over the recessed entrance and round the white tower, and the glass that steps down over Old Street. Three photos, solved together against the OSM outline, gave the heights to about a metre, the tower and the recess. The model replaces the generated building, so its waiting correction to glass is gone. The build, the street check, walks along both fronts and to the doors, and pictures from two sides were checked, on level ground. The street check still lists the same four tiny faults. Left: the south and east sides, the far end on Old Street and the plant on the roof are guesses.
- 2026-12-31: Modelled the Bezier Apartments: two round towers of 14 and 12 floors with white balconies, fins and metal crowns, the link between them and the wing behind. The plan is from OSM. Open photos gave the floors, the outline and the crowns, and two cameras solved against OSM gave the height. The build, the street check, a walk along the front and pictures from near and far were checked, on level ground. The street check still lists four tiny faults that a build without the junction also has. Left: no photo shows the east walls, the link or the wing well, so these are guesses, and the survey has to confirm the height.
- 2026-12-31: Corrected the canopy of Old Street station. The front is 12.3 m wide, not 14.7 m, and the roof is one slope that rises to the back. Three photos, solved together, gave the shape, and people in them gave the scale. This opens the walkway beside the enclosure. The check of the station, a walk through the walkway and one down the stairs passed, on level ground. Left: no photo shows the back, and the survey has to confirm the place.
- 2026-12-29: Added `check.py` with `check.js`, one test tool for all streams. It holds the clock of the published page, so a walk of 220 m takes three seconds, and needs no change in `viewer/`. Round 5 with 12 views and 10 walks took 519 seconds with the old scripts, 27 with the tool, and 40 with the comparison to the live map. It found a hole in a floor, a wall across a route and two missing files, each planted on purpose. The live map compared with itself has no pixel that differs. It walks only the routes that it gets, so the test of all places that a person reaches stays with the older scripts, for stations and cuts. The walk is on Low and does not cycle, drive or fly.
- 2026-12-29. Opened the Euston railway frontage for the 11.6 m Tube piazza entrance in both files. Checked both bays from 18 m away to the stair top with the viewer collision code and live pavement. The pavement is 12 to 13 cm above the nominal sill. Compared the meshes outside the frontage.

- 2026-12-29: Fitted brick paving and recessed seating at the Barbican, darkened the concrete and added trailing plants. Compared six views with Commons photos. The override check and 14,540 viewer collision samples passed. Deeper seating needs a cut in the bank.

- 2026-12-29: Added 32 [Barbican Estate](places/barbican-estate/NOTES.md) exterior models around the existing towers. Checked the overrides, a local map, the Commons comparisons and the raised routes in both sets of GLBs. Engine still needs to test walking. The podium levels and school wings are simplified.

- 2026-12-29. Refined the South Bank concrete finishes, Hayward roof lights and stairs, and the Queen Elizabeth Hall undercroft. Replaced the generated house on way/1060462032 with the container frontage. Checked the map against six Commons views, nine stair routes and the Oxo deck in Chrome. Commons was busy, so five other façades still lack photo checks.

- 2026-12-29. Built Capital Tower and both stair cores beside the Union Jack Club. Checked the paired towers against the Waterloo Road photo and a 0.947 footprint overlap. The framing rhythm is estimated.

- 2026-12-29. Checked the Old Vic entrance and 0.949 overlap. The frontage ornament is estimated from the outline and survey because Commons search was busy.

- 2026-12-29. Checked the Sandell Street group and 0.944 overlap, including the 25-storey neighbour. The window spacing is estimated.

- 2026-12-29. Compared the church with the garden photo and checked 0.954 overlap. The survey misses the steeple, so its height is estimated.

- 2026-12-29. Checked the set back roofs and street frontage in the map and 0.937 overlap. The window rhythm is estimated.

- 2026-12-29. Checked the university frontage and raised roofs in the map and 0.973 overlap. The light wells are simplified.

- 2026-12-29. Built both mapped Whitehouse ranges and checked the courtyard view and 0.965 overlap. Bay widths are estimates.

- 2026-12-29. Built the North Block with a pitched roof and checked 0.928 overlap and the approach in Chrome. Windows are estimates from the survey envelope.

- 2026-12-29. Checked both towers together in Chrome and a 0.973 overlap. Kept the existing reviewed style for distant views.

- 2026-12-29. Checked the shorter Casson tower from Waterloo Bridge and a 0.975 overlap. Balcony returns are estimates.

- 2026-12-29. Checked the map and 0.913 overlap. Used the OSM height of 50 m because the scan predates the building.

- 2026-12-29. Checked the green balcony returns, survey levels and a 0.977 overlap. The link uses its mapped height.

- 2026-12-29. Checked Two Southbank Place against the river photo, survey and 0.977 overlap. Roof plant is simplified.

- 2026-12-29. Built the five surveyed roof levels of One Southbank Place. Checked the map and 0.976 overlap. Bay spacing is estimated.

- 2026-12-29. Checked 0.940 footprint overlap and the river view in Chrome. The survey catches the IBM refurbishment in progress. Kept the generated works on the former ITV site.

- 2026-12-29. Checked the yard and shutters against Commons views and 0.979 footprint overlap. Colour order and shutter spacing are estimates.

- 2026-12-29. Added the wharf, open passages and riverside deck. Checked a 0.958 footprint overlap and the quay view in Chrome. The lantern omits lettering.

- 2026-12-29. Checked both BFI Southbank fronts under the bridge in the map. The canopy has a plain red fascia.

- 2026-12-29. Checked the IMAX drum against the survey and the roundabout view in Chrome. The external frame spacing is estimated.

- 2026-12-29. Built the two halls, their public decks and skate banks. Tested the stairs in both files and checked the map. Some tree crowns reach into the soffit.

- 2026-12-29. Built the Hayward Gallery and roof lights. Compared the entrance with Commons views and traced the public stair in both files. The roof light spacing is approximate.

- 2026-12-29. Modelled the National Theatre from its OSM parts and survey roof levels. Checked the South Bank build and two views in Chrome. The terrace stairs and recesses are estimates.

- 2026-12-29. Modelled the Royal Festival Hall, its terrace and both river stairs. Checked both files in the South Bank build and compared the river and terrace views with Commons photos. The rear bays are estimates.

- 2026-12-29: Modelled round 3: St Paul's Cathedral, Temple Bar, Marble Arch, Wellington Arch, HMS Belfast with her footbridge, Battersea Power Station with its square, and the old City Hall as the building site that it is in 2026. Checked on a copy of the live tiles, with the collisions of the page: people walk up the steps of St Paul's, through all three arches, from the quay over the bridge onto the deck of HMS Belfast, across the square at Battersea and along the river past the site. Nobody gets into a building or below the steps. The interiors are closed. The ground around the old City Hall and at the pier of HMS Belfast changed, and `check.py` finds nothing new there. No full build was run. Some trees beside Battersea and the old City Hall are far too tall, which is noted for Generator.
- 2026-12-28: Modelled round 2 of the West End, eleven models from Westminster Cathedral to 123 Victoria Street, and took three trees off the terrace of County Hall. Checked on a copy of the live tiles: people walk up the steps of the cathedral, through Admiralty Arch and into the portico of Canada House, and nobody gets into a building or below a floor. The site before Admiralty Arch is open ground now, without the invented tower and its crane. A tree beside the lion that no longer exists is gone, and The View and Verde have the colours of their photos. The next full build takes the hoarding away beside the Victoria Palace Theatre and leaves bare earth, which is noted for Generator. No full build was run.
- 2026-12-28: Modelled the London Eye, County Hall, Trafalgar Square with Nelson's Column and its fountains, the National Gallery, the Sainsbury Wing, St Martin-in-the-Fields, Cardinal Place, Portland House and the two buildings of Nova. The wheel turns clockwise, seen from the river, and the fountains have water. It needs a page that can turn it, such as `engine-turning`. Five lawns that brought large trees into the roof garden of Cardinal Place are gone. Checked on a copy of the live tiles, by walking with the keys up the steps, into the porticos, onto the boarding deck, through Cathedral Walk and up to the roof garden. The interiors are closed. No full build was run. The terrace of the square and the rims of the fountains are slightly too high, and the lamps on the terrace are the modern ones of the map. [MODELS.md](docs/MODELS.md) now says how to convert coordinates, because a wrong conversion had moved three models by 1.7 m.
- 2026-12-28: Found that No. 8 and No. 9 Thames City in Nine Elms, 177 and 125 m tall in the survey, stand in the finished map as blocks of 10 m. OSM gives their parts no height. Generator takes their height from the survey now, and the pending entries in `places/thames-city/` give them style and colours. Generator also found 18 height tags in OSM that the survey contradicts. 16 of them have a pending entry, in `places/survey-heights/` and for One Casson Square in `places/tower-styles/`. The other two keep their tag: way/1146073403 is a low part at the foot of Elizabeth Tower, and way/1389773664 is a sloping stone ledge of 2 m beside a taller building. There the survey reads the neighbour. The list of the 100 tallest had missed them for the same reason. Found while matching a photo to the directions of the towers. Not seen in the map yet.
- 2026-12-28: Chose a style and three colours for each of the 63 towers without a model, in `places/tower-styles/`. 44 come from open photos and 19 are guesses. River Park Tower, the twin of the Park Hyatt, was missing from the list and has the same look now. All were compared with their photos in Engine's test page, by day and at golden hour, and 31 colours are darker or greyer since. Checked against the version of each building in the OSM extract, and side by side with the photos as flat drawings. The build does not know the `map:tower` keys, so a build of central London stops at this file until Generator adds them.
- 2026-12-28: Repaired the simple files of Marylebone and Waterloo stations. At the open end of Marylebone a step catches people where the map's own platforms drop, so 0 of 61 m² are left. The simple tracks of Waterloo ran 1.5% too far, below the visible concourse. 13 of 103 m² are left there, under the front steps. A gap beside the gate in Waterloo's front is closed too. An earlier note blamed the curved platforms, which was wrong. Checked in the page on `london-7b`.
- 2026-12-28: Brought Euston, Charing Cross and Paddington back to their heights. The map puts `y = 0` of such a model at its ground at the point of the entry, and that ground had changed by 0.2 to 0.3 m, so the models no longer met their tracks, and the ground covered the track beds of Euston. The scripts allow for it now. Paddington stands 0.1 m higher than before, to stay above the ground.
- 2026-12-28: Closed a way in below the floor of King's Cross. The map draws its own platforms at the north end of the suburban shed now, about 0.5 m lower than those of the model. The simple file has a step there. Checked in the page on `london-7b`, where nobody gets in below the floor any more.
- 2026-12-27: Repaired the simple files of five models for a viewer that makes them solid, and checked them in the page. At Crossrail Place and under the colonnades of Queen Mary Court and King William Court, people got in below the floor where the ground is 0.5 to 0.6 m lower: too low for a wall to stop them, and too high for a step. A rim 0.13 m above the floor closes this. At Wembley Stadium two mapped roads run in below the stands, and the page could start people there, shut in the base. Walls fill these roads now. The simple roof of The O2 has more points and follows the cloth to about 0.3 m. Also widened the simple floor of London Bridge, which leaves 8 m² of the 100 m², and opened French Ordinary Court, the lane through the base of Fenchurch Street station. The height of its vault is a guess. Waterloo keeps about 100 m² along its curved platforms, because its simple file is at the limit of 2,000 triangles.
- 2026-12-27: Repaired the simple files of six stations for a viewer that makes every model solid. Checked in the page itself: a person walks in from the street at all 14 stations and nothing inside stops them. At 13 they reach a platform. At Blackfriars it is only the hall, because its platforms belong to the bridge. Then a script filled everything that a person can reach. The page can start people on roads that run below a floor, so Euston, Paddington, Liverpool Street and Fenchurch Street have walls there, closer than a car is wide. Up to about 100 m² stay below a step or a platform edge at Waterloo and London Bridge, and less than 50 m² at King's Cross, Cannon Street, Liverpool Street and Stratford. The other models were filled too, apart from the cable car. The five with faults are in the list above.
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
