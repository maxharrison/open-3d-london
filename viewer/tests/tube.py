"""Ride every train of the map from the first stop to the last one.

uv run --no-project --python 3.13 --with playwright viewer/tests/tube.py out/map.html [row ...]
A row is the number of a track in tiles/lines.js. All of them take about eight minutes, four at a time. At each stop it checks
that the doors open, that a floor lies outside each door, and that the person is still in the train. At the end everybody gets
out on the platform. Old Street and Borough southbound have narrow gaps at the ends, which the door sills cover."""

import sys
from concurrent.futures import ThreadPoolExecutor

from browser import Tester, along, finish, lines

file, *chosen = sys.argv[1:] or ["out/map.html"]
tracks = lines(file)
rows = [int(row) for row in chosen] or [i for i, row in enumerate(tracks) if len({stop[0] for stop in row[4]}) > 1]

WAIT = """const row = ROW, T = page.trains; const train = () => [...T.rows[row]?.trains.values() ?? []].find(t => t.stop === 0 && t.doors === 1);
if (!await until(train, 12000)) return 'no train came to the first stop';
const t = train(), c = t.cars[1], side = -T.rows[row].stops[0].doors || 1, s = Math.sin(c.yaw), k = Math.cos(c.yaw), x = 1.7 * side, z = 3.15;
page.roaming.pos.set(c.middle.x + x * k + z * s, c.middle.y + .98, c.middle.z - x * s + z * k);
if (!await until(() => T.rider, 300)) return 'could not get in';
T.rider.x = T.rider.z = 0; return '';"""
NEXT = """const T = page.trains; let end;
await until(() => end = !T.rider ? 'out' : T.rider.train.doors === 1 && T.rider.train.stop !== LAST && 'stop', 20000);
if (end !== 'stop') return [end || 'stuck', here(), page.world.footing(page.roaming.pos.x, page.roaming.pos.z, page.roaming.pos.y)?.height];
const t = T.rider.train, side = t.row.stops[t.stop].doors, W = page.world, wrong = []; W.prepare(page.roaming.pos);
t.cars.forEach((c, i) => { for (const x of side ? [-side] : [-1, 1]) for (const z of [-7.97, -3.15, 3.15, 7.97]) {
  // The cabs have no such door.
  if (!i && z > 7 || i === t.cars.length - 1 && z < -7) continue;
  const s = Math.sin(c.yaw), k = Math.cos(c.yaw), u = 2.3 * x, d = W.floor(c.middle.x + u * k + z * s, c.middle.z - u * s + z * k, c.middle.y + 1.6)?.height - c.middle.y - .98;
  if (!(Math.abs(d) < .06)) wrong.push([i, z]);
} });
return ['stop', t.stop, wrong];"""


def ride(row):
    line, way, flat, _, stops = tracks[row]
    points = [flat[i:i + 3] for i in range(0, len(flat), 3)]
    faults, name = [], f"{row} {line} {way}"
    with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
        t.open()
        (x, y, z), (east, south) = along(points, stops[0][1])
        side = stops[0][2] or 1
        # lines.js counts from the corner of the map, and the page from its own origin.
        x, z = x - south * side * 2.9, z + east * side * 2.9
        t.do(f"page.travel.stop(); page.ui.close?.(); await page.trains.load(); window.corner = [page.trains.rows[{row}].points[0].x - {points[0][0]}, page.trains.rows[{row}].points[0].z - {points[0][2]}];"
             f"page.roaming.startAt('walk', {{ x: {x} + corner[0], y: {y + .98}, z: {z} + corner[1], heading: 0 }}); await until(() => mode() === 'walk', 20000);")
        if problem := t.do(WAIT.replace("ROW", str(row))):
            return [f"{name}: {problem} {stops[0][0]}"]
        last, seen = -1, []
        while True:
            kind, where, *more = t.do(NEXT.replace("LAST", str(last)))
            if kind != "stop":
                break
            last = where
            seen.append(stops[last][0])
            if more[0]:
                faults.append(f"{name}, {stops[last][0]}: no floor outside {len(more[0])} doors, such as {more[0][:3]} (car, metres from its middle)")
        if seen != [stop[0] for stop in stops]:
            faults.append(f"{name}: stopped at {seen}")
        if kind != "out" or more[0] is None or abs(more[0] - where[2]) > .3:
            faults.append(f"{name}: after the last stop {kind} at {where}, floor {more[0]}")
        if t.errors:
            faults.append(f"{name}: {t.errors[:3]}")
    print(name, len(seen), "stops", "ok" if not faults else "FAULT", flush=True)
    return faults


if not rows:
    sys.exit("This map has no trains.")
with ThreadPoolExecutor(4) as pool:
    finish([fault for faults in pool.map(ride, rows) for fault in faults])
