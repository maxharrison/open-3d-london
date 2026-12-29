"""Put the heights of the survey into a finished map, without building its ground and streets.

It builds the buildings of each piece twice on the ground of the map, once without the rule in objects.py and the new
corrections, and once with them. Only the rows that differ go into a copy of the map. patch.py puts in single places."""

import argparse
import json
import os
import pickle
import shutil
import struct
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from difflib import SequenceMatcher
from functools import partial
from pathlib import Path

import numpy as np

import far
from cells import CELL, load, save
from patch import ROOT, compare, git, read, write

BUILDS = ROOT / "data/heights"
# What decides about the buildings. The rest of the code is that of the map.
NEW = ("objects", "lidar", "heights", "models", "towers", "overrides")
FLOOR = 3.5
# The build stops here, when it knows the rows of each cell.
STOP = "    def index(layers, constraints):\n        trees = {}\n"
RESULT = '''    import os, pickle
    with open("data/build/objects.pkl", "wb") as file:
        pickle.dump({"cells": {k: list(v) for k, v in cells.items()}, "gone": {k: dict(v) for k, v in gone.items()},
                     "hidden": dict(hidden), "frames": dict(frames), "models": models}, file)
    os._exit(0)

'''
RULE = "        polygon, tags, floors, height, clearance = row\n        site = sites.query("
# The invented buildings of a site follow their neighbours. They keep the heights that their own files give them.
SITES = (("        outlines[i] = whole = surveyed(",
          "        flat.append((polygon, tags, floors, height, clearance))\n        outlines[i] = whole = surveyed("),
         ("    mapped_heights = [row[3] for row in outlines]\n    for i,",
          "    flat = []\n    mapped_heights = [row[3] for row in outlines]\n    for i,"),
         ("invent(outlines, gone", "invent(flat, gone"))


def change(path, *pairs):
    text = path.read_text()
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit(f"{path} has another form than this script knows: {old.strip()}")
        text = text.replace(old, new)
    path.write_text(text)


def build(piece, code, before):
    """The buildings of a piece without and with the heights. before is the commit of the corrections in the map."""
    head = git("rev-parse", "HEAD").decode().strip()
    for side, corrections in (("without", before), ("with", head)):
        folder = BUILDS / f"{piece}-{side}"
        if (folder / "data/build/objects.pkl").exists():
            continue
        if folder.exists():
            sys.exit(f"{folder} is not finished. Move it away.")
        (folder / "data").mkdir(parents=True)
        (folder / "out").mkdir()
        subprocess.run(["tar", "-x", "-C", folder, "--exclude", "overrides"], input=git("archive", code), check=True)
        subprocess.run(["tar", "-x", "-C", folder], input=git("archive", corrections, "overrides"), check=True)
        (folder / "data/raw").symlink_to(ROOT / "data/raw")
        source = folder / "generator/src"
        for name in NEW:
            (source / f"{name}.py").write_bytes(git("show", f"{head}:generator/src/{name}.py"))
        change(source / "tiles.py", (STOP, RESULT + STOP))
        change(source / "objects.py", *(SITES if side == "with" else [(RULE, "        return row\n" + RULE)]))
        script = folder / "scripts/build.sh"
        text = script.read_text()
        script.write_text(text[:text.index("uv run --locked generator/src/join.py")])
        with open(folder / "build.log", "w") as log:
            subprocess.run(["bash", "./scripts/build.sh"], cwd=folder, stdout=log, stderr=log,
                           env=os.environ | {"AREA": piece})
        if not (folder / "data/build/objects.pkl").exists():
            sys.exit(f"The build failed. See {folder / 'build.log'}")


def plain(value):
    """A value as it is after a way through a file."""
    return json.loads(json.dumps(value))


def merge(live, old, new):
    """The near file of the map with what new has more or less than old. Styles and facades have a number in each file,
    and plant, doors and stacks name their row."""
    def full(data, row):
        front = data[3][row[7]] if row[7] >= 0 else None
        return json.dumps([row[:5], data[0][row[5]], row[6], front and [data[0][front[0]], *front[1:]], row[8:]])

    if len(live[1]) != len(old[1]) or any([a[4], a[6]] != [b[4], b[6]] or abs(a[3] - b[3]) >= .03
                                          for a, b in zip(live[1], old[1])):
        return None
    found = plain(live)
    found[1], found[2], found[4], found[5] = [], {}, {}, {}

    def number(value, known):
        if value not in known:
            known.append(value)
        return known.index(value)
    same = SequenceMatcher(None, [full(old, row) for row in old[1]], [full(new, row) for row in new[1]], autojunk=False)
    for tag, i, j, m, n in same.get_opcodes():
        for step, k in enumerate(range(m, n)):
            row, at = list(new[1][k]), str(len(found[1]))
            if tag == "equal":
                row = live[1][i + step]
            else:
                row[5] = number(new[0][row[5]], found[0])
                if row[7] >= 0:
                    base, *front = new[3][row[7]]
                    row[7] = number([number(new[0][base], found[0]), *front], found[3])
            found[1].append(row)
            for part in (2, 4, 5):
                value = new[part].get(str(k))
                if tag == "equal" and old[part].get(str(i + step)) == value:
                    value = live[part].get(str(i + step))
                if value is not None:
                    found[part][at] = value
    return found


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


def put_cell(source, target, pieces, job):
    """Write the near and the far file of a cell. Return its cell with the highest roof, or with 0 where nothing
    changes, and whether the blocks of the map came out the same from its own rows."""
    cell, old, new, hidden_old, hidden_new = job
    folder, name = pieces[cell], f"{cell[0]}_{cell[1]}.js"
    live = json.loads(load(source / folder / f"near_{name}"))
    near = merge(live, old, new)
    if near is None:
        return cell, None, False
    if near == live:
        return cell, 0, True
    raw = load(source / folder / f"far_{name}")
    soil, *counts, trees = struct.unpack("<5I", raw[:20])
    crowns = len(raw) - 9 * trees
    bare = frames(source, pieces, cell)
    known = blocks(live, hidden_old, bare)[0] == tuple(counts)
    counts, built = blocks(near, hidden_new, bare)
    save(target / folder / f"near_{name}", "near", json.dumps(near, separators=(",", ":"), allow_nan=False).encode())
    save(target / folder / f"far_{name}", "far",
         struct.pack("<5I", soil, *counts, trees) + raw[20:20 + soil] + built + raw[crowns:])
    return cell, int(np.ceil(max(row[2] for row in near[1]))), known


def put(source, target):
    """Copy the map and put what differs between the two builds into the copy."""
    if target.exists():
        sys.exit(f"{target} exists. Name a new folder.")
    target.mkdir(parents=True)
    copy = ["/bin/cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"]
    subprocess.run([*copy, source / "tiles", target / "tiles"], check=True)
    source, target = source / "tiles", target / "tiles"
    call, index = read(source / "index.js")
    list_call, models = read(source / "models.js")
    pieces = {(col, row): index["pieces"][piece] for col, row, piece, *_ in index["cells"]}
    boxes = {tuple(row[:2]): row for row in index["cells"]}
    written = set()
    for piece in sorted(set(pieces.values())):
        if not (BUILDS / f"{piece}-with/data/build/objects.pkl").exists():
            print(f"{piece} is not built and stays as it is")
            continue
        old, new = (pickle.loads((BUILDS / f"{piece}-{side}/data/build/objects.pkl").read_bytes())
                    for side in ("without", "with"))
        # A model names the rows that it hides by their number.
        moved = {}
        for name, *_, rows in (row[:10] for row in models):
            for key, numbers in rows.items():
                if pieces.get(tuple(map(int, key.split("_")))) == piece:
                    if old["gone"].get(name, {}).get(key) != numbers:
                        sys.exit(f"{name} hides other rows in {key} than in the build")
                    moved[name, key] = new["gone"][name][key]
        jobs = []
        for cell in sorted(cell for cell in pieces if pieces[cell] == piece and cell in old["cells"]):
            before, after, key = plain(old["cells"][cell]), plain(new["cells"][cell]), f"{cell[0]}_{cell[1]}"
            if before != after:
                own = [(row[0], row[9][key]) for row in models if row[8] and key in row[9]]
                jobs.append((cell, before, after, {n for _, rows in own for n in rows},
                             {n for name, _ in own for n in moved[name, key]}))
        with ProcessPoolExecutor() as pool:
            found = list(pool.map(partial(put_cell, source, target, pieces), jobs))
        if other := [cell for cell, top, _ in found if top is None]:
            sys.exit(f"The buildings in {other} have another order than in the map")
        changed = {cell: top for cell, top, _ in found if top}
        path = target / piece / "piece.json"
        value = json.loads(path.read_text())
        earlier = json.dumps(value)
        for cell, top in changed.items():
            key = f"{cell[0]}_{cell[1]}"
            written |= {f"{piece}/near_{key}.js", f"{piece}/far_{key}.js"}
            # A taller building raises the box of its cell.
            for box in (boxes[cell], next(row for row in value["cells"] if tuple(row[:2]) == cell)):
                box[-1] = max(box[-1], top)
            for row in models:
                if key in row[9]:
                    row[9][key] = moved[row[0], key]
            for name, rows in value["gone"].items():
                if key in rows and (name, key) in moved:
                    rows[key] = moved[name, key]
        if json.dumps(value) != earlier:
            path.write_text(json.dumps(value))
        print(f"{piece}: {len(changed)} cells change")
        if odd := [cell for cell, _, known in found if not known]:
            print(f"  The far files of {odd} had slightly other blocks than their near files give")
    write(target / "index.js", call, index)
    write(target / "models.js", list_call, models)
    compare(source, target, written | {"index.js", "models.js"} | {f"{piece}/piece.json" for piece in index["pieces"]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    steps = parser.add_subparsers(dest="step", required=True)
    step = steps.add_parser("build", help="build the buildings of some pieces, about 13 minutes for each")
    step.add_argument("pieces", nargs="+")
    step.add_argument("--code", required=True, help="the commit that built the pieces")
    step.add_argument("--before", required=True, help="the commit whose corrections are in the map")
    step = steps.add_parser("put", help="put what the builds change into a copy of the map")
    step.add_argument("source", type=Path, help="the finished map, a folder that holds tiles/")
    step.add_argument("target", type=Path, help="the new copy")
    options = parser.parse_args()
    if options.step == "build":
        for number in options.pieces:
            build(number, options.code, options.before)
    else:
        put(options.source, options.target)
