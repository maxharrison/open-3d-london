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
  return distant ? markKinds(shape) : shape;
}
