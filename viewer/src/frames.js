import * as THREE from 'three';
import { linear } from './materials.js';

// The unfinished buildings of a construction site, as one shape: slabs, columns, cores, screens, scaffolding, netting and the
// sheet walls of pits. overrides/docs/SITES.md has the sizes. All colours are in the dark scale of furniture.js.
const FLOOR = 3.5, SLAB = .28;
const CONCRETE = 0x4e4b45, EDGE = 0x5a574f, STEEL = 0x1a1e21, ORANGE = 0x9c2402, TUBE = 0x43484b, BOARD = 0x4a3216, RUST = 0x2c120a, RAIL = 0x9a5200;
const NETS = [0x9a9a94, 0x1f4a2c, 0x1d3a5a];

export function frameBuilder() {
  const position = [], normal = [], color = [], net = [], corner = new THREE.Vector3(), paints = new Map();
  let tint;
  const paint = hex => {
    if (!paints.has(hex)) paints.set(hex, linear(hex).toArray());
    tint = paints.get(hex);
  };
  // Three or four corners, anticlockwise from where one sees them. sheet has the place of each one on a net.
  function face(a, b, c, d, both, sheet) {
    const [ux, uy, uz] = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e = d ?? c, [vx, vy, vz] = [e[0] - a[0], e[1] - a[1], e[2] - a[2]];
    corner.set(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx).normalize();
    const all = [a, b, c, ...d ? [a, c, d] : []], at = d ? [0, 1, 2, 0, 2, 3] : [0, 1, 2];
    const add = sign => at.map((_, i) => sign > 0 ? i : at.length - 1 - i).forEach(i => {
      position.push(...all[i]);
      normal.push(sign * corner.x, sign * corner.y, sign * corner.z);
      color.push(...tint);
      if (sheet) net.push(...sheet[at[i]]);
    });
    add(1);
    if (both) add(-1);
  }
  // Something upright on an outline of [x, z], with its flat ends.
  function prism(ring, low, high, top = true, bottom = false) {
    ring.forEach(([x, z], i) => {
      const [u, w] = ring[(i + 1) % ring.length];
      face([x, low, z], [u, low, w], [u, high, w], [x, high, z]);
    });
    if (!top && !bottom) return;
    for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(ring.map(([x, z]) => new THREE.Vector2(x, -z)), [])) {
      const [p, q, r] = [ring[a], ring[b], ring[c]], turned = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) > 0, [s, t] = turned ? [r, q] : [q, r];
      if (top) face([p[0], high, p[1]], [s[0], high, s[1]], [t[0], high, t[1]]);
      if (bottom) face([p[0], low, p[1]], [t[0], low, t[1]], [s[0], low, s[1]]);
    }
  }
  const square = (x, z, half, [ax, az]) => [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(([a, b]) => [x + half * (a * ax - b * az), z + half * (a * az + b * ax)]);
  return { paint, face, prism, square, geometry() {
    const shape = new THREE.BufferGeometry();
    for (const [name, list] of Object.entries({ position, normal, color })) shape.setAttribute(name, new THREE.Float32BufferAttribute(list, 3));
    if (net.length) shape.setAttribute('net', new THREE.Float32BufferAttribute(net, 2));
    return shape;
  } };
}

const inside = (ring, x, z) => {
  let odd = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [ax, az] = ring[i], [bx, bz] = ring[j];
    if (az > z !== bz > z && x < (bx - ax) * (z - az) / (bz - az) + ax) odd = !odd;
  }
  return odd;
};
const away = (ring, x, z) => Math.min(...ring.map(([ax, az], i) => {
  const [bx, bz] = ring[(i + 1) % ring.length], dx = bx - ax, dz = bz - az, t = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(ax + t * dx - x, az + t * dz - z);
}));
// A list of numbers as [x, z] corners, in the order in which prism() has its sides look outwards.
function outline(list) {
  const ring = [];
  for (let i = 0; i < list.length; i += 2) ring.push([list[i], list[i+1]]);
  const turn = ring.reduce((sum, [x, z], i) => sum + x * ring[(i + 1) % ring.length][1] - ring[(i + 1) % ring.length][0] * z, 0);
  return turn > 0 ? ring.reverse() : ring;
}

// Add one building of the file of a cell, with its nets to a builder of their own. Return its solid sides as [x, z, x, z, low, high].
export function addFrame(build, nets, [flat, middle, base, stage, from, built, seed]) {
  const { paint, face, prism, square } = build, ring = outline(flat), core = outline(middle), sides = [];
  const edges = ring.map((a, i) => {
    const b = ring[(i + 1) % ring.length], long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, along = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
    return { a, b, long, along, out: [-along[1], along[0]] };
  });
  const wall = (shape, low, high) => shape.forEach(([x, z], i) => sides.push([x, z, ...shape[(i + 1) % shape.length], low, high]));
  const beside = ({ a, along, out }, at, off) => [a[0] + along[0] * at + out[0] * off, a[1] + along[1] * at + out[1] * off];
  // A flat strip along an edge, off metres outside it, seen from both sides.
  const strip = (edge, start, end, off, low, high) => {
    const [p, q] = [beside(edge, start, off), beside(edge, end, off)];
    face([p[0], low, p[1]], [q[0], low, q[1]], [q[0], high, q[1]], [p[0], high, p[1]], true);
  };
  if (stage === 1) {
    // The pit. The ground slopes down within a metre of its edge, so the walls stand inside of that, and a beam covers the gap.
    const inner = ring.map((p, i) => {
      const { out: [ax, az] } = edges[(i + edges.length - 1) % edges.length], { out: [bx, bz] } = edges[i], size = .9 / Math.max(.3, (1 + ax * bx + az * bz) / 1);
      return [p[0] - (ax + bx) * size, p[1] - (az + bz) * size];
    });
    paint(CONCRETE);
    edges.forEach((edge, i) => {
      const j = (i + 1) % ring.length, [p, q] = [beside(edge, -.9, .9), beside(edge, edge.long + .9, .9)], y = base + .25;
      face([inner[i][0], y, inner[i][1]], [p[0], y, p[1]], [q[0], y, q[1]], [inner[j][0], y, inner[j][1]], true);
      strip(edge, -.9, edge.long + .9, .9, base - .5, y);
    });
    paint(RUST);
    for (const edge of inner.map((a, i) => ({ ...edges[i], a, long: Math.hypot(inner[(i + 1) % inner.length][0] - a[0], inner[(i + 1) % inner.length][1] - a[1]) }))) {
      const folds = Math.max(2, 2 * Math.round(edge.long / .7));
      for (let i = 0; i < folds; i++) {
        const [p, q] = [i, i + 1].map(k => beside(edge, edge.long * k / folds, k % 4 < 2 ? .1 : -.1));
        face([p[0], base - 4.3, p[1]], [q[0], base - 4.3, q[1]], [q[0], base + 1, q[1]], [p[0], base + 1, p[1]], true);
      }
    }
    wall(inner, base - 4, base + 1);
    return sides;
  }
  const longest = edges.toSorted((p, q) => q.long - p.long), [{ along: axis }] = longest, steel = stage > 2 && seed % 3 === 0;
  const top = base + built * FLOOR, height = stage === 2 ? 3 + seed % 4 : built + (stage === 3 ? 2 : 1);
  // Where the columns stand: a grid along the longest side, and none in the core.
  const columns = [], [ox, oz] = ring.reduce(([x, z], p) => [x + p[0] / ring.length, z + p[1] / ring.length], [0, 0]);
  const reach = Math.max(...ring.map(([x, z]) => Math.hypot(x - ox, z - oz)));
  for (let i = -Math.ceil(reach / 7.5); i <= reach / 7.5; i++) for (let j = -Math.ceil(reach / 7.5); j <= reach / 7.5; j++) {
    const x = ox + 7.5 * (i * axis[0] - j * axis[1]), z = oz + 7.5 * (i * axis[1] + j * axis[0]);
    if (inside(ring, x, z) && away(ring, x, z) > 1.5 && !(core.length && (inside(core, x, z) || away(core, x, z) < 1.2))) columns.push([x, z]);
  }
  for (const edge of edges) {
    const parts = Math.max(1, Math.round(edge.long / 7.5));
    if (edge.long > 2) for (let i = 0; i < parts; i++) columns.push(beside(edge, edge.long * i / parts + .5, -.55));
  }
  if (core.length) {
    paint(CONCRETE);
    prism(core, base + from * FLOOR, base + height * FLOOR);
    wall(core, base, base + height * FLOOR);
  }
  if (stage === 2) {
    paint(EDGE);
    prism(ring, base - .3, base + .25);
    for (const [x, z] of columns) {
      paint(CONCRETE);
      prism(square(x, z, .225, axis), base + .25, base + 1.3);
      // The ends of the steel bars that the next column goes round.
      paint(RUST);
      prism(square(x, z, .13, axis), base + 1.3, base + 2.2, false);
    }
  } else if (built > from) {
    for (let k = from; k <= built; k++) {
      const y = base + k * FLOOR;
      if (k > from || !from) {
        paint(EDGE);
        prism(ring, y - SLAB, k ? y : y + .15, true, true);
      }
      if (k === built) break;
      paint(steel ? STEEL : CONCRETE);
      for (const [x, z] of columns) prism(square(x, z, steel ? .17 : .225, axis), y, y + FLOOR - SLAB, false);
      if (steel) for (const edge of edges) strip(edge, 0, edge.long, -.4, y + FLOOR - SLAB - .4, y + FLOOR - SLAB);
      // Rails at every open edge, and screens on the highest floors while the frame still grows.
      const screen = stage === 3 && k >= built - 3;
      paint(screen ? ORANGE : RAIL);
      for (const edge of edges) for (const [low, high] of screen ? [[0, 1.1]] : [[.55, .6], [1.05, 1.1]]) strip(edge, 0, edge.long, .02, y + low, y + high);
    }
    wall(ring, base, top);
    if (stage === 3) {
      paint(RUST);
      for (const [x, z] of columns) prism(square(x, z, .13, axis), top, top + .9, false);
      paint(ORANGE);
      for (const edge of edges) strip(edge, 0, edge.long, .02, top, top + 1.1);
    }
  }
  // The orange form in which the next piece of the core is cast.
  if (core.length && stage < 4) {
    const [cx, cz] = core.reduce(([x, z], p) => [x + p[0] / core.length, z + p[1] / core.length], [0, 0]), y = base + height * FLOOR;
    paint(ORANGE);
    prism(core.map(([x, z]) => [x + .3 * Math.sign(x - cx), z + .3 * Math.sign(z - cz)]), y - 1.2, y + 1.4);
  }
  // Scaffolding on the two longest sides, or on a part of one when the building is nearly done, with a net where walls are missing.
  const scaffolds = stage === 4 ? longest.slice(0, 2).map(edge => [edge, 0, edge.long]) : stage === 5 ? [[longest[0], longest[0].long * .2, longest[0].long * .5]] : [];
  for (const [side, [edge, start, end]] of scaffolds.entries()) {
    const high = top + 1.2, bays = Math.max(1, Math.round((end - start) / 2.4));
    paint(TUBE);
    for (let i = 0; i <= bays; i++) for (const off of [.2, 1.4]) prism(square(...beside(edge, start + (end - start) * i / bays, off), .035, edge.along), base, high, false);
    for (let y = base + 2; y < high; y += 2) {
      paint(BOARD);
      const [p, q, r, s] = [[start, .25], [end, .25], [end, 1.35], [start, 1.35]].map(([at, off]) => beside(edge, at, off));
      face([p[0], y, p[1]], [q[0], y, q[1]], [r[0], y, r[1]], [s[0], y, s[1]], true);
      paint(TUBE);
      strip(edge, start, end, 1.42, y + .97, y + 1.03);
    }
    if (stage === 4) {
      // Sheets of net hang from pole to pole, one bay wide and two boards high. Few sites cover all of a side: some have them
      // only from one end on, or not up to the top, and here and there one is missing.
      const chance = k => (Math.abs(Math.sin(seed * 12.9898 + side * 4.1 + k * 78.233)) * 43758.5453) % 1;
      const wide = side === 0 && chance(1) < .35 ? 1 : .35 + .45 * chance(2), first = chance(3) < .5 ? 0 : bays - Math.ceil(bays * wide), last = first + Math.ceil(bays * wide);
      const bottom = Math.floor(from * FLOOR / 4), rows = Math.ceil((high - base) / 4), up = rows - (chance(4) < .5 ? 0 : Math.floor((rows - bottom) * .4 * chance(5)));
      nets.paint(NETS[seed % NETS.length]);
      for (let i = first; i < last; i++) for (let k = bottom; k < up; k++) {
        if (chance(7 + i * 31 + k) < .02) continue;
        const [p, q] = [i, i + 1].map(n => beside(edge, start + (end - start) * n / bays, 1.5)), low = Math.max(base + from * FLOOR, base + 4 * k), top = Math.min(high, base + 4 * k + 4);
        const u = i + 64 * (seed % 50), [v, w] = [low, top].map(y => (y - base) / 4);
        if (top > low) nets.face([p[0], low, p[1]], [q[0], low, q[1]], [q[0], top, q[1]], [p[0], top, p[1]], true, [[u, v], [u + 1, v], [u + 1, w], [u, w]]);
      }
    }
  }
  // A hoist up a side without scaffolding.
  if (stage === 4 && longest[2]?.long > 6) {
    const edge = longest[2], at = edge.long / 2;
    paint(TUBE);
    for (const [along, off] of [[-.35, .6], [.35, .6], [-.35, 1.3], [.35, 1.3]]) prism(square(...beside(edge, at + along, off), .05, edge.along), base, top + 2.5, false);
    paint(RAIL);
    for (const side of [-1.3, 1.3]) prism(square(...beside(edge, at + side, 1), .75, edge.along), base + (seed % 7 + side) % 5 * 2 + .5, base + (seed % 7 + side) % 5 * 2 + 3, true, true);
  }
  return sides;
}
