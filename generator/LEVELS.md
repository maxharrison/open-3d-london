# Levels plan

**Draft for the user to agree. No code is written yet.** Counts are for the central London rectangle.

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
4. **Build the structure.** Each deck gets a thickness, an underside, side walls and plain supports. Supports keep off the roads and tracks below.
5. **Fit the ground to it.** Ground rises to meet a deck at each end, and never pokes through one.

The outlines that OSM maps for whole bridges (`man_made=bridge`, 223 of them) set the deck width where they exist.

## Stages

Each stage merges on its own and leaves the map working.

| Stage | Adds | How we check it |
| --- | --- | --- |
| 1. Heights | The network and its heights, with a report. Nothing is drawn differently. | Hide part of the survey and see how well the heights are predicted. List slopes and clearances that cannot be real. |
| 2. Roads | Road bridges and flyovers. The old bridge code goes. | `tower-bridge` and `westway` areas, then drive over and under them |
| 3. Railways | Viaducts, bridges, tracks and platforms | `viaduct` area, and driving under it |
| 4. Paths | Footbridges, highwalks, and the steps and ramps between levels | The Barbican and the Millennium Bridge |
| 5. Underpasses | Road tunnels and sunken roads, with openings in the ground | Upper Thames Street and the Piccadilly underpass |

`check.py` gets new tests: gaps between a deck and the ground, impossible slopes, too little headroom over a road, and ground showing through a deck. `audit.py` already counts bridges that are not raised.

## What changes in the tiles

Decks are now one list in `index.js`, loaded all at once. Five City bridges already make most of that file's 3.3 MB, so 140 km of bridges needs another way.

I propose to put decks in the ordinary map tiles, with the same surface kinds as the ground, plus new kinds for the bridge structure, rails and track bed. Tiles then load and unload as they do now. A tile would hold more than one surface at the same place, so Engine has to confirm that driving, clicking and the distant view can cope. This needs agreement from Engine and the user before stage 2.

## Questions for the user

1. **Order.** I recommend roads, then railways, then paths, then underpasses. Railways come second because about 140 bridges over streets are missing, and you see those while driving. The other choice is paths second, which completes the Barbican and the river footbridges first.
2. **Look of ordinary bridges.** I recommend plain, believable shapes: a deck, side walls, simple piers, and arched brick viaducts for railways where OSM or the setting suggests them. OSM gives the type for only 20 bridge ways. Famous bridges such as Tower Bridge and Albert Bridge then get hand-made models of their towers and cables on top of the generated deck. The other choice is to spend time on many bridge types in the generator.
3. **Underpasses and road tunnels.** I recommend including them, but last. They need holes in the ground, which is new work for Generator and Engine. The other choice is to leave them out for now, and streets such as Upper Thames Street keep a gap where the tunnel is.
4. **Inside buildings.** I recommend leaving out upper floors of stations and shopping centres, and drawing only what is outdoors or passes through a building in the open. The other choice is to draw every mapped level.
5. **Railway detail.** I recommend rails, sleepers and ballast at the right height, and platforms. I would leave out overhead wires, third rails, signals and trains. Is that enough for a first version?

## Risks

- **Heights from the survey can be wrong locally.** Traffic, trees and bridge towers were all in view of the laser. The Tower Bridge line reads up to 51 m where it passes the towers. The method has to ignore short bumps.
- **Bridges changed since 2020** will show the old height or none.
- **Tile size.** Railway decks are long. Stage 1 can estimate the size before anything is drawn.
- **Hand-made models** may later sit on a bridge. The agreed model format already allows for that, but needs a field for the deck level.
