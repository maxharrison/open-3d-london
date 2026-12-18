# map

A 3D model of central London built from OpenStreetMap data with headless Blender, plus a three.js viewer and a driving game.

## Run

The tiles are not in the repo. Build them first:

```
mkdir -p data
curl -L -o data/greater-london.osm.pbf https://download.geofabrik.de/europe/united-kingdom/england/greater-london-latest.osm.pbf
python3 tools/tiles.py
```

`tools/tiles.py` needs `nix` (it runs osmium-tool and Blender through `nix shell`). It writes `out/tiles/`.

Then serve the site:

```
cd out
python3 -m http.server 8766
```

Open http://127.0.0.1:8766/ for the viewer or http://127.0.0.1:8766/drive.html for the game.

Map data © OpenStreetMap contributors, ODbL.
