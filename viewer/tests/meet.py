"""Look for trains in the open that run into each other, over a full hour of the clock.

uv run --no-project --python 3.13 --with playwright viewer/tests/meet.py out/map.html
Each train is a row of points 3 m apart along its middle. Two trains meet where points of both are nearer than a train is wide.
It also says how many trains there are, and whether one jumps from one second to the next."""

import sys

from browser import Tester, finish

file = sys.argv[1] if len(sys.argv) > 1 else "out/map.html"
with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
    t.open()
    if not t.run("until(() => page.surface?.rows.length, 300)"):
        sys.exit("This map has no trains in the open.")
    found = t.do("""const rows = page.surface.rows, base = 1.8e9 + .537, meets = {}, jumps = {}, counts = [], { trainAt } = page.surface, { west, east, north, south } = page.area, outside = ({ x, z }) => x < west || x > east || z < north || z > south, hidden = new Set(), below = new Set(); let before = new Map();
    for (let now = base; now < base + 3600; now++) {
      const grid = new Map(), trains = new Map();
      for (const [k, row] of rows.entries()) for (let n = Math.ceil((now - row.start - row.course.total) / row.every); row.start + n * row.every <= now; n++) {
        const at = trainAt(row.course, now - row.start - n * row.every);
        if (!at) continue;
        // A train keeps its name when it goes back.
        const name = `${row.line} to ${row.to}, way ${k} ${n}`, middle = row.stock.at(row, at.s, row.cars >> 1).middle, points = [];
        // Beyond the edge of the map nobody sees it.
        if (outside(middle)) { hidden.add(name); continue; }
        hidden.delete(name);
        // Deep in a tunnel it can change to the other track.
        if (row.stock.sealed && row.dark.some(([from, to, deep]) => deep && at.s > from && at.s < to)) below.add(name);
        else below.delete(name);
        for (let i = 0; i < row.cars; i++) {
          const { middle: m, yaw } = row.stock.at(row, at.s, i);
          for (let z = 1.5 - row.stock.long / 2; z < row.stock.long / 2; z += 3) points.push([m.x + z * Math.sin(yaw), m.y, m.z + z * Math.cos(yaw)]);
        }
        trains.set(name, middle);
        for (const p of points) for (let u = -1; u < 2; u++) for (let v = -1; v < 2; v++) for (const [other, q] of grid.get(`${Math.floor(p[0] / 4) + u},${Math.floor(p[2] / 4) + v}`) ?? [])
          if (other !== name && Math.abs(p[1] - q[1]) < 3.5 && Math.hypot(p[0] - q[0], p[2] - q[2]) < 2.65) meets[[name.replace(/ [0-9]+$/, ''), other.replace(/ [0-9]+$/, '')].sort().join(' and ')] ??= [Math.round(now - base), +Math.hypot(p[0] - q[0], p[2] - q[2]).toFixed(2), Math.round(page.origin[0] + p[0]), Math.round(page.origin[1] - p[2])];
        for (const p of points) { const key = `${Math.floor(p[0] / 4)},${Math.floor(p[2] / 4)}`; grid.set(key, [...grid.get(key) ?? [], [name, p]]); }
      }
      for (const [name, p] of trains) if (before.has(name) && before.get(name).distanceTo(p) > 30) jumps[name] = Math.round(now - base);
      // One that is gone has to stand where another one begins.
      for (const [name, p] of before) if (!trains.has(name) && !hidden.has(name) && !below.has(name) && ![...trains.values()].some(q => q.distanceTo(p) < 45)) jumps[name + ' is gone'] = Math.round(now - base);
      before = trains; counts.push(trains.size);
    }
    return { meets, jumps, least: Math.min(...counts), most: Math.max(...counts) };""")
    print(f"{found['least']} to {found['most']} trains at a time")
    # OSM has some tracks so near to each other that trains brush past.
    for names, (s, near, x, y) in found["meets"].items():
        if near > 2.1:
            print(f"Tracks too near: {names}, {near} m at E{x} N{y}")
    finish([f"{names} meet after {s} s, {near} m apart, at E{x} N{y}" for names, (s, near, x, y) in found["meets"].items() if near <= 2.1]
           + [f"{name} jumps after {s} s" for name, s in found["jumps"].items()] + t.errors)
