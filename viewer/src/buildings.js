import * as THREE from 'three';
import { List } from './list.js';
import { roofDetails } from './roofs.js';

// The shape of the generated buildings. worker.js runs this. layers.js holds their materials.

// Add a vertex wherever a ring edge crosses a roof crease. Each piece keeps what its wall is, and how far along it starts.
function creaseRing(path, coordinate, creases) {
  return path.flatMap((a, i) => {
    const b = path[(i + 1) % path.length], ca = coordinate(a), cb = coordinate(b);
    const cuts = creases.filter(c => (c - ca) * (c - cb) < 0).map(c => (c - ca) / (cb - ca));
    return [a, ...cuts.sort((x, y) => x - y).map(t =>
      Object.assign(a.clone().lerp(b, t), { side: a.side, wall: a.wall, from: a.distanceTo(b) * t }))];
  });
}

// Split triangles along a crease so each piece lies on one roof plane.
function creaseFaces(faces, coordinate, crease) {
  return faces.flatMap(face => {
    const d = face.map(p => coordinate(p) - crease);
    const side = d.map(x => x > 1e-6 ? 1 : x < -1e-6 ? -1 : 0);
    if (!side.includes(1) || !side.includes(-1)) return [face];
    const cut = (i, j) => face[i].clone().lerp(face[j], d[i] / (d[i] - d[j]));
    const on = side.indexOf(0);
    if (on >= 0) {
      const [a, b, c] = [on, (on + 1) % 3, (on + 2) % 3].map(i => face[i]);
      const m = cut((on + 1) % 3, (on + 2) % 3);
      return [[a, b, m], [a, m, c]];
    }
    const i = [0, 1, 2].find(k => side[k] !== side[(k + 1) % 3] && side[k] !== side[(k + 2) % 3]);
    const [j, k] = [(i + 1) % 3, (i + 2) % 3];
    const ab = cut(i, j), ac = cut(i, k);
    return [[face[i], ab, ac], [ab, face[j], face[k]], [ab, face[k], ac]];
  });
}

// Fit bays across shallow bends and all the pieces of an edge split by roof creases. A front never runs on into a back.
// real has three numbers for each front with measured windows: the middle of the first one in metres from the left end as seen
// from the street, the step to the next, and how many there are. A step of 0 leaves the front as it is. Takes the fronts off
// the list. Returns where each piece begins and ends in bays, the bays in a metre, and the first bay with a window and the one
// after the last.
export function wallRuns(path, bay, real = []) {
  const edges = path.map((a, i) => path[(i + 1) % path.length].clone().sub(a));
  const lengths = edges.map(edge => edge.length());
  edges.forEach(edge => edge.normalize());
  const corner = i => {
    const last = (i + path.length - 1) % path.length;
    return edges[i].dot(edges[last]) < .97 || path[i].side !== path[last].side;
  };
  const start = Math.max(0, edges.findIndex((_, i) => corner(i)));
  const runs = [];
  for (let j = 0; j < path.length; j++) {
    const i = (start + j) % path.length;
    if (!j || corner(i)) runs.push({ length: 0, indices: [] });
    const run = runs[runs.length - 1];
    run.length += lengths[i];
    run.indices.push(i);
  }
  const result = [];
  for (const run of runs) {
    const { side } = path[run.indices[0]], [first, step, count] = side === 'f' && real.shift() || [0, 0, 0];
    const scale = step ? 1 / step : Math.round(run.length / bay(side)) / run.length || 0;
    // A ring runs from right to left as seen from the street. Count from a whole bay, so that no number is below 0.
    const start = step && (run.length - first) / step - count + .5, low = step && Math.ceil(Math.max(0, start)), high = step ? low + count : Infinity;
    let offset = step && (low - start) * step;
    for (const i of run.indices) {
      result[i] = [offset * scale, (offset + lengths[i]) * scale, scale, low, high];
      offset += lengths[i];
    }
  }
  return result;
}

// The bays whose window a door takes, all in bays: the middle of the door, its width, and that of the window where it is measured.
export function takenBays(at, across, pane) {
  const half = Math.max(0, across / 2 - .02), from = pane ? Math.ceil(at - half - pane / 2 - .5) : Math.floor(at - half);
  const to = pane ? Math.floor(at + half + pane / 2 - .5) : Math.floor(at + half);
  return Array.from({ length: Math.max(0, to - from + 1) }, (_, i) => from + i);
}

// Merge the footprints into one mesh and keep the roof holes for courtyards.
// Pitched roofs rise from top - rise, along an axis chosen by the generator.
export function buildingPart({ styles, plant, facades, doors, stacks }, blocks) {
  const details = roofDetails();
  const floats = () => new List(Float32Array), bytesList = () => new List(Uint8Array);
  const positions = floats(), colours = floats(), uv = floats(), indices = new List(Uint32Array);
  const levels = floats(), openings = bytesList(), trims = bytesList(), glazing = bytesList(), frames = bytesList(), finishes = bytesList();
  const colour = new THREE.Color();
  const tint = hex => new THREE.Color(Math.abs(hex));
  const bytes = hex => tint(hex).toArray().map(c => Math.round(255 * c));
  let layout, pane, trim, glass, frame, surface;
  function vertex(p, y, u, v) {
    positions.push(p.x, y, p.y);
    colours.push(colour.r, colour.g, colour.b);
    uv.push(u, v);
    levels.push(...layout);
    openings.push(...pane);
    trims.push(...trim);
    glazing.push(...glass);
    frames.push(...frame);
    finishes.push(...surface);
  }
  // Where each building starts in the two index lists, so that hideRows() can skip it.
  const starts = [];
  for (const [id, block] of blocks) {
    starts.push([indices.length, details.count()]);
    const [rings, bottom, top, base, floors, style, seed, look, sides, tall, , shape, rise = 0, angle = 0, glazed, inset] = block;
    const [wall, covering, bay, ratio, fraction, high, head, , , foot, lower, band, upper, , , width, height, breast, , , , roofScan] = styles[style];
    const back = styles[facades[look]?.[0]];
    let walls = 0;
    let paths = rings.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2, walls++) {
        path.push(Object.assign(new THREE.Vector2(ring[i], ring[i+1]), { side: back && sides[walls] || 'f', wall: walls, from: 0 }));
      }
      return path;
    });
    const eaves = top - rise, outline = paths[0];
    const along = new THREE.Vector2(Math.cos(angle), Math.sin(angle));
    if (!shape) {
      // Align seams, terraces and plant with the longest wall. Join the pieces of a straight one.
      let longest = 0;
      const straight = outline.filter((p, i) => {
        const o = outline.at(i - 1), q = outline[(i + 1) % outline.length];
        return Math.abs((p.x - o.x) * (q.y - p.y) - (p.y - o.y) * (q.x - p.x)) > .02 * o.distanceTo(p) * p.distanceTo(q);
      });
      straight.forEach((p, i) => {
        const q = straight[(i + 1) % straight.length], length = p.distanceTo(q);
        if (length > longest) {
          longest = length;
          along.subVectors(q, p).normalize();
        }
      });
    }
    const across = new THREE.Vector2(-along.y, along.x);
    if (plant[id]) details.units(plant[id], along, across, top, seed);
    if (!shape && Math.abs(floors) >= 4 && band !== 1 && band !== 4 && THREE.ShapeUtils.area(outline) >= 120) {
      for (const path of paths) details.parapet(path, top, p => tint(p.side === 'f' ? wall : back[0]));
    }
    for (let i = 0; i < (stacks[id]?.length ?? 0); i += 4) {
      details.stack(stacks[id].slice(i, i + 4), eaves - .5, top + 1.2, tint((back ?? styles[style])[0]));
    }
    const us = outline.map(p => p.dot(along)), vs = outline.map(p => p.dot(across));
    const [uMin, uMax, vMin, vMax] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)];
    const mid = (vMin + vMax) / 2, half = (vMax - vMin) / 2;
    const centre = along.clone().multiplyScalar((uMin + uMax) / 2).addScaledVector(across, mid);
    // Gabled, round and skillion roofs are height fields with straight creases.
    let coordinate = p => p.dot(across), creases = [], field = () => 0;
    if (shape === 'skillion') {
      coordinate = p => p.dot(along);
      field = p => rise * (uMax - p.dot(along)) / (uMax - uMin);
    } else if (shape === 'gabled') {
      creases = [mid];
      field = p => rise * (1 - Math.abs(p.dot(across) - mid) / half);
    } else if (shape === 'round') {
      creases = [1, 2, 3, 4, 5, 6, 7].map(k => mid + half * Math.cos(k * Math.PI / 8));
      field = p => rise * Math.sqrt(Math.max(0, 1 - ((p.dot(across) - mid) / half) ** 2));
    }
    paths = paths.map(path => creaseRing(path, coordinate, creases));
    const lift = p => eaves + field(p);
    const finish = hex => colour.copy(tint(hex)).multiplyScalar(hex < 0 ? .87 + seed / 1000 : 1);
    // A front with a facade measures its floors from the street, so that parts line up. Others start at their own foot.
    const origin = look < 0 ? Math.max(base, bottom) : base, span = Math.max(0, (glazed ? top : eaves) - origin);
    const end = span - (band ? Math.min(upper, span * .3) : 0);
    // Rustication, shopfronts, lobbies and loading bays take the first storey.
    const ground = bottom <= base && lower > 0 && foot >= 2;
    let start = bottom > base ? 0 : Math.min(lower, end * .4);
    if (ground) start = floors === 1 ? end : Math.min(lower, end * .65);
    let pitch = (end - start) / Math.max(1, floors - Number(ground));
    if (floors < 0) {
      pitch = (end + bottom - base) / -floors;
      start = end - Math.floor(end / pitch + .0001) * pitch;
    }
    const row = Math.max(.01, ground && floors === 1 ? start : pitch);
    // A single register on a tall nave still needs room for piers between arches.
    const natural = head === 1 ? Math.min(fraction, 2 * bay / row) : fraction;
    const h = height ? Math.min(.96, height / row) : natural;
    const sill = breast >= 0 ? Math.min(1 - h, breast / row) : (1 - h) * (high ? .88 : .5);
    function setPane(scale) {
      if (look >= 0) {
        // The bay in metres, the plinth and the foot of the wall. The table holds the windows.
        const under = Math.max(0, Math.round((bottom - base) * 20));
        pane = [scale && Math.min(255, Math.round(32 / scale)), Math.min(255, Math.round(lower * 100)), under >> 8, under & 255];
        return;
      }
      const fits = scale && row >= 1.5 && width * scale < 1 && h >= .004;
      const w = ratio && fits ? Math.min(head === 1 && !width ? .44 : .94, width ? width * scale : ratio / h) : 0;
      pane = [Math.round(w * 255), Math.round(h * 255), Math.round(sill * 255), head];
    }
    // Set the colours and the layout for one side of the building.
    function dress(side, scale) {
      const front = side === 'f', [paint, , , , , , , cols, panes, foot, , band, , glassColour, frameColour, , , , stoneTrim, scan, curtain]
        = front ? styles[style] : back;
      glass = [...bytes(glassColour), 255];
      frame = [...bytes(frameColour), stoneTrim * 255];
      surface = [scan, seed, curtain, Number(bottom <= base)];
      finish(paint);
      if (paint < 0) {
        const warmth = (seed % 17 - 8) * .004;
        colour.r *= 1 + warmth;
        colour.b *= 1 - warmth;
      }
      layout = look < 0 ? [start, end, span, Math.max(.01, pitch)] : [tall, front ? end : span, span, -1 - look - (front ? 0 : facades.length)];
      trim = look < 0 ? [bottom > base ? 0 : foot, band, cols, panes] : [bottom > base ? 0 : foot, band, cols * 16 + panes, 0];
      setPane(side === 'p' ? 0 : scale);
      if (!front) pane[1] = 0;
    }
    const real = [...facades[look]?.[9] ?? []];
    const v0 = bottom - origin, runs = paths.map(path => wallRuns(path, side => side === 'f' ? bay : back[2], real));
    paths.forEach((path, j) => {
      for (let i = 0; i < path.length; i++) {
        const a = path[i], b = path[(i + 1) % path.length], ya = lift(a), yb = lift(b);
        if (Math.max(ya, yb) <= bottom + .01) continue;
        const [u, next, scale, low, high] = runs[j][i];
        dress(a.side, scale);
        // A piece of wall can leave out the ground floor window of one bay, so cut it after each bay with a door.
        const bays = new Set();
        for (const [wall, along, across] of doors[id] ?? []) {
          if (wall !== a.wall || !scale) continue;
          const pane = high < Infinity && facades[look][1][0][1] * scale;
          for (const bay of takenBays(u + (along - a.from) * scale, across * scale, pane)) if (bay >= Math.floor(u) && bay < next) bays.add(bay);
        }
        // Where the windows are measured, the wall beside the first and the last of them has none.
        const doored = [...bays].sort((x, y) => x - y), cuts = [...doored.slice(0, -1).map(bay => bay + 1), low, high]
          .filter(cut => cut > u + .001 && cut < next - .001).sort((x, y) => x - y);
        let t0 = 0;
        for (const cut of [...new Set(cuts), next]) {
          const t1 = cut === next ? 1 : (cut - u) / (next - u), middle = u + (next - u) * (t0 + t1) / 2;
          if (doored.length) trim = [...trim.slice(0, 3), Math.min(255, (doored.find(bay => bay + 1 > middle) ?? doored.at(-1)) + 1)];
          if (high < Infinity) setPane(a.side !== 'p' && middle > low && middle < high ? scale : 0);
          const c = t0 ? a.clone().lerp(b, t0) : a, d = t1 < 1 ? a.clone().lerp(b, t1) : b;
          const yc = ya + (yb - ya) * t0, yd = ya + (yb - ya) * t1, uc = u + (next - u) * t0, ud = u + (next - u) * t1;
          // Face walls outwards for shadow casting. Driving reads this corner order.
          const n = positions.length / 3;
          vertex(c, bottom, uc, v0); vertex(d, bottom, ud, v0); vertex(d, yd, ud, yd - origin); vertex(c, yc, uc, yc - origin);
          indices.push(n, n+2, n+1, n, n+3, n+2);
          t0 = t1;
        }
      }
    });
    // Party walls of a mansard stand upright to the top of the roof.
    const flat = shape === 'mansard' && inset.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2) path.push(new THREE.Vector2(ring[i], ring[i+1]));
      return path;
    });
    if (flat) paths.forEach((path, j) => path.forEach((a, i) => {
      if (a.side !== 'p') return;
      const k = (i + 1) % path.length, b = path[k], [u, next] = runs[j][i], n = positions.length / 3;
      dress('p', 0);
      vertex(a, eaves, u, eaves - origin); vertex(b, eaves, next, eaves - origin);
      vertex(flat[j][k], top, next, top - origin); vertex(flat[j][i], top, u, top - origin);
      indices.push(n, n+2, n+1, n, n+3, n+2);
    }));
    const axis = along.angle();
    dress('f', 1 / bay);
    if (!glazed) {
      finish(covering);
      surface = [roofScan, seed, 0, 0];
      pane = trim = [0, 0, 0, 0];
      layout = [1, 1, 1, axis];
    }
    // Glazed roofs keep the facade, with bays in -1 - u so roof UVs stay negative.
    const roofVertex = (p, y, u = 0) => glazed ? vertex(p, y, -1 - u, y - origin) : vertex(p, y, -1, -1);
    const roof = (a, b, c, ya, yb, yc, ua, ub, uc) => {
      const n = positions.length / 3;
      roofVertex(a, ya, ua); roofVertex(c, yc, uc); roofVertex(b, yb, ub);
      indices.push(n, n+1, n+2);
    };
    if (flat) {
      paths.forEach((path, j) => path.forEach((a, i) => {
        if (a.side === 'p') return;
        const k = (i + 1) % path.length;
        roof(a, path[k], flat[j][k], eaves, eaves, top, 0, 0, 0);
        roof(a, flat[j][k], flat[j][i], eaves, top, top, 0, 0, 0);
      }));
      // Slates would slide off the flat part, so it is bitumen.
      finish(0x55585a);
      surface = [2, seed, 0, 0];
      const points = flat.flat();
      for (const face of THREE.ShapeUtils.triangulateShape(flat[0], flat.slice(1))) roof(...face.map(i => points[i]), top, top, top, 0, 0, 0);
    } else if (shape === 'dome') {
      // Shrink the outline towards its centre along a quarter circle.
      const bands = glazed ? 16 : 6, ring = (p, k) => centre.clone().lerp(p, Math.cos(k * Math.PI / 2 / bands));
      const height = k => eaves + rise * Math.sin(k * Math.PI / 2 / bands);
      for (let k = 0; k < bands; k++) {
        outline.forEach((a, i) => {
          const b = outline[(i + 1) % outline.length], [u, next] = runs[0][i];
          roof(ring(a, k), ring(b, k), ring(b, k + 1), height(k), height(k), height(k + 1), u, next, next);
          if (k < bands - 1) roof(ring(a, k), ring(b, k + 1), ring(a, k + 1), height(k), height(k + 1), height(k + 1), u, next, u);
        });
      }
    } else if (shape === 'pyramidal' || shape === 'hipped') {
      // Slope each edge up to the nearer end of a ridge, a point for pyramids.
      const length = shape === 'hipped' ? Math.max(0, (uMax - uMin - vMax + vMin) / 2) : 0;
      const ends = [-length, length].map(d => centre.clone().addScaledVector(along, d));
      const end = p => ends[+(p.dot(along) > centre.dot(along))];
      outline.forEach((a, i) => {
        const b = outline[(i + 1) % outline.length], ea = end(a), eb = end(b), [u, next] = runs[0][i];
        roof(a, b, eb, eaves, eaves, top, u, next, (u + next) / 2);
        if (length && ea !== eb) roof(a, eb, ea, eaves, top, top, u, u, u);
      });
    } else {
      const points = paths.flat();
      let faces = THREE.ShapeUtils.triangulateShape(paths[0], paths.slice(1)).map(f => f.map(i => points[i]));
      for (const crease of creases) faces = creaseFaces(faces, coordinate, crease);
      // Interpolate distance only to real roof edges, never to triangulation seams.
      const next = new Map();
      for (const path of paths) path.forEach((p, i) => next.set(p, path[(i + 1) % path.length]));
      for (const face of faces) {
        if (glazed) {
          // Count bays along the level edge of each sloping face.
          const u = p => (shape === 'skillion' ? p.dot(across) - vMin : p.dot(along) - uMin) / bay;
          roof(face[0], face[1], face[2], lift(face[0]), lift(face[1]), lift(face[2]), u(face[0]), u(face[1]), u(face[2]));
          continue;
        }
        const distances = face.map(() => [1, 1, 1, axis]);
        for (let i = 0; i < 3; i++) {
          const j = (i + 1) % 3, k = (i + 2) % 3;
          const a = face[i], b = face[j], c = face[k];
          if (next.get(a) !== b) continue;
          distances[i][k] = distances[j][k] = 0;
          distances[k][k] = Math.abs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) / a.distanceTo(b);
        }
        const n = positions.length / 3;
        indices.push(n, n+1, n+2);
        for (const i of [0, 2, 1]) {
          layout = distances[i];
          vertex(face[i], lift(face[i]), -1, -1);
        }
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setIndex(indices.attribute(1));
  geometry.setAttribute('position', positions.attribute(3));
  geometry.setAttribute('color', colours.attribute(3));
  geometry.setAttribute('uv', uv.attribute(2));
  geometry.setAttribute('levels', levels.attribute(4));
  geometry.setAttribute('opening', openings.attribute(4));
  geometry.setAttribute('trim', trims.attribute(4));
  geometry.setAttribute('glazing', glazing.attribute(4, true));
  geometry.setAttribute('frameTint', frames.attribute(4, true));
  geometry.setAttribute('finish', finishes.attribute(4));
  geometry.computeVertexNormals();
  starts.push([indices.length, details.count()]);
  // Chimneys stop a plane.
  return { walls: geometry, details: details.geometry(), rows: Uint32Array.from(blocks, ([id]) => id), starts, stacks: details.stacks };
}

// One row of numbers per facade for the wall shader. First comes the ground floor's kind, wall scan and colour, then
// where the second to ninth runs of equal floors start, then two pixels per run. Heights are shares of the front's.
export function facadeTable(fronts, styles) {
  // The backs follow in the same order, with smaller, square windows in the same places and a plain ground floor.
  const facades = [...fronts, ...fronts.map(([style, floors, , , , , , , tower]) => {
    const [, , bay, across, high] = styles[style];
    return [style, floors.map(([share, width, height, sill]) =>
      [share, width > bay ? .6 * bay : width * across, height * high, sill + height * (1 - high) / 2, 0]), 0, , , , , , tower];
  })];
  const runs = facades.map(([, floors]) => {
    const list = [];
    let at = 0;
    floors.forEach(([share, ...window], level) => {
      // The ground floor keeps its own run.
      const last = list.length > 1 && list.at(-1).floor;
      if (!last || [share, ...window].some((value, i) => value !== last[i])) list.push({ at, level, floor: [share, ...window] });
      at += share;
    });
    return list;
  });
  const width = 4 + 2 * Math.max(1, ...runs.map(list => list.length)), data = new Float32Array(4 * width * Math.max(1, facades.length));
  const colour = new THREE.Color();
  facades.forEach(([, , ground, , , , , , tower], i) => {
    const [kind, paint, scan] = ground || [0, -1, 0], row = 4 * width * i;
    data.set([kind, scan, Number(paint >= 0), 0, ...colour.set(Math.max(0, paint)).toArray(), 0], row);
    if (tower) {
      // The style of a tall building, in the two numbers that are left: style, every and share in one, the colour in the other.
      const [style, stands, every, share] = tower, [r, g, b] = colour.set(stands).toArray().map(c => Math.round(255 * c));
      data[row + 3] = style + 8 * every + 128 * Math.round(100 * share);
      data[row + 7] = 65536 * r + 256 * g + b;
    }
    data.set([1, 2, 3, 4, 5, 6, 7, 8].map(k => runs[i][k]?.at ?? 2), row + 8);
    runs[i].forEach(({ at, level, floor: [share, across, tall, sill, head] }, k) => {
      data.set([at, share, across, tall, sill, head, level, 0], row + 16 + 8 * k);
    });
  });
  return { data, width, height: data.length / width / 4 };
}
