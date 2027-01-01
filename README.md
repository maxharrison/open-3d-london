# Open 3D London

**An open 3D model of London, built with AI and open data. Walk, cycle, drive and fly around it in your browser.**

**Open the map: [open-3d-london.maxharrison.me](https://open-3d-london.maxharrison.me)**

The aim is to recreate London in as much detail as possible, down to your street, your local pub and the park around the corner. So far the model covers about 475 km², from Kew to Woolwich and from Wembley to Crystal Palace, with more than 530,000 buildings. It runs offline.

You can help. Pick one building or place, model it, and open a pull request. [CONTRIBUTING.md](CONTRIBUTING.md) shows how. Later, we want anyone to be able to donate their leftover AI tokens too.

The model is generated from [OpenStreetMap](https://www.openstreetmap.org) (OSM) and 1 m LiDAR, at true scale. By default it builds the [City of London](https://www.openstreetmap.org/relation/51800), and it can also build all of central London. The build also produces a static map and GIS files.

## Build and open the map

Install [Nix](https://nixos.org/download/), [turn on flakes](https://wiki.nixos.org/wiki/Flakes#Setup) and [set up direnv](https://direnv.net/docs/hook.html). From the repository root, run `direnv allow` once. This loads the project tools whenever you enter the directory. Without direnv, run `nix develop` before building.

```sh
./scripts/download.sh
./scripts/build.sh
```

Open **`out/map.html`** directly in a modern browser. Keep `out/tiles/`, `out/horizon/`, `out/textures/` and `out/minimap/` beside it. No server is needed.

| When you want to… | Run |
| --- | --- |
| Rebuild from local data | `./scripts/build.sh` |
| Check the built streets for impossible shapes | `uv run --locked generator/src/check.py` |
| Refresh the OSM and LiDAR inputs | `./scripts/download.sh` followed by `./scripts/build.sh` |
| Build central London instead of the City | `AREA=central ./scripts/download.sh` followed by `AREA=central ./scripts/build.sh` |
| Build another area | See [changing the area](generator/README.md#changing-the-area) |
| Rebuild just the viewer after editing it | `./scripts/viewer.sh` |

The first build downloads missing textures. Subsequent builds reuse the cache.

## Explore the map

The page opens on the start screen, over Tower Bridge. Choose a place, then **Walk**, **Cycle**, **Drive**, **Fly** or **Look around freely**, then a vehicle. **Enter** twice walks at Tower Bridge.

On a phone or a tablet you can walk and look around. Cycling, driving and flying need a keyboard or a game controller.

| Action | Keyboard and mouse | PlayStation controller | Xbox controller |
| --- | --- | --- | --- |
| Choose in a list | Arrow keys, then **Enter**, or the mouse | D-pad, then Cross | D-pad, then A |
| Open the menu, or go back | **Esc** | Options | Menu |
| Walk, cycle, drive or fly | **1**, **2**, **3**, **4** | D-pad down | D-pad down |
| Move | **WASD** | Left stick, R2 and L2 | Left stick, RT and LT |
| Look around | Mouse, or drag while driving | Right stick | Right stick |
| Get in, get out, or jump from a plane | **F** | Triangle | Y |
| Change the camera distance | **V** | Create | View |

A plane also needs the arrow keys to climb, dive and roll. The guides for [walking](viewer/README.md#walk), [cycling](viewer/README.md#cycle), [driving](viewer/README.md#drive) and [flying](viewer/README.md#fly) have all the controls, and so does **Controls** in the menu.

The menu also has:

- **Back to home**, to end the trip and choose another place on the start screen.
- **Whole map**, to see all of it at once.
- **Light**, for a clear day, golden hour or dusk.
- **Detail**, which the page sets for your computer. Choose **Low** if it runs slowly, or **High** if you have a fast graphics chip.
- **About**, with all sources.

When you are not travelling, use the mouse or your fingers on the map:

| Action | Control |
| --- | --- |
| Move the map | Drag, use one finger, or press the arrow keys |
| Zoom | Scroll, pinch, or press **+** and **-** |
| Zoom in at a point | Double-click or double-tap |
| Turn and tilt the map | Right-drag, Shift-drag, or twist and slide two fingers |
| Turn north to the top | Click the compass, or press **N** |
| Look straight down, with north at the top | **R** |
| Name what is there | Click or tap |
| Copy the British National Grid coordinates and the height | Right-click |

## Outputs

Coordinates use British National Grid (EPSG:27700). Heights are in metres above Ordnance Datum Newlyn.

| File | Contents |
| --- | --- |
| `out/map.html` and `out/tiles/` | Offline Three.js viewer, and the tiles that it loads |
| `out/map.png` | Static overhead map at two pixels per metre. The viewer build cuts it into `out/minimap/`. |
| `out/terrain.tif` | Original clipped 1 m LiDAR grid for measurements, with NoData set to `-9999` |
| `out/roads.gpkg` | 2D road centrelines with OSM IDs, names and road classes |
| `out/streets.gpkg` | Street surface polygons with OSM IDs, names and types. Polygons can overlap at junctions. |

## How it works

1. `scripts/download.sh` fetches the OSM extract and LiDAR for the chosen area.
2. `scripts/build.sh` clips the OSM layers and applies reviewed corrections from `overrides/`.
3. `generator/` turns those layers and the LiDAR into streets, terrain, bridges, buildings and trees, and writes them to `out/tiles/`. It works procedurally, with nothing placed by hand. See [what the map estimates](generator/README.md#what-the-map-estimates).
4. `viewer/` loads the tiles in the browser and adds materials, lighting, controls, walking, cycling, driving and flying.

## Work streams

Work is split into three streams that can run in parallel. Each folder has a `README.md` that explains how it works, an `AGENTS.md` with instructions for agents and a `PROGRESS.md` of open and finished work.

| Stream | Folder | Job |
| --- | --- | --- |
| Generator | [`generator/`](generator/README.md), with `scripts/` | Turn any OSM and LiDAR data into the best 3D map it can |
| Modeller | [`overrides/`](overrides/README.md) | Correct or model specific places |
| Engine | [`viewer/`](viewer/README.md) | Improve driving, graphics, speed and controls |

To start an agent, name the stream and optionally a task, such as "do the next generator task".

A fix that helps many places belongs in Generator. A fix for one place belongs in Modeller.

### Run streams in parallel

Give each stream its own worktree, because every build replaces `data/build/` and `out/`. Run this from the repository root on macOS, with the stream's name in place of `generator`:

```sh
git worktree add ../map-generator -b generator
cp -Rc data out ../map-generator/
```

`cp -c` makes copies that take no extra disk space until a file changes.

## Project layout

| Directory | Purpose |
| --- | --- |
| `scripts/` | Shell commands for downloading data, building the map and packaging the viewer |
| [`overrides/`](overrides/README.md) | Local geographic corrections and review instructions for people and agents. Only reviewed entries affect the map. `docs/` holds the guides and plans, `rules/` the looks and districts, `tools/` the helpers for models, and `places/` a folder for each place. |
| [`generator/`](generator/README.md) | Python code for the boundary, terrain, streets, bridges, ground cover, objects and tiles |
| [`viewer/`](viewer/README.md) | JavaScript for the page, rendering, controls and driving |
| `data/` | Downloads in `raw/`, cached textures in `materials/`, intermediate files in `build/` and unused experiments in `archive/` |
| `out/` | Generated maps and GIS files |

Git ignores `data/` and `out/`. To reuse existing downloads, put `london.osm.pbf`, `dtm.tif` and `lidar-dsm/dsm.tif` in `data/raw/` and skip the download step.

### Development tools

`flake.nix` supplies curl, esbuild, GDAL, Osmium, uv and Three.js 0.187, and `flake.lock` pins their versions. Run `nix flake update nixpkgs` to update the tools. Add new project tools to `flake.nix` and document them here. Run all Python scripts and checks through `uv run`. Use `uv add` for Python dependencies. The build uses `uv run --locked` with `pyproject.toml`, which pins Python 3.15, and `uv.lock` to manage `.venv/`.

## Licence

| Part | Licence |
| --- | --- |
| Code in `generator/`, `viewer/`, `scripts/` and `overrides/tools/`, and `overrides/rules/building_types.json` | [MIT](LICENSE) |
| Hand-made models in `overrides/places/*/models/`, their scripts and GLB files | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Map corrections in `overrides/places/`, `overrides/rules/districts.geojson`, the built tiles, `roads.gpkg` and `streets.gpkg` | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), because they contain OSM data |
| `terrain.tif` | [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/), like the LiDAR it comes from |
| Text and pictures about the project | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Pictures of the map also need the OSM and Environment Agency credits below. |

A pull request is shared under the licence of the files it changes.

If you meet me in a pub on this map, you may buy me a pint. This is a wish, not a term of the licence.

## Sources and licences

[Environment Agency 1 m LiDAR composite](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) and [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) © Environment Agency copyright and/or database right 2022. All rights reserved. [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

Coordinates are converted with the [Ordnance Survey's OSTN15 grid](https://www.ordnancesurvey.co.uk/geodesy-positioning/coordinate-transformations/resources), converted by the [PROJ data collection](https://cdn.proj.org/uk_os_README.txt). Derived from work by Ordnance Survey. [2-Clause BSD licence](https://opensource.org/licenses/bsd-license.php).

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), licensed under the ODbL. [Greater London extract from Geofabrik](https://download.geofabrik.de/europe/united-kingdom/england/greater-london.html).

Some house fronts were read from street photos on [Mapillary](https://www.mapillary.com), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

Textures from [Poly Haven under CC0](https://polyhaven.com/license) include [Clean Asphalt](https://polyhaven.com/a/clean_asphalt), [Concrete Pavement 02](https://polyhaven.com/a/concrete_pavement_02), [Brown Mud Dry](https://polyhaven.com/a/brown_mud_dry), [Grass Ground](https://polyhaven.com/a/grass_ground), [Gravel Ground 01](https://polyhaven.com/a/gravel_ground_01) and [Square Cobblestone](https://polyhaven.com/a/square_cobblestone).

Wall textures also come from Poly Haven under CC0. They are [Brick Wall 09](https://polyhaven.com/a/brick_wall_09), [Sandstone Blocks 08](https://polyhaven.com/a/sandstone_blocks_08), [Concrete Wall 004](https://polyhaven.com/a/concrete_wall_004) and [Grey Plaster 02](https://polyhaven.com/a/grey_plaster_02).

Roof textures from Poly Haven under CC0 include [Gravel Stones](https://polyhaven.com/a/gravel_stones), [Bitumen](https://polyhaven.com/a/bitumen), [Roof Slates 02](https://polyhaven.com/a/roof_slates_02) and [Clay Roof Tiles 02](https://polyhaven.com/a/clay_roof_tiles_02). Terraces and planted roofs reuse the pavement and grass scans. The sky lighting uses [Canary Wharf](https://polyhaven.com/a/canary_wharf) under the same licence.
