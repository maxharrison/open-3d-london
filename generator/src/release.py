"""Check a new map against the live one, and collect the files that differ.

It stops before it writes anything when a file or a model is lost, when a model has no file, or when a building shows
again that a model had replaced. scripts/release.sh runs it. PATCHING.md says what to do then."""

import argparse
import filecmp
import json
import shutil
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

import numpy as np
import shapely as s

from cells import CELL, ORIGIN, load
from packs import packed

# A piece of a building under this size does not count, in square metres, nor one that shares less height, in metres.
LEAST, SHARED = 2, .3


class Map:
    """The buildings and models of a finished map."""
    def __init__(self, tiles):
        self.tiles = tiles
        index = self.read("index.js")
        self.pieces = {f"{col}_{row}": index["pieces"][piece] for col, row, piece, *_ in index["cells"]}
        self.models = self.read("models.js")
        self.hidden = defaultdict(dict)
        for row in self.models:
            for cell, numbers in row[9].items():
                self.hidden[cell] |= dict.fromkeys(numbers, row[0])
        for name, rows in packed(tiles, index):
            for cell, numbers in rows.items():
                self.hidden[cell] |= dict.fromkeys(numbers, name)

    def read(self, name):
        text = (self.tiles / name).read_text()
        return json.loads(text[text.index("(") + 1:text.rindex(")")])

    @cache
    def rows(self, cell):
        """The rows of the buildings in a cell, with their outlines."""
        rows = json.loads(load(self.tiles / self.pieces[cell] / f"near_{cell}.js"))[1]
        rings = [[np.reshape(ring, (-1, 2)) for ring in row[0]] for row in rows]
        return rows, [s.Polygon(ring[0], ring[1:]).buffer(0) for ring in rings]


def missing(new):
    """Models without a file, and hidden rows that do not exist."""
    for row in new.models:
        for end in ("", "_far") if row[8] else ("",):
            if not (new.tiles / f"{row[1]}{end}.js").exists():
                yield f"{row[0]} has no file {row[1]}{end}.js"
    for cell, numbers in new.hidden.items():
        if cell in new.pieces and max(numbers, default=0) >= len(new.rows(cell)[0]):
            yield f"{numbers[max(numbers)]} hides a building that cell {cell} does not have"


def reopened(live, new):
    """Buildings that a model hides in the live map, and that show in the new one."""
    for cell in sorted(live.hidden.keys() & new.pieces.keys()):
        if live.rows(cell)[0] == new.rows(cell)[0] and live.hidden[cell].keys() <= new.hidden[cell].keys():
            continue
        (old_rows, old_shapes), (rows, shapes) = live.rows(cell), new.rows(cell)
        before = [shape for number, shape in enumerate(old_shapes) if number not in live.hidden[cell]]
        seen, tree = s.STRtree(before), s.STRtree(shapes)
        for number, model in live.hidden[cell].items():
            row, shape = old_rows[number], old_shapes[number]
            for i in tree.query(shape, predicate="intersects"):
                if i in new.hidden[cell] or min(row[2], rows[i][2]) - max(row[1], rows[i][1]) < SHARED:
                    continue
                size = shape.intersection(shapes[i]).area
                # A building that showed there before is no news.
                known = any(before[k].symmetric_difference(shapes[i]).area < .02 * shapes[i].area
                            for k in seen.query(shapes[i]))
                if size > LEAST and not known:
                    col, line = map(int, cell.split("_"))
                    east, north = ORIGIN + (np.multiply((col, line), CELL) + shape.centroid.coords[0]) * [1, -1]
                    yield f"{size:.0f} m² of a building show again in {model}, at E{east:.0f} N{north:.0f}"


def main(live, new, out):
    if out.exists():
        sys.exit(f"{out} exists. Name a new folder.")
    one, two = Map(live / "tiles"), Map(new / "tiles")
    old, files = ({path.relative_to(folder.tiles).as_posix() for path in folder.tiles.rglob("*") if path.is_file()}
                  for folder in (one, two))
    faults = [f"{name} is gone" for name in sorted(old - files)]
    lost = {row[0] for row in one.models} - {row[0] for row in two.models}
    faults += [f"The model {name} is gone" for name in sorted(lost)]
    faults += [*missing(two), *reopened(one, two)]
    if faults:
        sys.exit("\n".join(faults))

    found = [name for name in sorted(files)
             if name not in old or not filecmp.cmp(one.tiles / name, two.tiles / name, shallow=False)]
    for name in found:
        (out / "tiles" / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(two.tiles / name, out / "tiles" / name)
    shutil.copyfile(new / "built.json", out / "built.json")
    (out / "changed-files.txt").write_text("".join(f"{'changed' if name in old else 'new'} {name}\n" for name in found))
    kinds = Counter("new" if name not in old else "changed" for name in found)
    size = sum(path.stat().st_size for path in out.rglob("*") if path.is_file()) / 1e6
    print(f"{len(two.models) - len(one.models)} more models. {len(found)} files differ from the live map, "
          f"{kinds['changed']} changed and {kinds['new']} new, {size:.1f} MB in {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("live", type=Path, help="the live map, a folder that holds tiles/ and built.json")
    parser.add_argument("new", type=Path, help="the new map, in the same form")
    parser.add_argument("out", type=Path, help="a new folder for the files that differ")
    options = parser.parse_args()
    main(options.live, options.new, options.out)
