# City of London

Build a bare-earth terrain map with streets, pavements and cycle routes for the Square Mile.
The layers use British National Grid (EPSG:27700) in metres and follow the
[City of London boundary](https://www.openstreetmap.org/relation/51800).
There is no building layer.

## Build the map

Install [Nix](https://nixos.org/download/) and [hook direnv into your shell](https://direnv.net/docs/hook.html).
Run `direnv allow` once from the repository root. On subsequent visits, direnv
loads the tools from `shell.nix` automatically. Without direnv, run `nix-shell` instead.

Then download the data and build the map.

```sh
./scripts/download.sh
./scripts/build.sh
```

Open `out/map.html` in a browser to explore the 3D map offline. Drag to orbit,
right-drag or Shift-drag to pan, and scroll to zoom. On touchscreens, use one
finger to orbit and two to pan or pinch.
The mesh averages the 1 m terrain into roughly 4 m cells. Roads follow the ground.

Open `out/map.png` for the static map. Both views use the same corrected terrain
at true vertical scale. Zoom in to see individual lanes and crossings.
The original elevations remain in `out/terrain.tif`.

Run `./scripts/build.sh` again to rebuild from local data. Run the download
script again to refresh the inputs. The London road extract changes over time.

## Streets

`scripts/streets.py` uses Shapely to turn OpenStreetMap lines and areas into
polygons. Dark grey shows roads, sand shows pavements and pedestrian areas,
and teal shows cycle lanes and tracks. Steps are darker than paths. White
lines show crossings and indicative centre markings.

Road widths come from `width`, then `lanes` at 3.3 m per lane, then road class.
Side-specific tags place pavements and cycle lanes relative to the way direction.
Where pavement tags are missing, the build assumes pavements on both sides
except on service roads. It skips inferred strips on sides tagged `no` or
`separate` and draws individually mapped paths. Widths and markings are estimates.
The viewer drapes these surfaces over the mesh at two pixels per metre.
It skips tunnels and indoor routes. Bridges follow the terrain.

## Terrain correction

`scripts/smooth.py` uses Rasterio and SciPy to estimate street level from nearby
road centrelines, giving more weight to closer streets. It raises local dips
to 1 m below the lower of that estimate and the surrounding ground level
in a 91 m window. Road samples stay unchanged. This can also fill genuine
excavations and sunken courtyards, so use the original GeoTIFF for measurements.

## Files and tools

- `shell.nix` pins the project tools. Add new tools here and document them in this README.
- `viewer.html` defines the 3D view. The build embeds Three.js and OrbitControls from Nix, the elevation grid and the road image into `out/map.html`.
- `scripts/download.sh` uses curl to fetch the elevation grid and Greater London map extract.
- `scripts/build.sh` uses Osmium to extract the boundary and nearby map features. GDAL clips both layers, reprojects the roads and draws the preview.
- `data/` holds downloads and intermediate files. Git ignores this directory and `out/`.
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
