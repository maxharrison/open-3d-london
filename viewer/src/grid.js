// Find the triangles and walls near a point, through squares of 4 m. Everything lies in a few typed arrays, so that
// worker.js can build them and hand them over.

const ROADS = new Set(['road', 'paved_road', 'sett_road', 'bus_lane', 'cycleway', 'paved_cycleway', 'crossing', 'marking', 'yellow_marking']);
const WATER = new Set(['river', 'lake', 'fountain']);
const SOFT = new Set(['grass', 'garden', 'scrub', 'wetland', 'flowerbed', 'earth', 'construction']);
const LOOSE = new Set(['gravel', 'sand', 'ballast']);
const ASPHALT = new Set(['road', 'asphalt_path', 'cycleway', 'bus_lane', 'crossing', 'marking', 'yellow_marking']);

// Numbers below a limit, in as few bytes as they need.
const whole = (limit, list) => new (limit < 65536 ? Uint16Array : Uint32Array)(list);
// List for each square what touches it. bounds(i) gives the west, north, east and south edge of a thing.
function squares(count, bounds) {
  const boxes = new Int32Array(4 * count);
  let west = Infinity, north = Infinity, east = -Infinity, south = -Infinity;
  for (let i = 0; i < count; i++) {
    const box = bounds(i);
    for (let k = 0; k < 4; k++) boxes[4*i+k] = Math.floor(box[k] / 4);
    west = Math.min(west, boxes[4*i]);
    north = Math.min(north, boxes[4*i+1]);
    east = Math.max(east, boxes[4*i+2]);
    south = Math.max(south, boxes[4*i+3]);
  }
  if (!count) west = north = east = south = 0;
  const across = east - west + 1, starts = new Uint32Array(across * (south - north + 1) + 1);
  const each = then => {
    for (let i = 0; i < count; i++) for (let v = boxes[4*i+1] - north; v <= boxes[4*i+3] - north; v++) {
      for (let u = boxes[4*i] - west; u <= boxes[4*i+2] - west; u++) then(v * across + u, i);
    }
  };
  each(square => { starts[square + 1]++; });
  for (let i = 1; i < starts.length; i++) starts[i] += starts[i-1];
  const items = whole(count, starts.at(-1)), next = starts.slice();
  each((square, i) => { items[next[square]++] = i; });
  return { west, north, across, down: south - north + 1, starts, items };
}
// Triangles with flags for road, water and stairs in the low three bits. The higher bits describe how the ground sounds.
function triangles(corners, kinds, at) {
  const list = whole(corners.reduce((most, corner) => Math.max(most, corner), 0), corners);
  return { corners: list, kinds: Uint8Array.from(kinds), grid: squares(list.length / 3, i => {
    const [a, b, c] = [at(list[3*i]), at(list[3*i+1]), at(list[3*i+2])];
    return [Math.min(a[0], b[0], c[0]), Math.min(a[2], b[2], c[2]), Math.max(a[0], b[0], c[0]), Math.max(a[2], b[2], c[2])];
  }) };
}
// A wall is a straight line on the plan and two heights: x, z, x, z, bottom, top.
export function wallGrid(list) {
  const walls = Float32Array.from(list);
  return { walls, grid: squares(walls.length / 6, i => {
    const [x, z, u, w] = walls.subarray(6 * i, 6 * i + 4);
    return [Math.min(x, u), Math.min(z, w), Math.max(x, u), Math.max(z, w)];
  }) };
}

// The ground of a tile: surfaces to stand on, undersides of decks, and the walls of bridges and rivers.
export function indexGround({ positions, index, levels, step }, kinds) {
  const at = v => [positions[4*v] * step, positions[4*v+1] * step, positions[4*v+2] * step];
  const surfaces = [], what = [], undersides = [], walls = [];
  let from = 0;
  for (const level of levels) level.forEach((size, k) => {
    const kind = kinds[k], sound = SOFT.has(kind) ? 1 : LOOSE.has(kind) ? 2 : ASPHALT.has(kind) ? 3 : 0;
    const flags = Number(ROADS.has(kind)) + 2 * Number(WATER.has(kind)) + 4 * Number(kind === 'steps') + 8 * sound;
    if (kind !== 'kerb') for (let i = from; i < from + size; i += 3) {
      const a = 4 * index[i], b = 4 * index[i+1], c = 4 * index[i+2];
      if (kind !== 'structure') {
        surfaces.push(index[i], index[i+1], index[i+2]);
        what.push(flags);
      } else if (positions[b] === positions[c] && positions[b+2] === positions[c+2]) {
        // Upright faces take two triangles: two bottom corners, then the top of the second and of the first.
        // Split them into level walls, half a metre of slope at a time.
        const [p, q, r, s] = [index[i], index[i+1], index[i+2], index[i+5]].map(at);
        const parts = Math.max(1, Math.ceil(2 * Math.max(Math.abs(p[1] - q[1]), Math.abs(r[1] - s[1]))));
        const mix = (u, v, k, t) => u[k] + (v[k] - u[k]) * t;
        for (let n = 0; n < parts; n++) {
          const t = n / parts, u = (n + 1) / parts;
          walls.push(mix(p, q, 0, t), mix(p, q, 2, t), mix(p, q, 0, u), mix(p, q, 2, u),
            Math.min(mix(p, q, 1, t), mix(p, q, 1, u)), Math.max(mix(s, r, 1, t), mix(s, r, 1, u)));
        }
        i += 3;
      } else if ((positions[b] - positions[a]) * (positions[c+2] - positions[a+2]) > (positions[c] - positions[a]) * (positions[b+2] - positions[a+2])) {
        // The undersides of decks face down.
        undersides.push(index[i], index[i+1], index[i+2]);
      }
    }
    from += size;
  });
  return { surfaces: triangles(surfaces, what, at), ceilings: triangles(undersides, new Uint8Array(undersides.length / 3), at), walls: wallGrid(walls) };
}

// Building walls and roofs. Each wall starts with two base corners and then the top of the second.
export function indexBuildings(xyz, ids, stacks) {
  const at = v => xyz.subarray(3 * v, 3 * v + 3), walls = [], roofs = [];
  for (let i = 0; i < ids.length; i += 3) {
    const a = 3 * ids[i], b = 3 * ids[i+2], c = 3 * ids[i+1];
    if (xyz[a+1] === xyz[b+1] && xyz[b] === xyz[c] && xyz[b+2] === xyz[c+2] && xyz[c+1] > xyz[b+1]) {
      walls.push(xyz[a], xyz[a+2], xyz[b], xyz[b+2], xyz[a+1], xyz[c+1]);
    } else roofs.push(ids[i], ids[i+2], ids[i+1]);
  }
  walls.push(...stacks.flat());
  return { roofs: triangles(roofs, new Uint8Array(roofs.length / 3), at), walls: wallGrid(walls) };
}

// A bridge's simple model, as three points for each triangle. Its undersides are ceilings, its tops are floors to walk
// and land on, and the rest are walls. Cut those into level strips, which follow an arch.
export function indexSolid(xyz) {
  const at = v => xyz.subarray(3 * v, 3 * v + 3), surfaces = [], undersides = [], walls = [];
  for (let i = 0; i < xyz.length / 3; i += 3) {
    const corners = [at(i), at(i + 1), at(i + 2)], [a, b, c] = corners;
    const [ux, uy, uz] = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], [vx, vy, vz] = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
    const up = uz * vx - ux * vz, size = Math.hypot(uy * vz - uz * vy, up, ux * vy - uy * vx);
    if (Math.abs(up) > .5 * size) {
      (up > 0 ? surfaces : undersides).push(i, i + 1, i + 2);
      continue;
    }
    // Stop short of the top, or a plane rolling over a joint would hit the face under it.
    const low = Math.min(a[1], b[1], c[1]), high = Math.max(a[1], b[1], c[1]), strips = Math.ceil((high - low) / .4);
    for (let s = 0; s < strips; s++) {
      const y = low + (s + .5) * (high - low) / strips, cut = [];
      corners.forEach((p, k) => {
        const q = corners[(k + 1) % 3], t = (y - p[1]) / (q[1] - p[1]);
        if ((p[1] > y) !== (q[1] > y)) cut.push(p[0] + (q[0] - p[0]) * t, p[2] + (q[2] - p[2]) * t);
      });
      if (Math.hypot(cut[2] - cut[0], cut[3] - cut[1]) < .01) continue;
      walls.push(...cut, low + s * (high - low) / strips, Math.min(high - .1, low + (s + 1) * (high - low) / strips));
    }
  }
  const none = list => new Uint8Array(list.length / 3);
  return { surfaces: triangles(surfaces, none(surfaces), at), ceilings: triangles(undersides, none(undersides), at), walls: wallGrid(walls) };
}
