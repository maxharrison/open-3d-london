import * as THREE from 'three';

// The shape of the ground, for the graphics card. worker.js runs this.

const sum = list => list.reduce((total, size) => total + size, 0);

// The walls of a river stand below its surface. Mark them with the height above their foot, in sixteenths of a
// metre, for materials.js to draw as stone. Leave out the low sides of floating piers.
function markBanks(positions, step, colour, index, sizes, kinds) {
  const height = i => positions[4*i+1] * step, flat = kinds.indexOf('structure'), river = kinds.indexOf('river');
  const tops = new Map(), place = v => positions.subarray(4 * v, 4 * v + 3).join();
  let start = 0, level = -Infinity;
  sizes.forEach((size, kind) => {
    if (size && kind % kinds.length === river) level = height(index[start]);
    if (kind % kinds.length === flat) for (let i = start; i < start + size; i += 3) {
      const [a, b, c] = index.subarray(i, i + 3);
      if (positions[4*b] !== positions[4*c] || positions[4*b+2] !== positions[4*c+2]) {
        // The top of a wall has corners of its own, and follows its sides.
        for (const v of [a, b, c]) colour[4*v+2] = tops.get(place(v)) ?? 255;
        continue;
      }
      const foot = height(a);
      if (foot < level - .5 && height(c) - foot > 2.2) for (const v of index.subarray(i, i + 6)) {
        colour[4*v+2] = Math.min(254, Math.round(16 * (height(v) - foot)));
        tops.set(place(v), colour[4*v+2]);
      }
      i += 3;
    }
    start += size;
  });
}

// One material draws the distant ground, and finds the kind of each corner in the alpha of its colour. So copy the
// corners that two kinds share.
function markKinds({ positions, colour, normals, index, levels, ...rest }) {
  const count = positions.length / 4, owner = new Uint8Array(count).fill(255), copies = [], more = new Map();
  const wide = new Uint32Array(index);
  let start = 0;
  for (const level of levels) level.forEach((size, kind) => {
    for (let i = start; i < start + size; i++) {
      const v = index[i];
      if (owner[v] === 255) owner[v] = kind;
      if (owner[v] === kind) continue;
      const key = v * 256 + kind;
      if (!more.has(key)) {
        more.set(key, count + copies.length);
        copies.push([v, kind]);
      }
      wide[i] = more.get(key);
    }
    start += size;
  });
  const total = count + copies.length;
  const extend = list => {
    const longer = new list.constructor(4 * total);
    longer.set(list);
    copies.forEach(([v], i) => longer.copyWithin(4 * (count + i), 4 * v, 4 * v + 4));
    return longer;
  };
  const colours = extend(colour);
  owner.forEach((kind, v) => { colours[4*v+3] = kind; });
  copies.forEach(([, kind], i) => { colours[4*(count+i)+3] = kind; });
  return { positions: extend(positions), colour: colours, normals: extend(normals), levels, ...rest,
    index: total < 65536 ? new Uint16Array(wide) : wide };
}

// Each upright kerb is two triangles, with the raised surface on the right of its top edge.
// Join the edges by their shared top vertices. Neither stair risers nor flush crossings get a cap.
function kerbstones(shape) {
  const { positions: p, index, levels, split, normals } = shape;
  const edges = new Map(), incoming = new Map();
  for (const [level, end] of [[levels[0], split], [levels[1], index.length]]) {
    for (let i = end - level.at(-1); i + 5 < end; i += 3) {
      const a = index[i], b = index[i+1], c = index[i+2], d = index[i+5];
      if (c !== index[i+3] || b !== index[i+4] || p[4*b] !== p[4*d] || p[4*b+2] !== p[4*d+2]) continue;
      const h = p[4*a+1] - p[4*c+1], k = p[4*b+1] - p[4*d+1];
      if (h < 4 || k < 4 || h > 15 || k > 15 || p[4*a] !== p[4*c] || p[4*a+2] !== p[4*c+2]) continue;
      const dx = p[4*b] - p[4*a], dz = p[4*b+2] - p[4*a+2], length = Math.hypot(dx, dz);
      if (length < 1) continue;
      const edge = { a, b, i, length, x: dz / length, z: -dx / length };
      edges.set(a, edge);
      incoming.set(b, edge);
      i += 3;
    }
  }
  if (!edges.size) return shape;

  // Walk each run, then any closed loops. Duplicate the end of a loop so that
  // the joint spacing never interpolates backwards across the closing stone.
  const corners = [];
  function run(edge) {
    if (edge.first !== undefined) return;
    let along = 0;
    corners.push([edge.a, index[edge.i+2], along]);
    while (edge && edge.first === undefined) {
      edge.first = (corners.length - 1) * 5;
      along += edge.length;
      corners.push([edge.b, index[edge.i+5], along]);
      edge = edges.get(edge.b);
    }
  }
  for (const edge of edges.values()) if (!incoming.has(edge.a)) run(edge);
  for (const edge of edges.values()) run(edge);
  const total = corners.length * 5;
  const positions = new Int16Array(total * 3), colour = new Uint8Array(total * 3);

  // Intersect the two offsets for a shared mitre, limiting the length at very sharp turns.
  // Red and green hold distance along the run in cm. Blue runs across the profile.
  let first = 0;
  for (const [v, foot, along] of corners) {
    const left = incoming.get(v) || edges.get(v), right = edges.get(v) || left;
    const scale = 1 / Math.max(.55, 1 + left.x * right.x + left.z * right.z);
    const x = (left.x + right.x) * scale, z = (left.z + right.z) * scale;
    const distance = Math.round(along);
    function point(row, source, offset, rise, across) {
      const j = 3 * (first + row);
      positions[j] = p[4*v] + Math.round(offset * x);
      positions[j+1] = p[4*source+1] + rise;
      positions[j+2] = p[4*v+2] + Math.round(offset * z);
      colour[j] = distance;
      colour[j+1] = distance >> 8;
      colour[j+2] = across;
    }
    // Follow the crossfall of the paving. One centimetre lifts the cap clear of it.
    const slope = -(x * normals[4*v] + z * normals[4*v+2]) / Math.max(1, normals[4*v+1]);
    point(0, v, 22, 1 + Math.round(22 * Math.max(-.12, Math.min(.12, slope))), 240);
    point(1, v, 2, 1, 140);
    point(2, v, 0, 0, 125);
    point(3, foot, 0, 0, 40);
    point(4, foot, -4, 0, 0);
    first += 5;
  }
  // Keep the stones separate so they do not force the whole tile to 32-bit indices.
  const stones = new (total < 65536 ? Uint16Array : Uint32Array)(24 * edges.size);
  const rest = new index.constructor(index.length - 6 * edges.size);
  let start = 0, at = 0, used = 0;
  for (const [level, end] of [[levels[0], split], [levels[1], index.length]]) {
    for (let i = end - level.at(-1); i < end; i += 3) {
      const edge = edges.get(index[i]);
      if (edge?.i !== i) continue;
      rest.set(index.subarray(start, i), at);
      at += i - start;
      start = i + 6;
      const a = edge.first, b = a + 5;
      for (let j = 0; j < 4; j++) {
        stones.set([a+j, b+j, a+j+1, a+j+1, b+j, b+j+1], used);
        used += 6;
      }
      level[level.length-1] -= 6;
      i += 3;
    }
  }
  rest.set(index.subarray(start), at);
  return { ...shape, split: sum(levels[0]), index: rest, kerbs: { positions, colour, index: stones } };
}

// Smooth the surfaces. Bridge structure and kerbs come last in both sets and stay sharp.
// layer is where the street guide of a near tile lies, plus one. The shader finds it in the alpha of the colours.
export function shapeGround({ positions, index, sizes }, step, kinds, layer = 0, distant = true) {
  const count = positions.length / 4, colour = new Uint8Array(4 * count).fill(255);
  for (let i = 0; i < count; i++) {
    colour[4*i] = 0;
    colour[4*i+3] = layer;
  }
  const levels = [sizes.slice(0, kinds.length), sizes.slice(kinds.length)], split = sum(levels[0]), flat = kinds.indexOf('structure');
  // Darken the foot of the kerbs.
  for (const [end, size] of [[split, sizes[kinds.length-1]], [index.length, sizes.at(-1)]]) for (let i = end - size; i < end; i += 6) {
    for (const v of [index[i+2], index[i+5]]) {
      colour[4*v] = 191;
      colour[4*v+1] = 140;
    }
    colour[4*index[i]] = colour[4*index[i+1]] = 89;
  }
  markBanks(positions, step, colour, index, sizes, kinds);
  const geometry = new THREE.BufferGeometry(), smooth = levels.map((level, i) => index.subarray(i * split, i * split + sum(level.slice(0, flat))));
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4));
  const both = new Uint32Array(smooth[0].length + smooth[1].length);
  both.set(smooth[0]);
  both.set(smooth[1], smooth[0].length);
  geometry.setIndex(new THREE.BufferAttribute(both, 1));
  geometry.computeVertexNormals();
  const normals = new Int8Array(4 * count);
  geometry.attributes.normal.array.forEach((n, i) => { normals[Math.floor(i / 3) * 4 + i % 3] = Math.round(n * 127); });
  // The box round it, as the graphics card reads the numbers: from -1 to 1.
  geometry.computeBoundingBox();
  const { min, max } = geometry.boundingBox;
  const shape = { positions, colour, normals, index, levels, split, step, distant, bounds: [min.x, min.y, min.z, max.x, max.y, max.z].map(v => v / 32767) };
  return distant ? markKinds(shape) : kerbstones(shape);
}
