# The bigger map

Design for a map of 26.5 by 17.5 km, from E517500 N171000 to E544000 N188500. No code exists yet. Numbers marked with * are estimates that the East block has to confirm.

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

## Pieces that join

1. A piece reads only OSM, the survey and `overrides/`, and never the output of another piece. The last step always copies in the same direction. So the order of the builds does not matter.
2. It builds 500 m* more on every side and writes only its own tiles. A bridge that touches this area comes in whole, with its ramps.
3. A building belongs to the cell that holds a fixed point inside its outline, also where it crosses the line. Its neighbours in the margin still decide its type and its free walls.
4. Three things depend on the whole area today and have to change:
   - The level of the Thames is the median over the map. It becomes a fixed level in the code, 3.11 m as today in central. The survey was flown at other tides elsewhere, and shows 1.5 to 1.7 m at Kew and 2.6 to 3.1 m at Woolwich, with steps between flights. At both places 3.11 m stays below the banks, which are at about 5 m.
   - Outlines of roads are simplified as one long line, so a cut far away can move a corner by up to 5 cm. They are simplified cell by cell, so that both pieces get the same corners. Central can change by up to 5 cm because of this, but not at the edges of a deck under a bridge model. Those stay as they are.
   - Heights of railways are solved as one network. Beyond the margin their influence fades to nothing that I expect to see, and the test below shows whether that is true.
5. The OSM extract of Greater London covers the whole rectangle and its margin. The survey is stored in 3 km squares and downloaded once. Two pieces share a square. The whole map needs about 4 GB.

## Tests

1. Compare small builds with central of the same commit, to see how far from a cut edge results still differ. This sets the 500 m, before any other work.
2. Build two pieces that meet inside central, and compare every tile with today's. Heights have to be the same within 1 cm and outlines within 5 cm. All bridge models have to pass the fit check. Today's outer edge, about 500 m wide, does change, because the city goes on there.
3. The last step compares both sides of every line between two pieces. Both sides need the same vertices. Where a height differs by 1 cm from rounding, it copies the height of the piece to the west or north, because even that gap shows at street level. It stops at any other difference, and if a building or override is missing or appears twice.
4. Build the same cell in two pieces with different borders. The files have to be the same.
5. Drive and walk across the line on a street, a flyover and a river wall, and fly over it.

## Order of work

1. Generator measures the margin.
2. Both write the new files for a map of one piece, the City. Engine measures memory and speed.
3. Generator builds in pieces, with tests 2 to 4 on central.
4. East block, which takes four pieces, 99 km². The estimates are set there.
5. The other pieces.

## Open

- Peak memory and time of a build. Central took about 14 GB of the whole Mac at its worst, for half a minute. A piece with its margin has 36 km², against 61 km² for central, so I expect about 60% of that.
- At Woolwich, a quarter of the land between 30 and 100 m from the river lies below 3.11 m. Water is drawn only where the river is mapped, so it stays dry, but the walls and slopes there need a look in the East block.
