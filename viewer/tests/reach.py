"""Find the platforms of the trains in the open that a person can walk to from a street.

uv run --no-project --python 3.13 --with playwright viewer/tests/reach.py out/map.html [name ...]
From the door of a train it tries steps of half a metre in all directions, as a walker could take them, until it comes to a road.
A name is the beginning of the name of a station."""

import sys
from concurrent.futures import ThreadPoolExecutor

from browser import Tester

file, *names = sys.argv[1:] or ["out/map.html"]
FLOOD = """const { row: k, stop } = PLACE, row = page.surface.rows[k], W = page.world, c = row.stock.at(row, row.stops[stop].at, 2), side = -row.stops[stop].doors || 1;
const s = Math.sin(c.yaw), q = Math.cos(c.yaw), door = row.stock.doors(row, 2)[0].z, x0 = c.middle.x + 2.6 * side * q + door * s, z0 = c.middle.z - 2.6 * side * s + door * q, y0 = c.middle.y + row.stock.floor;
page.roaming.startAt('walk', { x: x0, y: y0, z: z0, heading: 0 }); await until(() => mode() === 'walk', 20000); await until(() => document.body.dataset.ready, 3000); await pass(30);
const STEP = .5, key = (i, j, h) => `${i},${j},${Math.round(h)}`, squares = new Map(), seen = new Set(); let at, count = 0, top = y0, low = y0;
const put = (i, j, h) => { const name = `${Math.floor(i / 40)},${Math.floor(j / 40)}`; if (!squares.has(name)) squares.set(name, []); squares.get(name).push([i, j, h]); };
W.prepare({ x: x0, y: y0, z: z0 });
const first = W.footing(x0, z0, y0 + .3)?.height;
if (first === undefined || Math.abs(first - y0) > .3) return ['no platform'];
put(0, 0, first); seen.add(key(0, 0, first));
while (squares.size) {
  const [name, list] = [...squares].sort((a, b) => b[1].length - a[1].length)[0]; squares.delete(name);
  const [u, v] = name.split(',').map(Number); W.prepare({ x: x0 + (u * 40 + 20) * STEP, y: list[0][2], z: z0 + (v * 40 + 20) * STEP }); await pass(1);
  while (list.length) {
    const [i, j, h] = list.pop(); count++; low = Math.min(low, h); top = Math.max(top, h);
    const x = x0 + i * STEP, z = z0 + j * STEP, road = W.height(x, z, h, .3, true);
    if (road !== undefined && count > 20) return ['street', count, page.origin[0] + x, page.origin[1] - z];
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const a = i + di, b = j + dj, X = x0 + a * STEP, Z = z0 + b * STEP;
      if (Math.hypot(a, b) * STEP > 220) continue;
      let y = h; let ok = true;
      // Two short steps, so that a kerb or a stair counts as it does for a walker.
      for (const t of [.5, 1]) { const px = x + (X - x) * t, pz = z + (Z - z) * t, f = W.footing(px, pz, y); if (!f || f.wet || f.buried || f.height < y - .6) { ok = false; break; } y = f.height; }
      if (!ok || seen.has(key(a, b, y))) continue;
      const free = W.pushOut(X, Z, 0, .25, .25, y + .5, y + 1.7);
      if (!free.free || Math.hypot(free.x - X, free.z - Z) > .3 || W.ceiling(X, Z, y + .5) < y + 1.7) continue;
      seen.add(key(a, b, y)); (Math.floor(a / 40) === u && Math.floor(b / 40) === v ? list : (put(a, b, y), [])).push([a, b, y]);
    }
  }
  if (count > 60000) break;
}
return ['closed', count, +(low - y0).toFixed(1), +(top - y0).toFixed(1)];"""


def flood(places):
    found = []
    with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
        t.open()
        t.run("until(() => page.surface?.rows.length, 300)")
        for name, row, stop in places:
            found.append((name, row, stop, t.do(FLOOD.replace("PLACE", f"{{ row: {row}, stop: {stop} }}"))))
            print(*found[-1], flush=True)
    return found


with Tester(file, "low", viewport={"width": 600, "height": 400}) as t:
    t.open()
    # Each platform once, for the first way that stops there.
    places = t.do("""await until(() => page.surface?.rows.length, 300); const seen = [], found = [];
    page.surface.rows.forEach((row, k) => !row.stock.sealed && row.stops.forEach(({ name, at }, i) => { const p = row.stock.at(row, at, 2).middle;
      if (seen.some(q => q.distanceTo(p) < 2.5)) return; seen.push(p); found.push([name, k, i]); })); return found;""")
places = [place for place in places if not names or any(place[0].startswith(name) for name in names)]
with ThreadPoolExecutor(4) as pool:
    found = sorted(row for rows in pool.map(flood, [places[k::4] for k in range(4) if places[k::4]]) for row in rows)
ends = {}
for name, _, _, result in found:
    ends.setdefault(name, []).append(result[0])
print(f"\n{sum('street' in own for own in ends.values())} of {len(ends)} stations have a way from a street to a platform")
for what in ("street", "closed", "no platform"):
    print(what + ":", ", ".join(f"{name} {own.count(what)}/{len(own)}" for name, own in sorted(ends.items()) if what in own))
