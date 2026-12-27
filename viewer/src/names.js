import { bytesOf, read } from './read.js';

// How far from the edge of a road or path its name still counts, such as on the pavement. In metres.
const REACH = 8;

function inside(points, x, z) {
  let odd = false;
  for (let i = 0, j = points.length - 2; i < points.length; j = i, i += 2) {
    const [ax, az, bx, bz] = [points[i], points[i+1], points[j], points[j+1]];
    if (az > z !== bz > z && x < (bx - ax) * (z - az) / (bz - az) + ax) odd = !odd;
  }
  return odd;
}

// Show the name of the road, path, square or park where one walks or drives. where() gives the place and the heading, and
// whether it is on a deck, or nothing. generator/PIECES.md describes the files.
export function setupNames({ nearby, where }) {
  const label = document.getElementById('street'), files = new Map();
  let shown = '', next = '', since = 0;
  async function load(cell) {
    files.set(cell, []);
    const packed = bytesOf(await read(`tiles/${cell.piece}/names_${cell.name}.js`, 'names'));
    const [names, ways] = await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
    files.set(cell, ways.map(([name, kind, half, level, steps]) => {
      const points = steps.map((_, i) => i < 2 ? steps[i] : 0);
      for (let i = 2; i < steps.length; i++) points[i] = points[i-2] + steps[i];
      return { name: names[name], kind, half, level, points: points.map((v, i) => v + (i % 2 ? cell.z : cell.x)) };
    }));
  }
  // The cost of each name in reach: how far away its road is, and how much it leads elsewhere. So a crossing keeps the road
  // that one follows.
  function find({ x, z, heading, deck }) {
    const costs = new Map(), areas = [], [east, south] = [Math.sin(heading), Math.cos(heading)];
    for (const { name, kind, half, level, points } of nearby({ x, z }, 20).flatMap(cell => files.get(cell) ?? [])) {
      if (kind > 1) {
        if (inside(points, x, z)) areas.push([kind, name]);
        continue;
      }
      // The map draws no tunnels.
      if (level < 0 || level > 0 !== deck) continue;
      for (let i = 0; i < points.length - 2; i += 2) {
        const [ax, az] = [points[i], points[i+1]], [dx, dz] = [points[i+2] - ax, points[i+3] - az], long = Math.hypot(dx, dz) || 1;
        const t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / long ** 2)), away = Math.max(0, Math.hypot(ax + t * dx - x, az + t * dz - z) - half);
        const cost = away + 4 * Math.abs(dx * south - dz * east) / long;
        if (away < REACH && !(cost > costs.get(name))) costs.set(name, cost);
      }
    }
    const [best] = [...costs].sort((a, b) => a[1] - b[1]);
    if (!best) return areas.sort((a, b) => a[0] - b[0])[0]?.[1] ?? '';
    return costs.get(shown) < best[1] + 1.5 ? shown : best[0];
  }
  setInterval(() => {
    const place = where();
    if (place) for (const cell of nearby(place, 100)) if (!files.has(cell)) load(cell).catch(console.error);
    let name = place ? find(place) : '';
    // A ramp counts as a bridge before it is high, and as ground after.
    if (place && !name) name = find({ ...place, deck: !place.deck });
    if (name !== next) [next, since] = [name, performance.now()];
    // Wait a second before a change, so that a crossing does not flicker. The first name comes at once, and the end of a trip
    // takes the last one away.
    if (next === shown || shown && place && performance.now() - since < 1000) return;
    shown = next;
    label.className = '';
    if (shown) setTimeout(() => {
      label.textContent = shown;
      label.className = 'on';
    }, label.textContent ? 300 : 0);
  }, 250);
}
