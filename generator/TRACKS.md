# Tracks and platforms

A proposal. Nothing here is built yet.

## What there is

OSM has about 1,730 km of single track in the open on the map, without tunnels. About 290 km of it lies on bridges and viaducts, and about 390 km is sidings and depots. It also has 877 platforms with 63 ha as areas. Today the map shows bare ground there, and no railway viaduct.

## What we draw

1. The track bed is a strip of ballast about 4 m wide for each track. Tracks side by side share one bed.
2. Rails and sleepers lie on it.
3. Platforms stand 0.9 m above the rails, with a pale edge and an upright side.
4. Viaducts and railway bridges get a deck with ballast, a low wall on each side and piers, like the flyovers.

## Format

- Two new surface kinds in the tiles, `ballast` and `platform`, before `structure`. They use the same meshes as all other surfaces, on the ground and on decks, so cars, walkers and the far view need nothing new.
- One new small file for each cell, `tracks_<col>_<row>.js`, like the names: the middle line of each track with its height every 20 m or less, its level and whether it is a siding. Engine draws rails and sleepers from it close to the viewer. Rails in the tiles would be heavy, and nobody sees them from afar. Trains can run on the same lines later.

Estimated size: about 1 MB for all `tracks` files. The tiles grow by a few per cent, which a test area has to show.

## Order

1. Track beds and platforms on the ground and in cuttings, with the `tracks` files.
2. Viaducts and bridges. In central London alone, a railway passes over a street in about 140 places.
3. Open ends of the station halls, and thin roofs on posts over the platforms, for `building=roof`.

The new kinds change the list of kinds in every tile, so step 1 needs a build of all 20 pieces. Steps 2 and 3 can share that build if they are ready.

## To decide

1. Do rails and sleepers come from Engine and the `tracks` files, as above, or from the tiles?
2. Does the map wait for viaducts, or does it show tracks on the ground first? Without step 2, a track ends where its viaduct begins.
3. Are the tracks of the Underground and the Docklands Light Railway in the open drawn like the others? They have an extra rail for the current, which this plan leaves out.
