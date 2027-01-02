# The bigger map

Design for a map of 26.5 by 17.5 km, from E517500 N171000 to E544000 N188500. All 20 pieces are built. Numbers marked with * are estimates that the East block has to confirm.

## Three sizes

| Unit | Size | Whole map | Purpose |
| --- | --- | --- | --- |
| Tile | 192 m | 12,880 | Ground at 1 m and 8 m, as today |
| Cell | 4 by 4 tiles, 768 m | 35 by 23 = 805 | Buildings, trees, and the far view |
| Piece | 7 by 6 cells, 5.4 by 4.6 km | 5 by 4 = 20 | One build |

The origin moves once, to E517490 N188501. That is 39 tiles west and 26 tiles north of today, so today's tiles keep their place. Pieces are cut at E522866, E528242, E533618 and E538994, and at N183893, N179285 and N174677. The last row of pieces has 5 cells.

## Files

Each piece writes one folder, `out/tiles/<piece>/`, and a new build replaces that folder. A short last step reads all folders and writes `index.js` and `models.js`. A small area such as the City is one piece in the same format.

| File | Contents | Average | Whole map |
| --- | --- | --- | --- |
| Tile, 1 m | As today, packed better | 360 kB | 4.6 GB* |
| Tile, 8 m | As today, packed better | 48 kB | 0.6 GB* |
| Cell, near | Rows of buildings, with the cell's own tables of styles, facades and doors, and its trees | 80 kB* | 65 MB* |
| Cell, far | Coarse ground, simple blocks and tree crowns | 60 kB* | 50 MB* |
| `map.png` | Static map of the piece, which the viewer build cuts up | | |

- Coordinates and indices are stored as differences, with low and high bytes apart. Engine packed and read back 143 tiles of each level without a loss. The 1 m tiles have 48% of today's size and the 8 m tiles 71%.
- Coordinates count from the corner of the tile or cell, or from the cell's centre for blocks.
- The blocks are one mesh per cell, with a colour and a share of glass at each corner. Joined houses of about the same height and colour become one block. Tall and long buildings come first, so that only those are drawn beyond 5 km.
- The far ground has about 4,000 triangles* per cell, without kerbs and paint. Its edge has a vertex every 32 m, and one wherever the 8 m ground there is more than 0.5 m off the line between two of them. It hangs down by 2 m, which hides the gap to the finer ground beside it.
- `index.js` has a format number, the origin, and for each cell its piece, its tiles, its box and its highest point.

| Distance | What the viewer shows |
| --- | --- |
| Up to 320 m | 1 m ground |
| 320 m to 1.4 km | 8 m ground |
| Up to 1.2 to 1.4 km* | Full buildings, trees and models |
| Beyond that | Far files, kept in memory once loaded |

Engine's budget is 2 GB for page and graphics together, 2.5 GB at the peak, and a complete first view in 5 s, on a map of any size.

## Layout of the files

Format number 2. All text files hold one call with one value. `[...]` below is that value, and `gzip` means that it is gzipped and in base64, as a string.

| File | Call |
| --- | --- |
| `out/tiles/index.js` | `showMap({...})` |
| `out/tiles/models.js` | `document.currentScript.loadLayer([...])` |
| `out/tiles/<piece>/<col>_<row>_1.js` and `_8.js` | `document.currentScript.tile(gzip)`, numbered by tile from the origin to the east and to the south |
| `out/tiles/<piece>/near_<col>_<row>.js` | `document.currentScript.near(gzip)`, numbered by cell |
| `out/tiles/<piece>/names_<col>_<row>.js` | `document.currentScript.names(gzip)`, numbered by cell |
| `out/tiles/<piece>/shops_<col>_<row>.js` | `document.currentScript.shops(gzip)`, numbered by cell |
| `out/tiles/<piece>/street_<col>_<row>.js` | `document.currentScript.street(gzip)`, numbered by cell |
| `out/tiles/<piece>/tracks_<col>_<row>.js` | `document.currentScript.tracks(gzip)`, numbered by cell |
| `out/tiles/<piece>/sites_<col>_<row>.js` | `document.currentScript.sites(gzip)`, numbered by cell |
| `out/tiles/<piece>/pack_<x>_<y>.js` | `document.currentScript.pack(gzip)`, numbered by square of 96 m from the origin to the east and to the south |
| `out/tiles/cranes.js` | `document.currentScript.cranes(rows)`, the tower cranes of the whole map |
| `out/tiles/lines.js` | `document.currentScript.lines(rows)`, the tracks below ground that trains run on |
| `out/tiles/surface.js` | `document.currentScript.surface([...])`, the [trains in the open](#surfacejs) |
| `out/tiles/<piece>/far_<col>_<row>.js` | `document.currentScript.far(gzip)`, numbered by cell |
| `out/tiles/<piece>/model_<name>.js` and `model_<name>_far.js` | `document.currentScript.model(gzip)`, as today |
| `out/tiles/<piece>/map.png` | Two pixels per metre, from the north-west corner of the first cell of the piece |
| `out/tiles/<piece>/piece.json` | What the last step needs from the piece. The page does not read it. |

A piece is named by its column and row, such as `3-1`. A small area such as the City has the name of the area. `x` runs east and `z` south. Cells and tiles always have their full size, also at the edge of a small area.

### index.js

```js
{ format: 2, name: "London", origin: [517490, 188501], size: [columns, rows], kinds: [...], pieces: ["3-1", ...],
  cells: [[col, row, piece, tiles, west, north, east, south, low, high], ...] }
```

- Every cell in the list has a near and a far file, also when it has no buildings or trees.
- `lines: true` says that the map has a `lines.js`. Without it, the page does not ask for the file.
- `packs` lists the [packs](#packs) as `[x, y, piece, level]`. `level` is the height above sea level from which the points of the pack count. Without it, the page asks for none.
- `surface: true` says the same of `surface.js`. An older page does not know it, and shows no trains in the open.
- `size` counts cells from the origin to the last one in use. `piece` is an index into `pieces`.
- `tiles` is a number with one bit for each of the 16 tiles that exist, row by row from the north-west. Bit 0 is the first.
- `west` to `south` are metres from the corner of the cell to the box round everything in it, with buildings that hang over its edge. `low` and `high` are heights above sea level.

### Tiles

The header and the numbers are as today, and only their order in the file changes. Each number is the difference from the one before it, starting at 0, wrapped to 16 bits for coordinates, and zigzagged.

1. The header: the count of vertices and the counts of indices, as Uint32
2. All `x`, then all `z`, then all heights, in centimetres. Of each, first all low bytes and then all high bytes
3. The indices, lowest bytes first, in three bytes each, or four from 65,536 vertices on
4. In a 1 m tile only: the street guide of the tile, 192 by 192 pixels of 1 m, row by row from the north, first all red bytes, then all green and all blue. It has the values of today's `street-guide.png`, and is left out where they are all 0

### Near file of a cell

Gzipped JSON:

```js
[styles, rows, plant, facades, doors, stacks, trees]
```

The first six are those of today's `buildings.js`, without its empty sixth value, and `trees` is today's `trees.js`. Every `x` and `z` counts from the north-west corner of the cell. Indices into `styles`, `facades` and `rows` count within the cell.

A facade can have `fronts` as its value with the index 9, for a house with measured windows: three numbers for each front, `[first, step, count]`. `first` is the middle of the first window in metres from the left end of the front, as seen from the street. `step` is the distance to the next one, and `count` says how many there are. Three zeros leave a front as it is without them. The fronts come in the order of the walls with an `f` in `sides`, and the first is the one that begins at the first corner of its ring. Walls that bend by less than about 14 degrees are one front. All floors share the three numbers. The page leaves out a window of the ground floor where a door of `doors` would overlap it. An older page ignores the value and spaces the windows by itself.

### Packs

The houses that are modelled by hand, all those of a square of 96 m in one file. `packs.py` writes them from `houses.json` of each folder in `overrides/places/`. It also gives the rows of these houses, and of the plain ones without a model, their real height, colours, floors and windows. Only the packs, `index.js` and the near files of the cells with such houses change. Bytes in this order:

1. One Uint32: the bytes of the header
2. The header, as JSON: `{ materials: [[red, green, blue, roughness, metalness, kind, scan], ...], houses: [[key, name, rows, barriers, solid, clear], ...] }`. The colours are linear, from 0 to 65535, and the rest from 0 to 255. `kind` is 255 for glass and 60 for a lamp, and `scan` is the number of the scan: 0 none, 1 brick, 2 stone, 4 plaster, and 5 a roof. The page draws felt on a level roof and slates on a pitched one. An older page draws plaster there. In older packs roofs have 0, and the page draws them plain. `rows` and `barriers` are those of `models.js`. `solid` and `clear` are lists of `[material, corners]`.
3. A mesh as in a tile, with two counts of indices: all that is solid, house by house, and then the clear glass in the same order. Its points count from the middle of the square and from `level`, in steps of 4 mm.
4. The normals: all `x`, then all heights, then all `z`, in one signed byte each, where 127 is 1

A house belongs to the square of a point inside it, within the cell of its building. Its rows can lie in another cell. A house under a model of its own stays out.

### Names of a cell

Gzipped JSON, for the page to show where somebody is:

```js
[names, ways]
// each way
[name, kind, half, level, points]
```

| Part | Contents |
| --- | --- |
| `names` | Each name once. A road without a name has its number, such as `M4`. |
| `name` | The number of the name in `names` |
| `kind` | 0 road, 1 path or street for walking, 2 square, 3 park |
| `half` | Half the width in metres, or 0 for a square or a park |
| `level` | The layer in OSM: 0 on the ground, more on a bridge, less in a tunnel. The map draws no tunnels. |
| `points` | Whole metres, `x` east and `z` south. The first point counts from the north-west corner of the cell, and each next one from the point before. They are the centreline of a road or path, and the outline of a square or park. |

Lines are simplified to about 1 m and outlines to about 3 m. A file holds what lies in its cell and up to 20 m beyond the edge. `names.py` writes the files at the end of a build. It can also add them to finished tiles, from the whole extract: `uv run --locked generator/src/names.py data/raw/london.osm.pbf --all`. The whole map has 2.3 MB of names, and the largest file has 12 kB.

### Street furniture of a cell

Gzipped JSON, with one flat list of whole numbers for each kind that the cell has:

```js
{ bench: [x, y, z, turn, x, y, z, turn, ...], ... }
```

| Number | Meaning |
| --- | --- |
| `x`, `y` | Decimetres from the north-west corner of the cell, east and south. A thing that moved off a road can lie up to a few metres outside the cell. |
| `z` | The height of the surface under it, in centimetres above sea level, on the ground or on a deck |
| `turn` | Where its front looks, in degrees clockwise from north. The front of a model looks along its +Z. |

| Kind | Contents |
| --- | --- |
| `lamp`, `lamp_old` | Mapped street lamps. An old one burns gas or is tagged as historic. |
| `lamp_guess` | Estimated lamps, on streets where nobody has mapped them |
| `signal` | The pole of a traffic signal, at the kerb on the left of the traffic that it stops, and looking at it |
| `beacon` | Two at each zebra crossing |
| `bus_stop`, `bus_shelter` | A pole with a flag, or a shelter with its own pole where OSM says that there is one and it fits |
| `phone_red`, `phone` | The red phone boxes K1 to K8, and all others with a booth. Screens such as InLink are left out. |
| `post_box`, `bench`, `bollard`, `bin` | One each. A mapped line of bollards or benches becomes a row. |
| `cycle_stand` | One hoop for each two places, side by side along the kerb. `turn` runs along the kerb, and the hoop lies across it. |
| `tube_entrance` | A stair down to a station, outside buildings and on level ground. OSM does not say which way it runs, so it runs along the road. |

A lamp, a pole, a box, a shelter and a bench look at the road. A bench away from a road looks at the path. `furniture.py` reads the places from OSM and from `furniture.geojson` in `overrides/places/`, and the heights from the finished tiles. It moves what stands in a road, a wall or water by up to 4 m, or leaves it out. A bridge model brings its own lamps, so its deck gets none.

A build writes the files of its own piece. For a map of many pieces, write them all at the end from the whole extract, so that the estimated lamps run on from piece to piece: `uv run --locked generator/src/furniture.py data/raw/london.osm.pbf --all`.

A reviewed entry in `overrides/places/<area>/furniture.geojson` adds one thing. No estimated lamp stands within 30 m of a real one, so real lamps take the place of the estimated ones along their streets. An estimated lamp also keeps 3.5 m from a tree where it can.

```json
{ "type": "Feature", "id": "local:lamp-example-street-1",
  "properties": { "action": "add", "reviewed": false, "kind": "lamp", "source": "...", "licence": "...",
                  "osm": false, "reason": "..." },
  "geometry": { "type": "Point", "coordinates": [530000, 180000] } }
```

`osm` says whether the licence of the source lets the position go into OpenStreetMap. The collection has the same `crs` as the other files in `overrides/`.

### Tracks of a cell

Gzipped JSON, for the page to draw rails and sleepers, and for trains later. The ballast and the platforms are kinds of surface in the tiles.

```js
[texts, tracks]
// each track
[line, operator, kind, use, way, level, speed, drawn, points]
```

| Part | Contents |
| --- | --- |
| `line`, `operator` | The number of the text in `texts`, or -1 |
| `kind` | 0 railway, 1 light rail, 2 Underground, 3 narrow gauge |
| `use` | 0 running track, 1 siding, 2 crossover |
| `way` | 1 if trains run in the order of the points, -1 against it, 0 for both ways or not known. Without a tag, the track on the left of a pair counts. |
| `level` | The layer in OSM: 0 on the ground, more on a bridge |
| `speed` | The limit in miles per hour, or 0 |
| `drawn` | 0 in a model of a station or a bridge that has its own rails, 1 for rails and sleepers, 2 for rails alone where a road crosses |
| `points` | `x`, `y` and height in centimetres. The first point counts from the north-west corner of the cell and from sea level, and each next one from the point before. |

- The top of a rail is 0.15 m above the points. In a road the points lie 0.15 m below it, and elsewhere on the ballast. A track slopes down to a road over 5 m.
- A track ends at each switch, at the edge of a cell, of a road and of a model with its own tracks. The next one starts at the same point and height.
- `tracks.py` writes the files at the end of a build. For a map of many pieces, write them all at the end, like the names.

### Construction sites of a cell

Gzipped JSON, a list of the sites with their middle in the cell. All lengths are metres from the north-west corner of the cell, with heights above sea level, and all angles are radians.

```js
[hoardings, gate, buildings, props]
```

| Part | Contents |
| --- | --- |
| `hoardings` | Lines as `[x, y, z, x, y, z, ...]`, with `y` up |
| `gate` | `[x, y, z, angle]`, or 0 |
| `buildings` | `[ring, core, base, stage, from, built, seed]`. `ring` and `core` are outlines as `[x, z, ...]`. The lowest `from` floors have walls and `built` floors have a slab, each 3.5 m high. At stage 1, `ring` is the edge of a pit, whose floor is 4 m below `base`. |
| `props` | `[kind, x, y, z, angle, seed]`. 0 cabins, 1 digger, 2 lorry, 3 materials, 4 heap. |

The floors with walls are ordinary buildings in the near and far files. The bare floors above them are a block of concrete in the far file only, so the page draws them from here when they are near. `overrides/docs/SITES.md` has the rules and the sizes of all parts.

### cranes.js

One row for each tower crane, `[x, y, z, height, jib, angle, colour]`, with the same coordinates as `models.js`. `height` is 3.5 m and a number of sections of 3 m, and `jib` is 2.6 m and a number of sections of 4 m. `colour` is 0 to 3.

### lines.js

One row for each track, in the direction of travel. A line can have more than two, with its branches and loops:

```js
[line, direction, [x, y, z, ...], [[from, to], ...], [[station, stop, doors], ...]]
```

- The points are the top of the rails, with the same coordinates as `models.js`. Straight lines between them stay within 3 cm of the course.
- `from`, `to` and `stop` are metres along these lines. The page builds the tunnel everywhere but between `from` and `to`, where the model of a station has its own. The middle of a train stands at `stop`.
- At a mouth the track is straight for 3 m on both sides. It runs on for about 170 m beyond the first and the last station, but only for 3 m where the track of OSM ends in the station.
- Outside the stations, two tracks at the same depth are at least 4.5 m apart, and about 4.6 m where one passes over the other. Beside a station it can be 4.4 m.
- A curve between two stations has a radius of 90 m or more where the stations allow it. The tightest are about 60 m.
- Where a line divides, each branch has a row of its own from end to end. A loop at the end of a branch is in the file only where no train goes further.
- `doors` is 1 for the right side, -1 for the left and 0 for both.

`lines.py` writes the file at the end of a build, from `models/tracks.json` of each station on the map and from the course in OSM. The DLR and the lines just below the street are not in it, because their trains and tunnels are different. For a map of many pieces, write it once at the end.

### surface.js

All trains in the open, for the whole map in one file. Each stretch of track is in it once, and the services say over which ones they run:

```js
[stocks, names, stretches, tunnels, services]
// each stock
[name, long, fast]
// each stretch
[x, y, z, ...]
// each tunnel
[stretch, from, to, left, right, box, mouth, mouth]
// each service
[line, stock, every, [way, way]]
// each way
[to, offset, begin, finish, wait, refs, [name, at, doors, stand, ...]]
```

- `name`, `line` and `to` are numbers of texts in `names`. `stock` is the number of a stock. `long` is the length of a train in metres, and `fast` its speed in metres a second. The page leaves out a service whose stock it does not know, so a new map can have trains that an older page has not.
- The points of a stretch are the top of the rails in centimetres, in the coordinates of `models.js`. The first point counts from the origin, and each next one from the point before. Straight lines between them stay within 3 cm of the course.
- A service is a round trip of two ways. Where a way leaves the map, its train runs on until it is out of sight, and the next way comes back from there, maybe on another track. The page draws nothing beyond the edge. A train that nobody can ride can also change its track deep in a tunnel. `refs` are the stretches of a way in order, from 1. A minus says that the train runs over it against its points.
- All other lengths are metres from the start of the way. `begin` and `finish` are where the middle of a train starts and ends. Where that is a stop, the train stands there with open doors until it goes back. Else it is in a siding, or in a tunnel whose station nobody has built yet.
- A train leaves every `every` seconds, `offset` seconds after a full round of the clock: number `n` begins its way at `offset + n * every` seconds since 1970. It waits for `wait` seconds where it begins. At each stop its doors are open for `stand` seconds. `doors` is 1 for the right side, -1 for the left and 0 for both. `legOf` in `timetable.js` has the rest, and `course` in `surface.py` counts the same times.
- A tunnel has walls from `from` to `to` metres along its stretch. `left` and `right` are the metres from the track to the wall, or 0 where the next track lies in the same tunnel. `box` is 1 for a short tunnel below a road. Each `mouth` is 1 where that end comes into the open.
- In a room, the page sends the number of a way as one byte, after 128. So people can ride on the first 128 ways of the file only. Put the services that they can ride first. They pass a station below ground that has no model, and the others stop there in the dark.

`surface.py` writes the file from the routes in OSM and `overrides/rules/trains.json`, which names the routes, their stock and how often they run. Each stock there has its length, its speed and the seconds that it stands at a stop, and `ride` where people can get in. `between` takes a part of a route, and `swap` lets the train come in at the other platform of a station. It chooses the offsets and the waits so that no two trains are on the same 20 m of track. Trains keep 8 seconds between them. Where a service finds no free time it is left out, with a message.

The DLR has 65 kB, or 28 kB packed. With the Overground, the Elizabeth line and c2c it is 267 kB, or 110 kB packed. All 530 whole routes in OSM, over 1,629 km of track on the map, have 1.1 MB, or 0.42 MB packed. `surface.py --all` measures that. So the file needs no cells.

### Shops

The names on the fronts, in `shops_<col>_<row>.js`. The page loads them only where `index.js` has `"shops": true`. Then every cell has a file, also one without names. It is gzipped JSON, like the names of a cell, with one row for each name:

```js
[x0, y0, x1, y1, bottom, height, board, letters, name, id]
```

| Value | Contents |
| --- | --- |
| `x0`, `y0`, `x1`, `y1` | The left and the right end of the board, as somebody in the street sees it. Whole centimetres from the north-west corner of the cell, to the east and to the south. The line lies on the front of the board, which is 12 cm in front of the wall. Several shops under one long board each have their stretch of it. |
| `bottom`, `height` | The lower edge above the datum, and the height of the board, in centimetres |
| `board` | -1 where `near` or a model has the board already. Else the colour of a board that the page draws behind the line. |
| `letters` | The colour of the letters |
| `name` | The name in one line, in Latin letters. Capitals take 0.53 of the height of the board, and less where the name is long. |
| `id` | The element in OSM, such as `n123` or `w456`, so that a wrong name can be found |

The place is a place in the world and not a building, so a name can also stand on the board of a model. `shops.py` leaves a name out where no ground floor front fits it: on another floor, where the address has a street or a house number that the building does not have, at a corner without an address, deep in a building, and on a model. It takes the part in Latin letters or the English name. It leaves out what stands in brackets, what follows a dash, and "Ltd", and a name that needs capitals under 14 cm. It reads the finished tiles, so it can add the files at any time. Write them again after a patch that changes buildings. New names come only with another OSM extract.

### search.js

The names that somebody can search for, once for the whole map. The page loads the file when somebody opens the search, and only where `index.js` has `"search": true`. It is gzipped JSON, like the names of a cell:

```js
[districts, names, kinds, inside, x, z, sizes, turns, decks]
```

The first list has the name of each district once, and the empty name for an area, which lies in none. The others have one value for each entry, sorted by name.

| List | Contents |
| --- | --- |
| `names` | The name as in OSM. A road without a name has its number. |
| `kinds` | 0 road, 1 path or street for walking, 2 square, 3 park, 4 station, 5 sight or known building, 6 pub, 7 area such as Soho |
| `inside` | The number of the district |
| `x`, `z` | Whole metres, with the same coordinates as `models.js`. The point of a street lies on the street, near its middle. |
| `sizes` | Metres: the length of a street, half the outline of a square or park, 300 for a station, 150 for a sight, 15 for a pub, 1000 to 3000 for an area and 200 for a housing estate |
| `turns` | The bearing of a street at its point, 0 to 179 degrees clockwise from north, and 0 for the rest |
| `decks` | 1 where all of a street lies on a bridge |

- Pieces of one name less than 250 m apart are one street. A piece under 50 m is left out near a piece of the same name over 200 m.
- A district is the nearest mapped point of a suburb, quarter, neighbourhood, town or village, by most of the points of a long street. OSM has outlines only for estates.
- A sight has a Wikidata number, or is a named building with a model.
- Of a station, a park and a sight with the same name in one place, only the first stays.

`search.py` writes the file at the end of a build. For finished tiles take the whole extract: `uv run --locked generator/src/search.py data/raw/london.osm.pbf --all`. It needs about a minute.

### Far file of a cell

Bytes in this order:

1. Five Uint32: the bytes of the ground part, the block vertices, the block indices, the block indices of the large buildings, and the trees
2. The ground part: a tile as above with the same kinds, but with `x` and `z` from the centre of the cell, and all three in steps of 2 cm. It has no kerbs, and paint counts as road. Bridges and river walls are in it.
3. The block vertices, packed like those of the ground part. Then all red bytes, all green, all blue, and all shares of glass. The colours are sRGB
4. The block indices, packed like those of a tile. Buildings over 12 m high or 40 m long come first.
5. The trees, tallest first: all `x` and then all `z` as Uint16 in decimetres from the north-west corner, all ground heights as Int16 in decimetres, all heights in steps of 20 cm, all radii in steps of 10 cm, and all seeds, in one byte each. Numbers of two bytes have all low bytes first and then all high bytes. They are not differences. The seed byte is the seed modulo 256.

A wall has the paint of its style, and a share of glass from its windows. Only a glass front, where entry 20 of the style is set, has the glass colour and a share of 255. A roof has the colour of its covering, times 0.79 for gravel and 0.66 for bitumen. A tree without a measured size is `5.5 + 8 * abs(sin(0.017 * seed))` high, with a radius of `height * (0.23 + 0.11 * abs(cos(seed))) * 1.16`.

A building that a model with a far version replaces is not in the far file.

### models.js

One row for each place where a model stands, so that 14 cranes are 14 rows with one file:

```js
[name, file, x, y, z, turn, radius, kind, far, rows, barriers]
```

| Value | Meaning |
| --- | --- |
| `name` | Names this place |
| `file` | Path from `out/tiles/` without `.js`, such as `3-1/model_cranes` |
| `x`, `y`, `z` | Position from the origin of the map. `y` is the height above sea level, and 0 for a bridge. |
| `turn` | Degrees clockwise, seen from above |
| `radius` | As today |
| `kind` | 0 for a model on or in place of a building, 1 for a bridge, 2 for one that stands on its own |
| `far` | 1 if there is a file with `_far` at the end of its name. 2 if that model goes below ground, as `asset.extras.underground` in the file says. The page loads those only near by. |
| `rows` | The rows that it replaces, as `{"col_row": [row, ...]}` by cell |
| `barriers` | As today, from the origin of the map |

## Pieces that join

1. A piece reads only OSM, the survey and `overrides/`, and never the output of another piece. The last step always copies in the same direction. So the order of the builds does not matter.
2. It builds one cell more on every side, 768 m, and writes only its own tiles. `centre`, which is central London up to the cut at E533618, has this margin only around the line that it shares with the East. A model or an override that reaches further than that stops the build.
3. A building belongs to the cell that holds a fixed point inside its outline, also where it crosses the line. Its neighbours in the margin still decide its type and its free walls. A model belongs to the piece of its building, or of the point where it stands. Every piece that it touches leaves out the building that it replaces, and shapes the ground under it in the same way. The O2 crosses the cut at E538994.
4. Five things depended on the whole area and changed:
   - The level of the Thames was the median over the map. It is a fixed level in the code, 3.11 m as in central. The survey was flown at other tides elsewhere, and shows 1.5 to 1.7 m at Kew and 2.6 to 3.1 m at Woolwich, with steps between flights. At both places 3.11 m stays below the banks, which are at about 5 m.
   - The width of a street was worked out along its whole length. Now a measured width has no influence beyond 768 m, and every street is read in one fixed direction. The edges of decks under a bridge model stay exact.
   - The same numbers have to give the same tile in every piece. So a tile counts from its own corner, and not from that of the piece.
   - Shapes at equal distances were taken in the order that a search tree gave them, which changes with the area. Now they have a fixed order.
   - Heights of railways are solved as one network. Beyond the margin their influence fades to nothing that I expect to see, and the test below shows whether that is true.
5. The OSM extract of Greater London covers the whole rectangle and its margin. The survey is stored in 3 km squares and downloaded once. Two pieces share a square. The whole map needs about 4 GB.

## Tests

1. Done: small builds against central and against each other, to see how far from a cut edge results still differ. With 576 m the heights were the same, and outlines differed by at most 6 cm. The margin is 768 m, because a measured width has an influence that far along its street.
2. Build two pieces that meet inside central, and compare every tile with today's. Heights have to be the same within 1 cm and outlines within 5 cm. All bridge models have to pass the fit check. Today's outer edge, about 768 m wide, does change, because the city goes on there.
3. The last step compares both sides of every line between two pieces. Both sides need the same vertices. Where they differ by up to 15 cm, it moves the vertices of the piece to the east or south onto those of its neighbour, and adds one where only one side has it, because even a gap of 1 cm shows at street level. It stops at any larger difference, and where the pieces do not agree which of them holds a building that crosses the line.
4. Build the same cell in two pieces with different borders. The edges of its tiles have to be the same. Inside, a few vertices can differ by centimetres.
5. Repeat tests 2 to 4 with a cut through a model inside central, and with Tower Bridge, which lies near the west edge of the East block.
6. Drive and walk across the line on a street, a flyover and a river wall, and fly over it.

## Order of work

1. Generator measures the margin. Done.
2. Both write the new files for a map of one piece, the City. Engine measures memory and speed.
3. Generator builds in pieces, with tests 2 to 4 on central. Done.
4. Done: East block, which takes four pieces, 99 km². The estimates are set there. It includes City Airport, with a flat runway at E542746 N180479 and its taxiways, aprons and markings from OSM, on which a plane can land.
5. The other pieces, in the order of [LONDON.md](LONDON.md).

## Open

- Peak memory and time of a build. Central took about 14 GB of the whole Mac at its worst, for half a minute. A piece with its margin has 42 km², against 61 km² for central, so I expect about 70% of that.
- At Woolwich, a quarter of the land between 30 and 100 m from the river lies below 3.11 m. Water is drawn only where the river is mapped, so it stays dry, but the walls and slopes there need a look in the East block.
