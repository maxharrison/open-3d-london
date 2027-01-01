"""Show a model in a finished map, without a build. MODELS.md says when a real build is still needed.

uv run --locked overrides/tools/preview.py overrides/places/<area>/models/<name>.py --map <folder with a finished out/ and data/raw/>

It runs the script, writes the new hashes into models.geojson, puts the model into a map of its own in data/preview/ and
photographs it from the front, the back, above and the street on one sheet. The finished map is only read, so several
agents can use the same one. Without a script, it photographs the map as it is, from each --view."""

import argparse
import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import warnings
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "generator/src"))

import numpy as np
import rasterio
import shapely as s
from rasterio.errors import NotGeoreferencedWarning
from rasterio.io import MemoryFile

from cells import CELL, ORIGIN, TILE, cell_of, load, read_mesh, save
from models import LIMITS, listed, triangles

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
SIZE = 1000, 700
# These lie this much above the bare ground.
PAVED, PAVING = ("plaza", "pavement", "asphalt_path", "setts", "cobbles"), .14
CLEAN = "<style>body > :not(canvas) { display: none !important }</style>"


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def value(path):
    """What a file of the finished map passes to the page."""
    text = path.read_text()
    return json.loads(text[text.index("(") + 1:text.rindex(")")])


def sandbox(folder):
    """What keeps the script of a model away from the network and from your files. Only macOS has it."""
    if sys.platform != "darwin":
        return []
    python = Path(sys.executable).resolve().parents[1]
    places = {"PLACE": folder, "OVERRIDES": ROOT / "overrides", "PYTHON": python, "VENV": sys.prefix}
    return ["/usr/bin/sandbox-exec", "-f", ROOT / "overrides/tools/model.sb",
            *(part for name, path in places.items() for part in ("-D", f"{name}={Path(path).resolve()}"))]


def rebuild(script):
    """Run the script of a model and return the entries that use its files, with new hashes."""
    started, folder = time.time(), script.parents[1]
    # The script does not see the environment either, which can hold keys.
    subprocess.run([*sandbox(folder), sys.executable, script], cwd=ROOT / "overrides", check=True,
                   env={"PYTHONPATH": str(ROOT / "overrides/tools"), "PYTHONDONTWRITEBYTECODE": "1"})
    path = folder / "models.geojson"
    text, entries = path.read_text(), []
    for feature in json.loads(text)["features"]:
        props = feature["properties"]
        # A script can write several models. Take those that it has just written.
        if (folder / props["file"]).stat().st_mtime < started - 1:
            continue
        for file, key in (("file", "sha256"), ("far", "far_sha256")):
            if file in props:
                text = text.replace(f'"{props[key]}"', f'"{sha256((folder / props[file]).read_bytes()).hexdigest()}"')
        entries.append(feature)
    path.write_text(text)
    return folder, entries


def outlines(ids, raw, out):
    """The polygons of OSM objects in British National Grid."""
    if not ids:
        return {}
    part = out / "part.osm.pbf"
    subprocess.run(["osmium", "getid", "-r", raw / "london.osm.pbf", *(key[0] + key.split("/")[1] for key in ids),
                    "-O", "-o", part], check=True)
    shapes = subprocess.run(["osmium", "export", part, "-f", "geojson", "-u", "type_id", "--geometry-types=polygon"],
                            stdout=subprocess.PIPE, check=True).stdout
    # Fail instead of falling back to a rougher conversion.
    env = os.environ | {"PROJ_USER_WRITABLE_DIRECTORY": str((raw / "proj").resolve()), "PROJ_ONLY_BEST_DEFAULT": "YES"}
    grid = subprocess.run(["ogr2ogr", "-f", "GeoJSON", "-t_srs", "EPSG:27700", "/vsistdout/", "/vsistdin/"],
                          input=shapes, stdout=subprocess.PIPE, env=env, check=True).stdout
    result = {}
    for feature in json.loads(grid)["features"]:
        # osmium numbers an area as twice the ID of its way, or as twice the ID of its relation and one.
        number = int(str(feature["id"]).lstrip("a"))
        result[("relation/" if number % 2 else "way/") + str(number // 2)] = s.geometry.shape(feature["geometry"])
    return result


class Finished:
    """The map that is only read."""
    def __init__(self, folder):
        self.tiles = folder / "out/tiles"
        self.index, self.models = value(self.tiles / "index.js"), {row[0]: row for row in value(self.tiles / "models.js")}
        self.cells = {(cell[0], cell[1]): self.tiles / self.index["pieces"][cell[2]] for cell in self.index["cells"]}

    def folder(self, cell, point):
        if cell not in self.cells:
            sys.exit(f"The finished map does not reach E{point[0]:.0f} N{point[1]:.0f}")
        return self.cells[cell]

    def buildings(self, shape, touching=False):
        """The rows of the buildings in an outline, or touching it, as (cell, number, ground level)."""
        found, near = [], shape.buffer(.3)
        # A building is in the cell of its middle, so a large one can reach in from the cell beside it.
        west, south, east, north = shape.buffer(150).bounds
        first, last = cell_of((west, north)), cell_of((east, south))
        for cell in self.cells:
            if not all(low <= at <= high for low, at, high in zip(first, cell, last)):
                continue
            corner = ORIGIN + np.multiply(cell, CELL) * [1, -1]
            for number, row in enumerate(json.loads(load(self.cells[cell] / f"near_{cell[0]}_{cell[1]}.js"))[1]):
                ring, *holes = [np.reshape(ring, (-1, 2)) * [1, -1] + corner for ring in row[0]]
                if len(ring) > 2:
                    solid = s.Polygon(ring, [hole for hole in holes if len(hole) > 2]).buffer(0)
                    if near.intersects(solid) if touching else near.contains(solid.representative_point()):
                        found.append((cell, number, row[3]))
        return found

    def ground(self, point):
        """The bare ground at a point, going by the surface that lies on it."""
        away = (np.array(point) - ORIGIN) * [1, -1]
        col, row = (away // TILE).astype(int)
        folder, kinds = self.folder(cell_of(point), point), self.index["kinds"]
        groups, _ = read_mesh(load(folder / f"{col}_{row}_1.js"), 2 * len(kinds))
        spot = away - [col * TILE, row * TILE]
        for kind, group in zip(kinds, groups):
            if kind in ("kerb", "structure") or not len(group):
                continue
            a, b, c = np.moveaxis(group / 100, 1, 0)
            whole = cross(b - a, c - a)
            with np.errstate(all="ignore"):
                u, v = cross(spot - a[:, :2], c - a) / whole, cross(b - a, spot - a[:, :2]) / whole
            for i in np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1)):
                height = a[i, 2] + u[i] * (b[i, 2] - a[i, 2]) + v[i] * (c[i, 2] - a[i, 2])
                return float(height) - (PAVING if kind in PAVED else 0)
        sys.exit(f"The finished map has no ground at E{point[0]:.0f} N{point[1]:.0f}")


def place(folder, entry, finished, raw, out, far):
    """Write the files of a model and return its rows for models.js."""
    props, name = entry["properties"], entry["id"].removeprefix("local:model-")
    for file, limit in (("file", "landmark"), ("far", "far")):
        if file in props:
            path = folder / props[file]
            count, size = len(triangles(path)), path.stat().st_size
            over = count > LIMITS[limit][0] or size > LIMITS[limit][1]
            print(f"{path.name}: {count} triangles, {size} bytes{', OVER THE LIMIT' if over else ''}")
            shown = folder / props["far"] if far and "far" in props else path
            save(out / f"model_{name}{'_far' if file == 'far' else ''}.js", "model", shown.read_bytes())
    model = {"file": folder / props["file"], "barriers": props.get("barriers", [])} | ({"far": folder / props["far"]} if "far" in props else {})
    kind = 1 if "bridge" in props else 2 if "alone" in props else 0
    under = list(props.get("replaces", props.get("on", {})))
    shapes = outlines(under, raw, out)
    found = {key: finished.buildings(shape) for key, shape in shapes.items()}
    hidden = {}
    if "on" not in props:
        for cell, number, _ in {spot for spots in found.values() for spot in spots}:
            hidden.setdefault("{}_{}".format(*cell), []).append(number)
    places = props.get("places") or [[*entry["geometry"]["coordinates"], 0]]
    before = finished.models.get(name if len(places) == 1 else f"{name}-1")
    if not hidden and before:
        hidden = before[9]
    rows = []
    for number, spot in enumerate(places, 1):
        level = props.get("level", "ground")
        if kind == 1 or level == "sea":
            level = 0
        elif kind == 0:
            # A model on or instead of a building stands as high as the largest of them.
            sizes = sorted((key for key in found if found[key]), key=lambda key: -shapes[key].area)
            chosen = props.get("ground", sizes[0] if sizes else None)
            level = found[chosen][0][2] if found.get(chosen) else before[3] if before else finished.ground(spot[:2])
        elif level == "ground":
            level = finished.ground(spot[:2])
        row = listed(out, name, model, spot, level, kind)
        row[9] = hidden
        rows.append([name + (f"-{number}" if len(places) > 1 else ""), *row[1:]])
        if number == 1:
            print(f"{name}: stands at {level:.2f} m, hides {sum(map(len, hidden.values()))} buildings")
    return rows


def clear(finished, rows, footprint, view):
    """The rows of a map without the buildings and models between a model and the camera of a view."""
    east, north, _, x, _, south = map(float, view.split(","))
    inner = footprint.buffer(-1)
    gap = s.union(footprint if inner.is_empty else inner, s.Point(east + x, north - south).buffer(3)).convex_hull
    others = [row for row in rows[1:] if row[7] == 1 or gap.distance(s.Point(ORIGIN + [row[2], -row[4]])) > row[6]]
    hidden = {cell: set(numbers) for cell, numbers in rows[0][9].items()}
    for cell, number, _ in finished.buildings(gap, touching=True):
        hidden.setdefault("{}_{}".format(*cell), set()).add(number)
    return [[*rows[0][:9], {cell: sorted(numbers) for cell, numbers in hidden.items()}, *rows[0][10:]], *others]


def overlay(finished, rows, out):
    """A map of its own that borrows everything but the models from the finished one."""
    tiles = out / "tiles"
    borrowed = {tiles / path.name: path for path in finished.tiles.iterdir() if path.name != "models.js"} | {
        out / path.name: path for path in finished.tiles.parent.iterdir() if path.is_dir() and path != finished.tiles}
    for link, path in borrowed.items():
        link.unlink(missing_ok=True)
        link.symlink_to(path.resolve())
    (tiles / "models.js").write_text(f"document.currentScript.loadLayer({json.dumps(rows)})\n")
    (out / "map.html").write_text((finished.tiles.parent / "map.html").read_text() + CLEAN)


def cameras(row, path, front):
    """The footprint of a model and its fixed views, each with a target and the camera's offset from it to the east, up
    and to the south."""
    solid = triangles(path)
    solid = solid[solid[..., 1].max(axis=1) > 0]
    low, high = solid.min(axis=(0, 1)), solid.max(axis=(0, 1))
    turn = np.radians(-row[5])
    turned = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
    x, z = (low + high)[[0, 2]] / 2 @ turned
    corner = ORIGIN + np.array([row[2], -row[4]])
    footprint = s.MultiPoint(corner + solid[..., [0, 2]].reshape(-1, 2) @ turned * [1, -1]).convex_hull
    ground = row[3] if row[7] != 1 and row[3] else max(0, low[1])
    target = f"{ORIGIN[0] + row[2] + x:.1f},{ORIGIN[1] - row[4] - z:.1f},{ground + 1:.1f}"
    size = max(np.hypot(*(high - low)[[0, 2]]), 1.6 * high[1], 12)
    way = np.radians(front)

    # The page always looks at the ground, so only a camera this far away has the top in its picture.
    back = max(1.35 * size, 3.1 * high[1])

    def seen(turn, away, up):
        angle = way + np.radians(turn)
        return f"{target},{np.sin(angle) * away:.1f},{up:.1f},{-np.cos(angle) * away:.1f}"
    return footprint, {"front": seen(0, back, .35 * size), "back": seen(180, back, .35 * size),
                       "above": seen(20, .5 * size, 1.5 * size), "street": seen(35, .55 * size + 12, 2)}


class Browser:
    """One headless Chrome for all views. It takes commands through a pipe."""
    flags = ("--mute-audio",)

    def __enter__(self):
        self.profile = tempfile.TemporaryDirectory()
        read, self.write = os.pipe()
        self.read, write = os.pipe()
        # Chrome reads commands from file 3 and answers on file 4.
        self.chrome = subprocess.Popen(["bash", "-c", f'exec "$@" 3<&{read} 4>&{write}', "bash", CHROME, "--headless=new",
                                        f"--user-data-dir={self.profile.name}", "--no-first-run", "--hide-scrollbars",
                                        "--allow-file-access-from-files", "--remote-debugging-pipe", *self.flags],
                                       pass_fds=(read, write), stderr=subprocess.DEVNULL)
        os.close(read), os.close(write)
        self.count, self.rest = 0, b""
        target = self("Target.createTarget", url="about:blank")["targetId"]
        self.tab = self("Target.attachToTarget", targetId=target, flatten=True)["sessionId"]
        self("Emulation.setDeviceMetricsOverride", self.tab, width=SIZE[0], height=SIZE[1], deviceScaleFactor=1, mobile=False)
        return self

    def __exit__(self, *_):
        self.chrome.terminate()
        self.chrome.wait()
        self.profile.cleanup()

    def __call__(self, method, tab=None, **params):
        self.count += 1
        message = {"id": self.count, "method": method, "params": params} | ({"sessionId": tab} if tab else {})
        os.write(self.write, json.dumps(message).encode() + b"\0")
        while True:
            while b"\0" not in self.rest:
                self.rest += os.read(self.read, 1 << 20) or sys.exit("Chrome has stopped")
            line, self.rest = self.rest.split(b"\0", 1)
            answer = json.loads(line)
            if answer.get("id") == self.count:
                if "error" in answer:
                    sys.exit(f"{method}: {answer['error']['message']}")
                return answer["result"]

    def look(self, page, view):
        """Photograph a view, once the page shows all it has for it."""
        self("Page.navigate", self.tab, url="about:blank")
        self("Page.navigate", self.tab, url=f"{page.as_uri()}#{view}")
        started, still = time.time(), 0
        while still < 3:
            if time.time() - started > 60:
                sys.exit("The map did not load")
            time.sleep(.15)
            ready = self("Runtime.evaluate", self.tab, expression="document.body?.dataset.ready === 'true'")["result"].get("value")
            still = still + 1 if ready else 0
        raw = base64.b64decode(self("Page.captureScreenshot", self.tab, format="png")["data"])
        with MemoryFile(raw) as file, file.open() as picture:
            return picture.read([1, 2, 3])


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("script", type=Path, nargs="?", help="the script of the model. Without it, --view shows the map as it is")
    parser.add_argument("--map", type=Path, required=True, help="a worktree with a finished out/ and data/raw/")
    parser.add_argument("--front", type=float, default=180, help="where the front looks, in degrees clockwise from north")
    parser.add_argument("--view", action="append", default=[], help="another view: easting,northing,height,east,up,south")
    parser.add_argument("--far", action="store_true", help="show the simple file from close by")
    options = parser.parse_args()
    warnings.simplefilter("ignore", NotGeoreferencedWarning)
    started = time.time()
    if not options.script and not options.view:
        sys.exit("Give the script of a model, or a --view of the map as it is")
    folder, entries = rebuild(options.script.resolve()) if options.script else (None, [])
    if options.script and not entries:
        sys.exit("The script wrote no file that an entry of models.geojson names")
    finished = Finished(options.map)
    out = Path("data/preview") / (options.script.stem if options.script else "map")
    (out / "tiles/preview").mkdir(parents=True, exist_ok=True)
    rows = [row for entry in entries for row in place(folder, entry, finished, options.map / "data/raw", out / "tiles/preview", options.far)]
    for row in rows:
        row[1] = f"preview/{row[1].split('/')[1]}"
    rows += [row for name, row in finished.models.items() if name not in {row[0] for row in rows}]
    placed, pictures = time.time(), []
    footprint, views = cameras(rows[0], folder / entries[0]["properties"]["file"], options.front) if entries else (None, {})
    views |= {f"view {number}": view for number, view in enumerate(options.view, 1)}
    with Browser() as browser:
        for name, view in views.items():
            # In a dense street, the neighbours would stand in the way of these.
            free = name in ("front", "back", "street")
            overlay(finished, clear(finished, rows, footprint, view) if free else rows, out)
            pictures.append(browser.look((out / "map.html").resolve(), view))
    pictures += [np.zeros_like(pictures[0])] * (len(pictures) % 2)
    sheet = np.concatenate([np.concatenate(pair, axis=2) for pair in zip(pictures[::2], pictures[1::2])], axis=1)
    path = out / "sheet.jpg"
    with rasterio.open(path, "w", driver="JPEG", width=sheet.shape[2], height=sheet.shape[1], count=3, dtype="uint8") as file:
        file.write(sheet)
    print(f"{path}: {', '.join(views)}. Model {placed - started:.1f} s, pictures {time.time() - placed:.1f} s")


if __name__ == "__main__":
    main()
