# Tracks and platforms

How the railways in the open are drawn. [PIECES.md](PIECES.md#tracks-of-a-cell) has the format, and [LEVELS.md](LEVELS.md) says where the heights come from.

## What there is

OSM has about 1,730 km of single track in the open on the map, without tunnels. About 290 km of it lies on bridges and viaducts, and about 390 km is sidings and depots. It also has 877 platforms with 63 ha as areas.

## Who draws what

1. Generator lays a bed of ballast for each track, on the ground and on viaducts. Tracks side by side share one bed. `greens.py` does the ground and `decks.py` the viaducts.
2. Generator writes the line of each track with its heights, and Engine draws rails and sleepers along it close to the viewer. Rails in the tiles would be heavy, and nobody sees them from afar. Trains run on the same lines, see [TRAINS.md](TRAINS.md).
3. Generator draws the platforms, as one more surface with upright sides.
4. Modeller's models of stations and railway bridges bring their own beds, platforms and rails. The `tracks` of a model in `models.geojson` say where. There Generator draws nothing, and its tracks and viaducts lead to those of the model.

## Decisions

- Ballast and platforms are surface kinds of their own, `ballast` and `platform`. So a new map needs a build of all 20 pieces, and a page that knows both kinds.
- The Underground and the Docklands Light Railway in the open are drawn like the others, without the extra rail for the current.
- A viaduct needs no bridge tag. A railway more than 1 m above the ground stands on one.
