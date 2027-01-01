"""Put the models and building corrections of one place into a finished map, without building a piece.

It builds the cells around the place twice with the code that made the map, once without the place and once with it.
Only the files that differ between the two go into a new copy of the map. It stops where the ground would change,
unless --ground says that this is right, such as for a station that people walk down into."""

import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
import rasterio
import shapely as s
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components

import far
from cells import CELL, ORIGIN, TILE, cell_of, load, pack_mesh, read_mesh, save, unpack

ROOT = Path.cwd()
# What stands this near to a cell can belong to it, in metres.
AROUND = 250
LAYERS = ("models", "buildings")
# A place changes the ground no further than this from its entries. Beyond it, two builds can cut the same ground in
# another way.
REACH = 100
# A triangle this small is only a leftover of the cutting, in square centimetres.
SLIVER = 50
# Old ground this small can stay under the new one, in square centimetres.
REMNANT = 400
# The height of a storey on a building site.
FLOOR = 3.5


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def read(path):
    """The value of index.js or models.js, with the call before it."""
    text = path.read_text()
    call = text[:text.index("(")]
    return call, json.loads(text[len(call) + 1:text.rindex(")")])


def write(path, call, value):
    path.write_text(f"{call}({json.dumps(value, separators=(',', ':'), allow_nan=False)})\n")


def spots(folder, deep):
    """The points of the entries of a place."""
    found = []
    for path in folder.glob("*.geojson"):
        if path.stem == "furniture":
            # furniture.py puts these in.
            continue
        # The build leaves out what is not reviewed yet.
        entries = [entry for entry in json.loads(path.read_text())["features"]
                   if entry["properties"].get("reviewed", True)]
        if entries and path.stem not in LAYERS and not (deep and path.stem == "areas"):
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
    # The page, the trains and the names of the shops are for the whole map.
    script.write_text(script.read_text().replace("\n./scripts/viewer.sh", "").replace(
        "\nuv run --locked generator/src/lines.py", "").replace("\nuv run --locked generator/src/surface.py", "").replace(
        "\nuv run --locked generator/src/shops.py", ""))
    with open(folder / "build.log", "w") as log:
        if subprocess.run(["bash", "./scripts/build.sh"], cwd=folder, stdout=log, stderr=log,
                          env=os.environ | {"AREA": "patch", "STRICT": "1"}).returncode:
            sys.exit(f"The build failed. See {folder / 'build.log'}")
    return folder / "out/tiles/patch"


def differ(live, old, new, key=json.dumps):
    """The things in live with what new has more or less than old."""
    was, now = ({key(thing) for thing in things} for things in (old, new))
    return [thing for thing in live if key(thing) in now or key(thing) not in was] + [
        thing for thing in new if key(thing) not in was]


def plain(value):
    """A value as it is after a way through a file."""
    return json.loads(json.dumps(value))


def aligned(live, old):
    """Whether two near files have the same buildings in the same order."""
    def spot(row):
        return np.append(np.reshape(row[0][0], (-1, 2)).mean(axis=0), row[3])
    return len(live[1]) == len(old[1]) and all(a[6] == b[6] and np.abs(spot(a) - spot(b)).max() < .5
                                               for a, b in zip(live[1], old[1]))


def full(data, row):
    """All of a row, with its style and its facade instead of their numbers."""
    front = data[3][row[7]] if row[7] >= 0 else None
    return json.dumps([row[:5], data[0][row[5]], row[6], front and [data[0][front[0]], *front[1:]], row[8:]])


def steps(old, new):
    """What to do with the rows of old to get those of new."""
    return SequenceMatcher(None, [full(old, row) for row in old[1]], [full(new, row) for row in new[1]],
                           autojunk=False).get_opcodes()


def adopt(found, data, row):
    """A row of data with the numbers that its style and its facade have in found."""
    def number(value, known):
        if value not in known:
            known.append(value)
        return known.index(value)
    row = list(row)
    row[5] = number(data[0][row[5]], found[0])
    if row[7] >= 0:
        base, *front = data[3][row[7]]
        row[7] = number([number(data[0][base], found[0]), *front], found[3])
    return row


def merge(live, old, new):
    """The near file of the map with what new has more or less than old, where the map has the rows of old. Styles and
    facades have a number in each file, and plant, doors and stacks name their row."""
    found = plain(live)
    found[1], found[2], found[4], found[5] = [], {}, {}, {}
    found[6] = differ(live[6], old[6], new[6], key=lambda tree: tuple(tree[:2]))
    for tag, i, j, m, n in steps(old, new):
        for step, k in enumerate(range(m, n)):
            at = str(len(found[1]))
            found[1].append(live[1][i + step] if tag == "equal" else adopt(found, new, new[1][k]))
            for part in (2, 4, 5):
                value = new[part].get(str(k))
                if tag == "equal" and old[part].get(str(i + step)) == value:
                    value = live[part].get(str(i + step))
                if value is not None:
                    found[part][at] = value
    return found


def fit(live, old, new):
    """The same as merge where the map has other rows than old, because it splits a building in another way. Also the
    number that each row of live gets, or None, and the numbers of the rows that stand for each row of new."""
    outlines = [s.polygons(np.reshape(row[0][0], (-1, 2))).buffer(0) for row in old[1]]

    def twin(row):
        """The row of old with the same building at the same place and height."""
        outline, best = s.polygons(np.reshape(row[0][0], (-1, 2))).buffer(0), (0, None)
        for k, other in enumerate(old[1]):
            if other[6] == row[6] and (common := outline.intersection(outlines[k]).area) > 0:
                tall = min(row[2], other[2]) - max(row[1], other[1])
                share = common / outline.union(outlines[k]).area * (max(tall, 0) / (row[2] - row[1]) + .01)
                best = max(best, (share, k), key=lambda pair: pair[0])
        return best[1]
    stays = {i + step: m + step for tag, i, j, m, n in steps(old, new) if tag == "equal" for step in range(j - i)}
    found = plain(live)
    found[1], found[2], found[4], found[5] = [], {}, {}, {}
    found[6] = differ(live[6], old[6], new[6], key=lambda tree: tuple(tree[:2]))
    numbers, places = [], [[] for _ in new[1]]

    def add(row, data, number):
        for part in (2, 4, 5):
            if str(number) in data[part]:
                found[part][str(len(found[1]))] = data[part][str(number)]
        found[1].append(row)
        return len(found[1]) - 1
    for number, row in enumerate(live[1]):
        other = twin(row)
        if other is not None and other not in stays:
            numbers.append(None)
            continue
        numbers.append(add(row, live, number))
        if other is not None:
            places[stays[other]].append(numbers[-1])
    for number in sorted({*range(len(new[1]))} - {*stays.values()}):
        places[number].append(add(adopt(found, new, new[1][number]), new, number))
    return found, numbers, places


def frames(tiles, pieces, cell):
    """The bare floors above the walls of a building site, which only the far file holds as blocks."""
    found = []
    for col in range(cell[0] - 1, cell[0] + 2):
        for row in range(cell[1] - 1, cell[1] + 2):
            if (col, row) not in pieces:
                continue
            for site in json.loads(load(tiles / pieces[col, row] / f"sites_{col}_{row}.js")):
                for ring, _, base, _, clad, floors, _ in site[2]:
                    ring = np.reshape(ring, (-1, 2)) + np.multiply((col - cell[0], row - cell[1]), CELL)
                    middle = ring.mean(0)
                    if floors > clad and (middle >= 0).all() and (middle < CELL).all():
                        found.append([[ring.round(2).ravel().tolist()], base + clad * FLOOR, base + floors * FLOOR,
                                      base, 1, "C", 0, -1, "", (floors - clad) * FLOOR, 0])
    return found


def blocks(near, hidden, bare):
    rows = [row for number, row in enumerate(near[1]) if number not in hidden]
    return far.blocks(rows + [[*row[:5], len(near[0]), *row[6:]] for row in bare], [*near[0], far.CONCRETE], near[3])


def cell_in(name):
    """The cell of a file, from its name. A tile of the ground is a quarter of a cell wide."""
    numbers = tuple(map(int, re.findall(r"\d+", name)[:2]))
    return tuple(number // 4 for number in numbers) if name[0].isdigit() else numbers


def carry(live, old, new, kinds):
    """Tile live of the map with the triangles that new has in place of those of old, or None where live has others. A
    small block is cut on its own grid, so its other triangles can lie a centimetre off. The rails along the water can
    lie further off, so they change as a whole in every square of 2 m where something changes."""
    def squares(shapes):
        return {*map(tuple, (np.reshape(shapes, (-1, 3, 3))[..., :2].mean(axis=1) // 200).tolist())}
    before, after = (read_mesh(load(path), 2 * len(kinds)) for path in (old, new))
    sizes, vertices, index, rest = unpack(load(live), 2 * len(kinds))
    if before[1] != after[1]:
        return None
    corners, groups, first = [vertices], [], len(vertices)
    for number, own in enumerate(np.split(index.reshape(-1, 3), np.cumsum(sizes)[:-1] // 3)):
        was, now = (Counter(map(tuple, tile[0][number].reshape(-1, 9).tolist())) for tile in (before, after))
        here = Counter(map(tuple, vertices[own].reshape(-1, 9).tolist()))
        if was - now - here and number == len(kinds) + kinds.index("structure"):
            where = squares([*(was - now), *(now - was)])
            was = Counter({shape: count for shape, count in here.items() if squares([shape]) & where})
            now = Counter({shape: count for shape, count in now.items() if squares([shape]) & where})
        gone, kept = was - now, []
        if gone - here:
            # Where the block cuts the same ground into other triangles, all of them change together.
            own_way, block_way = alike(here - was, was - here, gone)
            gone, now = gone - block_way + own_way, now + (block_way & now)
        for row, shape in zip(own, map(tuple, vertices[own].reshape(-1, 9).tolist())):
            if gone[shape] > 0:
                gone[shape] -= 1
            else:
                kept.append(row)
        # A sliver that only the block has leaves no gap that anybody sees.
        if any(s.area(s.polygons(np.reshape(shape, (3, 3))[:, :2])) > REMNANT for shape in +gone):
            return None
        added = np.reshape(list((now - was).elements()), (-1, 3)).astype(int)
        corners.append(added)
        groups.append(np.concatenate([np.reshape(kept, (-1, 3)), np.arange(first, first + len(added)).reshape(-1, 3)]))
        first += len(added)
    index = np.concatenate(groups).astype(int).ravel()
    # Leave out the corners that nothing uses any more.
    used, index = np.unique(index, return_inverse=True)
    return pack_mesh([3 * len(group) for group in groups], np.concatenate(corners)[used], index.ravel()) + rest


def alike(live, block, gone):
    """The triangles that only the map has and those that only the block has, in the places where one of them goes. Both
    cover the same ground there."""
    shapes = [*live, *block]
    if not live or not block:
        return Counter(), Counter()
    plans = s.polygons(np.reshape(shapes, (-1, 3, 3))[..., :2])
    flat = s.area(plans) > 1
    plans = np.where(flat, plans, s.linestrings(np.reshape(shapes, (-1, 3, 3))[..., :2]))
    a, b = s.STRtree(plans[:len(live)]).query(plans[len(live):], predicate="intersects")
    a = a + len(live)
    common = s.intersection(plans[a], plans[b])
    # Two triangles side by side have an edge in common, but a wall and its twin have no area at all.
    same = np.where(flat[a] & flat[b], s.area(common) > 1, s.length(common) > 5)
    a, b = a[same], b[same]
    label = connected_components(coo_array((np.ones(len(a)), (a, b)), shape=(len(shapes),) * 2), directed=False)[1]
    size = s.area(plans)
    ours, theirs = (np.bincount(label[part], size[part], len(plans)) for part in (
        slice(len(live)), slice(len(live), None)))
    found = {label[len(live) + k] for k, shape in enumerate(block) if gone[shape] > 0}
    # Both have to cover as much ground, or a hole would be left.
    found = {k for k in found if (label[:len(live)] == k).any()
             and abs(ours[k] - theirs[k]) < SLIVER + .02 * theirs[k]}
    picked = [Counter({shape: part[shape] for k, shape in enumerate(part) if label[k + start] in found})
              for part, start in ((live, 0), (block, len(live)))]
    return picked[0], picked[1]


def carry_sites(live, old, new):
    """The building sites of a cell with what new has more or less than old, or None where live has others."""
    live, old, new = (json.loads(load(path)) for path in (live, old, new))

    def spot(site):
        return s.multipoints(np.reshape(site[0][0], (-1, 3))[:, [0, 2]]).bounds
    for site in [site for site in old if site not in new and site not in live]:
        # The ground at its edge can have another height in the map.
        twins = [other for other in live if other not in old and np.allclose(spot(other), spot(site), atol=.05)]
        if len(twins) != 1:
            return None
        live.remove(twins[0])
        old.remove(site)
    return pack(differ(live, old, new))


def carry_street(live, old, new):
    """The street furniture of a cell with what new has more or less than old. Each thing has four numbers."""
    live, old, new = ({kind: np.reshape(numbers, (-1, 4)).tolist() for kind, numbers in json.loads(load(path)).items()}
                      for path in (live, old, new))
    kinds = sorted({*live, *new})
    found = {kind: differ(live.get(kind, []), old.get(kind, []), new.get(kind, [])) for kind in kinds}
    return pack({kind: np.ravel(things).tolist() for kind, things in found.items() if things})


def repaint(target, before, after, pieces, cells):
    """Change the overhead picture of each piece where it differs between the two builds, and return the files."""
    was, now = (rasterio.open(path / "map.png").read() for path in (before, after))
    size, (left, top), written = 2 * CELL, np.min(cells, axis=0), []
    for piece in sorted({pieces[cell] for cell in cells}):
        path = target / piece / "map.png"
        with rasterio.open(path) as src:
            picture = src.read()
        corner, dirty = np.min([cell for cell, name in pieces.items() if name == piece], axis=0), False
        for col, row in (cell for cell in cells if pieces[cell] == piece):
            part, own = (np.s_[:, (row - y) * size:(row - y + 1) * size, (col - x) * size:(col - x + 1) * size]
                         for x, y in ((left, top), corner))
            changed = (was[part] != now[part]).any(axis=0)
            picture[own][:, changed] = now[part][:, changed]
            dirty |= changed.any()
        if dirty:
            with rasterio.open(path, "w", driver="PNG", count=3, width=picture.shape[2], height=picture.shape[1],
                               dtype="uint8") as dst:
                dst.write(picture)
            written.append(f"{piece}/map.png")
    return written


def pack(value):
    return json.dumps(value, separators=(",", ":"), allow_nan=False).encode()


def main(place, source, target, code, deep, fix=None, again=False):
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
    points = np.array(spots(folder, deep))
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
    before, after = (ROOT / "data/patch" / name / "out/tiles/patch" for name in ("before", "after"))
    if not again:
        with ThreadPoolExecutor() as pool:
            before, after = pool.map(lambda job: build(ROOT / "data/patch" / job[0], job[1], job[2], first, last),
                                     (("before", code, built["places"]),
                                      ("after", fix or code, built["places"] | {place: head})))

    names = {path.name for path in [*before.iterdir(), *after.iterdir()]} - {"piece.json", "map.png"}
    changed = sorted(name for name in names if not (before / name).exists() or not (after / name).exists()
                     or (before / name).read_bytes() != (after / name).read_bytes())

    def near_by(name):
        """Whether a tile changes near an entry of the place."""
        was, now = (Counter((number, *shape) for number, group in enumerate(read_mesh(
            load(path / name), 2 * len(index["kinds"]))[0]) for shape in group.reshape(-1, 9).tolist())
            for path in (before, after))
        shapes = np.reshape([shape[1:] for shape in (was - now) + (now - was)], (-1, 3, 3))[..., :2] / 100
        found = ORIGIN + (np.array(name.split("_")[:2], dtype=int) * TILE + shapes.mean(axis=1)) * [1, -1]
        return len(found) > 0 and np.linalg.norm(found[:, None] - points, axis=2).min() < REACH
    changed = [name for name in changed if not name[0].isdigit() or near_by(name)]
    ground = [name for name in changed if not name.startswith(("near_", "far_", "model_", "street_"))]
    if ground and not deep:
        sys.exit(f"The ground changes in {len(ground)} files, such as {ground[0]}. Build the piece.")
    tiles, other = {}, []
    for name in ground:
        home = source / "tiles" / pieces[cell_in(name)] / name
        if (before / name).read_bytes() == home.read_bytes():
            continue
        if name[0].isdigit():
            tiles[name] = "tile", carry(home, before / name, after / name, index["kinds"])
        elif name.startswith("sites_"):
            tiles[name] = "sites", carry_sites(home, before / name, after / name)
        if not tiles.get(name, (0, None))[1]:
            other.append(name)
    if other:
        sys.exit(f"The code does not give the ground of the map in {', '.join(other)}. Build the piece.")
    old, new = (json.loads((path / "piece.json").read_text()) for path in (before, after))
    # A model can stand at several places, and has a row for each.
    earlier, models = ({name: [row for row in value["models"] if row[0] == name] for name in value["gone"]}
                       for value in (old, new))
    moved = [name for name in sorted({*models, *earlier}) if models.get(name) != earlier.get(name)
             or new["gone"].get(name) != old["gone"].get(name)
             or any(f"model_{name}{end}.js" in changed for end in ("", "_far"))]
    if not changed and not moved:
        sys.exit(f"{place} changes nothing")
    near, other = {}, {}
    for cell in cells:
        name = f"near_{cell[0]}_{cell[1]}.js"
        files = [json.loads(load(path / name)) for path in (source / "tiles" / pieces[cell], before, after)]
        if not aligned(*files[:2]):
            found, *other[f"{cell[0]}_{cell[1]}"] = fit(*files)
        elif name in changed:
            found = merge(*files)
        if name in changed:
            near[cell] = found

    # On macOS the copy takes no space until it changes.
    copy = ["/bin/cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"]
    subprocess.run([*copy, source, target], check=True)
    written = repaint(target / "tiles", before, after, pieces, cells)

    if old["cranes"] != new["cranes"]:
        crane_call, cranes = read(target / "tiles/cranes.js")
        write(target / "tiles/cranes.js", crane_call, differ(cranes, old["cranes"], new["cranes"]))
        written.append("cranes.js")
        for piece in {pieces[cell] for cell in cells}:
            path = target / "tiles" / piece / "piece.json"
            value = json.loads(path.read_text())
            found = [crane for crane in differ(value["cranes"], old["cranes"], new["cranes"])
                     if pieces.get((int(crane[0] // CELL), int(crane[2] // CELL))) == piece]
            if found != value["cranes"]:
                path.write_text(json.dumps(value | {"cranes": found}))
                written.append(f"{piece}/piece.json")

    def put(name, piece):
        shutil.copyfile(after / name, target / "tiles" / piece / name)
        written.append(f"{piece}/{name}")
    for name in changed:
        if name in ground:
            put(name, pieces[cell_in(name)])
        if name in tiles:
            save(target / "tiles" / pieces[cell_in(name)] / name, *tiles[name])
        if name.startswith("street_"):
            piece = pieces[cell_in(name)]
            save(target / "tiles" / piece / name, "street",
                 carry_street(source / "tiles" / piece / name, before / name, after / name))
            written.append(f"{piece}/{name}")
    list_call, listed = read(target / "tiles/models.js")
    known = {row[0]: {cell for each in listed if each[0] == row[0] for cell in each[9]} for row in listed}
    renumbered = [name for name, own in known.items() if name not in moved and own & {*other}]
    mine = {entry["id"].removeprefix("local:model-") for path in folder.glob("models.geojson")
            for entry in json.loads(path.read_text())["features"]}
    for name in moved + renumbered:
        rows = models.get(name, [])
        # The block knows only its own cells.
        kept = {cell: own for row in listed if row[0] == name for cell, own in row[9].items()
                if tuple(map(int, cell.split("_"))) not in cells}
        was, now = (value["gone"].get(name, {}) for value in (old, new))
        gone = kept | now
        # Where the map has other rows than the block, only a model of this place takes all the numbers of the block.
        live = {cell: own for row in listed if row[0] == name for cell, own in row[9].items()}
        for cell, (numbers, places) in other.items():
            if name in mine and was.get(cell) != now.get(cell):
                rows_of = [places[number] for number in now.get(cell, [])]
                if not all(rows_of):
                    sys.exit(f"The map has no row for a building in near_{cell}.js that {name} hides.")
                gone[cell] = sorted(at for found in rows_of for at in found)
            else:
                stay = {at for at in numbers if at is not None}
                gone[cell] = sorted([numbers[number] for number in live.get(cell, []) if numbers[number] is not None]
                                    # A building that this place cuts has new rows, which stay as hidden as before.
                                    + [at for number in now.get(cell, []) for at in places[number] if at not in stay])
            if not gone[cell]:
                del gone[cell]
        if name in renumbered or not rows and name in new["gone"]:
            # It stands outside the block, or only its numbers change.
            for row in listed:
                if row[0] == name:
                    row[9] = gone
            for piece in {pieces[tuple(map(int, cell.split("_")))] for cell in gone}:
                path = target / "tiles" / piece / "piece.json"
                value = json.loads(path.read_text())
                own = {cell: rows for cell, rows in gone.items()
                       if pieces[tuple(map(int, cell.split("_")))] == piece}
                if value["gone"].get(name) != own:
                    path.write_text(json.dumps(value | {"gone": value["gone"] | {name: own}}))
                    written.append(f"{piece}/piece.json")
            continue
        # A model belongs to the piece where it stands.
        home = pieces[cell_of(ORIGIN + np.multiply(rows[0][2:5:2], [1, -1]))] if rows else None
        # Things that stand in several places, such as lamps, share one file.
        file = rows[0][1].split("/")[-1] if rows else ""
        for end in ("", "_far"):
            if (after / f"{file}{end}.js").exists():
                put(f"{file}{end}.js", home)
        rows = [[name, f"{home}/{file}", *row[2:9], gone, *row[10:]] for row in rows]
        at = next((i for i, row in enumerate(listed) if row[0] == name), len(listed))
        listed = [row for row in listed if row[0] != name]
        listed[at:at] = rows
        for piece in {*pieces.values()}:
            note(target / "tiles" / piece / "piece.json", name, piece, rows if piece == home else [],
                 {cell: own for cell, own in gone.items()
                  if pieces.get(tuple(map(int, cell.split("_")))) == piece}, written)
    if moved or renumbered:
        write(target / "tiles/models.js", list_call, listed)
        written.append("models.js")
    # The far file has the blocks of the near file, and the ground of the finest tiles far away.
    for name in changed:
        if name.startswith("far_") or name.startswith("near_"):
            cell = cell_in(name)
            piece = target / "tiles" / pieces[cell]
            key = f"{cell[0]}_{cell[1]}"
            hidden = {number for row in listed if row[8] for number in row[9].get(key, [])}
            rows = near.get(cell) or json.loads(load(piece / f"near_{key}.js"))
            soil = any(cell_in(tile) == cell and tile.endswith("_8.js") for tile in ground)
            raw = load((after if soil else piece) / f"far_{key}.js")
            size, *_ = struct.unpack("<5I", raw[:20])
            counts, solid = blocks(rows, hidden, frames(target / "tiles", pieces, cell))
            save(piece / f"far_{key}.js", "far", struct.pack("<5I", size, *counts, len(rows[6])) + raw[20:20 + size]
                 + solid + (far.crowns(rows[6]) if rows[6] else b""))
            written.append(f"{pieces[cell]}/far_{key}.js")
            if cell in near:
                save(piece / f"near_{key}.js", "near", pack(near[cell]))
                written.append(f"{pieces[cell]}/near_{key}.js")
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
    parser.add_argument("--fix", help="a commit with other code for the build that has the place, which brings a "
                        "fix of the generator into the map round it")
    parser.add_argument("--again", action="store_true", help="use the last two builds, after a change of this file")
    options = parser.parse_args()
    main(options.place, options.source, options.target, options.code, options.ground, options.fix, options.again)
