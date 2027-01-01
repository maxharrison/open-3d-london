# Generator

Turn OSM and LiDAR data into the best 3D map the data allows, for any place. This stream owns `generator/` and `scripts/`.

## Files

`scripts/build.sh` runs the first group. The second group is run by hand.

| File in `src/` | Contents |
| --- | --- |
| `grid.py` | Sets up the conversion to British National Grid |
| `boundary.py` | The map area |
| `trim.py` | Trims the OSM layers to an area that is not a rectangle |
| `overrides.py` | Applies and checks local corrections |
| `yards.py` | Corrects the bare survey beside buildings |
| `underpasses.py` | Streets below a railway that are mapped as short tunnels |
| `smooth.py` | Display terrain |
| `streets.py` | Roads, pavements and markings, and the static map |
| `profiles.py` | Road widths and kerbs, and the direction in which each street is read |
| `kerbs.py` | Finds kerbs in the LiDAR ground |
| `scenery.py` | Parks, water and other ground cover |
| `greens.py` | Lawns and gardens on open ground that nobody mapped |
| `airfield.py` | Runways, taxiways and aprons, with their paint |
| `banks.py` | River walls, beaches, river stairs, slipways and piers |
| `terraces.py` | Terraces at the end of a foot bridge, stairs that climb to a deck or a terrace, and walls beside bridge ends |
| `levels.py` | Heights of bridges, viaducts and raised paths. By hand, it prints a report, and `--test` measures its accuracy. |
| `decks.py` | Bridges and viaducts of roads and railways: where each deck starts and ends, its outline, walls and piers |
| `objects.py` | Buildings and trees |
| `planting.py` | Trees that only the survey shows, tree rows, and the crowns of all trees |
| `models.py` | Checks and writes hand-made 3D models |
| `building_types.py` | The type of each building, its colours, ground floor and windows |
| `sides.py` | Fronts, backs, party walls and doors |
| `roofs.py` | Roof shapes from the LiDAR, mansards and chimneys |
| `spans.py` | Joins hand-made bridge models to the road decks |
| `building_styles.py` | Material, colour and roof tags, and walls without floors of windows |
| `lidar.py` | LiDAR heights |
| `tiles.py` | Writes the 3D tiles |
| `cells.py` | The grid of the map, and how its files are packed |
| `far.py` | The coarse ground, simple blocks and tree crowns for far views |
| `join.py` | Joins the pieces of the map, and lists them in `index.js` and `models.js` |
| `names.py` | The names of streets, squares and parks in each cell, for the page |
| `packs.py` | Real houses: the models of each square of 96 m in one file, and plain houses as rows, from `houses.json` of each place. [PIECES.md](PIECES.md#packs) has the format. |
| `shops.py` | The names of shops, pubs, cafés, restaurants, banks and pharmacies on the boards of the fronts. [PIECES.md](PIECES.md#shops) has the format. |
| `search.py` | The names of streets and places of the whole map, for the search of the page |
| `furniture.py` | Lamps, signals, benches and other street furniture in each cell, for the page to draw as models |
| `tracks.py` | Railway platforms, and the line of each track in each cell, for the page to draw the rails |
| `lines.py` | The tracks of the trains below ground, for stations that people can walk into |
| `surface.py` | The round trips of the trains in the open, their times and their tunnels. [TRAINS.md](TRAINS.md) has the plan. |
| `sites.py` | Construction sites: what stands on each one, and how far it is built |

| Tool in `src/` | Purpose |
| --- | --- |
| `audit.py` | Lists each OSM feature type as drawn, partly drawn or missing, with counts |
| `check.py` | Finds impossible street shapes in the built tiles |
| `services.py` | Lists which tracks each kind of train uses, where they lie and where they have faults, and draws a map of them. [TRAINS.md](TRAINS.md) has the result. |
| `shots.py` | Photographs the small test areas before and after a change |
| `heights.py` | Compares building heights with LiDAR |
| `cid.py` | Compares OSM with TfL cycling data |
| `patch.py` | Puts one place into a finished map. `scripts/patch.sh` runs it for several. |
| `swap.py` | Puts pieces that were built again into a finished map. [LONDON.md](LONDON.md#build-a-few-pieces-again) says when. |
| `release.py` | Checks a new map against the live one and collects the files that differ. `scripts/release.sh` runs it. |
| `walk.py` | Checks whether people can walk from the street down into a station |
| `patch_heights.py` | Puts the heights of the survey into a finished map, without building its ground |

Run a tool with `uv run --locked generator/src/audit.py` after a build. The audit covers the area that was built last. A type is partly drawn when some of its features are missing or incomplete, and the reasons follow in brackets. It judges ground areas by their surface alone, so a pitch drawn as plain grass counts as drawn.

Run `shots.py before`, make a change, then run `shots.py after`. Each run builds the six small test areas and takes 12 screenshots, in about two minutes. The second run prints the share of each picture that changed and writes `data/shots/compare.html`, which shows the pairs side by side. An unchanged map gives identical pictures. It needs Google Chrome. Set `CHROME` to the program's path if it is not in the usual place on macOS. Afterwards `out/` holds the last test area, so rebuild the map you want.

## Changing the area

Set `AREA` for both scripts to choose the map. `city`, the default, is the City of London relation `51800`. `central` is a rectangle set in [boundary.py](src/boundary.py) that holds every station in TfL fare zone 1 with a 300 m margin. The generator adds a 500 m margin for OSM ways before clipping to the boundary.

`AREA=530000,180000,600` is a square of 600 m around a point, by its easting, northing and size in metres, which is at least 100. The place has to lie in the Greater London extract.

`download.sh` fetches the newest OSM extract. When somebody has edited an element since a correction or a model in `overrides/` was made for it, the build leaves that entry out and prints a warning. A bridge model that no longer fits its deck is left out as well. Set `STRICT=1` to stop the build there instead. `overrides.py --check` always stops.

The LiDAR service returns at most 50 MB per request, so the download fetches 3 km squares and retries timeouts. They stay in `data/raw/lidar-tiles/`, and every area that touches a square uses it. Delete them to fetch them again. A central download also covers the City, so `./scripts/build.sh` can rebuild the City from it. Both areas share `data/build/` and `out/`, so each build replaces the other.

A name such as `3-1` is a piece of the big map, by its column and row. [PIECES.md](PIECES.md) shows the grid. `centre` is central London up to E533618, where the first pieces of the East begin. A piece keeps the tiles of the other pieces in `out/tiles/`, and the last step joins them. It moves points on the line between two pieces by up to 15 cm, and stops the build at any larger difference. The map in `out/terrain.tif` and the GIS files hold the last piece only, with its margin. `download.sh` keeps the OSM extract that is there, because all pieces need the same one.

Central London is about 9.3 by 6.5 km. Its build takes about 7 minutes on 10 cores, writes about 1.3 GB of tiles and draws about 77,000 buildings. The viewer then needs about 3 GB of memory. The boundary must fit within the Greater London extract. Location bookmarks are in British National Grid coordinates and cover the City only.

Eight small areas are for testing. Each builds in under 25 seconds from a central download, and skips overrides outside it.

| `AREA` | What it tests |
| --- | --- |
| `bank` | A dense junction and the streets around it |
| `tower-bridge` | A long road bridge, the river and its banks |
| `pimlico` | Stucco and brick terraces, mews, shops and pubs |
| `westway` | An elevated road beside a railway |
| `viaduct` | Railway viaducts through Borough Market |
| `terrace` | Terraced streets in Kennington |
| `park` | St James's Park, with its lake, paths and trees |
| `embankment` | River walls, stairs and piers at Westminster, and Westminster Bridge |

## Put places into a finished map

```sh
./scripts/patch.sh path/to/map path/to/new-maps clapham-common old-street-junction
```

The first path is a finished map, the folder that holds `tiles/` and `built.json`. It stays as it is. The second gets one folder for each place, each on top of the last. The names are folders in `overrides/places/`, which have to be committed.

For each place, `patch.py` builds the cells around it twice with the code that made the map, once without the place and once with it, and copies only what differs. That takes 3 to 8 minutes. It works for models, for corrections of buildings and areas, and for openings in the ground. It stops where a change reaches a street or a bridge, and those need a build of the piece. [PATCHING.md](PATCHING.md) has all steps to the finished map, the checks, and what goes wrong.

## Coordinates

OSM uses longitude and latitude, and the LiDAR uses British National Grid. The build converts OSM with the Ordnance Survey's OSTN15 grid, which `scripts/grid.sh` downloads once to `data/raw/proj/`. Without the grid, GDAL puts OSM about 1.8 m east of the LiDAR in London. The build stops if the grid is missing or damaged.

Import `grid.py` in any Python tool that converts coordinates, and convert with a GDAL command. The copy of PROJ inside rasterio cannot see the grid.

## Limits of the data

- LiDAR has one height per square metre. It misses thin spires and railings, and cannot see under bridges.
- The City was surveyed from 2017 to 2020, so newer buildings are missing or wrong.
- The LiDAR source covers England only.
- OSM rarely records façades, exact road widths or bridge heights.

## What the map estimates

Use OSM for what exists and where, and LiDAR for ground heights and for building heights that OSM lacks. Missing tags can leave gaps.

- The bare survey guesses the ground under buildings, and the guess can sink a whole yard or street between them. There the ground takes the height of the first return, where that runs on in steps under 12 cm per metre from at least 30 m² on which both surveys agree. Bridges, railways, water and covered ways are left out. A tower that hangs over a yard hides it from both surveys, so its ground stays a guess.
- The display terrain uses 2 m smoothing, and bridge decks keep their estimated heights. It fills local dips while preserving road samples, but not railway cuttings and station halls. Near a road bridge it fills no higher than the nearest street in view of the survey. This can hide real excavations and sunken courtyards. Use `out/terrain.tif` for measurements.
- Roads use `width` where mapped. Elsewhere, consistent pairs of kerbs set both edges along runs of at least 12 samples, roughly one per metre. Gaps fall back to `lanes` at 3.3 m per lane with a 4 m minimum, then road class. One-way class defaults are capped at 4.5 m. Nearby kerbs refine individual edges, and can widen one-way and lane-count widths by up to 4 m on each side. Kerb points mapped at crossings then correct the edges that no kerb line sets, by up to 4 m. Kerbs found in the LiDAR ground do the same, away from those points. A find needs a steady rise of at least 4 cm along 10 m or more, within 4 m of the expected edge. Corrections run straight from one to the next and fade over about 100 m past the last one. More than 100 m from a mapped kerb or a bridge, only the long run of an edge counts, over about 20 m, because parked cars and drives bend it. The survey ended in 2020, so an unmapped change since then is drawn as it was.
- Pavements require sidewalk tags or mapped paths. Where a road side has no sidewalk of its own, pavement fills up to 6 m beyond the edge to a parallel sidewalk line, the edge of a park or other cover, or across a median to the next carriageway. Enclosed pockets under 100 m² between street surfaces are paved. Without a `width`, a mapped sidewalk keeps its own surface out to its road and to buildings within 8 m, and a pedestrian street reaches sidewalks or buildings within 12 m on each side. Neither crosses the edge of a park or other cover. A pedestrian street keeps within 1 m of its usual width over about 50 m, so corners and side streets do not make it bulge. Connected runs of asphalt footway under 50 m are drawn as paving. Kerbs drop at every crossing, except beside a point tagged `kerb=raised`. Corner radii, dropped kerb ramps and marking dimensions are estimates.
- Medians between carriageways combine mapped islands with the gap between the road edges, with notches filled and slivers under about 1 m removed. Slivers of estimated median and slits in the road under 0.5 m wide are removed, but mapped islands keep their shape, and scraps of road under 5 m² that an island cuts off are paved. Cycle tracks keep their surface beside a road, get painted squares where they cross one, and otherwise stop at its edge.
- Steps climb evenly between the heights at the two ends of the way. An end is on the ground, a road deck or a terrace, whichever is nearest to the height that `levels.py` finds for it. Stairs that run on below a deck stay on the ground. `step_count` sets the number of treads, or 2.7 per metre where it is missing. The survey smooths out many short flights, so their risers are often too low.
- Road markings follow the tags. Lines stop at junctions, crossings, stop lines and islands, and stretches under 15 m between those get none. Roads with two or more `lanes` get dashed lane lines unless `lane_markings=no`, with forward traffic on the left. `busway` and `lanes:bus` add red bus lanes with a solid edge line. Signal-controlled crossings get stop lines 1.7 m before them on the approach, parallel to the crossing. Crossings follow `crossing:markings`, and signal-controlled ones without it get studs. One marked by a change of `surface` is paved, whatever its colour. `turn:lanes` adds arrows 2 m before the lane lines end. `parking=no` and `no_parking` or `no_stopping` restrictions add double yellow lines, except on trunk roads, which are red routes. Give-way lines, stop lines and advanced stop lines for cyclists are drawn where OSM maps a point for them, and replace the estimated stop line within 10 m. The box for cyclists is 5 m deep. Stop lines at signals with neither a mapped crossing nor a mapped line are missing. So are box junctions, which OSM does not map.
- Road bridges take their height from the first return of the LiDAR, and their width from a mapped outline or the edges in the survey. Beyond the ends of an outline, the survey decides. Under a flyover or a building, the height runs on from both sides. Lanes beside each other share a deck where they lie at one height, and get their own decks where they lie more than 0.8 m apart, or 0.15 m at a slip road. Walls, thickness and piers are plain guesses. Footbridges, highwalks and upper floors are omitted. Where a foot bridge with a model ends above the bare ground, the first return gives the outline and height of the terrace there. It is drawn as a solid platform.
- The bed of an open railway is ballast, 3 m to each side of each track, and the ground there takes the height of the track. A railway that stands more than 1 m above the ground is on a viaduct, with a wall 0.5 m high on each side, also where OSM has no bridge tag. Its heights come from the first return, without the trains on it. Yards and sidings take the bare survey. Mapped platforms stand 1.05 m above the ballast and keep 1.5 m from the middle of a track. A platform that is mapped as a line is 3 m wide without a `width`. Near a model of a station or a bridge with its own tracks, ours bend to those over the last 30 m. A stretch of less than 60 m between two tunnels stays covered, and so does a track on a lower layer that lies below a building or well below the ground. The Underground and the Docklands Light Railway have no extra rail for the current.
- A street of up to 100 m that is mapped as a tunnel lies on the ground where it crosses an open railway at least 2.5 m below the first return. The railway passes over it on a viaduct. The survey can show the bank there, so the ground runs straight between the two ends. One that leads into another tunnel within 30 m stays a tunnel.
- A street that dips below a viaduct has the height of the bare survey up to 60 m from it, and blends into the display terrain by 150 m. So do the streets that join it. It comes up again before the mouth of a tunnel, which is closed.
- What stands on a construction site is invented from its OSM ID, after the rules in `overrides/docs/SITES.md`. OSM rarely says more than the outline. The real site can look quite different.
- Unclassified ground is paved at pavement height, unless it is far enough from the streets. Such ground is a lawn where it lies 6 m from a road, 1 m from a path and 1.5 m from a building, and is at least 6 m wide in a housing area or 16 m wide elsewhere. Shops, offices, industry, railways, schools, hospitals, car parks, zoos and building sites stay paved. Parks, cemeteries, commons and fields default to grass, and woods to scrub. Water is flat at an estimated level. The Thames does not simulate tides. It stands at 3.11 m everywhere, the middle of the levels in the survey of central London, which was flown near high water. The survey has other levels elsewhere, because it was flown at other tides.
- Every bank of a river is an upright wall along its mapped outline, with a parapet 1.1 m above the ground behind it. The survey blurs that edge, so the ground within 5 m of it takes the level from further back. A wall has no parapet at a pier, at the head of river stairs, under a road deck or where a building stands on the edge. A path or road mapped over the outline stands on solid ground, with the wall around it. Islands under 1,500 m² are the feet of bridges and keep a low flat top, unless a bridge model stands there.
- Beaches appear only where OSM maps one. The survey shows water there, so their height is a guess: up to 0.7 m above the water at the wall, and below it further out. They are drawn as gravel.
- Steps that end in the river go down to the beach or into the water. Slipways without a road class are drawn as very low steps.
- A pier floats where OSM says so or where boats for passengers stop. It lies 1 m above the water, with a slope of up to 1 in 8 from the bank. Other piers stand on posts at the level of the bank. Railings, posts and hulls are guesses.
- Buildings use mapped `building:part` polygons with heights or floor counts. `roof:levels` add storeys above `building:levels`. Parts without either take the height of the building below. Stacked parts share a ground height and use `min_height` or `building:min_level` for clearance. Parts with a negative `height` cover the outline but are not drawn. Uncovered areas use the outline height. An outline with a floor count, no `height` and no parts uses the 90th percentile of the LiDAR surface when that gives 2 to 8 m per floor, counting roof levels. Otherwise, and on construction sites, each floor is 3.4 m. An outline without a height or floor count is skipped when measured outlines inside it cover it. Outlines without a height or floor count use the 90th percentile of the LiDAR surface. Parts with their own height are left out of that measurement. The survey dates from 2017 to 2020, so it can show an earlier building. They fall back to the median of the 7 nearest outlines with heights, or to 6.8 m where there are none, if the outline is on a construction site, if LiDAR reads under 3 m, or if `data/raw/lidar-dsm/dsm.tif` is missing. A building under construction is drawn as part of a construction site, unless it has a model. Buildings tagged `building=demolished`, or with an `end_date` or `demolished:date` before the OSM extract timestamp, are skipped. Using the extract date keeps rebuilds of one download identical.
- In a housing area, grass begins 2 m from the kerb beside small houses that stand alone, in pairs or in short rows. OSM maps neither the path to a door, nor the drives that 40% of the homes get, nor the low walls in front of half of the semi-detached ones, so all three are guesses. A street where nobody has mapped the houses yet has plain grass on both sides.
- Mapped driveways under 40 m are strips of paving without a kerb. Tracks and bridleways are earth paths 3 m wide where OSM gives neither a surface nor a width. Car parks on the ground are asphalt at the height of a pavement.
- A building over or beside an open railway stands on the street above the tracks or on the ground beside them, whichever brings its roof nearest to the survey. Its walls reach down to the lowest ground at its corners.
- Buildings open where a way runs through them at ground level, as wide as the way plus 0.3 m on each side. This covers every road, paths tagged `tunnel=building_passage` or `covered`, and paths under a building with a `layer` above 0. Other paths stay blocked, since the path or the outline can be mapped wrongly. The clear height is `maxheight` where mapped. Otherwise it is 2.6 m for paths, 3.2 m for service roads, 4 m for residential and unclassified roads and 4.5 m for the rest. A low building can reduce it.
- Every building gets one of 26 types, such as a pub or a Victorian terrace, from its tags, size, neighbours and what is mapped inside it. `overrides/docs/FACADES.md` has the rules and `overrides/rules/building_types.json` the looks. The look is a guess unless colours or materials are mapped.
- A wall is a front where it faces a named street within 25 m and no building at least half as tall stands between them. Walls along a neighbour are blank. The rest are backs, with smaller windows. Doors go where OSM has an entrance, or else in the middle of the longest front. A long outline of terraced houses gets a door for each house. Garage doors, shop signs and awnings are guesses.
- The names on the shops come from OSM and can be out of date. On Lamb's Conduit Street, photos of June 2026 show another name on 5 of 28 boards, always because the shop has changed. Of 25 names compared there, all 18 with a `check_date` in OSM were right, and 5 of the 7 without one were wrong. About a third of the names in the map have a check since 2024. The date of the last edit says little. A shop with `level=1` counts as one on the ground floor where no other shop is within 3 m on the same shopfront, because four such shops in that street are on the ground floor.
- Window rows follow `building:levels` where that gives floors of 2.2 to 5.5 m. A part without levels inside an outline with them takes the outline's storey height, its height divided by its levels and roof levels, kept between 3 and 5 m. Other parts use the building class storey height.
- Columns, monuments and towers mapped without `building` are drawn like buildings when they have a `height` or `building:levels`. This covers `man_made=tower`, `chimney`, `obelisk` and `column`, and `historic=monument` and `memorial`.
- Roofs follow `roof:shape` with `roof:height` or `roof:levels`. A pitched roof without either rises as its slope in the LiDAR shows, or 0.7 m for each metre. Dome, pyramidal, hipped, gabled, round and skillion shapes are drawn, and rarer shapes use the closest of these. Domes, pyramids and hips on irregular footprints converge towards the centre. Other roofs are flat. On curtain walls, a `roof:material=glass` roof that rises at least three storeys keeps the facade glazing.
- Roof finishes use `roof:material` and `roof:colour` where mapped. Other finishes depend on building class and roof shape. Parapets and rooftop equipment are illustrative. Placement favours LiDAR samples 0.8 to 4 m above large flat roofs and falls back to seeded positions.
- Street lamps are estimated where OSM has none within 30 m, which is on about 95% of the streets. They stand every 30 m on alternate sides, or on the left of a one-way road, and not on service roads. All other street furniture is mapped, but most of its directions are a guess: it faces the road.
- Trees use mapped positions, and stand every 8 m along a mapped tree row. In parks, woods, cemeteries and other mapped green, each further peak of the survey over 3.5 m tall is a tree too. Each bit of canopy belongs to the nearest trunk, up to 12 m away. Trees that are not mapped as points move up to 2 m to stand beside a road or path, or are left out. One up to 1.5 m inside a road moves to just outside its edge, and one further in is left out. Height and crown width come from that canopy, read 3 to 35 m tall. Other trees use seeded sizes. Façades, canopies and surface wear are illustrative.
