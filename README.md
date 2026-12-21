# City of London

Build an offline 3D map of the [City of London](https://www.openstreetmap.org/relation/51800) from OpenStreetMap (OSM) and 1 m LiDAR. Explore streets, junctions and bridges at true vertical scale, with optional trees and buildings. The build also produces a static map and GIS files.

## Build and open the map

Install [Nix](https://nixos.org/download/) and [set up direnv](https://direnv.net/docs/hook.html). From the repository root, run `direnv allow` once. This loads the project tools whenever you enter the directory. Without direnv, run `nix-shell` before building.

```sh
./scripts/download.sh
./scripts/build.sh
```

Open **`out/map.html`** directly in a modern browser. Keep `out/tiles/` and `out/map.png` beside it. No server is needed.

| When you want to… | Run |
| --- | --- |
| Rebuild from local data | `./scripts/build.sh` |
| Refresh the OSM and LiDAR inputs | `./scripts/download.sh` followed by `./scripts/build.sh` |
| Rebuild just the viewer after editing it | `./scripts/viewer.sh` |

The first build downloads missing textures. Subsequent builds reuse the cache.

## Explore the map

| Action | Control |
| --- | --- |
| Orbit | Drag or use one finger |
| Pan | Arrow keys, right-drag, Shift-drag or two-finger drag |
| Zoom | Scroll or pinch |
| Identify a surface | Click |
| Copy British National Grid coordinates and the selected surface height | Right-click |
| Centre the view without changing the angle or zoom | Double-click |
| Look straight down or return to the starting view | **Top view** or **Reset** |

Use **Go to location** to compare **Holborn Viaduct** with **Farringdon Street below**. Try **Bank** for junctions or **Finsbury Circus** for the **Trees** and **Buildings** layers. Both layers start on.

The 3D terrain uses 2 m smoothing. Bridge decks keep their estimated heights.

### Drive

Choose **Drive** to start on a nearby road. The car can leave the road and cross pavements, grass and bare ground at the selected level. Try **Holborn Viaduct** and **Farringdon Street below** to drive above and below the same junction.

Use **WASD** or the **arrow keys** to steer, accelerate and reverse. Press **Space** to brake, hold **Shift** for the handbrake to slide or spin the car, press **R** to return to the starting point or **Esc** to resume exploring. Press **M** to mute or unmute driving sounds. The handbrake starts a drift, which holds under power until you straighten up. Kerbs slow the car, and pavements and grass drag more than the road. A glancing hit on a wall turns the car along it. A head-on hit, water and the map edge stop it, and so do buildings while the **Buildings** layer is on. Driving mode does not simulate traffic.

While driving, the view reaches 1.6 km. If frames slow down, the map turns off ambient occlusion and then lowers the resolution until driving is smooth again.

A game controller also works, including a PS5 DualSense connected to a Mac by USB or Bluetooth. Press any button after the page loads so the browser can see it.

| Action | Controller |
| --- | --- |
| Steer | Left stick |
| Look around | Right stick |
| Accelerate | R2 |
| Brake and reverse | L2 |
| Handbrake | Cross or Square |
| Restart | Triangle |
| Back to the last checkpoint | Circle |
| Mute or unmute | Create |
| Start the time trial, or exit driving | Options |

### Time trial

Choose **Time trial** to race a 1.9 km loop. It runs east along Holborn Viaduct, Newgate Street and Cheapside, down New Change, past St Paul's and down Ludgate Hill, then north on Farringdon Street under the viaduct and up Snow Hill to the start. Red and white kerbs run along both road edges, wider on corners, with a white track limit line inside them that closes across side streets. They draw in as the streets ahead load. Floating arrows every 30 m show the way ahead, and the minimap traces the loop and marks the next gate.

After the countdown, drive over the start line to start the clock. Pass the nine checkpoints in order and cross the line again. Each checkpoint shows how far ahead or behind your best lap you are. A new lap starts four seconds after you finish. A see-through ghost replays your best lap, and the browser keeps that lap for next time. Press **R** or **Restart lap** to start again, or **Backspace** to return to the last checkpoint with the clock still running.

### Minimap

The minimap in the lower-right corner shows the static map around the view or the car, with an arrow for the heading. Scroll over it or use **+** and **−** to zoom. Click it to drive from the nearest road to that point. It needs `out/map.png` beside `out/map.html`.

## Outputs

Coordinates use British National Grid (EPSG:27700). Heights are in metres above Ordnance Datum Newlyn.

| File | Contents |
| --- | --- |
| `out/map.html` and `out/tiles/` | Offline Three.js viewer, terrain tiles and optional layers |
| `out/map.png` | Static overhead map at two pixels per metre, also used by the viewer's minimap |
| `out/terrain.tif` | Original clipped 1 m LiDAR grid for measurements, with NoData set to `-9999` |
| `out/roads.gpkg` | 2D road centrelines with OSM IDs, names and road classes |
| `out/streets.gpkg` | Street surface polygons with OSM IDs, names and types. Polygons can overlap at junctions. |

## Project layout

| Directory | Purpose |
| --- | --- |
| `scripts/` | Shell commands for downloading data, building the map and packaging the viewer |
| [`overrides/`](overrides/README.md) | Local geographic corrections and review instructions for people and agents. Only reviewed entries affect the map. |
| `generator/` | Python code for the boundary, terrain, streets, bridges, ground cover, objects and tiles |
| `viewer/` | Page in `index.html`, rendering in `map.js`, navigation in `controls.js`, driving in `drive.js`, the time trial in `race.js`, the minimap in `minimap.js`, shaders in `materials.js` and optional layers in `layers.js`. `build.py` bundles them for offline use. |
| `data/` | Downloads in `raw/`, cached textures in `materials/`, intermediate files in `build/` and unused experiments in `archive/` |
| `out/` | Generated maps and GIS files |

Git ignores `data/` and `out/`. To reuse existing downloads, put `london.osm.pbf`, `dtm.tif` and `lidar-dsm/dsm.tif` in `data/raw/` and skip the download step.

Validate local corrections with `uv run --locked generator/overrides.py --check` after the first build. The generator applies them to fresh OSM extracts before GIS export and terrain generation. See the [override guide](overrides/README.md) for IDs, evidence and review steps.

### Development tools

`shell.nix` supplies curl, GDAL, Osmium, uv and Three.js. Add new project tools there and document them here. Run all Python scripts and checks through `uv run`. Use `uv add` for Python dependencies. The build uses `uv run --locked` with Python 3.14, `pyproject.toml` and `uv.lock` to manage `.venv/`.

### Changing the boundary

Change `RELATION` in [generator/boundary.py](generator/boundary.py) and rerun the download and build scripts. The current relation is `51800`. The generator adds a 500 m margin for OSM ways and 10 m for LiDAR before clipping to the boundary.

Only the City has been tested. The boundary must fit within the Greater London extract. The viewer streams 192 m tiles, but the build holds the full terrain grid and static map in memory. The viewer title and location bookmarks are specific to the City.

## What the map estimates

Use OSM for what exists and where, and LiDAR for ground heights and for building heights that OSM lacks. Keep location-specific modelling out of the generator. Missing tags can leave gaps.

- The display terrain fills local dips while preserving road samples. This can hide real excavations and sunken courtyards. Use `out/terrain.tif` for measurements.
- Roads use `width` where mapped. Elsewhere, consistent pairs of kerbs set both edges along runs of at least 12 samples, roughly one per metre. Gaps fall back to `lanes` at 3.3 m per lane with a 4 m minimum, then road class. One-way class defaults are capped at 4.5 m. Nearby kerbs refine individual edges, and can widen one-way and lane-count widths by up to 4 m on each side.
- Pavements require sidewalk tags or mapped paths. Where a road side has no sidewalk of its own, pavement fills up to 6 m beyond the edge to a parallel sidewalk line, the edge of a park or other cover, or across a median to the next carriageway. Enclosed pockets under 100 m² between street surfaces are paved. Corner radii, dropped kerb ramps and marking dimensions are estimates.
- Bridge heights come from the terrain beyond each end. Short, steep or poorly mapped spans can remain at ground level. Detached highwalks, upper floors and railway decks are omitted.
- Brown soil marks unclassified ground. Parks default to grass. Water is flat at an estimated level. The Thames does not simulate tides.
- Buildings use mapped `building:part` polygons with heights or floor counts. `roof:levels` add storeys above `building:levels`. Parts without either take the height of the building below. Stacked parts share a ground height and use `min_height` or `building:min_level` for clearance. Parts with a negative `height` cover the outline but are not drawn. Uncovered areas use the outline height. An outline without a height or floor count is skipped when measured outlines inside it cover it. Outlines without a height or floor count use the 90th percentile of the LiDAR surface. The survey dates from 2017 to 2020, so it can show an earlier building. They fall back to the median of the 7 nearest outlines with heights if the outline is on a construction site, if LiDAR reads under 3 m, or if `data/raw/lidar-dsm/dsm.tif` is missing. Buildings under construction appear once they have a height, floor count or `construction` type. Buildings tagged `building=demolished`, or with an `end_date` or `demolished:date` before the OSM extract timestamp, are skipped. Using the extract date keeps rebuilds of one download identical.
- Window rows follow `building:levels`. A part without levels inside an outline with them takes the outline's storey height, its height divided by its levels and roof levels, kept between 3 and 5 m. Other parts use the building class storey height.
- Columns, monuments and towers mapped without `building` are drawn like buildings when they have a `height` or `building:levels`. This covers `man_made=tower`, `chimney`, `obelisk` and `column`, and `historic=monument` and `memorial`.
- Roofs follow `roof:shape` with `roof:height` or `roof:levels`. Dome, pyramidal, hipped, gabled, round and skillion shapes are drawn, and rarer shapes use the closest of these. Domes, pyramids and hips on irregular footprints converge towards the centre. Other roofs are flat. On curtain walls, a `roof:material=glass` roof that rises at least three storeys keeps the facade glazing.
- Roof finishes use `roof:material` and `roof:colour` where mapped. Other finishes depend on building class and roof shape. Parapets and rooftop equipment are illustrative. Placement favours LiDAR samples 0.8 to 4 m above large flat roofs and falls back to seeded positions.
- Trees use mapped positions. Façades, canopies and surface wear are illustrative.

## Sources and licences

[Environment Agency 1 m LiDAR composite](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) and [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) © Environment Agency copyright and/or database right 2022. All rights reserved. [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), licensed under the ODbL. [Greater London extract from Geofabrik](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html).

Textures from [Poly Haven under CC0](https://polyhaven.com/license) include [Clean Asphalt](https://polyhaven.com/a/clean_asphalt), [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02), [Brown Mud Dry](https://polyhaven.com/a/brown_mud_dry), [Grass Ground](https://polyhaven.com/a/grass_ground), [Gravel Ground 01](https://polyhaven.com/a/gravel_ground_01) and [Square Cobblestone](https://polyhaven.com/a/square_cobblestone).

Wall textures also come from Poly Haven under CC0. They are [Brick Wall 09](https://polyhaven.com/a/brick_wall_09), [Sandstone Blocks 08](https://polyhaven.com/a/sandstone_blocks_08), [Concrete Wall 004](https://polyhaven.com/a/concrete_wall_004) and [Grey Plaster 02](https://polyhaven.com/a/grey_plaster_02).

Roof textures from Poly Haven under CC0 include [Gravel Stones](https://polyhaven.com/a/gravel_stones), [Bitumen](https://polyhaven.com/a/bitumen), [Roof Slates 02](https://polyhaven.com/a/roof_slates_02) and [Clay Roof Tiles 02](https://polyhaven.com/a/clay_roof_tiles_02). Terraces and planted roofs reuse the pavement and grass scans. The sky lighting uses [Canary Wharf](https://polyhaven.com/a/canary_wharf) under the same licence.
