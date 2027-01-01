"""Start walks all over the map, and report whoever lands below the street or falls.

uv run --no-project --python 3.13 --with playwright viewer/tests/starts.py out/map.html [--every 400] [--random 100]
It starts every 400 m above the Tube tracks, where a fall is most likely, and at random places. The random places are the same
each time. About two starts a second."""

import argparse
import random

from browser import Tester, along, finish, lines

parser = argparse.ArgumentParser()
parser.add_argument("file", nargs="?", default="out/map.html")
parser.add_argument("--every", type=float, default=400)
parser.add_argument("--random", type=int, default=100)
options = parser.parse_args()

# Look at the place from above and walk from there, as key 1 does. The street is the highest floor.
START = """page.travel.stop(); page.ui.close?.(); const { world: W, roaming, controls: c } = page; c.target.set(X, 20, Z);
roaming.startWalk(X, Z); if (!await until(() => mode() === 'walk', 9000)) return ['no start'];
const p = roaming.pos, from = p.y; let low = from; for (let i = 0; i < 45; i++) { await pass(1); low = Math.min(low, p.y); }
const street = W.height(p.x, p.z, p.y, 1e3);
return [low < from - 1 ? 'fell' : p.y < street - 2.5 ? 'below the street' : '', here(), +street?.toFixed(1)];"""

faults, count = [], 0
with Tester(options.file, "low") as t:
    t.open()
    spots = [tuple(spot) for spot in t.run("page.stream && [...page.stream.cells.values()].map(c => [c.x, c.z])")]
    chosen = random.Random(1)
    places = [(x + 768 * chosen.random(), z + 768 * chosen.random()) for x, z in (chosen.choice(spots) for _ in range(options.random))]
    tracks = lines(options.file)
    if tracks:
        corner = t.do(f"await page.trains.load(); const a = page.trains.rows[0].points[0]; return [a.x - {tracks[0][2][0]}, a.z - {tracks[0][2][2]}];")
    for row in tracks:
        points, metres = [row[2][i:i + 3] for i in range(0, len(row[2]), 3)], 5
        while found := along(points, metres):
            (x, _, z), _ = found
            places.append((x + corner[0], z + corner[1]))
            metres += options.every
    for x, z in places:
        result, *more = t.do(START.replace("X", f"({x:.2f})").replace("Z", f"({z:.2f})"))
        count += 1
        if result:
            faults.append(f"{result}: wanted {t.run(f'[page.origin[0] + {x}, page.origin[1] - {z}].map(Math.round)')}, stands at {more[:2]}")
    if t.errors:
        faults.append(f"errors: {t.errors[:3]}")
print(count, "starts")
finish(faults)
