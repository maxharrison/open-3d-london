# Generator: progress

The next task is first. Counts are for the central London rectangle, from the December 2026 audit.

## 2. Fix what is already drawn

- [ ] Set road edges from kerbs found in the LiDAR, where no kerb line is mapped. The test in **Done** says it works. Ignore a find where a newer kerb point on that side is over 1 m away.
- [ ] Remove the thin spikes and the notch along Oxford Street, and the lumpy corners at Oxford Circus.
- [ ] Give crossings paved in coloured asphalt their own surface. They are drawn as paving. A new surface changes the tile format, so agree it first.
- [ ] Clear the walls that still cross the road in 41 of 649 drivable building passages (from Engine). They stop the car. Named ones, by easting and northing, include Golden Lane `25247771` at 532333,181954; Beech Street `25247811` at 532135,181860; Magdalen Street `27611465` at 533146,180054; Bishopsgate Churchyard `39658108` at 533091,181500; Bulleid Way `205144805` at 528799,178739; Station Approach Road `318359967` at 530990,179633; Rainsford Street `351534309` at 527115,181444; Mews Yard `374835686` at 530131,181241; Hatton Place `570440724` at 531393,181911; Portman Mews South `665756831` at 528165,181167; Cheyne Mews `723363794` at 527397,177683; Moreton Street `755255296` at 529547,178425; Bermondsey Street `775659504` at 533172,179957; Beech Street `1068013034` at 532140,181855; Albion Way `1167138780` at 532075,181583; Bermondsey Street `1379393495` at 533145,180055; The Royal Porch `1425628054` at 530257,179372. The other OSM ways are `86440010`, `102730452`, `139726514`, `193460046`, `193460071`, `252613092`, `252613324`, `318835982`, `516984455`, `675395931`, `809951107`, `828179019`, `845712783`, `853331527`, `1019034131`, `1188811284`, `1276244743`, `1376788633`, `1376788634`, `1425628052`, `1425628055`, `1457510283`, `1536188846`, `1593838752`.
- [ ] Open the streets that buildings still block, 191 in the City. About half are tagged `covered` and the rest have no tag for it.
- [ ] Add box junctions, give-way lines and advanced stop lines.

## 3. Levels

Plan this with the user before writing code.

- [ ] Replace the bridge code with one system for road bridges, footbridges, highwalks, viaducts and underpasses. Now 78 of 181 road bridge ways and 715 of 811 path bridge ways are not on a raised deck. They include Tower Bridge, Albert Bridge, the Westway, the Millennium Bridge and the Golden Jubilee Bridges.

## 4. Missing large features

- [ ] Railway tracks, viaducts and platforms. Needs levels.
- [ ] Walls, fences, hedges and retaining walls.
- [ ] Woodland, tree rows, pitches, playgrounds, cemeteries and car parks.
- [ ] Standalone roofs, canopies and piers.

## 5. Buildings

- [ ] Use LiDAR for the height of buildings that have a floor count but no `height`, and keep the count for the windows. Requested by Modeller. The City has 782 such buildings without parts. Drawn at 3.4 m per floor, they are a median 3.8 m lower than the LiDAR 90th percentile, and 40% are more than 5 m too low. The median from LiDAR is 4.2 m per floor.
- [ ] Test the height estimates against buildings with mapped heights, then improve them. 31,125 outlines have no height or floor count.
- [ ] Estimate roof shapes from LiDAR where OSM has none.

## 6. Street objects

- [ ] Agree a format with Engine: position, type and direction. Generator writes the list and Engine draws the models.
- [ ] Write traffic signals, lamps, bus shelters, benches, bollards and signs.

## 7. Anywhere in England

- [ ] Accept any boundary, not just `city` and `central`.
- [ ] Move UK assumptions into one settings file: driving side, markings, lane widths, coordinates and LiDAR source.

## Done

Newest first.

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
