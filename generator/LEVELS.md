# Levels plan

**The user agreed this plan on 2026-12-23.** Counts are for the central London rectangle.

## Goal

Draw everything that stands above or below the ground at its real height: road bridges, flyovers, footbridges, highwalks, railway viaducts and underpasses. One system replaces today's bridge code. You can drive over, under and along them.

## Where we are

| | Ways | Length | Raised today |
| --- | --- | --- | --- |
| Road bridges and flyovers | 182 | 14 km | 103 of 181 ways in the December audit |
| Footbridges and highwalks | 812 | 29 km | 96 of 811 |
| Railway bridges and viaducts | 874 | 97 km | None. No railway is drawn. |
| Upper-level paths without a bridge tag | 207 | 6 km | None |
| Road tunnels and underpasses | 93 | 3.8 km | None |

Today's code handles one straight span at a time and guesses a flat deck from the land at each end. It draws London Bridge at 12.6 m. The survey shows it at 14.4 m.

The road tunnels leave out another 8.6 km of tagged service ways, which look mostly like car parks and loading bays.

Railways matter most for the streets below. A railway passes over a ground-level road in about 140 places, and none of those bridges is there now.

## The main idea

We have two LiDAR surveys. One is bare ground, with bridges removed. The other is the first thing the laser hit, so it shows the top of every deck. The difference between them is the height of the deck.

I checked this along the mapped bridges. The typical deck stands 6.5 m above the bare ground for roads, 5.6 m for paths and 7.2 m for railways. Road and rail decks are smooth in the survey, moving about 5 cm or less every 2 m. Paths are rougher, at 20 cm.

The survey cannot see some decks:

- 102 bridge ways run under a higher bridge.
- 31% of rail bridge length and 13% of path bridge length is inside a building outline, such as a station roof.
- About one in nine road and path bridges reads less than 1.5 m above the ground. Some, such as Warwick Avenue Road Bridge, read zero, because the bare ground survey kept the bridge. There the street is right already, and the water or road below is what is missing.
- Anything built since December 2020.

## How it works

1. **Join the ways into a network.** Ways that share a point must meet at the same height. That covers ramps, steps, lifts and the ends of every bridge.
2. **Find heights for the whole network at once.** Each point on a deck is pulled towards the survey. Ground ways stay on the ground. Slopes stay within a limit for roads, paths and rails. Where the survey is blind, heights carry on smoothly from both sides, with a minimum clearance over whatever is below.
3. **Lay out each level like the ground.** The same code that shapes roads, pavements, markings and crossings runs once per level, so a flyover gets lanes, kerbs and islands.
4. **Build the structure.** Each deck gets a thickness, an underside, side walls and plain supports, and no more detail than that. Supports keep off the roads and tracks below.
5. **Fit the ground to it.** Ground rises to meet a deck at each end, and never pokes through one.

The outlines that OSM maps for whole bridges (`man_made=bridge`, 223 of them) set the deck width where they exist.

## Stages

Each stage merges on its own and leaves the map working.

| Stage | Adds | How we check it |
| --- | --- | --- |
| 1. Heights (done) | The network and its heights, with a report. Nothing is drawn differently. | Hide part of the survey and see how well the heights are predicted. List slopes and clearances that cannot be real. |
| 2. Roads (done) | Road bridges and flyovers. The old bridge code goes. | `tower-bridge` and `westway` areas, then drive over and under them |
| 3. Railways | Viaducts, bridges, tracks and platforms | `viaduct` area, and driving under it |
| 4. Paths | Footbridges, highwalks, and the steps and ramps between levels | The Barbican and the Millennium Bridge |
| 5. Underpasses | Road tunnels and sunken roads, with openings in the ground | Upper Thames Street and the Piccadilly underpass |

`check.py` gets new tests: gaps between a deck and the ground, impossible slopes, too little headroom over a road, and ground showing through a deck. `audit.py` already counts bridges that are not raised.

## What changes in the tiles

Decks are now one list in `index.js`, loaded all at once. Five City bridges already make most of that file's 3.3 MB, so 140 km of bridges needs another way.

Decks go in the ordinary map tiles, with the same surface kinds as the ground, plus new kinds for the bridge structure, rails and track bed. Engine agreed, on these terms:

- Each tile has a second set of counts per kind for decks, after the ground's counts and in the same order of kinds.
- Bridge structure comes last, just before `kerb`. `kerb` stays last.
- In the street guide image, the top deck wins where two roads cross.

Engine reads walls from the upright faces of the structure, so side walls and piers are solid without an extra list.

## What the user decided

1. The order is roads, railways, paths, then underpasses.
2. Ordinary bridges stay plain: deck, side walls and simple piers, with no bridge types. The effort goes into correct deck heights, widths and surfaces to drive on. Modeller replaces the look of any bridge that matters with a hand-made model, and the generated deck stays as the surface the car drives on.
3. Road tunnels and underpasses are included, last.
4. Upper floors inside stations and shopping centres are left out.
5. Railways get rails, sleepers, ballast and platforms, without wires, signals or trains.

## Stage 1 result

`levels.py` works out a height every 2 m along 2,550 raised ways on central. Run it after a build for the report, or with `--test` for the accuracy.

| | Roads | Paths | Railways |
| --- | --- | --- | --- |
| Raised length | 17.3 km | 41.5 km | 110.5 km |
| In view of the survey | 88% | 65% | 61% |
| Median miss where in view | 0.01 m | 0.05 m | 0.01 m |
| Median miss across a hidden 20 m | 0.02 m | 0.08 m | 0.02 m |
| Median miss across a hidden 60 m | 0.05 m | 0.27 m | 0.03 m |
| Median miss across a hidden 200 m | 0.37 m | 1.23 m | 0.16 m |
| Over 1 m wrong across a hidden 60 m | 8% | 27% | 1% |
| Too steep for more than 6 m | 14 of 237 ways | 87 of 1,311 | 22 of 1,002 |
| Less than 4.5 m above a road or railway | 5 | 74 | 2 |

The hidden rows cover up parts of the survey and compare the guess with what was there. These places were in view, so real blind spots, such as stations, can be worse.

- Roads and railways are good enough to build on. The bad ones are few and can be looked at one by one.
- Paths need more work before stage 4. 452 have no survey from end to end, mostly highwalks inside buildings and footbridges in stations. Nothing yet keeps such a path clear of the road or railway below it, so a few sit under what they cross.
- 16 km of railway stands on a viaduct with no bridge tag. Stage 3 has to raise it too.
- Trains stood on the tracks during the survey. A track that reads 2.5 m above the tracks beside it is taken as a train. The noisy survey near Tower Gateway leaves the Docklands Light Railway too uneven to use as it is.
- Decks cover about 0.55 km². At the rate the ground tiles use, that adds about 11 MB to the 1.4 GB of central tiles, before sides and piers.

## Stage 2 result

`decks.py` cuts each road where it rises more than 1 m above the bare ground, whether OSM calls it a bridge or not. Streets on arches, such as those round London Bridge station, are raised too. Central has 89 decks.

- Carriageways side by side at the same level share a deck. A slip road leaves it once the two differ by 0.15 m.
- A low ramp that runs into a street becomes a bank of earth. Nothing stands on it that could cut the street off.
- Walls stand only where there is a drop, and never across a road.
- A thin building part inside a bridge is taken for its deck and left out. A building that only just shows above a deck is kept below it.
- Roads through a building on a deck, such as Tower Bridge, get an opening at the height of the deck.

The accuracy above was measured before this stage. Better approaches changed it a little. Over six random samples, a road hidden for 60 m is now wrong by 0.05 m at the median and by over 1 m in 6% of places.

### Tile layout

Each tile file is little-endian, gzipped and in base64. K is the number of kinds: `ground`, the surfaces, `structure`, then `kerb`.

| Part | Type | Contents |
| --- | --- | --- |
| Vertex count | 1 × uint32 | V, for the ground and the decks |
| Ground counts | K × uint32 | Indices per kind. `structure` is always 0. |
| Deck counts | K × uint32 | Indices per kind, in the same order. `ground` is always 0. |
| Vertices | 3V × int16 | East, south and height in centimetres from the tile's corner |
| Indices | uint16, or uint32 from 65,536 vertices | The ground's groups, then the decks' groups |

- An upright face of `structure` is one quad: bottom A, bottom B, top B, then bottom A, top B, top A. It faces away from the solid. Its corners belong to no other face.
- A deck is cut at tile edges with no face across the cut. A wall or pier face goes whole into one tile and can reach 2 m past its edge.
- Where a deck meets the ground, both sides have the same height.
- River walls and piers use the deck groups too: `structure` for their faces, and `pavement` for the top of a pier.
- The `river` surface runs on for 1.5 m under its banks, and a beach (`gravel`) lies over it. The highest ground surface at a point is the one that shows.

## What a bridge model needs

The agreed model format sits on buildings. A bridge has none, so it needs these additions. Agree them with Modeller and Engine before the first bridge.

- **The ways it stands on.** `on` or `replaces` has to accept bridge ways and their versions, not only buildings.
- **A level.** The model's origin sits on the deck of the way that `ground` names, at the point nearest the origin. Generator writes that height above sea level, as it does for buildings.
- **The deck's shape.** Decks are not flat. London Bridge runs from about 10.4 to 15.2 m. The modeller needs the deck line, its height every 2 m, its width and the ground or water level below. Generator can write this as a small file for each named bridge.
- **Room for the road.** The generated deck stays as the surface to drive on. The model must stay just below it, and leave the road clear up to 5 m above it.
- **The plain structure.** Sides and piers are part of the ground tiles, so the viewer cannot hide them for one bridge. Generator has to leave them out when a model replaces them. The model then has no stand-in from far away, so Engine has to show it at any distance or keep a simple version.
- **Collisions.** Parapets and towers need `barriers`, with heights measured from the deck beside them rather than from one level.

## Risks

- **Heights from the survey can be wrong locally.** Traffic, trees and bridge towers were all in view of the laser. The Tower Bridge line reads up to 51 m where it passes the towers. The method has to ignore short bumps.
- **Bridges changed since 2020** will show the old height or none.
- **Tile size.** Railway decks are long. Stage 1 estimates 11 MB for the surfaces alone.
- **Hand-made models** may later sit on a bridge. The agreed model format already allows for that, but needs a field for the deck level.
