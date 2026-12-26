# Outer London

What all pieces of the map share outside central London. [PIECES.md](PIECES.md) explains the grid and the format.

All 20 pieces have to come from the same code. A change to streets, lawns or water can move their edges on the line between two pieces, and the last step then stops.

## Known gaps: streets without houses

OSM has streets where nobody has mapped the houses yet. Houses come only from OSM, so these streets stay without houses until OSM has them. The table has the share of residential streets with no mapped building within 25 m, on 26 December 2026. Over the whole map it is 477 of 3,975 km.

| Row | Column 0 | Column 1 | Column 2 | Column 3 | Column 4 |
| --- | --- | --- | --- | --- | --- |
| 0 | 60% | 9% | 0% | 0% | 15% |
| 1 | 31% | 1% | 1% | 1% | 0% |
| 2 | 12% | 1% | 1% | 3% | 8% |
| 3 | 20% | 13% | 12% | 34% | 42% |

## Rules that all pieces share

- Semi-detached houses have the type `semi`. [FACADES.md](../overrides/docs/FACADES.md) has the rule and the looks. A pair or a short row is drawn as one building with one roof. In the outer pieces, 11 to 26% of the mapped homes are in pairs and 7 to 19% in rows of 3 or 4.
- There are no hand-made models of landmarks in the new pieces for now. Such buildings are generated like the others.
- Front gardens. In a housing area with small houses that stand alone, in pairs or in short rows, grass begins 2 m from the kerb. A paved path leads to each door. 40% of the homes have a drive 2.7 m wide instead. OSM maps neither, so both are guesses.
- About half of the semi-detached homes have a wall 0.7 m high between the pavement and the garden, of the same material as the foot of the house. It is a row of its own in the near file, like a bay window, and the far file leaves it out. Hedges need a new kind in the tiles, so there are none.
- Driveways that OSM maps are 3 m wide and paved where they are under 40 m long, without a kerb or markings.
- The edge of a street without a mapped kerb runs evenly, because the kerbs found in the survey jump from house to house.
- A street without mapped houses has plain grass from the back of its pavement on both sides. It gets no yards, fences or driveways that are not mapped.
- The Thames keeps its level of 3.11 m in the whole map. Between Richmond and Wandsworth, the bank 5 to 12 m from its edge is typically at 4.6 to 5.3 m, and at most 5% of it is lower than 3.6 m. The survey shows the water there at 0.8 to 1.7 m, at a low tide. Richmond Lock and Teddington Lock lie outside the map.
- Woods and big parks keep their real number of trees. The survey shows at most 2,057 in one cell, in Wimbledon Common, E522482 N171989. That is less than the 2,598 of today's fullest cell.

Try a change to these rules on small areas in Kew, Richmond Park, Hampstead Heath and Crystal Palace, and on one street of semi-detached houses.
