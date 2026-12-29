"""Put the models and building corrections of one place into a finished map, without building a piece.

It builds the cells around the place twice with the code that made the map, once without the place and once with it.
Only the files that differ between the two go into a new copy of the map. It stops where the ground would change,
unless --ground says that this is right, such as for a station that people walk down into."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from cells import CELL, ORIGIN, cell_of, load, pack_mesh, read_mesh, save, unpack

ROOT = Path.cwd()
# What stands this near to a cell can belong to it, in metres.
AROUND = 250
LAYERS = ("models", "buildings")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def read(path):
    """The value of index.js or models.js, with the call before it."""
    text = path.read_text()
    call = text[:text.index("(")]
    return call, json.loads(text[len(call) + 1:text.rindex(")")])


def write(path, call, value):
    path.write_text(f"{call}({json.dumps(value, separators=(',', ':'), allow_nan=False)})\n")


def spots(folder):
    """The points of the entries of a place."""
    found = []
    for path in folder.glob("*.geojson"):
        if path.stem == "furniture":
            # furniture.py puts these in.
            continue
        # The build leaves out what is not reviewed yet.
        entries = [entry for entry in json.loads(path.read_text())["features"]
                   if entry["properties"].get("reviewed", True)]
        if entries and path.stem not in LAYERS:
            sys.exit(f"{path.relative_to(ROOT)} changes the streets or the ground. Build the piece.")
        for entry in entries:
            props, shape = entry["properties"], entry["geometry"]
            if "bridge" in props:
                sys.exit(f"{entry['id']} is a bridge, which changes the deck of a road. Build the piece.")
            if shape:
                found.append(np.reshape(shape["coordinates"], (-1, 2)).mean(axis=0))
                found += [place[:2] for place in props.get("places", [])]
                found += [corner[:2] for ring in props.get("opens", []) for corner in ring]
                found += [corner for room in props.get("rooms", []) for corner in room["area"]]
            else:
                found.append(middle(entry["id"]))
    return found


def middle(key):
    """The middle of an element of the OSM extract, in British National Grid."""
    target = ROOT / "data/patch/element.osm.pbf"
    subprocess.run(["osmium", "getid", "-r", "data/raw/london.osm.pbf", key[0] + key.split("/")[1], "-O", "-o", target],
                   check=True, capture_output=True)
    text = subprocess.check_output(["osmium", "export", "-f", "geojson", target, "--geometry-types=polygon"])
    shape = json.loads(text)["features"][0]["geometry"]["coordinates"]
    while not isinstance(shape[0][0], (int, float)):
        shape = shape[0]
    lon, lat = np.mean(shape, axis=0)
    line = subprocess.check_output(["gdaltransform", "-s_srs", "EPSG:4326", "-t_srs", "EPSG:27700", "-output_xy"],
                                   input=f"{lon} {lat}\n", text=True)
    return [float(value) for value in line.split()[:2]]


def build(folder, code, places, first, last):
    """Build a block of cells with the code of the map and some places, and return the folder of its files."""
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "data").mkdir(parents=True)
    subprocess.run(["tar", "-x", "-C", folder], input=git("archive", code), check=True)
    for place, commit in places.items():
        path = f"overrides/places/{place}"
        shutil.rmtree(folder / path, ignore_errors=True)
        subprocess.run(["tar", "-x", "-C", folder], input=git("archive", commit, path), check=True)
    (folder / "data/raw").symlink_to(ROOT / "data/raw")
    # The block is a piece with a margin, like the pieces of the big map.
    script = folder / "generator/src/boundary.py"
    script.write_text(script.read_text().replace(
        "\nMARGIN = 1", f"\nPIECES['patch'] = {tuple(first)}, {tuple(last)}\nMARGIN = 1", 1))
    script = folder / "scripts/build.sh"
    script.write_text(script.read_text().replace("\n./scripts/viewer.sh", ""))
    with open(folder / "build.log", "w") as log:
        if subprocess.run(["bash", "./scripts/build.sh"], cwd=folder, stdout=log, stderr=log,
                          env=os.environ | {"AREA": "patch", "STRICT": "1"}).returncode:
            sys.exit(f"The build failed. See {folder / 'build.log'}")
    return folder / "out/tiles/patch"


def rings(path):
    """The outlines of the rows in a near file, in order. Models name buildings by their row."""
    return [np.concatenate(row[0]).round(1).tolist() for row in json.loads(load(path))[1]]


def cell_in(name):
    """The cell of a file, from its name. A tile of the ground is a quarter of a cell wide."""
    numbers = tuple(map(int, re.findall(r"\d+", name)[:2]))
    return tuple(number // 4 for number in numbers) if name[0].isdigit() else numbers


def carry(live, old, new, kinds):
    """Tile live of the map with the triangles that new has in place of those of old, or None where live has others. A
    small block is cut on its own grid, so its other triangles can lie a centimetre off."""
    before, after = (read_mesh(load(path), 2 * kinds) for path in (old, new))
    sizes, vertices, index, rest = unpack(load(live), 2 * kinds)
    if before[1] != after[1]:
        return None
    corners, groups, first = [vertices], [], len(vertices)
    for own, was, now in zip(np.split(index.reshape(-1, 3), np.cumsum(sizes)[:-1] // 3), before[0], after[0]):
        was, now = (Counter(map(tuple, group.reshape(-1, 9).tolist())) for group in (was, now))
        gone, kept = was - now, []
        for row, shape in zip(own, map(tuple, vertices[own].reshape(-1, 9).tolist())):
            if gone[shape] > 0:
                gone[shape] -= 1
            else:
                kept.append(row)
        if +gone:
            return None
        added = np.reshape(list((now - was).elements()), (-1, 3)).astype(int)
        corners.append(added)
        groups.append(np.concatenate([np.reshape(kept, (-1, 3)), np.arange(first, first + len(added)).reshape(-1, 3)]))
        first += len(added)
    index = np.concatenate(groups).astype(int).ravel()
    # Leave out the corners that nothing uses any more.
    used, index = np.unique(index, return_inverse=True)
    return pack_mesh([3 * len(group) for group in groups], np.concatenate(corners)[used], index.ravel()) + rest


def carry_sites(live, old, new):
    """The building sites of a cell with what new has more or less than old, or None where live has others."""
    live, old, new = (json.loads(load(path)) for path in (live, old, new))
    if any(site not in live for site in old if site not in new):
        return None
    found = [site for site in live if site in new or site not in old] + [site for site in new if site not in old]
    return json.dumps(found, separators=(",", ":")).encode()


def main(place, source, target, code, deep):
    folder = ROOT / "overrides/places" / place
    if not folder.is_dir():
        sys.exit(f"There is no {folder.relative_to(ROOT)}")
    if git("status", "--porcelain", "--", folder):
        sys.exit(f"Commit {folder.relative_to(ROOT)} first")
    if target.exists():
        sys.exit(f"{target} exists. Name a new folder.")
    call, index = read(source / "tiles/index.js")
    pieces = {(col, row): index["pieces"][piece] for col, row, piece, *_ in index["cells"]}
    (ROOT / "data/patch").mkdir(parents=True, exist_ok=True)
    points = np.array(spots(folder))
    corners = np.array([cell_of(point) for point in np.concatenate([points - AROUND, points + AROUND])])
    first, last = corners.min(axis=0).tolist(), corners.max(axis=0).tolist()
    cells = [(col, row) for col in range(first[0], last[0] + 1) for row in range(first[1], last[1] + 1)
             if (col, row) in pieces]
    if not cells:
        sys.exit(f"{place} lies outside the map")
    # built.json says which code made each piece, and which places were put in later.
    record = source / "built.json"
    built = json.loads(record.read_text()) if record.exists() else {"code": {}, "places": {}}
    code = code or built["code"].get(pieces[cells[0]])
    if not code:
        sys.exit(f"{record} does not say which code made the map. Give its commit with --code.")
    head = git("rev-parse", "HEAD").decode().strip()
    print(f"{len(cells)} cells around {place}, with the code of {code}")
    with ThreadPoolExecutor() as pool:
        before, after = pool.map(lambda job: build(ROOT / "data/patch" / job[0], code, job[1], first, last),
                                 (("before", built["places"]), ("after", built["places"] | {place: head})))

    names = {path.name for path in [*before.iterdir(), *after.iterdir()]} - {"piece.json"}
    changed = sorted(name for name in names if not (before / name).exists() or not (after / name).exists()
                     or (before / name).read_bytes() != (after / name).read_bytes())
    ground = [name for name in changed if not name.startswith(("near_", "far_", "model_", "street_"))]
    if ground and not deep:
        sys.exit(f"The ground changes in {len(ground)} files, such as {ground[0]}. Build the piece.")
    tiles, other = {}, []
    for name in ground:
        home = source / "tiles" / pieces[cell_in(name)] / name
        if (before / name).read_bytes() == home.read_bytes():
            continue
        if name[0].isdigit():
            tiles[name] = "tile", carry(home, before / name, after / name, len(index["kinds"]))
        elif name.startswith("sites_"):
            tiles[name] = "sites", carry_sites(home, before / name, after / name)
        if not tiles.get(name, (0, None))[1]:
            other.append(name)
    if other:
        sys.exit(f"The code does not give the ground of the map in {', '.join(other)}. Build the piece.")
    old, new = (json.loads((path / "piece.json").read_text()) for path in (before, after))
    if old.get("cranes") != new.get("cranes"):
        sys.exit("The cranes change, which only a build of the piece can put in.")
    # A model can stand at several places, and has a row for each.
    earlier, models = ({name: [row for row in value["models"] if row[0] == name] for name in value["gone"]}
                       for value in (old, new))
    moved = [name for name in sorted({*models, *earlier}) if models.get(name) != earlier.get(name)
             or new["gone"].get(name) != old["gone"].get(name)
             or any(f"model_{name}{end}.js" in changed for end in ("", "_far"))]
    for name in changed:
        if name.startswith("near_"):
            cell = tuple(map(int, name[5:-3].split("_")))
            # Other models name the buildings of a cell by their number.
            if rings(before / name) != rings(source / "tiles" / pieces[cell] / name):
                sys.exit(f"The buildings in {name} have another order than in the map. Build the piece.")
    if not changed and not moved:
        sys.exit(f"{place} changes nothing")

    # On macOS the copy takes no space until it changes.
    copy = ["/bin/cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"]
    subprocess.run([*copy, source, target], check=True)
    written = []

    def put(name, piece):
        shutil.copyfile(after / name, target / "tiles" / piece / name)
        written.append(f"{piece}/{name}")
    for name in changed:
        if name.startswith(("near_", "far_")) or name in ground:
            put(name, pieces[cell_in(name)])
        if name in tiles:
            save(target / "tiles" / pieces[cell_in(name)] / name, *tiles[name])
    list_call, listed = read(target / "tiles/models.js")
    for name in moved:
        rows = models.get(name, [])
        # A model belongs to the piece where it stands.
        home = pieces[cell_of(ORIGIN + np.multiply(rows[0][2:5:2], [1, -1]))] if rows else None
        for end in ("", "_far"):
            if (after / f"model_{name}{end}.js").exists():
                put(f"model_{name}{end}.js", home)
        rows = [[name, f"{home}/model_{name}", *row[2:9], new["gone"].get(name, {}), *row[10:]] for row in rows]
        at = next((i for i, row in enumerate(listed) if row[0] == name), len(listed))
        listed = [row for row in listed if row[0] != name]
        listed[at:at] = rows
        for piece in {*pieces.values()}:
            note(target / "tiles" / piece / "piece.json", name, piece, rows if piece == home else [],
                 {cell: own for cell, own in new["gone"].get(name, {}).items()
                  if pieces.get(tuple(map(int, cell.split("_")))) == piece}, written)
    if moved:
        write(target / "tiles/models.js", list_call, listed)
        written.append("models.js")
    # A taller building can raise the box of its cell.
    was, now = ({tuple(row[:2]): row[3:] for row in value["cells"]} for value in (old, new))
    raised = {cell: box for cell, box in now.items() if cell in pieces and box != was[cell]}
    if raised:
        rows = [row[:4] + raised.get(tuple(row[:2]), row[4:]) for row in index["cells"]]
        write(target / "tiles/index.js", call, index | {"cells": rows})
        written.append("index.js")
        for piece in {pieces[cell] for cell in raised}:
            path = target / "tiles" / piece / "piece.json"
            value = json.loads(path.read_text())
            value["cells"] = [row[:3] + raised.get(tuple(row[:2]), row[3:]) for row in value["cells"]]
            path.write_text(json.dumps(value))
            written.append(f"{piece}/piece.json")
    (target / "built.json").write_text(json.dumps(built | {"places": built["places"] | {place: head}}, indent=1) + "\n")
    compare(source / "tiles", target / "tiles", {*written})


def note(path, name, piece, rows, gone, written):
    """Change what a piece says about a model, for the next join of the pieces."""
    value = json.loads(path.read_text())
    models = [row for row in value["models"] if row[0] != name] + [row[:9] + [[]] + row[10:] for row in rows]
    kept = {key: own for key, own in value["gone"].items() if key != name} | ({name: gone} if gone or rows else {})
    if models != value["models"] or kept != value["gone"]:
        path.write_text(json.dumps(value | {"models": models, "gone": kept}))
        written.append(f"{piece}/piece.json")


def compare(source, target, written):
    """Prove that nothing else in the copy differs from the map."""
    files = {path.relative_to(folder).as_posix() for folder in (source, target) for path in folder.rglob("*")
             if path.is_file()}
    found = {name for name in files if not (source / name).exists() or not (target / name).exists()
             or (source / name).read_bytes() != (target / name).read_bytes()}
    if found - written:
        sys.exit(f"Other files changed too: {', '.join(sorted(found - written))}")
    print(f"{len(found)} of {len(files)} files differ from the map:")
    for name in sorted(found):
        print(f"  {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("place", help="a folder in overrides/places")
    parser.add_argument("source", type=Path, help="the finished map, a folder that holds tiles/")
    parser.add_argument("target", type=Path, help="the new copy")
    parser.add_argument("--code", help="the commit that built the map, where the map does not say it")
    parser.add_argument("--ground", action="store_true", help="let the place change the ground")
    options = parser.parse_args()
    main(options.place, options.source, options.target, options.code, options.ground)
