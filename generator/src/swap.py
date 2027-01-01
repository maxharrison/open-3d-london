"""Put pieces that were built again into a finished map, without building those beside them.

The new pieces come from a folder with out/tiles, and everything else from the finished map. On the line to an old piece
both have to show the same ground. Where they do not, the tile of the old map stays on the new side, and so on inwards,
until all fits. It goes on with the lists of the map: index.js, models.js, cranes.js and built.json. Then run
scripts/release.sh. LONDON.md says when this is the way to go."""

import argparse
import filecmp
import json
import shutil
import subprocess
import sys
from pathlib import Path

from cells import CELL
from join import Mesh, stitch
from patch import git, read, write

LEVELS = (1, 8)


def seams(homes, new, old):
    """The pairs of tiles beside each other of which one is new and one is old, in the order of join.py."""
    for col, row in sorted(homes, key=lambda tile: (tile[1], tile[0])):
        for axis, other in enumerate(((col - 1, row), (col, row - 1))):
            if other in homes and ((col, row) in old) != (other in old) and {(col, row), other} & new:
                yield other, (col, row), axis


def fits(path, one, two, axis, kinds):
    """Give two tiles the same points on the line between them, or return False and leave them alone."""
    pairs = [[Mesh(path(tile, step), kinds, axis, end) for tile, end in ((one, 1), (two, 0))] for step in LEVELS]
    for pair in pairs:
        # A trial that writes nothing.
        for mesh in pair:
            mesh.save = lambda: None
        try:
            stitch(*pair)
        except ValueError:
            return False
    for pair in pairs:
        for mesh in pair:
            del mesh.save
            mesh.save()
    return True


def main(live, built, target, names):
    if target.exists():
        sys.exit(f"{target} exists. Name a new folder.")
    # The commit of the worktree where the pieces were built.
    here = git("-C", built, "rev-parse", "--show-toplevel").decode().strip()
    head = git("-C", built, "rev-parse", "HEAD").decode().strip()
    if git("-C", here, "status", "--porcelain", "--", "generator", "overrides", "scripts"):
        sys.exit(f"{here} has changes without a commit, and built.json has to name the commit")
    copy = ["/bin/cp", "-Rc"] if sys.platform == "darwin" else ["cp", "-R", "--reflink=auto"]
    target.mkdir(parents=True)
    subprocess.run([*copy, live / "tiles", live / "built.json", target], check=True)
    tiles = target / "tiles"
    for name in names:
        # What the build writes later for the whole map, such as the names of shops, stays until release.sh writes it.
        for path in (built / name).iterdir():
            if not (tiles / name / path.name).exists() or not filecmp.cmp(path, tiles / name / path.name, shallow=False):
                shutil.copyfile(path, tiles / name / path.name)
        for path in (tiles / name).iterdir():
            if not (built / name / path.name).exists() and not path.name.startswith("shops_"):
                print(f"{name}/{path.name} is not in the new piece, and goes")
                path.unlink()

    call, index = read(tiles / "index.js")
    pieces = {(col, row): index["pieces"][piece] for col, row, piece, *_ in index["cells"]}
    homes = {(4 * col + bit % 4, 4 * row + bit // 4): index["pieces"][piece]
             for col, row, piece, own, *_ in index["cells"] for bit in range(16) if own >> bit & 1}

    def path(tile, step):
        return tiles / homes[tile] / f"{tile[0]}_{tile[1]}_{step}.js"
    new = {tile for tile, piece in homes.items() if piece in names}
    old, kept, done = set(homes) - new, [], set()
    while wrong := next((seam for seam in seams(homes, new, old) if seam not in done), None):
        one, two, axis = wrong
        if fits(path, one, two, axis, index["kinds"]):
            done.add(wrong)
            continue
        tile = one if one in new - old else two
        for step in LEVELS:
            shutil.copyfile(live / "tiles" / path(tile, step).relative_to(tiles), path(tile, step))
        old.add(tile)
        kept.append(tile)
        # Its other sides have to fit now too, and a neighbour can have moved a point for it before.
        done = {seam for seam in done if tile not in seam[:2]}
    print(f"{len(done)} tile edges fit. {len(kept)} tiles stay as they were: "
          + (", ".join(f"{homes[tile]}/{tile[0]}_{tile[1]}" for tile in kept) or "none"))

    said = {name: json.loads((tiles / name / "piece.json").read_text()) for name in names}
    rows = {tuple(row[:2]): row[2:] for piece in said.values() for row in piece["cells"]}
    for row in index["cells"]:
        if tuple(row[:2]) in rows:
            row[3:] = rows[tuple(row[:2])]
    write(tiles / "index.js", call, index)

    ours = {f"{col}_{row}" for (col, row), piece in pieces.items() if piece in names}
    call, models = read(tiles / "models.js")
    fresh = {}
    for piece in said.values():
        for row in piece["models"]:
            fresh.setdefault(row[0], []).append(row)
    # A model of an old piece can stand in for buildings in a new one, and the other way round.
    hidden = {row[0]: {cell: own for cell, own in row[9].items() if cell not in ours} for row in models}
    for piece in said.values():
        for name, own in piece["gone"].items():
            hidden.setdefault(name, {}).update({cell: numbers for cell, numbers in own.items() if cell in ours})
    lost = {row[0] for row in models if row[1].split("/")[0] in names} - set(fresh)
    if lost:
        sys.exit(f"The new pieces have no {', '.join(sorted(lost))}")
    found, seen = [], set()
    for row in [*models, *(row for own in fresh.values() for row in own)]:
        if row[0] in fresh:
            found += [] if row[0] in seen else fresh[row[0]]
            seen.add(row[0])
        else:
            found.append(row)
    for row in found:
        row[9] = hidden.get(row[0], {})
    write(tiles / "models.js", call, found)

    call, cranes = read(tiles / "cranes.js")
    cranes = [crane for crane in cranes if pieces.get((int(crane[0] // CELL), int(crane[2] // CELL))) not in names]
    write(tiles / "cranes.js", call, cranes + [crane for piece in said.values() for crane in piece["cranes"]])

    record = json.loads((target / "built.json").read_text())
    record["code"] |= dict.fromkeys(names, head)
    (target / "built.json").write_text(json.dumps(record, indent=1) + "\n")
    print(f"{', '.join(names)} with the code of {head} in {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("live", type=Path, help="the finished map, a folder that holds tiles/ and built.json")
    parser.add_argument("built", type=Path, help="the folder out/tiles of the build of the pieces")
    parser.add_argument("target", type=Path, help="the new copy")
    parser.add_argument("pieces", nargs="+", help="the pieces to take, such as 3-1")
    options = parser.parse_args()
    main(options.live, options.built, options.target, options.pieces)
