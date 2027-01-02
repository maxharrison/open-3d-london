"""Ride every train in the open that people can get into, from the first stop of each way to the last one.

uv run --no-project --python 3.13 --with playwright viewer/tests/rail.py out/map.html [way ...]
A way is the number of a row in page.surface.rows. At each stop it checks that the doors open and that the person is still in the
train, and it lists the doors without a platform outside. Some platforms are shorter than the train, and some are missing. At the end the person goes back with the train, or gets out where it runs on
into a siding."""

import sys
from concurrent.futures import ThreadPoolExecutor

from browser import Tester, finish

file, *chosen = sys.argv[1:] or ["out/map.html"]
WAIT = """const row = page.surface.rows[ROW], T = page.trains, side = -row.stops[0].doors || 1, car = 2;
const c = row.stock.at(row, row.stops[0].at, car), s = Math.sin(c.yaw), k = Math.cos(c.yaw), door = row.stock.doors(row, car)[0].z, at = u => ({ x: c.middle.x + u * k + door * s, z: c.middle.z - u * s + door * k, y: c.middle.y + row.stock.floor });
page.travel.stop(); page.ui.close?.(); page.roaming.startAt('walk', { ...at(2.9 * side), heading: 0 }); await until(() => mode() === 'walk', 20000); await pass(60);
const high = page.roaming.pos.y - at(0).y;
const train = () => [...row.trains.values()].find(t => t.stop === 0 && t.doors === 1);
if (!await until(train, 30000)) return ['no train came to', row.stops[0].name];
Object.assign(page.roaming.pos, at(1.7 * side));
if (!await until(() => T.rider, 300)) return ['could not get in at', row.stops[0].name];
T.rider.x = T.rider.z = 0; return [Math.abs(high) < .1 ? '' : 'the platform is ' + high.toFixed(2) + ' m too high at', row.stops[0].name];"""
NEXT = """const row = page.surface.rows[ROW], T = page.trains, W = page.world; let end;
await until(() => end = !T.rider ? 'out' : T.rider.train.row !== row ? 'back' : T.rider.train.doors === 1 && T.rider.train.stop !== LAST && 'stop', 30000);
if (end !== 'stop') return [end || 'stuck', here(), W.footing(page.roaming.pos.x, page.roaming.pos.z, page.roaming.pos.y)?.height ?? null];
const t = T.rider.train, side = row.stops[t.stop].doors, wrong = []; W.prepare(page.roaming.pos); await until(() => page.stream.settled ? true : true, 1); await pass(20); W.prepare(page.roaming.pos);
t.cars.forEach((c, i) => { for (const x of side ? [-side] : [-1, 1]) for (const { z } of row.stock.doors(row, i)) {
  const s = Math.sin(c.yaw), k = Math.cos(c.yaw), u = 2.1 * x, d = W.floor(c.middle.x + u * k + z * s, c.middle.z - u * s + z * k, c.middle.y + 1.6)?.height - c.middle.y - row.stock.floor;
  if (!(Math.abs(d) < .6)) wrong.push([i, x, Number.isNaN(d) ? null : +d.toFixed(2)]);
} });
return ['stop', t.stop, wrong];"""


def ride(way):
    faults, bare = [], []
    with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
        t.open()
        t.run("until(() => page.surface?.rows.length, 300)")
        line, to, stops = t.run(f"(({{ line, to, stops }}) => [line, to, stops.map(s => s.name)])(page.surface.rows[{way}])")
        name = f"{way} {line} to {to}"
        problem, where = t.do(WAIT.replace("ROW", str(way)))
        if problem:
            faults.append(f"{name}: {problem} {where}")
            if "no train" in problem or "get in" in problem:
                return faults
        last, seen = -1, []
        while True:
            kind, where, *more = t.do(NEXT.replace("ROW", str(way)).replace("LAST", str(last)))
            if kind != "stop":
                break
            last = where
            seen.append(stops[last])
            if more[0]:
                bare.append(f"{stops[last]} {len(more[0])}")
        if seen != stops:
            faults.append(f"{name}: stopped at {seen}")
        if kind == "stuck" or kind == "out" and (more[0] is None or abs(more[0] - where[2]) > .3):
            faults.append(f"{name}: after the last stop {kind} at {where}, floor {more[0]}")
        if t.errors:
            faults.append(f"{name}: {t.errors[:3]}")
    print(name, len(seen), "stops, then", kind, "ok" if not faults else "FAULT", "· doors without a platform:", ", ".join(bare) or "none", flush=True)
    return faults


if __name__ == "__main__":
    with Tester(file, "low", viewport={"width": 600, "height": 400}) as first:
        first.open()
        count = first.do("await until(() => page.surface?.rows.length, 300); return page.surface?.rows.filter(row => !row.stock.sealed).length ?? 0;")
    if not count:
        sys.exit("This map has no trains in the open.")
    with ThreadPoolExecutor(4) as pool:
        finish([fault for faults in pool.map(ride, [int(way) for way in chosen] or range(count)) for fault in faults])
