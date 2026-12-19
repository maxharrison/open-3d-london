# City of London

Build a bare-earth terrain map with streets, pavements and cycle routes for the Square Mile.
The layers use British National Grid (EPSG:27700) in metres and follow the
[City of London boundary](https://www.openstreetmap.org/relation/51800).
The 3D viewer has optional building and tree layers.

Use OSM to decide what exists and where it belongs. Use LiDAR for ground
heights. Estimate the dimensions needed to draw mapped features when tags
are incomplete. Keep place names and camera positions in the viewer, and
keep local modelling exceptions out of the geographic build.

## Build the map

Install [Nix](https://nixos.org/download/) and [hook direnv into your shell](https://direnv.net/docs/hook.html).
Run `direnv allow` once from the repository root. On subsequent visits, direnv
loads the tools from `shell.nix` automatically. Without direnv, run `nix-shell` instead.

Then download the data and build the map.

```sh
./scripts/download.sh
./scripts/build.sh
```

Open `out/map.html` in a recent browser to explore the 3D map offline. Keep
`out/tiles/` beside it. Toggle **Trees** and **Buildings** independently.
Both start off and load on first use. Finsbury Circus is a good place to
compare the layers. For junctions, try **Bank**, **Ludgate Circus** and
**Holborn Circus**. Choose **Holborn Viaduct** or **Farringdon Street below**
from **Go to location** to compare the two road levels. The same menu includes
Blackfriars Bridge, London Bridge, King William Street, Southwark Bridge,
White Lion Hill and the Upper Thames Street passage at Cannon Street station.
Choose Finsbury Circus, St Paul’s Churchyard or Inner Temple Garden to see
the ground cover.
Click a surface to identify it. Double-click to centre the view on that point
without changing the zoom or viewing angle. Drag to orbit, scroll to zoom,
and use the arrow keys, right-drag or Shift-drag to pan. On touchscreens, use one
finger to orbit and two to pan or pinch.

Open `out/map.png` for the static map. Both views use the same corrected terrain
at true vertical scale. Zoom in to see individual lanes and crossings.
The original elevations remain in `out/terrain.tif`.

Run `./scripts/build.sh` again to rebuild from local data. Run the download
script again to refresh the inputs. The London road extract changes over time.

## Extent

`scripts/boundary.sh` holds the OSM boundary relation, currently `51800`.
The download script fetches the Greater London extract first, then requests
the 1 m terrain grid for the boundary plus a 10 m margin. The build uses a
500 m margin to extract nearby OSM ways before clipping to the same boundary.
Both scripts use the same relation. To expand the area within the London
extract, change that ID and rerun both scripts.

The build writes 192 m tiles. The terrain grid and static map still cover
the whole selected extent in memory. Only the City has been tested. The
viewer title and location menu are City-specific bookmarks in local metres.

## Python

Nix provides uv. Run all Python scripts and checks with `uv run`. Use
`uv run python` for an interactive session and `uv add` for dependencies.
`.python-version` selects Python 3.14. The build uses `uv run --locked`
to create and sync `.venv/` from `pyproject.toml` and `uv.lock` automatically.

## Local data

Git ignores `data/` and `out/`. Keep downloads separate from generated files.

- `data/raw/` holds the original LiDAR grid and London OSM extract. If you already downloaded `dtm.tif` and `london.osm.pbf` into `data/`, move them here to reuse them.
- `data/materials/` caches the texture scans.
- `data/build/` holds intermediate terrain and street files. The build recreates them from the downloads.
- `data/archive/` holds earlier local experiments, previews and logs. The build never reads it.
- `out/` contains the finished maps, tiles and GIS layers.

## Streets

`scripts/streets.py` uses Shapely to turn OpenStreetMap lines and areas into
polygons. The route type and surface are separate. A cycleway can use asphalt
or paving stones. Pedestrian paths can use asphalt too. Where surface tags are
missing, the viewer assumes asphalt for roads and cycle routes and slabs for
footpaths. Brown soil fills unclassified ground, including building sites.
It does not indicate surveyed soil or land use.

Initial road widths come from `width`, then `lanes` at 3.3 m per lane, then
road class. The fallback width for one-way roads is capped at 4.5 m.
`scripts/build.sh` extracts OSM `barrier=kerb` lines into `data/build/kerbs.geojson`.
At ground level, each road edge follows nearby, roughly parallel kerbs within
1.8 m of its estimated position. The two sides can move independently.

`scripts/profiles.py` samples each chain at roughly 1 m intervals, smoothing
the centreline, width and kerb offsets. It connects matching streets on the
same level and follows unambiguous straight continuations across name changes.
Centre dashes keep their spacing across way boundaries. They require a two-way
road with `lane_markings=yes` and at least two tagged lanes. The dash pattern
is illustrative. Mapped cycle lanes have their own dividers.

At junctions, the generator joins the approach edges and reserves round end
caps for dead ends. The 3D build rounds corners locally with a 3.5 m radius
and cuts mapped traffic islands out of the carriageway and cycle surfaces.
Island areas use their mapped outlines. Refuge paths use their tagged width
or a 2.2 m default. The build fills narrow paving gaps and clips lane paint
at junctions and crossings. Crossing paths can carry studs, dashes, lines
or zebra stripes. Unmarked crossings still get dropped kerbs.

Side-specific tags place pavements and cycle lanes relative to the way direction.
Pavement strips require an explicit sidewalk tag. Separately mapped paths
use their own geometry. Missing data can leave gaps. Widths and marking
dimensions are estimates.
The static map uses two pixels per metre. The 3D viewer uses separate geometry
for each surface. Building passages such as Upper Thames Street under Cannon
Street station stay visible, as do open road ramps with negative OSM layers.
The generator skips actual tunnels and indoor routes.

## Ground cover

`scripts/scenery.py` reads the clipped OSM area polygons. Explicit grass,
flowerbeds, scrub, reedbeds, sandy foreshore, construction sites and gravel
have separate materials. Parks, gardens and recreation grounds use grass
where there is no more specific surface. Click the ground to distinguish
this estimate from mapped grass. Squares and courtyards default to paving.
Setts and cobbles use a stone scan. The map does not infer the stone type.
Paths and streets take priority over the surrounding land cover.

Lakes, ponds and fountain basins use the median terrain height within each
outline, held flat at all smoothing settings. Fountains show the basin only.
The base terrain and static map exclude buildings and trees.

## Optional trees and buildings

`scripts/objects.py` exports the two OSM layers into separate scripts in
`out/tiles/`. `viewer-layers.js` combines building footprints into one mesh
with courtyard holes, flat roofs and procedural windows. Heights come from
`height`, then `building:levels` at 3.4 m per floor, then the median of the
seven nearest buildings with usable heights or floor counts. Small unmeasured
structures, including garden kiosks, default to 3.5 m. Building details and
landmark silhouettes are approximate.

The viewer instances trunks and crowns at mapped `natural=tree` points.
The build skips tree centres inside building footprints, carriageways, the
river and lakes. Tree height, colour and crown shape are generated from the
OSM ID. The remaining point locations can still be inaccurate. Tree bases
follow the terrain smoothing setting. Buildings stay level on sloping ground.

## Elevated paths and rail

The build omits detached highwalks, upper floors and railway decks. It does
not assign fixed heights to individual estates or stations. Ordinary mapped
ground features, including paths, lakes and gardens, remain visible.

## River Thames

`scripts/build.sh` selects `water=river` from the full London OSM extract
before clipping the polygons to the City boundary. The smaller street extract
cuts off the river relations. The static map and 3D tiles use this shoreline.
In 3D the river sits at the median corrected LiDAR elevation inside the
polygons across all smoothing levels. This is a fixed estimate of the tide.
The viewer adds procedural ripples and sky colour. Choose **River Thames**
in **Go to location** for a view across Southwark Bridge.

## Bridges

`scripts/bridges.py` groups road spans tagged `bridge=yes` by name and layer.
Unnamed road spans use their OSM IDs. Spans sharing endpoints can join across
a name change, as on London Bridge and King William Street. It samples the terrain 8 to 18 m beyond
each end and interpolates between the median elevations. If the map cuts off
one approach, the deck holds the other approach's estimated height to the
boundary. Only land approaches blend into the terrain after smoothing.
Roads below keep their own surfaces. The original elevation raster stays unchanged.

The generator samples the carriageway at roughly 1 m intervals. Sidewalk
and cycle tags can widen the deck. Separate footways and cycleways tagged
as bridges join a road deck when their name and layer match. The build
does not add a standard pavement, parapet or centre line to every bridge.
Mapped traffic islands tagged as bridges sit on the overlapping deck at
the same layer, even when unnamed. Other gaps between divided lanes are
covered by the carriageway. Individual turning lanes are not reproduced.

The prototype looks for spans at least 20 m long with a terrain drop of
at least 3.5 m somewhere below. It accepts nearby parallel carriageways
and bends that progress along one axis. It skips widely separated or steep
groups and spans without a usable approach. Other bridges still follow the
ground. Generated decks have no piers. Deck edges are estimates.
Separate stairs and unnamed paths do not yet connect to the deck.

## 3D viewer

`scripts/tiles.py` clips the street polygons to 192 m tiles and triangulates them
with the corrected LiDAR grid. Near the camera it uses the native 1 m samples.
Distant tiles use 8 m spacing. Both keep street outlines and 1 m spacing along
tile boundaries. Pavements and steps rise 14 cm above the terrain. The build
lowers pavement to road level where crossing paths or mapped flush and lowered
kerbs meet the carriageway. A 1.5 m ramp connects the two heights at both
detail levels. Ramp lengths and corner radii are estimates. Elevated bridge
decks use separate geometry. Individual stair treads are not modelled.

Use the temporary **Smoothing** menu to compare the same spot at 2, 5 or 10 m.
The default is 2 m. Bridge decks stay at their estimated elevation.
These are Gaussian filter widths (σ). Larger values soften short, steep slopes
but also flatten genuine terrain features. **Off** restores the corrected terrain.
The filter moves streets and ground together and preserves the 14 cm kerbs.
It only affects the 3D view.

The viewer loads compressed tiles as you move, swaps detail levels and releases
off-screen meshes. Each tile stores indexed triangles grouped by material.
Three.js combines scanned colour, normal, roughness and ambient occlusion maps
with procedural weathering. The shader varies soil colour and dampness across
the City and fades fine details as you zoom out.

`scripts/streets.py` writes `data/build/street-guide.png` for the viewer.
It encodes nearby road directions, offsets, lane counts and proximity to
junctions. The shader uses it to orient paving and place tyre wear along
roads. Slab patterns, repairs, cracks and tyre marks are illustrative.
The static map and LiDAR elevations are unaffected.

## Terrain correction

`scripts/smooth.py` uses Rasterio and SciPy to estimate street level from nearby
road centrelines, giving more weight to closer streets. It raises local dips
to 1 m below the lower of that estimate and the surrounding ground level
in a 91 m window. Road samples stay unchanged. This can also fill genuine
excavations and sunken courtyards, so use the original GeoTIFF for measurements.

## Files and tools

- `shell.nix` pins the project tools. Add new tools here and document them in this README.
- `viewer.html` defines the 3D view. The build embeds Three.js and OrbitControls from Nix into `out/map.html`. The tile index and meshes live in `out/tiles/`.
- `scripts/download.sh` uses curl to fetch the elevation grid and Greater London map extract.
- `scripts/materials.sh` downloads missing texture maps into `data/materials/` on the first build.
- `scripts/viewer.sh` embeds the textures and renderer. Run it after editing the viewer to reuse existing tiles.
- `scripts/build.sh` uses Osmium to extract the boundary and nearby map features. GDAL clips both layers, reprojects the roads and draws the preview.
- `out/terrain.tif` is a 1 m GeoTIFF. Heights are in metres above Ordnance Datum Newlyn. NoData is -9999.
- `out/roads.gpkg` contains 2D road lines with the OpenStreetMap way ID, name and road class. It includes service roads and pedestrian streets. Bridges and tunnels have no separate elevation.
- `out/streets.gpkg` contains the street surface polygons with their OSM IDs, names and types. Polygons can overlap at junctions.

## Sources

The [Environment Agency 1 m LiDAR composite](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc)
is a digital terrain model. Ground heights under buildings are estimated.
© Environment Agency copyright and/or database right 2022. All rights reserved.
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

Roads and boundary © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright),
licensed under the ODbL. The [Greater London extract](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html)
comes from Geofabrik.

The [Clean Asphalt](https://polyhaven.com/a/clean_asphalt),
[Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02),
[Brown Mud Dry](https://polyhaven.com/a/brown_mud_dry),
[Grass Ground](https://polyhaven.com/a/grass_ground),
[Gravel Ground 01](https://polyhaven.com/a/gravel_ground_01) and
[Square Cobblestone](https://polyhaven.com/a/square_cobblestone) scans come from
[Poly Haven under CC0](https://polyhaven.com/license).
