# Generator: progress

The next task is first. Counts are for the central London rectangle, from the December 2026 audit.

## Now

In this order:

1. [ ] All of Soho as real houses, once the maintainer has seen [the test block](HOUSES.md#the-test-block). The program, the page and the block at Frith Street are built on the branch `soho-fronts`. `release.sh` and `build.sh` run `packs.py`, so the block goes into the next map that comes from this code. Test first whether `patch.py` still puts a place into a map with packs, because nobody has.
2. [ ] Put the places that are approved into the live map, as [PATCHING.md](PATCHING.md) says.
3. [ ] A full build of the whole map, when enough has collected. It brings in what a patch leaves out:
   - AirW1, the whole block between Glasshouse Street, Brewer Street and Sherwood Street at Piccadilly Circus, way/107803105. The map has an empty square there. OSM gives the building `end_date=2006`, the year the old hotel in it closed, and `demolished()` in `objects.py` leaves it out. Correct the tag in OSM or skip it for this building. Its model waits in `places/soho-4` and goes in when `packs.py` finds the building.
   - The piers of bridges stay out of openings. Now this is so only round Waterloo.
   - Brick pavers on paved streets. That changes 25,760 tiles, about 5.5 GB.
   - Deeper recesses in the fronts of the Barbican, if Modeller still wants them.
   - Everything under **Faults to fix** that is done until then. Do those first that many people see.
4. [ ] Building styles and glass types. Steps 1 to 3 of 5 are done. Next is step 4, the glass types. Modeller's `overrides/docs/FACADES.md` has the rules, the format and the build order.
5. [ ] All the trains, as [TRAINS.md](TRAINS.md) plans. The DLR, the Overground, the Elizabeth line and c2c are done. Next are Thameslink and the lines south of the river. The list of faults is there too, and the stairs to the platforms of the DLR are the first of them.
6. [ ] Put the pieces 0-1, 1-0, 1-2, 2-0, 2-1, 2-2 and 4-0 into the live map. They were built for a test on 2027-01-02. They bring the platforms of 13 stops, the bridge over St Pancras Way, and a track at Stonebridge Park that lies in a trench 30 m deep today. 3-1, 3-2 and 3-3 are next, for Shoreditch High Street, Brockley and Sydenham. With 0-1 in the map, take `between` off the Lioness line in `overrides/rules/trains.json`. Until then its trains turn at Willesden Junction, before the trench.
7. [ ] The western Tube stations, when they are approved. Each tunnel has to end at least 14 m before a curve tighter than about 90 m.

After the building styles: ground materials. Modeller is writing the plan in `overrides/GROUND.md`. It adds surface kinds to the tiles, so agree the format with Engine first.

## Faults to fix

- [ ] OSM is drawn up to 1.8 m beside the survey in some places. Modeller measured the shifts of all outlines within 300 m: Lamb's Conduit Street 1.8 m west, Brunswick Square 1.5 m east, Soho and Marylebone 1 m west, Holborn 1 m north, Fitzrovia 0.5 m west. It matters wherever the survey is read close to a wall, such as for roofs and the ground beside a house.
- [ ] The far view still shows the generated building where a model has no far file, such as the 39 houses of Lamb's Conduit Street.
- [ ] `check.py` of `waterloo-tube` stops at an entry without `level`, before it looks at the openings. That is Modeller's tool.
- [ ] A part that lies 50 to 90% in one outline is drawn beside the outline and not instead of it, so two buildings stand in one place. `footprints` in `objects.py` gives a part to an outline only from 90%. There are 112 such parts, 76 of them with more than 40 m² in the outline, first way/755945975 at the Broadcast Centre, way/1490078695 at The Peninsula and way/1487969807 beside Liverpool Street station. Cut such a part out of the outline. Modeller found it.
- [ ] Outlines that stand in one another. In the tiles of version C there are 1,371 pairs of building rows that share more than 60 m² over more than 3 m of height, 641 of them with roofs within 3 m of each other. Their walls show through each other. Some come from the parts above, others are mapped twice in OSM, such as way/40770466 and way/294894099 beside Heal's.
- [ ] Parts with `indoor` are left out now. That takes 12 free shafts away, such as two in Oxford Street at E529829 N181334, and 43 lifts and 13 other parts inside a building. Nine of those have no `level`. Most are the mass of the building: 55 Broadway, way/409816768, and six at Lambeth Palace, relation/1403938. Keep parts without a `level` that are not a lift. After the next full build, look at both, and at the station roofs that had a lift above them.
- [ ] Buildings with `level` below 0 and no `indoor`: 27 are drawn, most of them the shops of One New Change, way/320420938 and others. A `layer` below 0 says nothing, because most of the 94 buildings with it are real, such as ExCeL.
- [ ] Euston: the ramp to the parcels deck, way/110657038, ends at 26.1 m instead of 29.9 m. `observe` in `levels.py` takes the survey for the roof of the station, way/4960746, whose outline covers the ramp. OSM gives the building layer 1 and the ramp layer 2. A building with a lower layer than the road does not hide it. Test this on the whole map, because it can change other bridges. The model of Euston has the same ramp, from 25.3 m to 29.9 m. Tell Modeller before the build, so that they take it out and the two do not flicker.
- [ ] Stratford: the three Jubilee tracks hump up to 6.1 m, from E538570 N184330 to E538655 N184175. The ground there is level at 3.65 m, and so are the DLR tracks beside them. The first return shows trains at the platforms, 2.8 m higher. `trains` in `levels.py` misses them, because trains stand on all three tracks. The roof at 8.25 m is right. Test a repair on the whole map, because low viaducts look the same.
- [ ] Stratford: platform 15 of the Jubilee line, way/48017710, is not drawn, because OSM gives it layer -1 and its track, way/48017674, none.
- [ ] London Bridge: the edge of the bus station deck, way/282348817, runs through the glass hall of the station near E532925 N180175. Two walls below it cross the way to the Underground, from E532881 N180175 to E532909 N180207 and from E532869 N180185 to E532896 N180217.
- [ ] Allow `level` as a number for models with `replaces`, as for those with `alone`. Now such a model moves up or down with the ground at its point. In `london-7` Euston, Charing Cross and Paddington moved by 0.2 to 0.3 m, away from the heights in their `tracks`.
- [ ] Streets near viaducts that are still steep: Dock Road at E539796 N180572 (31%), Marshgate Lane at E537924 N183622 (49%), Leamore Street at E523002 N178666 (35%), and the service roads at E528473 N185387 (66%) and E542665 N174881 (34%).
- [ ] The ramp of the power station at E535854 N178118, way/1303286733, dips in the middle. Its deck follows the first return, which reads the ground beside the mapped line for one stretch. The ramp really climbs to about 9 m and ends there.
- [ ] Two small places of the corrected ground, which Modeller found. A short piece of retaining wall stands across the end of the slope at Chelsea Bridge, E528556 N177917. The ground rises to the surface of the access ramp at the Thames Barrier, E541443 N179850, by 1.8 m.
- [ ] Ground shows through a deck at two small places that are new in `east-4`, E538015 N183189 (2 m²) and E539448 N179034 (1.3 m²). The raised ground is the likely cause.
- [ ] Classes that OSM has in the whole map and that are not drawn, in this order: walls (845 km) and retaining walls (139 km), which can be rows like the garden walls; streams (50 km), ditches (26 km) and drains (4 km) that are only lines; hard pitches (121 ha) and running tracks (12 ha); playgrounds (135 ha); fences and hedges, which need a new kind; golf bunkers, tees and greens; outdoor pools; dams and weirs; beaches without a tide tag; the roof shapes many, side_hipped, butterfly, sawtooth and slanted.
- [ ] Small joined homes of the 1980s at Beckton and the old Surrey Docks can miss the type `semi`. Modeller counts 1,086 and 146 homes there, and the code finds 764 and 90. Without the homes under 40 m², Modeller has 802 and 104. Look up which type a joined home of 30 to 40 m² gets. `victorian` looks too old there.
- [ ] On the A406, E543195 N186286, a slit a few decimetres long is open between two decks that slope past each other, 0.5 to 1 m apart. A short piece of parapet stands alone there beside the right wall. The road itself is free.
- [ ] A model with `replaces` can never take the place of a building with a part that is not drawn, such as one with height -0.1, way/949000145 at 20 Fenchurch Street. `left` in `models.py` could count only the parts that are drawn. Those models use `alone` with a `level` until then.
- [ ] A mast such as the Crystal Palace transmitter, way/4960820, is drawn as a glass office tower. Without a model, leave out `man_made=mast` and `tower:type=communication`, or draw a plain shaft.
- [ ] The levels of two canals that run through two pieces stand in `CANALS` in `tiles.py`, by hand. No other water needs it, because both pieces see the whole of it. Work the levels out from the whole extract, as `turned.json` does for the streets.
- [ ] Banks of small rivers without a wall: 13 places in 1-3, the largest 6 m² at E525819 N173081, 5 in 0-3 and 1 in 0-2. Decks less than 4 m above a road: 37 places in 3-0, the largest 207 m² at E536169 N187048.
- [ ] Two long flat buildings at White City, E523472 N181135, touch the sides of the raised road beside them.
- [ ] The check script finds no large fault in the whole map. Its largest places are decks steeper than 12%, at E543146 N186346 (297 m²), E543253 N179375 (287 m²), E519003 N186593 (264 m²), E535854 N178118 (180 m²) and E526696 N180847 (154 m²), and ground through a deck at E535909 N174112 and E522729 N187538 (about 7 m² each).
- [ ] Car parks lie at the height of a pavement, with a kerb along every aisle. Asphalt at the height of the road would be better.
- [ ] The quay under the tower of Newfoundland, E537178 N180214, dips by up to 0.7 m. The tower hangs over it, so neither survey shows it.
- [ ] Poplar station, way/170221172, is a brick block of five floors on the ground, E537674 N180621. The real one is a hall across the tracks, on a viaduct. The tracks stand at about 7.4 m, the platforms at 8.5 m and the roof at 16 to 19 m, over ground at about 3 m. The hall cannot be lifted before the viaduct and the platforms are drawn, which is stage 3 of [LEVELS.md](LEVELS.md). 20 stations in central and the East have tracks on a raised layer through them, such as Westferry, Pudding Mill Lane and Canary Wharf.
- [ ] A building without a mapped material can take the wall of its mapped neighbours, as terraces already do. In central, 16,154 of 55,406 buildings without a mapped material or colour draw a red wall by chance.
- [ ] A construction site loses its hoarding, cabins and lorries as soon as a building with a model touches it, and only the bare earth is left. Leave a site out only where the model covers most of it. Modeller found this beside the Victoria Palace Theatre, way/1243118520, which has a real site next to it. The line is in `invent` in `sites.py`.
- [ ] A mapped tree takes the height of a building that stands close to it, when the tree itself is gone. Three stood on the terrace of County Hall with up to 29 m, and one beside the South Bank Lion with 21 m. The survey shows flat ground at the trunk in all four cases, so it could tell. The same happens at Battersea Power Station (node/12185825846 to 849, 29 to 33 m, node/12747891955 and four unmapped trees at the north corners, 24 to 35 m) and at the old City Hall (node/1735774225, 1735774358 and 3079338101, 23 to 35 m). These trees are probably real, but far too tall.
- [ ] A build of a small area can stop in `without_hairlines` in `decks.py` with `'LineString' object has no attribute 'interiors'`. It happened with the cells 250 m around the old City Hall. The union there leaves a line beside the polygon. `polygonal` before the loop drops it.

- [ ] 12 short railway bridges have no deck, so the rails hang in the air. The worst are at E537489 N183275, E527516 N176194 and E536879 N171723.

## Next, in order

1. [ ] Street furniture, what is left. The files are in [PIECES.md](PIECES.md#street-furniture-of-a-cell).
   - Real lamps in place of the estimated ones. The first place to look is the open data of the councils, as in [ROADMAP.md](../ROADMAP.md).
   - An old kind of the estimated lamps, for small streets with old houses.
   - Nothing keeps a thing out of a doorway, or two things of different kinds apart.
   - OSM does not say which way the stair of a Tube station runs, so its front is a guess.
   - Signals and zebra crossings on cycle tracks are left out.
2. [ ] River and water. The banks of the Thames are done. Engine does the look of the water. If it needs depth or distance from the bank, agree that format first.
   - Agree surface kinds for river stone and for mud with Engine. The walls look like bridge concrete, and a click calls them "Bridge structure".
   - Decide the state of the tide. The river stands near high water, so the walls show only about 1.5 to 2 m above it. A lower river needs the bridge models to reach further down.
   - Lakes, canals and docks: clean edges and the right level for each.
3. [ ] Ends of bridges.
   - Small platforms beside HMS Belfast (E533277 N180350, E533212 N180368) and at Embankment Pier (E530503 N180419) have no railing.
   - `lay_out` in `decks.py` still shrinks slits by a centimetre, which can lose some of them.
   - Walks under the end of a bridge are filled by the ground, such as at Lambeth Bridge, Vauxhall Bridge (way/8118813), Battersea Bridge (way/998217609) and Blackfriars Bridge (way/80394274). One rule fits them all: along a mapped way under a deck, the ground stays 2.4 m below the underside.
   - The wall of a deck crosses a footway at Lambeth Bridge, E530513 N178931, and runs along one at Westminster Bridge, from E530332 to E530338 at N179653.
   - The pavement at the south end of Tower Bridge tilts down towards the building at E533602 N180114, because the ground is smoothed over the lower street behind it. The largest pale sliver of paving there is 0.09 m², at E533615.7 N180111.1.
   - The ground steps by about 1 m at the south end of Chelsea Bridge, near E528595 N177680. Engine found it, and it is less than 1 m wide.
   - A piece of river wall about 2 m long stands alone beside the south-west corner of Blackfriars Bridge, near E531627 N180549. It blocks nothing.
   - The bridge ends without a model can have sheer drops without a wall. On central that would be about 390 m of wall, and some of it looks clumsy.
   - The north-west stairs of Waterloo Bridge, way/1348379526, are a passage through Brettenham House, which is solid there. Stairs with `tunnel=building_passage` need an opening that follows their treads.
   - River stairs have no side walls, such as at E531672 N180551, where a person can fall 1.5 m onto the beach.
   - Stairs that turn back below their own upper flight end at a wall, at E532311 N180402 near Southwark Bridge.
   - The ground falls by 0.9 m beside the pier at the west end of Westminster Bridge, at E530335 N179655, and a low patch lies below the bridge at E530338 N179658.
4. [ ] Railways, then footbridges and highwalks, then underpasses. These are stages 3 to 5 of [LEVELS.md](LEVELS.md). 715 of 811 path bridge ways are not on a raised deck. Of the railways, this is left:
   - Roofs over platforms, for `building=roof`.
   - Look for paved walks that the first return shows as level and the bare ground some metres lower. They are terraces like Peter's Hill, but today only the ends of foot bridges with a shown model get one.
5. [ ] Walls, fences, hedges and railings, including retaining walls.
6. [ ] Greenery and open spaces: hard pitches, playgrounds and car parks.
7. [ ] Buildings.
   - Estimate roof shapes from LiDAR where OSM has none.
   - Test the height estimates against buildings with mapped heights, then improve them. 31,125 outlines have no height or floor count.
   - Read the Historic England list of listed buildings. Modeller counts 190 on City streets that are drawn as `plain` because OSM does not say they are listed. Check the licence first.
8. [ ] Station roofs, canopies and piers.

Not in the order yet:

- [ ] Engine request, 2027-01-01. Smooth the road and pavement outlines together on tight bends and islands, including Bank near E532696 N181121 and the bend near E530560 N181950. Keep the dropped crossings and tactile strips aligned. The viewer can mitre a stone on each existing face. Rounding the bend there would leave wedges against the original road, paving and collision surfaces. At junctions the nearest street in the metre guide can also change halfway across a slab. Give each continuous stretch of pavement a consistent bearing where possible within the existing guide. Agree any format change first.

- [ ] A brown piece of deck wall sticks out of the Shard's glass at its cut corner, near E532898 N180161.
- [ ] A slot half a metre wide and 1.9 m deep beside the deck at E529080 N177417, and a building pit drawn too deep at E528907 N177405, both by Circus Road South.
- [ ] Real low ground away from bridges is still filled, such as the Tower moat, which is drawn up to 7 m too high at E533665 N180686. The bare ground also has false pits, so a fix has to test it against the first return.
- [ ] The Royal Albert Hall has a pit in the south-west, round E526568 N179566 and E526584 N179538. The survey shows an excavation there, about 45 m by 25 m and down to 8.7 m, with level ground at 18 m on all sides. `smooth.py` fills only the part near the streets, and a dip of 1 to 1.5 m stays. A rule could fill a pit with steep sides that OSM has no water, railway or cutting for.
- [ ] Give crossings paved in coloured asphalt their own surface. They are drawn as paving. A new surface changes the tile format, so agree it first.

## Done

Newest first.

### 2027-01-02: The Overground, the Elizabeth line and c2c

- 19 services with the trains 378, 710, 345, 357 and 720. They leave the map and come back. `surface.py` keeps those apart, and [TRAINS.md](TRAINS.md#the-trains-in-the-open) has the list.
- `tracks.py` takes the height of tracks in a station from its model, follows a line over several short tracks, and brings ends that meet to one height. Places with bad heights went from 8 to 4 on the test map.
- `furniture.py` puts nothing on ballast. 94 cells change, with 157 bike stands and 69 bollards that stood on railways over a street.
- `levels.py` holds a track that no survey shows, and drops samples that no train could get down to. Both need a build.

### 2027-01-02: Five pieces in the east built again

- 3-0, 3-1, 3-2, 4-1 and 4-2 have the platforms on viaducts and the right heights of tracks. Lewisham is a station in a cutting, and the hall at Poplar stands above the tracks. `swap.py` put the pieces into the live map, and [LONDON.md](LONDON.md#build-a-few-pieces-again) says how.
- The track at Lewisham lay 2 m too high at first. It is 48 m long, and `tracks.py` read its height at four points, two of them on the banks. A track that stands alone between two tunnels now gets a point every 4 m.

### 2027-01-01: The whole DLR, to ride

- `surface.py` writes round trips for all six services of the DLR, with 31 trains that never meet, and the walls of their tunnels. [PIECES.md](PIECES.md#surfacejs) has the file, and `overrides/rules/trains.json` the services.
- A platform belongs to the tracks of its own layer also on a viaduct, or to those one layer off, and reaches to the edge of its track.
- A track at the edge of its viaduct has the height of the track beside it. Before, it took now the deck and now the ground. That ends the ramps at East India, E538698 N180820, and Blackwall, E538274 N180629.
- Checked on five pieces against the survey, and by rides over all twelve ways.

### 2027-01-01: The list of trains, four deep lines and a trial in the open

- Central, Victoria and Piccadilly run through between the stations with a model, and pass the others without a stop. `lines.py` joined stations only up to 2.2 km apart. Ridden from end to end in both directions with `tube.py`, like all other lines.
- Two lines that cross in a station keep the order of the station. Before, the crossings near by could outvote it, and then the tunnels at King's Cross found no place.
- No tunnel cuts another one, a model or the ground. That was checked every metre. The stops of the Northern, Bakerloo and Waterloo & City lines are the same, and their tracks moved by at most 1.7 m, near King's Cross.
- `services.py` and `surface.py` are new. [TRAINS.md](TRAINS.md) has the list, the tracks, the trial and the plan.

### 2027-01-01: Real houses in packs and as rows

- `packs.py` joins the models of each square of 96 m and gives plain houses their real height, colours, floors and windows, in a finished map and in seconds. [PIECES.md](PIECES.md#packs) has the format, and [HOUSES.md](HOUSES.md#the-test-block) the result for the block at Frith Street.
- The far file stays as it was, so beyond 400 m on Low and 750 m on Medium a house still has its old height and colour.
- An older page draws a map with packs as before, pixel for pixel, and the new page an older map. Two runs give the same files.

### 2027-01-01: Shop names, real fronts and a handover

- `shops.py` writes the names of shops for the boards of the fronts. [README.md](README.md#what-the-map-estimates) says how far to trust them. Checked in the page on Shaftesbury Avenue, Oxford Street and Lamb's Conduit Street.
- 60 more places went into the live map by patches: the two halves of Bloomsbury, Old Street, Waterloo, four tunnel mouths and the 39 real fronts of Lamb's Conduit Street. `patch.py` can now take a building site away and keep the one file of several lamps.
- Piers of bridges stay out of the ways down into a station.
- A model can have 12 materials.
- [PATCHING.md](PATCHING.md) says how to put places into the live map. `patch.sh` takes several places, and `release.sh`, `page.sh`, `release.py` and `walk.py` are new. Tested with a good map and with three faults of earlier maps, which they find.

### 2026-12-29: Version D

- The Charing Cross branch of the Northern line from Kennington to Euston, the Battersea branch, Leicester Square, Tottenham Court Road, Waterloo and King's Cross St Pancras, with trains on 22 tracks. Checked with walks from the street to the platforms and with rides by Engine.

### 2026-12-29: Names for a search

Wrote `search.py`, which makes `search.js` for Engine's search: 39,296 streets and places in 378 districts, 697 kB. Compared with Engine's sample, whose names are all in it but two schools and an office, and tried with Engine's own search code. The points of single streets agree. Oxford Street lies in Mayfair now. Known: places that OSM maps without a Wikidata number and without a model are missing, and 529 names occur twice in one district, mostly a station and a street. GDAL leaves out a building with a name that is the edge of a site with a name, so the file asks for buildings on their own.

### 2026-12-29: Tube stations that people can walk into

- An entry of a model with `alone` takes `opens`, a list of outlines in British National Grid where people walk down into it. Its `level` is a number then, the height of the street there. The 1 m tiles have no surface inside the outlines. The ground round them goes to 1 cm above `level` over 2 m, and blends into the land up to 6 m away, but not in the roads. The 8 m tiles and the far file stay whole.
- A corner in `opens` can have a third number. It is the height of the street there, and between two corners the height runs in a straight line. With `null`, the ground stays as it is, for the side where tracks come in. An edge with `null` at one end has the height of its other corner. Long edges need a corner wherever the slope of the street changes. A building over the hole stands on the height of the street, and its walls end there.
- Tested at Liverpool Street with a hole of 155 by 245 m, and tracks at 8.3 m. The ground meets the hole within 1 cm of the given height, but not in a road. The two Clapham stations come out the same as before, byte for byte.
- Mapped stairs that cross an outline are left out, because the model brings its own. Trees and street furniture stay 3 m away. Where people walk in, an outline ends 20 cm behind the edge of the top step, because any gap stops a person.
- An entry with `alone` also takes `rooms`, a list of `{"area": outline, "height": metres}`. An ordinary building over such an area has no walls and nothing solid in it, from the street up to that height above `level`. Above it are a ceiling and the building as before. A hall is one area, and a door is a narrow one that runs from the hall through the wall to 0.3 m outside. The build names each area that no building stands over. A building that is a model itself is not cut.
- `models.js` has the mark 2 for a model below ground, and `lines.py` writes `lines.js` with the tracks between the stations. [PIECES.md](PIECES.md#linesjs) has both.
- Each track follows its own way through OSM, also over a branch or a loop. Two tracks beside each other are pushed apart, and where two cross, one goes below the other. A track that passes a station keeps 9 m away from the one there.
- Tested on 1 km round Clapham Common and Clapham North. Engine walked through both stations and rode the train there, on tracks from its own test script. The `bank` area comes out the same as before.
- The tracks alone were tested on seven stations from Clapham Common to Borough, with the branches at Kennington, the Victoria line at Stockwell and the Bakerloo line at Elephant & Castle. Engine rode the Northern line there in both directions. With nine stations, to Bank, the tightest curve is 98 m, and 66 m on the loop at Kennington. No track is steeper than 4.5%. A train needs at least 95 m. No tunnel cuts another one, a station or the ground.
- The tracks alone lead through all 14 stations from Clapham Common to Euston on the Bank branch, 12.6 km. Where two tracks cross, the one that is lower by the models goes below, at each crossing by itself. The layers of OSM count only where the heights are nearly the same. A tunnel that touches a model of another station gives way by up to 1 m in height. `lines.py` names the places where a model stands further in the way.
- Left: where two stations have another one between them that has no model, the train passes without a stop.

### 2026-12-29: The heights of the survey for the whole map

- `surveyed` in `objects.py` takes the height of a building or part from the survey where OSM has none or far too few floors. It uses the median where a roof is stepped. A court that is open in the survey, a slot between tall blocks and a podium below other buildings keep their height.
- 1,051 buildings and parts change on the whole map, 896 up and 155 down. The maintainer approved 1,057 with the first form of the rule.
- `patch_heights.py` put them into the live map: 576 files. It builds each piece twice up to its buildings, without and with the heights, on the ground of the live map, and only what differs goes in. `build` takes the commit that built the pieces, 72c7b4f, and e555ecd for 3-0 and 4-0, and the commit of the corrections in the map, 3871fed. Then `put` makes the copy, in about two minutes.
- Checked: all models hide the same ground, the towers keep their styles, and trees and ground are the same. Whitehall, Marylebone, One New Change and Canary Wharf were compared with the survey from above.
- Left: two parts of the Foreign Office, way/1489424250 and way/1489424251, stay 10 m too low, because they miss the limit of the rule by centimetres. They need entries. 31 other roofs in the seven central pieces stay low beside a raised one.

### 2026-12-28: The whole map again without the humps

- `london-7b` has 18 pieces from 72c7b4f, and 3-0 and 4-0 from e555ecd. Its joins moved points by 15 cm at most, and no tile has more than 12 m² of open ground.
- 138 places with a fault in `london-7` were measured in the tiles. 123 are now at most 12% steep, or no more than 3 points steeper than on the live map.
- The ground of all pieces was compared with the survey and the live map before the build, every 2 m along each street. It showed that a tunnel opened below a railway could cut through a street above it, at three places. Such a tunnel stays closed now.
- The part of a construction site on water is left out, such as 2.3 ha of the Thames at Nine Elms.
- The first join stopped on Eastern Avenue at E538994 N186858. The middle line of a street took other cells in each of the two pieces. It takes every cell that the line touches now.
- All 157 models stand at the same heights as in `london-7`.

### 2026-12-28: The whole map with tracks and construction sites

- All 20 pieces are built from 836d3d1 and joined as `london-7`: 6.4 GB in 30,887 files. The joins moved points by 15 cm at most, and a second run moved none.
- It has 1,714 km of track, 906 construction sites with 1,309 buildings, and 594 cranes.
- A building pit in a street that dips below a viaduct is filled now, and a path through the pit of a construction site stays level.
- That fill also lifted the ground at 130 places near viaducts by 1 to 8.7 m, over 3.7 ha. The North Circular Road at E519915 N184305 has a hump of 29%. The cause was a street that climbs one way, which counted as a pit, and the middle of streets that took the filled height. "Keep streets near viaducts at their surveyed height" repairs both. Checked on the ground of all pieces and on four small builds: the steepest slope there falls to 12%, and Latchmere Road stays level.
- Left: 75 places where a track climbs more than 1 m at over 10%, and 39 where two ends differ by more than 1 m. The largest is 19.5 m at E538740 N184751 in Stratford.
- Left: 385 stretches of deck edge without a wall in the check script, up from 122. The three longest, about 120 m each, lie side by side in the tracks south of Waterloo at E530982 N179772.

### 2026-12-27: Streets below and beside railways

- The comparison of every street in 9 finished pieces with `london-6b` found about 20 places with a hole of 2 to 7 m or a hump of 4 m: beside platforms, at the ends of viaducts, above gaps in covered railways and below viaducts. Streets keep their height there now.
- Below a viaduct, streets follow the bare survey over their whole dip, such as Falcon Road at E527331 N175590, with 2% in place of 12%. Before, the display terrain filled such dips.
- `underpasses.py` opens streets below a railway that OSM has as short tunnels, 22 in the piece 2-1 with paths, such as Old Oak Common Lane at E521374 N181807 and Latchmere Road at E527689 N175932. Before the railways were drawn, one could drive there over the filled ground. With them, a bank or a viaduct stood in the way.
- Checked on about 40 small areas, with the height along each street against the old map and the bare survey. Eight pieces that touch each other joined with 14 cm at most, before `underpasses.py`.
- Left: a street that leads into a real tunnel still ends at its mouth, such as the Limehouse Link at E537370 N180677.

### 2026-12-27: Construction sites

- `sites.py` sorts every site and places buildings at five stages, cranes, hoardings, a gate and machines, after `overrides/docs/SITES.md`. [PIECES.md](PIECES.md#construction-sites-of-a-cell) has the files.
- A dry run of the rules over the whole map gives 906 sites with 452 ha, 1,309 buildings and 595 cranes. 505 sites lie in the view of two pieces or more. 9 of them differ, and all of those lie more than 500 m outside the piece that sees them differently, which writes nothing there.
- Finished walls are ordinary buildings, so types, doors and the far view need nothing new. The ground is level round each new building, and 4 m lower in a pit.
- A site that a model touches, or that an override sets to `map:site=none`, stays empty.
- A street through a site keeps its height, and hoardings run up to the walls beside them.
- Checked on small builds near Canning Town, in the City and at Euston with plans, the check script and pictures from Engine's new page.
- Left: the edge of a pit follows the 1 m grid. An infill in a narrow plot often gets no crane, because none fits beside the building. `patch.sh` does not write `cranes.js`, so a model on a site needs a build of the piece.

### 2026-12-27: Tracks, viaducts and platforms

- Railways in the open have ballast, on the ground and on viaducts, and `tracks.py` writes the line of each track with its heights for the page to draw rails. [TRACKS.md](TRACKS.md) has the decisions and [PIECES.md](PIECES.md#tracks-of-a-cell) the format.
- Heights come from the same network as the bridges. A sample that no line could climb to from those near it is a parked train or a building and does not count.
- Beds, platforms and tracks stop at the 13 station models and the 4 bridge models that have their own, and lead to their tracks. No more than 1 m² of ballast or platform is left inside any of the nine stations that were checked, and none shows on the plans of the four bridges.
- An open stretch of less than 60 m between two tunnels counts as covered. So does a track on a lower layer where it lies below a building or 2.5 m below the ground.
- A road bridge now reaches over every track below it, and a viaduct over every street. The bare survey can show the upper one there, and then the deck ended too early. The bed of a track leaves a street beside it alone, unless they cross on the level. A street that dips below a viaduct keeps its dip, such as at Clapham Junction, E527331 N175590, by 2.4 m.
- Checked on small builds at more than 20 places with plans, the slope along every track, the check script at most of them, and the height of every street against `london-6b`. Streets that moved by more than 1 m were looked at one by one at the places where they moved most. At Waterloo the steepest track has 8%, right at the station.
- Checked on the whole piece 2-1, built with four workers in 21 to 25 minutes. It has 384 MB, against 379 MB in `london-6b`. The whole Mac used 12 GB more than before at the worst moment. On 96 km of track one rises by 1.6 m in 16 m, at E531423 N182105, and one meets the wall of Euston station 1.8 m too high, at E529516 N182836.
- Joins checked between 2-1 and areas across its four edges, built with the same code. 70 of 72 tile edges fit, and points moved by up to 14 cm. The other two are one place, a canal at E529534 N183893, whose level the small area cannot know.
- Left: a street at the end of a bridge over tracks can dip by up to 1.5 m over its last metre, such as at E529361 N182962 and E530617 N182899. Some tracks at Stratford and Poplar are steeper than 10% for a short way.
- The check script counts a wall from 0.4 m above the deck, because the wall of a railway viaduct is 0.5 m high.

### 2026-12-27: Gravel under the tracks

- The bed of every open railway is gravel, 3 m to each side of a track, with gaps of up to 4 m between two beds. In `london-6`, 169 of 1,393 km of track on the ground and 38 of 338 km on bridges lie over grass, such as at Waterloo, E531010 N179730, and most others over pale paving.
- Under a viaduct the gravel lies only where nothing else is mapped, and keeps 1 m from it. On the ground it lies over mapped grass and under every street and path.
- It uses the kind `gravel`, so the format stays the same. [TRACKS.md](TRACKS.md) replaces it with ballast.
- Checked on five small areas with pictures and the check script, round E531010 N179730, E524700 N185100, E531900 N173100, E527200 N175450 and E536500 N177300. It needs a build of the pieces, and is not in `london-6`.

### 2026-12-27: Buildings over a railway

- A building over or beside an open railway stands on the street above the tracks or on the ground beside them, whichever brings its roof nearest to the survey. Before, it took the middle height of the ground at its corners, and so sank into the cutting in `london-6`. The entrance at E532384 N185035 goes up by 4.4 m, to its street. Its walls still reach down to the tracks.
- On the whole map 230 of 1,413 such buildings would move by more than 1 m, 74 of them up. The roofs that miss the survey by more than 4 m fall from 139 to 85. The rule reads the same survey, so this shows what it does and not that it is right everywhere.
- A building that a model replaces keeps its level, because the model stands on it.
- Checked with small builds at nine places. It needs a build of the pieces, and is not in `london-6`.
- Left: no path leads from the street to such an entrance, because footbridges are not drawn. A building of which the survey says nothing new, such as one built after 2020, takes the lowest ground.

### 2026-12-27: The whole map again

- All 20 pieces come from one commit, 6b54d2f, with STRICT=1, in `data/try/london-6`. It has the small faults, the furniture, the ground in stations and cuttings, the rule for low buildings beside towers, and Modeller's batches 1 to 5: 49 new models, 156 in all.
- The join compares 1,576 tile edges, and a second run changes none. All 12,880 tiles have no open ground, near and far. All 27 parts of bridge models that lie on a deck fit.
- Of about 578,000 rows of buildings, 261 have a roof that is more than 1 m lower or higher than in `london-4`. The largest are low buildings beside towers. The rest stand mostly over or beside railway cuttings, and 111 of the 173 whose ground moved are closer to the survey than before.
- The check script finds 425 places, against 427 in `london-4`. The only new one over 6 m² is a road on a deck steeper than 12%, 27 m² at E523454 N181108, where two decks now meet at one height.
- A first build from 854cfa7, `london-5`, had about 1,000 houses that were too low. Compare the roofs of the first pieces with the map before, as `london-6` did.

### 2026-12-27: Ground in stations and railway cuttings

- `smooth.py` fills dips beside streets, and it took a station hall or a railway cutting for one. Both now keep the ground of the bare survey, except within 12 m of the middle of a street. At Liverpool Street the ground on the tracks goes from 13.3 to 10.9 m, and at Paddington from 24.0 to 23.1 m. The survey has 10.7 and 22.9 m. King's Cross was at most 0.3 m too high and hardly changes. The strip between two tracks up to 18 m apart is as low as they are.
- Checked on a small area at each of the three stations, before and after. Streets stay as they were. Some paving beside Liverpool Street sinks by up to 0.65 m, at E533230 N181620.
- Build all pieces with it at once. With only the six pieces that are due now, 90 tracks on the ground cross a line to an old piece, and a new piece beside an old one can differ there by more than the 15 cm that `join.py` allows.
- [TRACKS.md](TRACKS.md) has the proposal for tracks and platforms.

### 2026-12-27: Low buildings beside towers

- A tower that hangs over a low building made the low one as tall as itself. Now a building whose survey is mostly low but reaches over 20 m, and that touches one about as tall as that, counts only what lies more than 3 m from the tall one. The restaurant beside Tower 42, way/166514748, goes from 158 m to 5 m, and way/140235964 at Canary Wharf from 123 m to 11 m.
- The first version had no limit of 20 m. It made about 1,000 houses in the whole map too low, and took the shared roof from some pairs, because the ridge of a pair lies at the wall between the halves. The comparison of the finished map found it, at E518149 N185503.
- Checked against buildings with a mapped height or floor count that the rule would change. Above 20 m, 68 of 78 come closer. Below 15 m, only 157 of 577 did.

### 2026-12-27: Street furniture

- `furniture.py` writes lamps, signals, beacons, bus stops, phone boxes, benches and more for each cell, from OSM and the finished tiles. No tile changes. The whole map has 292,622 things in 805 files with 3.3 MB, and 158,572 of them are estimated lamps. All cells take half an hour.
- Where OSM has no lamp within 30 m, lamps are estimated, as a kind of their own. A reviewed entry in `furniture.geojson` in `overrides/places/` adds a real one and takes the place of the estimated ones near it.
- Checked with a second script on 200 of the 805 cells, 72,311 things: none stands on a road or in water, all stand at the height of the surface, and two cycle stands touch a wall, at E531944 N180925. Two things lie just off the edge of the map.
- Checked with a small build: a reviewed lamp from `overrides/` stands, a pending one does not, and an entry without a proper `osm` stops the build.
- Engine looked at about 20 places in the page with files from an earlier run. The final files and doorways are not checked.

### 2026-12-27: Small faults on roads, stairs and water

- Two decks of the same layer that differ by less than 40 cm where they touch now meet at one height, and blend over 4 m. At the slip road onto the eastbound M4, E518583 N178323, 256 steps of 8 to 20 cm are gone.
- The top of a slipway or river stairs reaches the quay. Before, a gap of 3 to 4 cm showed water, as at the Royal Albert Dock, E541712 N180661.
- One to three steps on a line of more than 3 m for each step are a path, because OSM does not say where on the line they are. The slab across Serpentine Road, E527587 N180151, is gone.
- The Regent's Canal at Haggerston stands at 16.55 m, the level that the survey shows for the whole of it. It stood at 16.92 m. Build 2-1 and 3-1 together, or the water has a step between them.
- Checked on small areas before and after: Blackfriars, the slipway at Limehouse and the Chiswick Flyover change in one tile each, only where a rule applies. The 27 parts of bridge models that lie on a deck fit it in ten small squares.
- Not checked: a build of a whole piece, joins between pieces, and a drive. The map shows these repairs only when its pieces are built again.
- The joint on the A406 stays as it was, because its decks are 0.5 to 1 m apart.

### 2026-12-27: One place into a finished map

- `scripts/patch.sh` puts the models or building corrections of one place into a copy of a finished map, without a build of the piece. It took 2 minutes 25 seconds for the clock tower at Clapham Common. Of 27,566 files, 3 changed: the model, `models.js` and `piece.json` of 2-2. No tile of the ground changed, so all edges stay.
- Checked with Wembley Stadium on an older copy of the outer ring that did not have it: the model, its row in `models.js` and the files of the cell to the south are the same as in the full build. The near file of its own cell differs in five of about 14,600 numbers: two roof directions are turned by half a circle, one door of a neighbour stands on another wall with a higher step, and one chimney is a centimetre off.
- Bridges, streets and anything that moves the ground still need a build of the piece, and the script says so.

### 2026-12-27: Names of streets

- `names.py` writes the names of streets, squares and parks for each cell. The whole map has 805 files with 2.3 MB, and the largest has 12 kB.

### 2026-12-26: Tiny and odd areas

- A small area builds even with few or no buildings, mapped heights, streets or street names. Where no outline near has a mapped height and the survey shows none, a building gets two floors, 6.8 m. A square is at least 100 m wide.
- Checked with squares in Richmond Park and Hyde Park without a building, in the Thames, at Bank, and at two corners of the big map.
- The tiles stay the same: Pimlico, Bank and the pieces 2-1 and 0-3 are identical file by file with the code before and after, 2,776 files.
- `AREA=544330,170860,100`, a square with hardly any ground, also needs Engine's fix of `viewer/horizon.py`.

### 2026-12-26: The whole map

- All 20 pieces are built, from E517490 N170837 to E544370 N188501: 805 cells, 12,880 tiles, 302,070 trees, 107 models and 6.1 GB. 15 pieces come from 0d332fe. 0-0, 1-1, 3-1 and 3-3 come from e92cf0e, which adds the level of two canals and two models, and 4-1 from 1584cdb, which draws the water of a marina inside a dock.
- All 1,576 tile edges between the pieces join, moved by 15 cm at most. All 25 road bridge models pass the fit check.
- The suburbs have semi-detached houses with bay windows, front gardens with paths, drives and low walls, hipped roofs and even kerbs.
- Motorways, tracks, bridleways, covered ways and car parks on the ground are drawn. Central has few or none of them, so nobody had missed them.
- Lanes beside each other at different heights get their own decks. Before, five places in the whole map had a slope between them, such as the M4 and its ramps at the Chiswick Flyover, E519480 N178255. Engine drove the repaired flyover without a hit.
- In central, half of the road edge moves by 4 cm or less, and 3% by more than 50 cm. 1,864 of 76,200 roofs change from flat to pitched, because OSM maps a shape there without a height or because the house is semi-detached.

### 2026-12-26: Builds with newer data

- A correction or a model for an older version of its OSM element is left out with a warning. So is a bridge model that no longer fits its deck. `STRICT=1` stops the build there instead.
- `AREA=530000,180000,600` builds a square of 600 m around a point.
- Checked with builds of three small squares, one of them west of the big map. In a copy, one model had an old version and one bridge model stood 6 m off. Without `STRICT=1` the build finished with a warning for both, and with it the build stopped.

### 2026-12-26: Central and the East again

- All five parts are built again with the corrected ground, the parks and lawns, and the ditch and slipway, in `data/try/east-4`. The code is ea5f8ba, and ee9e436 for 3-2, 4-1 and 4-2, which only adds the smallest building parts.
- They have 119,798 trees, 105 models and 2.25 GB of tiles. All 278 tile edges between the parts join, moved by 14 cm at most. All 25 road bridge models pass the fit check.
- The ground differs from the last build by more than 20 cm on 1.5% of the points, and by more than 1 m on 0.2%. Decks steeper than 12% go from 109 places to 56, and river banks without a wall from 13 to 11.
- Engine drove 12 streets in Mayfair and 9 park roads, and landed at City Airport. It found one fault, which is older: the slab on Serpentine Road. Trees that still stand on roads and paths are points in OSM. Three of them were looked up.
- Not checked: walking.

### 2026-12-26: Trees off the roads and paths

- A tree that comes from the survey or from a mapped row moves up to 2 m to get off a road, a path, a cycle track or steps, and is left out where that is not enough. A tree that OSM maps as a point stays, unless it stands in a carriageway, as before.
- In three parks, trees on a road go from 61 to 1, and on paths, cycle tracks and steps from 62 to 11. Those 11 are mapped points. 17 of 2,406 trees are gone. The one on a road stands at E527796 N177740, where the corner of a junction is rounded later.
- Checked on small areas in Battersea Park, Green Park and Kensington Gardens. Not checked: a full build.

### 2026-12-26: Ground beside buildings

- `yards.py` corrects the bare survey where it sinks yards, streets and terraces between buildings. In central and the East, 208 ha of 11,870 ha of open ground rise by more than 10 cm, half of that by more than 34 cm, and 0.18% of the ground by more than 1 m. No ground sinks. A street in Mayfair, E528598 N180320, was 2 m too low, and the terrace at Flamsteed House up to 2.4 m.
- The fill of `smooth.py` still goes by the bare survey. With the corrected ground it raised the quay beside Crossrail Place by 3.5 m.
- Checked with four small areas and 37 models in them. One model changes its own level by more than 10 cm, `river-gates` at the Tower, by 18 cm. The share of ground is counted for all five parts from the terrain alone.
- All 25 road bridge models pass the fit check with this ground, and the deck edges stay the same, apart from 2 m at the south end of Albert Bridge.
- Modeller compared the 32 models whose ground moves by more than 10 cm within 5 m. None has to be fitted again.
- Not checked: a full build, and walking.

### 2026-12-25: A ditch beside a deck, and a slipway

- A slanted side of a surface gets points on the metre grid from west to east as well, where the ground under it bends by more than 5 cm. Before, a long side could cut through a bank. The ditch at E543268 N180879 is gone. Tiles grow by 0.4 to 2.4%.
- Solid ground closes the wedge of water behind the top of a slipway where the quay runs at a slant, as at the Royal Albert Dock, E541713 N180655.
- Checked on five small areas against the last build. Walls and railings keep their area, apart from 2 m² more at the slipway. The slipway at Limehouse, E535480 N180592, looks the same. Two of the areas meet, and their join moves points by 1 cm at most.
- Not checked: walking down the slipway, and a full build.

### 2026-12-25: Trees in parks, green open ground and lost outlines

- `planting.py` adds mapped tree rows and the trees that only the survey shows in mapped green, and gives each bit of canopy to its nearest trunk. In samples of 118 ha, Regent's Park goes from 499 to 1,577 trees and Hyde Park from 1,041 to 2,061.
- Commons, heaths, meadows, woods, grass pitches, golf courses, cemeteries and allotments are read. `greens.py` makes lawns of open ground that nobody mapped and that is far enough from the streets.
- In central up to E533618, 321 ha of 1,322 ha of open paving turn green: 34 ha by the map and 287 ha by the rule. This is counted from the layers, without a build. The sample of the City hardly changes, from 64.3% to 64.2% paving.
- `build.sh` cuts OSM to the rectangle around the area, and `trim.py` trims it afterwards. relation/11940798 at West Brompton and relation/8307061 at the north edge are back in the layers of central.
- The pontoon at E541160 N179228 has a railing, with openings where a gangway meets it. A shape snapped to a grid could vanish when it was shrunk.
- Central and the four pieces are built and joined again, 288 cells. 278 tile edges were compared, and the largest move is 14 cm. The map has 119,901 trees and before 79,497. The cell with the most has 2,598. The tiles take 2.24 GB and before 2.10 GB.
- A lawn is simplified in each square of 768 m on its own. Simplified as a whole, its edge depended on where the piece ends, and differed by 45 cm on the line at E533618 N183334.
- All 25 road bridge models pass the fit check, and the edges of the 38 bridges from the central build before are the same within 2 mm. The ground keeps its height on the metre grid. In the four pieces, `check.py` finds the same kinds of problem as before, with 9 more thin strips in the road, 2 more open deck edges in 4-1 and 2 fewer in 4-2.
- Not checked: walking and driving, and the speed of the viewer with more trees.

### 2026-12-25: The East, with docks and City Airport

- The four pieces 3-1, 3-2, 4-1 and 4-2 and central up to E533618 are built and joined, 288 cells and 4,263 tiles. A piece takes 5 to 7 minutes and its checks 4 to 7. The checks need the most memory, about 29 GB of the whole Mac. In the join, 278 tile edges were compared, and the largest move is 14 cm. The limit is 15 cm.
- Docks have upright walls, an open railing and their own water level from the survey. `banks.py` decides what a dock is by the height of the ground right behind its edge. A low gate parts two waters with different levels.
- `airfield.py` draws runways, taxiways and aprons without kerbs, with their paint. The survey is smooth enough along the runway of City Airport, with steps of at most 3 cm per metre.
- The survey of the East is in `data/raw/lidar-tiles/`, 25 squares for each of the two surveys.
- Open: four open edges of up to 5 m² on piers in St Katharine Docks and at bridges. Moored houseboats are drawn as brick houses.
- Not tested: walking, driving and landing in the new pieces.

### 2026-12-25: The map in pieces

- `AREA=3-1` builds one piece of the big map, with one cell more on every side, and leaves the other pieces in `out/tiles/`. [PIECES.md](PIECES.md) has the grid and the rules. The last step gives both sides of the line between two pieces the same points, and stops at any difference over 10 cm.
- Tested with two small pieces that meet at E533618, through the Tower of London and beside Tower Bridge, against one build of the same 48 tiles. All rows of buildings, all trees and all 17 models are the same. Four models stand on buildings on both sides of the line, and all of these are hidden. The surfaces differ on 0.9 m² in total, by up to 11 cm, at one junction in Southwark, E532259 N180147, 1.4 km from the line. Heights differ by up to 5 cm. On the line, 4 of 8 tile edges needed a change, of up to 5 cm. A later build of the first piece does not change the second one.
- The survey of central ends 650 m east of the line, so the eastern piece had a shorter margin than a real one.
- The test found three causes of differences far from the edge of the map. A river that fits into the area was drawn as a lake on top of the river, which lowered the ground beside it. Walls and parks at the same distance from a street, and buildings beside a square on a deck, were taken in any order. All three are fixed. On central, a lake goes away at the mouth of the Wandle, E526364 N176964.
- Models can stand on their own, at one place or many. None is on the map yet. All 86 entries of Modeller's branch for the East pass the first checks.
- From afar, a dome has rings, and round and gabled roofs are flat at half their rise. The backs and sides of a building have the paint of its back style, as they have close by.
- The fall of 4 m at Tower Bridge Approach, E533732 N180471, is closed. Two walls there led to the same corner of the bridge, with a ledge between them. The rule for such a ledge adds this one wall of 2.7 m on central and no other.
- All 25 road bridge models pass the fit check on central, and the edges of all 38 bridges in `decks.json` are the same as before within 2 mm.
- Not tested yet: a cut through a flyover, a real piece of 42 km², and its memory.

### 2026-12-25: Three falls

- A drop beside the end of a deck that runs out into a gentle slope had no wall. At the ends of the bridges with a model, a wall now follows each sheer drop of more than 1.2 m. It closes the falls at Lambeth Bridge, E530516 N178928, and Blackfriars Bridge, E531664 N180546. On central there are 109 m of new wall at 17 bridge ends, and none on a road.
- A path beside such a wall keeps 0.9 m on each side of its middle, and one that goes on through a tunnel no longer opens the wall.
- A quay more than a metre above the pier beside it has a parapet, such as at Sugar Quay Jetty, E533276 N180535.

### 2026-12-25: Streets and the river no longer depend on where the map ends

- A piece of a bigger map has to give the same streets as its neighbour. The width of a street was worked out along its whole length, so it depended on where the map cuts it. Now a measured width has no influence further than 768 m along the street.
- A street is read in one fixed direction, which `data/raw/turned.json` holds for every road of the extract. Reading it the other way round can move a kerb by metres, because small differences decide between two lines in the survey. Streets in central London keep the direction that they had.
- On central, 41 of 28,595 ways change their width by more than 10 cm, on 645 m of street. The largest change is 1.8 m at Maida Vale, E525698 N183321, where the new edge follows the kerb in the survey and the old one did not. No deck changes, and the edges of all 38 bridges in `decks.json` are the same within 2 mm. All bridge models pass the fit check.
- The Thames has a fixed level of 3.11 m, as before in central.

### 2026-12-24: Towers beside the edge of a deck

- An `on_deck` strip passes when 1.5 m stay free on one side of it, towards the edge of the deck or towards the road. Before, only the side of the edge counted. Albert Bridge needs this, because its towers stand on the outer part of the pavement.
- All 26 road bridge models pass the fit check on central, with the new towers of Albert Bridge from a158a98. Strips that leave less than 1.5 m on both sides or touch the road still stop the build.

### 2026-12-24: The river wall across the street at Lambeth Bridge

- The mapped river bank crosses the street in front of some decks. The river wall stood 1.1 m high across both footways and a cycle track at the west end of Lambeth Bridge. Within 2 m of the end of a deck, the wall now stays just below the street. On central this changes 7 pieces, 7.5 m together: 6.4 m at Lambeth Bridge, 0.9 m at the north end of Albert Bridge and 0.2 m at Vauxhall Bridge.
- `check.py` reads the parapets of the simple bridge models. On central it reports 9 open edges of decks and not 20. It also knows that a river wall under a deck ends at the underside of the deck.
- Engine's nine places at Vauxhall, Albert and Battersea have no fall of more than 1 m left in the central build of 7fa3e3e.

### 2026-12-24: Models without a review

- Every valid entry in `models.geojson` is shown. Models need no review. Files that still have `reviewed` are accepted, and its value has no effect there. Roads, areas, buildings and districts need it as before.
- `MAP_PREVIEW` only counts pending changes to those layers, so it stops with an error for a folder that has only models.
- Checked with the overrides step on the City: all eight files that it writes are the same as before, also with `reviewed` removed from the models or set to `false`. No full build was run.

### 2026-12-24: The deck edge at Blackfriars, and two falls at stairs

- The loop that joins the mouths of staggered roads overwrote the number of the deck. Where two decks share an area, the wrong one could take it. At Blackfriars, 56 m² went to the slip road and the edge moved by some metres. This was in 7af70d0 to 152e730. All 87 decks on central have the same area as in 139b5b3 again, and the edges of all 38 bridges in `decks.json` are the same within 5 cm.
- Stairs that turn back have a wall between their flights and at the turn, such as at E532312 N180403 near Southwark Bridge.
- The treads run on to the deck where OSM ends the stairs a little before it. A person could fall through the gap at E532732 N180279 near London Bridge.

### 2026-12-24: Lost river walls, and the ground in the Blackfriars Underpass

- Shrinking a shape by a centimetre to find needles loses some good shapes with four corners, because of a fault in GEOS. From 78a2739 to 7af70d0 this dropped pieces of river wall at random, such as 35 m at E533663 N180135, and four small piers. Needles are now found by their mean width. On central, every river wall, pier and railing of 16450fb is there again.
- `check.py` reports a river bank with no wall. It finds the lost walls in the builds of 7af70d0. On the City it reports six places of up to 1 m². Five are at the edge of the map, and one is beside the stairs of Sugar Quay Jetty.
- The ground filled the Blackfriars Underpass up to 4.4 m, since the bridge has one wide deck. A street that passes well under a deck now sets the ground below that deck too. The underpass is at 1.8 to 2.0 m, as before. The same fault was at about ten other places on central, such as E531119 N182194 and E528622 N178440, also before today.

### 2026-12-24: Walls where people could fall at bridge ends

- Stairs that climb to a deck or a terrace have a wall on both sides, 1 m above the treads.
- Within 25 m of the end of a deck, a wall stands along the top of ground that falls steeply by more than 1.2 m, such as at the south end of Tower Bridge and the north end of Waterloo Bridge. It runs up to the wall of the deck, and stays open where a way leads down. On central this gives 450 m of wall, and 480 m beside stairs. The one place where it touches a road is a rounded kerb at E529460 N177160, by 0.2 m².
- Under a shown bridge model, and half a metre beside it, the river wall keeps the height that it has beside the bridge. It rose up to the deck and closed the end arches of Waterloo Bridge.
- The paving of a terrace keeps 1 m away from the railing of a lower path, so nobody can step onto it.
- Where two roads stop some metres apart at the end of a deck, the step between them has a kerb and no wall.
- Tested around seven bridges with their models and on the City. `check.py` finds nothing new on the City. A full central build has not run.

### 2026-12-24: Terraces at foot bridges, and stairs onto decks

`terraces.py` draws the terrace where a foot bridge with a shown model ends above the bare ground. The bare ground leaves such a terrace out, because there are rooms or a road below. The first return shows it as a level surface, and OSM can map its outline.

- Millennium Bridge now ends on the terrace of Peter's Hill at 11.2 m, which runs on to the street behind it. The Golden Jubilee bridge joins the Festival Terrace at 8.4 m.
- Stairs that end on a road deck or a terrace climb to it, and the edge opens there. 25 flights on central do, such as both at the north end of Waterloo Bridge and three at Southwark Bridge. Stairs that run on below a deck, such as four at London Bridge, stay as they were.
- `data/build/decks.json` has a break in the edge at each of these stairs, and the parapet check allows it.
- Stairs that a shown bridge model brings are left out.
- Without the models of the foot bridges, no terrace is drawn. A terrace never covers a street or a mapped bridge, because the survey shows bridges as level too.
- Tested around both foot bridges and Southwark Bridge, Waterloo Bridge and Tower Bridge, and on the City, where `check.py` finds no open edge. All 23 road bridge models of `modeller-bridges` f2739b2 give the same results as before. A full central build has not run.

### 2026-12-24: Decks reach the buildings beside them

The width of a deck came from the drop at its edge, so a deck beside a building fell back to a narrower width. The pavement at the north-east end of London Bridge was cut by 3 m. Where the survey is level up to a taller building within 12 m of the road, the deck now ends in its wall. On central this widens decks by 9,100 m², mostly on London Bridge, at London Bridge station and at Waterloo station.

- The listed edges of a bridge now end with its mapped outline. They ran on for 1.5 m, so a model depended on what follows the bridge.
- All 23 road bridge models of `modeller-bridges` f2739b2 were checked on central. Only London Bridge and Southwark Bridge need small changes at their corners.
- Tested on the City, on `tower-bridge` and around Waterloo Bridge with their models, and around London Bridge and Waterloo station without one. `check.py` finds nothing new.

### 2026-12-24: Parts of a bridge model on the deck

The entry of a bridge model takes an optional `on_deck`, a list of strips such as `{"line": [[528571.3, 177692.9], [528543.5, 177889.9]], "width": 1.2}`. The model can stand on the deck there at any height, as the towers and cables of Chelsea Bridge do between the road and the footway.

- The build stops where a strip touches the road or a cycle track, leaves less than 1.5 m to the edge of the deck, or is wider than 3 m. The edge still needs its own parapet.
- Tested on Chelsea Bridge with a post in its strip, which passes, and with four faulty ones, which stop the build.

### 2026-12-24: No paved islands under a bridge model

A small island at the foot of a bridge kept a low paved top, which showed around the piers of a bridge model. An island is now left out where a shown model stands on it. Tested with the models of Waterloo Bridge and Tower Bridge.

### 2026-12-24: Blackfriars Bridge at its full width

Blackfriars Bridge was about 26 m wide and is now 33.5 m, as in the survey. Its two carriageways are 9 m apart, so each had a deck of its own, and neither covered enough of the mapped outline to use it. Carriageways at one height on one mapped bridge now share a deck.

- Two roads that end side by side share the end of the deck, and the whole deck opens there. A deck that joins from the side at the same height leaves the edge of a model open.
- On central this joins two pairs of decks: Blackfriars Bridge and the bridge at E529185 N183033. Edges of the other bridges over the Thames stay, but for 5 m at the south end of Chelsea Bridge.
- Stairs that end on a pier go down to it. They went into the water, such as at Sugar Quay Jetty, which had an open edge.
- A stretch of river without an island stopped the build. That is fixed.
- Tested on the City, on a small area around each of the two bridges, and on `tower-bridge` with its four models. `check.py` finds three more low patches of 3 to 4 m² under the north end of Blackfriars Bridge, where the deck now reaches further over the underpass. A full central build has not run.

### 2026-12-24: Banks of the Thames

The Thames has upright walls with a parapet, beaches, stairs down to them, and piers on posts and floats. `banks.py` does this.

- The wall rule was measured on central, every 5 m along the Thames, 4,322 places. OSM maps a wall within 1 m of the river outline at 45% of them. Leaving out buildings, bridges, piers and drops under 1 m, 2,545 places remain, 1,322 with a mapped wall and 1,223 without.
- The wall follows the river outline. The survey has its edge within 2 m of the outline at 80% of the places with a mapped wall and 85% of the others, and within 3 m at 91% and 93%.
- The survey cannot tell a wall from a natural bank. The ground rises within 8 m at 97% of the mapped walls and 98% of the rest. The 27 unmapped places with a wider slope lie in short runs of 30 m at most, and 3% of the mapped walls look the same. So every bank is a wall, and no natural bank is kept.
- The top of the wall goes by the ground behind it. The level 3 to 7 m behind the edge is within 0.25 m of the level 1.5 to 2.5 m behind it at 89% of 1,388 clear places, and within 0.5 m at 97%.
- The height of the parapet is a guess. The first return rises 0.5 m above the street at the middle of 701 open places with a mapped wall, and 0.98 m at the 90th percentile. A wall half a metre thick is too thin for the survey, so 1.1 m is not measured.
- Beaches come from OSM, which maps one along 63% of the bank. The survey saw high water, and reads the same 2.3 to 3.8 m on the beaches as on the open river, so it shows no beach.
- Tested on `tower-bridge`, `embankment` and the City. `check.py` finds nothing new on `tower-bridge`. On `embankment` it adds one patch of 3 m² under the end of Westminster Bridge, where the ground is now at street level. On the City it adds two specks of road and 1 m² of open edge on Sugar Quay Jetty at E533273 N180533. `park`, which has no river, is unchanged. A second build of `embankment` is identical.
- A walk through the tiles with the viewer's rules reaches the feet of the Queen's Steps, Horsleydown Old Stairs and three flights at Westminster, the beaches, and six piers. That test leaves out the walls of buildings, and the viewer itself was not walked.
- Tried with the Tower of London models and with the four finished parts of the Tower Bridge model from `modeller-bridges`. The walls meet both, and all bridge checks pass.
- `check.py` now reads the highest ground at a point, because the river runs on under its banks.
- The one slipway on central without a road class, at E532511 N180440, was looked at in a small area made for it. One with a road class, such as at E530502 N178690, is not drawn as a slipway.
- Gangways to ships, such as the Tattershall Castle, are still missing. Short stubs of parapet stand between the bays of buildings on the edge, such as at Queenhithe.
- On central only this step ran, on data from the last central test. It takes 20 seconds more, with a peak of 11 GB of memory. A full central build has not run.

### 2026-12-24: Building styles, step 3

Fronts have ledges, cornices and window surrounds. Roofs are read from the survey, mansards have dormers, and houses have chimneys. `roofs.py` does the roofs and chimneys. Engine's branch `engine-roofs` draws them.

- A roof without a mapped shape is pitched where more than 20% of it is a clean slope and that is more than its clean flat part, in planes of 3 by 3 m. A steep step behind the front wall makes a mansard, on a type that usually has one.
- The outline has to fill 80% of the box around it, and the survey has to show a building within 3 m of the same height. In a row, a roof that falls towards the houses beside it stays flat, because it hides behind a level parapet.
- Measured with all of these rules on outlines on central whose roof OSM maps. The rule seldom draws a pitched roof that is not there, but it misses most of the real ones.

| Mapped roof | Outlines | Drawn pitched | Drawn as a mansard | Drawn flat |
| --- | --- | --- | --- | --- |
| Gabled | 1,477 | 33% | 2% | 65% |
| Hipped | 228 | 22% | 4% | 75% |
| Mansard or gambrel | 311 | 11% | 9% | 80% |
| Flat | 858 | 2% | 3% | 95% |

- On the three types of terrace it finds 34% of the 1,135 gabled roofs, and 4% of the 208 flat ones get a slope. The slope test alone finds 55% of the gabled roofs and is wrong on 12% of the flat ones, and the other rules cut both. The two tests used slightly different samples.
- On central 13,250 of 83,438 rows have a pitched roof, a mansard or a dome, mapped ones included. There are 49,385 chimney stacks.
- The flat top of a mansard is `inset`, point for point with the walls. All 2,635 on central are valid shapes. A house too narrow for it gets a hipped roof.
- A house has its stack on a shared wall, on the higher side. A long outline of houses has one between every two houses. Chimneys are guesses, and none is read from the survey.
- `stacks` is the seventh value of `buildings.js`, which is now 21.5 MB on central.
- Overrides can use the `map:ledges`, `map:top:`, `map:window:surround`, `map:dormer` and `map:chimneys` keys of FACADES.md.
- Looked at Pimlico, Kennington and Fleet Street in Engine's viewer. `check.py` gives the same City counts as before. A full central build has not run.

### 2026-12-24: No gap beside a bridge model

The wall of a deck started 0.8 to 1.6 m past the end of the edge that a bridge model follows, wide enough to walk through. It now starts within 0.1 m of that end.

- Narrow gaps between two footways on an asphalt deck close with asphalt. They were pale paving, such as near E533622 N180115 on Tower Bridge.
- Tested on `tower-bridge` with the four finished models, and on the City. `check.py` finds the same as before. On the City only the surfaces of asphalt decks changed.

### 2026-12-24: Full width at the ends of a bridge

The pavements of Tower Bridge stopped at a wall 6 m short of its south end. A deck runs on past its mapped outline to meet the ground, and there it was only as wide as the road. The survey now gives its width there, so the pavements run on. Westminster Bridge had the same fault at its west end, and Lambeth Bridge at its east end. So did about a dozen smaller bridges.

- The space beside the road on a deck now has the surface that most of its footway has. This changes 8 of the 88 decks on central to asphalt, with Tower Bridge, Vauxhall Bridge and Chelsea Bridge among them.
- The edges of Tower Bridge, London Bridge, Southwark Bridge, Westminster Bridge, Lambeth Bridge and Chelsea Bridge moved by up to a few metres at their ends, so `data/build/decks.json` changed there. The four Tower Bridge models need new end walls.
- `check.py` finds the same on the City and `tower-bridge` as before. On central only the decks were laid out, and no two overlap more than before. No full central build has run.

### 2026-12-24: Bridge models on road decks

A bridge with a hand-made model keeps only its road, pavements, kerbs and markings. The model brings the walls, the underside, the piers and the buildings on the bridge. `spans.py` joins them, and `overrides/docs/MODELS.md` has the rules.

- The build stops when a model comes within 0.1 m of the road from below, stands in the 2.4 m above it, or leaves a gap in the parapet of its simple file.
- Every build writes `data/build/decks.json`, with the edges and heights of each road bridge for the modellers.
- Tested on `tower-bridge` with a crude model of two walls, and with two faulty ones that stop the build.
- One bridge can have several models. The parapet check looks at all of them together, and again at only those that are shown, so a bridge cannot be shown in part and lose a parapet. The four models of Tower Bridge pass together, and stop the build without the middle one.
- The overlap check judges a monument by its steps, because it gets narrower as it rises.

### 2026-12-23: Building styles, step 2

Every wall is now a front, a back or a party wall, and buildings have doors, shop signs, awnings and garage doors. `sides.py` sorts the walls and places the doors. The layout is the one in FACADES.md, with three changes agreed with Engine: a ninth value `foot` on each door, garage doors as door type 3, and the shop's frame colour in the facade.

- On central 39% of the wall length is front, 32% back and 26% party wall. There are 91,679 doors, of which 3,998 are garage doors. `buildings.js` grows from 14 MB to 19.3 MB, and the work takes about 45 s.
- A wall that stands less than 1.5 m above its neighbour is a party wall, because no window fits. An open wall under 2.5 m beside a front belongs to the front. A building at least half as tall blocks the view of a street, so that a terrace does not get a second front towards the mews behind it. A wall within 12 m of a mapped footpath or pedestrian square is a front too, such as in the courts of the Temple.
- A long outline of houses ignores its mapped entrances where fewer than half of the houses have one.
- A wall within 40 m of the river, a lake or a park of over 5,000 m² is a front, with nothing in between. A church, a palace, a museum, a government building, a listed building of over 1,500 m² and whatever is joined to a cathedral or an abbey keep one wall material all round. All but the churches also get a front on every side with 40 m of clear view, such as the forecourt of Buckingham Palace.
- Statues, memorials, gate piers and other tiny outlines are plain stone without a door. That covers untagged outlines under 12 m² that touch no house.
- An untagged wall with a pale mapped colour is stone or stucco, not brick, where the type has such a look. A listed church is stone.
- Floors of up to 9 m are believed where OSM has both the height and the floor count.
- A door is shortened to fit its ground floor, and left out under 1.8 m. It stays on one wall where a bay runs round a bend. Where another building stands in front, it moves to the nearest bay that shows, or to another wall. On central 271 of 67,383 buildings that want a door have no place for one.
- Buildings tagged as garages have a garage door in every bay of their longest front. A mews house has one at most, in the share that `garage` in `building_types.json` gives.
- Backs use the `back` colour of `building_types.json`, which this code needs.
- Overrides can use `map:sides`, `map:front`, `map:floors`, and the `map:back:`, `map:door`, `map:base:` and `map:shop:` keys of tags 1 to 4 in FACADES.md. No override uses them yet. The checks were tried with a few good and bad values.
- `runs()` in `sides.py` has to place the bays exactly like `wallRuns()` in the viewer, or doors miss their bays.
- Checked the layout of every row on central, the City and Pimlico, and looked at Pimlico and parts of the City in Engine's `engine-doors` viewer. `check.py` gives the same City counts as before, and the six models need the same wall depths. A full central build has not run.
- A gap of more than half a metre between two houses shows as a strip of plain brick, for example near E529225 N178215.

### 2026-12-23: Building styles, step 1

Every building has one of the 25 types in `overrides/docs/FACADES.md`, with the wall, colours, windows, bays and ground floor of its look. `building_types.py` picks them. The tile layout is the final one from FACADES.md, with the later parts empty, and Engine's branch `engine-styles` draws it. Both sides have to merge together, with Modeller's `building_types.json` and `districts.geojson`.

- Central gives 68,108 buildings a type in about a second, and the counts are close to the trial in FACADES.md: 17,639 Victorian terraces, 9,151 Georgian ones and 4,032 in stucco. `buildings.js` grows from 12.5 MB to 14 MB.
- The stucco areas count only once they are reviewed. `MAP_PREVIEW=rules` shows them before that.
- Floor counts that give floors under 2.2 m or over 5.5 m are ignored. Floors in a roof that is drawn flat count as floors of the wall.
- Glass buildings, monuments, columns, shafts and walls tagged without windows are drawn as before. That is 3,162 of 83,437 rows on central.
- The type goes by the height that half of a building's ground area stays below, not by its tallest part. Before that, the Palace of Westminster, the Royal Courts of Justice and the Old Bailey became glass towers.
- A part of 25 m or more that rises to 1.5 times that height gets `tower_flats`, `office` or `glass` of its own. Churches, stations, theatres, hospitals, schools, hotels, warehouses and `period` buildings keep one look. On central 209 parts take a type this way.
- Flats over 10 floors or from 36 m are `tower_flats` and not `mansion`, unless they are named "Mansions" or "Chambers". 96 tall blocks were mansions before, such as Ingestre Court in Soho.
- Pitched roofs take the slate or tile of their type. Mansards and gables that OSM does not map wait for step 3, so those roofs are flat and dark.
- Checked the layout of every row on central, the City and Pimlico, and looked at Pimlico and parts of the City in Engine's viewer. `check.py` gives the same City counts as before, and the six models need the same wall depths. A full central build has not run.
- An area without any bridge, such as Pimlico, stopped the build since the road bridges. That is fixed.

### 2026-12-23: London Bridge station square

Paved squares beside a road deck, and the ground that its roads enclose, now belong to the deck where the survey shows nothing below it. `join_squares` in `decks.py` does this.

- The station square and the bus station at London Bridge stand at the level of the busways, not at 4 m. The square is drawn at 12.2 to 12.3 m, and the bus station at 10.6 to 11.0 m beside E532840. The square runs into the buildings beside it, so no parapet stands in front of the Shard.
- Two trees and a small kiosk in the bus station are no longer drawn, because they stood on the old ground under the deck.
- On central the rule also joins a few islands at the ends of Blackfriars Bridge, a 35 m² gap in the bus station and a 700 m² pocket at E532004 N180095. It leaves out the lower square at E530873 N180274.

### 2026-12-23: Streets under viaducts, and steep patches

Three faults on the road bridges are fixed.

- The terrain filled low ground up to the streets around it, so a street under a viaduct was buried by the one above. Farringdon Street under Holborn Viaduct stood up to 2 m too high and fell 1.5 m within 8 m at E531582 N181496. Near a road bridge the fill now stops at the height of the nearest street that the first return can see. The street falls gently from 9.3 m to 7.6 m. On central the ground drops by more than 1 m over 2.1 hectares, all of it near road bridges.
- The commit named "WIP covered ramps" fixes streets hidden from the survey. Where a flyover or building hides a street from the survey, `levels.py` used to trust the bare ground below it, which can be a pit or a lower road. It now gives such samples very little weight and carries the height on from the parts in view. Weight returns over the last 100 m to where the road meets the ground. A first return more than 9 m above the ground is normally taken for a flyover overhead. It now counts as the road itself where it is within 3 m of the height of the nearest bridge end.
- The Harrow Road roundabout at E526298 N181702 stands at 33.0 to 33.5 m instead of dipping to 26.5 m. Circus Road South at E528961 N177396 is level at 8 m instead of falling into a building pit. The steep patch at E526696 N180843 is a real car ramp of 14 to 16%.
- A bridge that forks just before the ground now ends at the fork. This clears the wall where Belgrave Road leaves Eccleston Bridge.
- Driven on central over 45,024 positions. On a deck, a wall and a 0.35 m step remain where two Harrow Road exits split at E526313 N181693, hidden under the Westway. The 0.76 m step at E525984 N181623 is the mouth of a road tunnel that is not drawn, so it waits for the underpasses. Two steps of 0.21 and 0.22 m and four low ceilings also remain.
- Deck checks on central give 55 steep patches, 35 low ones and 7 open edges of up to 2.5 m long. All have ground beside them. The deepest is a slot about half a metre wide and 1.9 m deep at E529080 N177417. The City, `tower-bridge` and `westway` are clear to drive, and the six models need the same wall depths as before.
- A first version stopped the fill at the nearest street everywhere. It lowered 0.58 km², opened false pits in streets such as the one by the Shard, and cut a bank across the Tower moat, so it was dropped.
- Central was tested from the last central data, building only the tiles with a deck. A full central build has not run.

### 2026-12-23: Road bridges and flyovers

Every raised road now stands on a deck at its surveyed height, with walls, an underside and piers. `decks.py` replaces `bridges.py`, and decks are in the ordinary tiles. [LEVELS.md](LEVELS.md#stage-2-result) describes the result and the tile layout.

- **Checked by driving.** A 1.8 m wide box went along every road on a deck and its approaches, every 0.5 m, 45,206 positions on central. It started with 19 places with a wall in the way and 14 jumps over 0.2 m. One place on a deck is left: a corner of wall and a 0.5 m step where Belgrave Road leaves Eccleston Bridge, at E528900 N178790. Three small steps of 0.21 to 0.24 m remain, and four places where a street on the ground goes under a low ceiling at Paddington station and St Mary's Hospital.
- **`check.py`** has five new tests: steep decks, ground showing through, less than 4 m of room over a road, a step at the end of a deck, and an edge with a drop and no wall. On central no deck has a step at its end or an open edge. 54 small patches are steeper than 12% and 32 are low, nearly all of them a few square metres beside a slip road or an abutment.
- **Steep for real, or a guess:** the car ramp at E526696 N180843, and the hidden end of Lord Hill's Bridge under the Westway.
- Central was tested from the last central data, building only the 140 tiles with a deck. A full central build has not run.
- Canals now take their level from the lowest ground inside their outline. The middle value put the Regent's Canal above the road at Lisson Grove.
- Mapped bridge piers, such as the old ones at Blackfriars, are plain stone without windows.
- The pavement at 13 to 22 Cornhill looks like road because OSM says its surface is asphalt (`way/256573722`). That needs an override.

### 2026-12-23: Levels stage 1, bridge and railway heights

`levels.py` works out the height of every raised road, path and railway from the two LiDAR surveys. Ways that share a point meet at one height. Where the survey is hidden, a deck runs on smoothly from both sides. Nothing is drawn differently.

- The results, the weak spots and what a bridge model needs are in [LEVELS.md](LEVELS.md#stage-1-result).
- Checked by hiding parts of the survey on central. A road deck hidden for 60 m comes back within 0.05 m at the median, and a railway within 0.03 m. The settings were chosen with the same kind of test on other random stretches.
- Looked at height profiles of about 15 bridges, including London Bridge, Tower Bridge, the Westway and the Golden Jubilee Bridge.
- London Bridge peaks at 15.2 m. Today's bridge code draws it flat at 12.6 m.
- Paths inside buildings and stations are still guesses, and some sit too low over the road or railway below.
- `build.sh` now also writes `data/build/rails.geojson`, which only this tool reads.

### 2026-12-23: Clipped paint and the last blocked passages

**Paint.** White lines are now cut where yellow lines or crossings lie on top, and any piece of paint under 0.08 m² is dropped. Cut dashes in the City go from 38 to 9. I did not find out why the other 9 remain. They are slim pieces, up to 1.1 m long.

**Passages.** My stricter test, a 1.8 m wide path along 683 drivable passages in central, goes from 16 with a wall to 13. Three were our fault and are fixed:

- Bulleid Way (`205144805`) was crossed by a sliver of wall 0.1 m wide and 35 m tall, where two mapped parts do not quite meet. Slivers under 0.5 m wide between parts are no longer drawn. This removes 14 on central, including one the full height of the Shard.
- `732443266` at Paddington is mapped as a bridge as well as a passage, and bridges were never given an opening.
- `195406730` runs under a dome whose roof started at the ground. A roof over a passage now starts at least 2.8 m up.

The other 13 stay:

- `4255346`, `79505558` and `1366277931` end at a building in OSM, so the wall is where the way stops.
- Montague Close (`204273105`), `744956081` and `703446319` have openings mapped 1.7, 1.8 and 1.3 m wide.
- Marylebone Mews, Mews Yard, Wells Mews, Green Mews and `1341060500` have at least 2.8 m free. The mapped line only runs close to one wall.
- The two Tower Bridge towers wait for road bridges.

Checked with a City build, and by rebuilding all central buildings and 60 random central tiles from the last central data. No central build has run with this yet. At Paddington the road climbs through the low roof above it, because the bridge is not raised.

### 2026-12-23: Central build failure, odd shapes, trees and towers

- **Build failure.** Central stopped at E530658 N180771 because simplifying the pavement left one piece nested inside another, and the next cut rejects that. The pieces are now merged afterwards. Any tile could have hit this, and nothing in the latest changes was wrong. The failing tile was reproduced exactly from central's data and now builds. City tiles are identical with and without the fix.
- **Odd shapes near 0.9 m².** Slivers cleared from medians were always filled with asphalt, even between two paved roads. They, junction patches and rounded corners now take the surface beside them. Dark triangles and arrowheads in paved and cobbled streets are gone.
- **Trees.** 2,728 trees on the central map fell inside a drawn road, 56% of them within 1 m of the edge. A tree up to 1.5 m inside now moves to just outside the edge. The LiDAR kerb is beyond the tree for 92% of the trees where one was found, so the roads are not generally too wide. Either the trees are mapped a little off, or they stand in the road. The City draws 1,036 trees instead of 1,024.
- **Towers inside an outline.** An outline with no height or floor count is now measured without the parts that have their own height. In the City 55 blocks change, and an office at E532824 N181300 drops from 101 to 32 m. Buildings with no mapped parts, such as the Cornhill churches, still read too high. Using the median instead made the test buildings worse, so they need an override.

`check.py` on the City reports 38 cut dashes, 9 isolated pieces and 1 strip. Central has not been rebuilt yet.

### 2026-12-23: Give-way and stop lines

Mapped give-way points, stop signs and advanced stop lines are now painted across the lanes that approach them. An advanced stop line gets a second line 5 m behind, and lane lines end there. The estimated stop line at a signal crossing is left out where a mapped one is within 10 m.

- OSM maps 2,363 give-way points, 40 stops and 1,174 advanced stop lines on the central map. The City has 282 points in all, some of them on cycle tracks, which get no line.
- Box junctions are not drawn. No tag for them was found on the central map, and guessing where they are would invent things.
- `check.py` on the City goes from 16 to 38 cut dashes, mostly ends of give-way and stop lines trimmed by the kerb. Isolated pieces and strips are unchanged.
- Looked at about ten places in the City. Central has not been rebuilt.
- Give-way triangles and cycle symbols are missing.

### 2026-12-23: Streets that buildings blocked

Buildings now open for every road that runs through them, for paths tagged `covered`, and for paths under a building mapped on a higher `layer`. Before, only ways tagged `tunnel=building_passage` got an opening.

- In the City the audit's count of blocked ways goes from 191 to 63. The rest looked at so far are footways and steps with no tag to say they pass through. Some are indoor routes in stations and offices.
- A road that only clips a corner also cuts it. On central 156 untagged crossings of a road and a building were found, 28 of them under 3 m long.
- Compared Cooper's Row, Upper Thames Street and Doby Court before and after from the street. `check.py` counts on the City are unchanged. Central has not been rebuilt.
- Ceilings are the same estimates as for passages, so covered markets such as Leadenhall come out too low.

### 2026-12-23: Cycle tracks along the road edge

A separately mapped cycle track that runs along the edge of a road and then joins it now keeps its own surface for the part beside the edge. Before, the whole track lost its surface or was painted as a crossing.

- St Martin's Le Grand at E532138 N181400: the track is drawn as a lane beside the kerb. The painted squares south of it stay. OSM maps that stretch as a marked cycle crossing over the mouth of Angel Street.
- The same fault painted about 35 m of squares along Farringdon Street at E531608 N181368. They are gone.
- Three City tiles change visibly, and `check.py` counts do not. Compared both places before and after. Central has not been rebuilt.

### 2026-12-23: Heights of buildings with only a floor count

A building with a floor count but no `height` now takes its height from the LiDAR, if that comes to 2 to 8 m per floor. Its window rows still follow the count. Otherwise it keeps 3.4 m per floor, as before.

- Tested on 411 central buildings and parts that have both tags, leaving out 177 whose height is exactly 3, 3.5 or 4 m per floor and so probably comes from the count. The median error falls from 4.8 to 2.2 m, and errors over 5 m from 45% to 20%. Three quarters of the 411 are parts, which this change does not touch. On the 98 whole buildings the median error falls from 3.6 to 1.9 m.
- The check for construction sites is not enough on its own. Of the 411, 14 read under 2 m per floor, and LiDAR was worse than the count for all of them. Of the 53 that read over 8 m per floor, it was worse for 89%. The limits were chosen on these same buildings.
- In the City 824 of 870 such buildings now use the LiDAR. The construction check stops 7 and the floor count stops 39, including 101 Moorgate (11 floors, 9 m in the LiDAR) and 10 King William Street (8 floors, 16 m).
- A building finished since the survey, on the site of one with a similar height per floor, still gets the old height. Only one of the test buildings has a start date from 2018, so this was not measured.
- In the City 296 blocks rise by over 5 m and 24 drop by over 5 m. Only `buildings.js` changes. Looked at Cornhill and Gracechurch Street before and after. Central has not been rebuilt.

### 2026-12-23: Smooth pedestrian streets

Edges of pedestrian streets and sidewalks are now worked out along the whole street instead of one OSM way at a time. A pedestrian street also keeps near its usual width, and the wedges where several meet are filled. This removes the spikes and the notch along Oxford Street and the lumps at Oxford Circus.

- Compared four places before and after from above, three on Oxford Street in a temporary test area and one at Copthall Avenue. `check.py` counts on the City are unchanged. Central has not been rebuilt.
- Copthall Avenue has a small square stub on the outside of its bend, at E532769 N181371. It is a separate 5.6 m way in OSM.
- A small gap opened beside John Prince's Street, just north of Oxford Street, and shows as plain paving in the asphalt.

### 2026-12-23: Walls across building passages

Openings are now cut with the full shape of the passage. Before, the cut stopped exactly at the building's outline, and rounding left a wall with no thickness across the mouth of some passages. Engine found this from the driving side.

- Looked for walls in a 1.8 m wide path along each of the 116 drivable City passages. 47 had one before and 3 do now: `4255346` and `1341060500` meet another building at one end, and a building part runs along the side of `703446319`. This test is stricter than Engine's, which counted 41 of 649 on central.
- Compared Golden Lane, Albion Way and Bishopsgate Churchyard from the street. `check.py` counts on the City are unchanged. Nobody has driven through them again, and central has not been rebuilt.

### 2026-12-23: All out-of-date overrides in one report

The override check now lists every entry whose version, expected tags or target no longer match, and then stops. Nothing is written to `data/build/` in that case. Tested in a scratch copy with four broken entries, which were all listed, and on the real entries, which pass. A file with a broken structure, such as a missing ID, still stops the check straight away.

### 2026-12-23: Hand-made 3D models

The build reads `models.geojson`, checks each entry as `overrides/docs/MODELS.md` describes, and writes `models.js` and one `model_<name>.js` per model. `overrides.py` checks the entry and the GLB. The checks that need the generated buildings run when those are written. `models.js` is always written, with an empty list when there are no models.

- Built the City with Modeller's two entries, marked as reviewed in a scratch copy. The club overlaps its building by 0.963 and needs walls 1.57 m deep. The Broadgate Tower frame needs 1.23 m. Modeller had worked out 0.962, 1.58 m and 1.23 m.
- Tried 15 broken entries. Each one stopped with a message that named the entry and the fault. The four that need the generated buildings ran against made-up ground levels.
- The other tiles, including `buildings.js`, are the same with and without the models.
- With Engine's loader, a City build with Modeller's six entries draws all six. The four full models overlap their buildings by 0.96 to 0.99. `check.py` counts do not change.
- A pending part inside a replaced building stops the build, because the model has to list every part it hides. Remove the part, since the model takes its place.
- An entry with `"landmark": true` can replace buildings with up to 40,000 triangles and 800 KB. It cannot be an add-on, and any other value stops the build. Tried nine entries, with the limits lowered to reach them.

### 2026-12-23: Road edges from LiDAR kerbs

Where no kerb line is mapped, the road edge now follows a kerb found in the LiDAR ground. Mapped kerb lines still win, and so does a kerb point within 10 m of it along the road.

- Tested as built, with the mapped kerb lines withheld, on 91,318 samples in the east of the central map. Edges within 1 m of the mapped kerb go from 62% to 76%, within 0.5 m from 40% to 51%, and over 1.5 m away from 24% to 15%. Where a kerb was found, 86% are within 1 m, up from 69%.
- The first plan for changes since 2020 failed its test. It ignored the LiDAR as far as the next crossing when a kerb point disagreed by over 1 m. Where that changed the edge, only 61% were within 1 m, against 70% without the rule. It was also worse beside kerb lines mapped since 2021. So points now win only near themselves. That choice used the same samples, and the versions tried differ by about 1 point.
- In the City, road under buildings falls from 23,007 to 20,381 m², which the test did not use. 6 more trees are drawn. Road area falls by 0.6%.
- `check.py` on the City goes from 8 to 10 isolated pieces, all new ones under 0.02 m², and from 12 to 16 cut dashes. Strips stay at 1. Central has not been rebuilt.
- At E532138 N181400 a cycle track now runs inside the wider road, so its crossing squares are painted along the road. Fixed in the entry on cycle tracks above.
- The street part of a central build took about 40 s longer in the test.

### 2026-12-23: Studs at signal-controlled crossings

A signal-controlled crossing without `crossing:markings` now gets two rows of studs. On the central map 195 crossings lack the tag, and 96% of the tagged ones have studs. In the City, 7 tiles changed visibly and `check.py` counts did not. Compared two crossings before and after in a browser.

### 2026-12-23: Buildings that cross themselves

No change made. GDAL drops a building with a crossed outline only when it also touches the edge of the map. On the central map that is one building, OSM `8307061`, on the northern edge. The GDAL option that repairs shapes runs after the clip, so it does not help. The build prints a `TopologyException` when this happens.

### 2026-12-23: Test of kerbs in the LiDAR

Yes, the 1 m LiDAR can place kerbs better than the generator's guess, but not as well as a careful trace. Nothing is built into the generator yet. A test program looks for a rise of at least 4 cm along each road side, close to the edge the generator draws. Its settings were chosen on the west of the central map, then used unchanged on the east.

- It finds a kerb on 68% of the road sides that have a mapped kerb line (89,074 samples a metre apart). Where it finds one, 85% are within 1 m of the mapped kerb, 58% within 0.5 m and 7% over 1.5 m away. The generator, with those kerb lines withheld and its kerb points in, has 68%, 44% and 17% at the same places.
- When the two differ by over 1 m, the LiDAR is nearer the mapped kerb 78% of the time.
- Searching only the carriageway, where there is no kerb to find, it reports one on 11% of samples. On the pavement behind a kerb it reports one on 38%, so the search has to stay near the expected edge.
- At Aldersgate it finds 58%, with 80% within 1 m, against 43% for the generator. Part of the mapped kerb there does not match the survey, which looks like a layout built since.
- It places kerbs 0.32 m too far out, and the figures above correct for that.
- The survey ended in December 2020. A mapped kerb line or an override wins over it, and a newer kerb point can veto it. A change that nobody has mapped would still be drawn as it was.

### 2026-12-23: OSM lined up with the LiDAR

The build now converts OSM with the Ordnance Survey's OSTN15 grid. Before, GDAL lacked the grid and used a rougher formula, so every OSM feature sat 1.8 m too far east and 0.2 m too far north of the LiDAR. A missing or damaged grid now stops the build.

- Checked with the drop at 604 mapped kerb lines in the City. They line up best with the LiDAR when moved 2.0 m west and 0.25 m south before the fix, and 0.25 m west and south after it. The test moves in steps of 0.25 m. The average drop at the mapped kerbs goes from 2.3 to 5.1 cm.
- Building heights tagged in OSM agree slightly better with the LiDAR: the median difference goes from 2.4 to 2.2 m on 948 City buildings. 87 of 3,521 drawn heights change by more than 1 m.
- `check.py` on the City reports 8 isolated pieces, 1 strip and 12 cut dashes. Before it was 10, 4 and 11. Central has not been rebuilt.
- The kerb point settings, such as the 100 m fade, compare OSM with OSM, so a shift of all of it does not affect them.
- Override geometry drawn on the old map needs the same shift. Modeller is moving it.

### 2026-12-23: Treads on steps

Steps at ground level have level treads with vertical risers. A flight climbs evenly between the ground at its two ends, and gets side walls where it stands above or below the ground beside it. The tile format is unchanged. The risers and side walls are part of the `kerb` surface.

- Looked at five City flights before and after in a browser. `check.py` counts on the City are unchanged.
- Risers are often too low. On the central map, 1,509 flights are at ground level, and half of them rise less than 0.3 m in the terrain. Where the steps are counted, the terrain gives a typical riser of 3 cm.
- Steps on bridges and other levels are still missing, which section 3 covers. Treads run square across the way at a bend, so they overlap slightly there. Central has not been rebuilt.

### 2026-12-23: Kerb points

Kerb points mapped where crossings meet the road now set the road edge there. They also correct the edge between crossings where no kerb line is mapped. Points tagged `kerb=raised` keep a full kerb, and dropped kerbs away from crossings get a ramp.

- Before, guessed edges on the central map missed the points by 1.25 m on average, and roads were mostly too narrow. Predicting one crossing from the nearest other one on the same road cut the average miss from 1.18 to 0.94 m. That test chose the 100 m fade, so it is not an independent check.
- In the City, points within 0.2 m of the built road edge go from 32% to 57%, and within 1 m from 65% to 82%. The points set these edges, so this shows they are used, not that the roads are right in between.
- The City has 4% more road. Road under buildings goes from 22,510 to 23,007 m².
- `check.py` on the City goes from 8 to 10 isolated pieces and from 3 to 4 strips, all the new ones under 0.07 m². Cut dashes stay at 11.
- Compared before and after with `shots.py`, at eight City places from above and at three raised kerbs. Central has not been rebuilt.
- Points are read straight from OSM, so overrides cannot change them yet.

### 2026-12-23: Repeatable screenshots

Added `shots.py`, which builds the six small test areas and photographs each from two fixed views. Run it before and after a change. The second run prints how much of each picture changed and writes a page with the pairs side by side.

- Ran it twice on the same code, while a central build was running. All 12 pictures were unchanged, and a run takes about two minutes.
- On a busy machine a picture can be taken before the map loads. The script detects that and tries again.
- Chrome is not part of the Nix tools, so it has to be installed separately.

### 2026-12-23: Hairline pockets

The generator paves small pockets that streets enclose. It now skips pockets under 4 cm wide.

- This explains the 1.7 m² patch at E531568 N180815 that changed with the crossing markings. A pocket there is 66 m long and about 3 mm wide. Simplifying it gave 1.28 m² or 0.04 m², depending on which corner its outline started from, and an edit elsewhere on the map can change that corner.
- The City drops from 9,312 pavement polygons to 8,442. One tile changes visibly, by 0.03 m². `check.py` reports 3 strips instead of 4, and the same 8 isolated pieces of road and 11 cut dashes.
- An edit still reorders vertices in tiles far away, so tile files can differ without a visible change.

### 2026-12-23: Building passages

Ways tagged `tunnel=building_passage` now run through an opening in the building. The lowest storeys are cut, and the storeys above keep the whole footprint and roof. Ceiling heights follow `maxheight`, or a default for the class of way. The tile format is unchanged.

- The audit now tests whether a building fills the space over the middle of each street. In the City that count goes from 477 to 191. None of the 191 is a tagged passage.
- Sampled every half metre, 366 of 376 City passages at ground level are clear for at least 97% of their length. Nine others are clipped by a neighbour or a wall at one end. The last, The Arcade, is `highway=road`, which the generator does not draw.
- `check.py` counts are unchanged in the City, `viaduct`, `terrace` and `bank`. Compared about ten passages before and after from street level, and the roofs around St Paul's from above.
- Central has not been rebuilt, and nobody has driven through a passage yet.
- Passage walls get the same windows as the street front. Window rows move slightly on a building with a passage. The City has 4,800 building blocks instead of 3,949.

### 2026-12-23: Crossing markings

Crossings now draw every value in `crossing:markings`, so `zebra;dots` gets stripes and studs. `surface` paves the crossing, `ladder` gets stripes and edge lines, and a rare value gets edge lines. `pictograms` are not drawn.

- The audit's count of unpainted crossings goes from 15 to 0 in the City. With the new rules, the audit of the previous central build finds none, against 350 before.
- `check.py` gives the same City counts as before: 4 strips, 8 isolated pieces of road and 11 cut dashes. `viaduct` and `park` are also unchanged.
- Compared before and after in a browser at two City junctions and in `park` and `viaduct`, and looked at a ladder crossing at E528436 N180895 in a temporary area. Central has not been rebuilt.
- Surfaces changed visibly in 14 of 110 City tiles. One 1.7 m² pocket at E531568 N180815 changed between construction ground and pavement, away from any changed crossing. The entry on hairline pockets above explains it.

### 2026-12-23: Small test areas

Added six values of `AREA`: `bank`, `tower-bridge`, `westway`, `viaduct`, `terrace` and `park`. Each builds in 11 to 20 seconds. Overrides outside a test area are skipped and counted. In `city` and `central` a missing target is still an error.

- Built all six and looked at each in a browser. The City tiles are identical to the previous build. The central build was not repeated.
- `check.py` reports 1 strip in `bank`, 1 cut dash each in `tower-bridge` and `viaduct`, 1 isolated piece of road in `terrace`, and nothing in the other two.

### 2026-12-23: Audit command

Added `audit.py`, which lists each OSM feature type as drawn, partly drawn or missing, with counts and reasons. It puts features through the generator's own rules and reads the bridge decks and trees from `out/tiles/`.

- Central: 202,998 features drawn, 3,362 partly drawn and 93,129 missing. Another 53,273 are hidden, planned, gone or not physical. City: 14,049, 725 and 7,561, with 5,148 more.
- Checked against the one-off audit below. Both find 78 road bridge ways without a raised deck. Unpainted crossings are 350 against 349, and kerb points 10,763 against 10,766. The total is 352,762 features against 353,373. The difference is unexplained.
- The generated map is unchanged. `check.py` on the City reports 4 strips, 8 isolated pieces of road and 11 cut dashes.
- Which tags count as visible is a list in `audit.py`. A new kind of feature needs adding there.

### 2026-12-23: Audit of OSM features

Compared the 353,373 OSM features in the central rectangle with the generator's rules and the built tiles. The gaps are in the list above. This was a one-off script, so the first task is to make it a command.

### 2026-12-22: Parallel tiles

Tiles are written in worker processes. A central build takes 405 s. All 636 tile files compared with the serial build were identical.

### 2026-12-22: Central London and street layout

- Added the `AREA=central` rectangle.
- Pavements reach building fronts. Slivers, slits and scraps of road are cleaned up, and mapped islands keep their shape.
- Added `check.py`. On the central map it reports 38 strips, 32 isolated pieces of road and 13 cut dashes. The largest strip is a real 0.33 m island.
