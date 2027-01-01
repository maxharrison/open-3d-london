// Read the files that the generator writes. generator/PIECES.md describes them.

// Integers are stored as differences from the one before, zigzagged, with all low bytes first, then the next ones.
function unpack(bytes, at, count, width, into, first = 0, step = 1) {
  for (let i = 0, value = 0; i < count; i++) {
    let v = bytes[at + i];
    for (let k = 1; k < width; k++) v |= bytes[at + k * count + i] << 8 * k;
    into[first + step * i] = value += v >>> 1 ^ -(v & 1);
  }
  return at + width * count;
}
const word = (bytes, at) => (bytes[at] | bytes[at+1] << 8 | bytes[at+2] << 16 | bytes[at+3] << 24) >>> 0;

// Whole steps of x, height and z, padded to the four bytes that GPUs align to, and the triangles.
function mesh(bytes, at, vertices, corners) {
  const positions = new Int16Array(4 * vertices), index = new (vertices < 65536 ? Uint16Array : Uint32Array)(corners);
  for (const axis of [0, 2, 1]) at = unpack(bytes, at, vertices, 2, positions, axis, 4);
  return { positions, index, at };
}
// Ground: how many corners each kind has, first on the ground and then on decks.
export function readGround(bytes, kinds, at = 0) {
  const vertices = word(bytes, at), sizes = Array.from({ length: 2 * kinds }, (_, i) => word(bytes, at + 4 + 4 * i));
  const found = mesh(bytes, at + 4 + 8 * kinds, vertices, sizes.reduce((a, b) => a + b, 0));
  found.at = unpack(bytes, found.at, found.index.length, vertices < 65536 ? 3 : 4, found.index);
  return { ...found, sizes };
}
// Simple blocks, with a colour and a share of glass on each corner.
function readBlocks(bytes, at, vertices, corners) {
  const found = mesh(bytes, at, vertices, corners);
  const colour = new Uint8Array(4 * vertices);
  for (let k = 0; k < 4; k++) for (let i = 0; i < vertices; i++) colour[4*i+k] = bytes[found.at++];
  found.at = unpack(bytes, found.at, corners, vertices < 65536 ? 3 : 4, found.index);
  return { ...found, colour };
}
// Trees as x, z, seed, ground height, tree height and crown radius, tallest first.
function readTrees(bytes, at, count) {
  const trees = [];
  const two = (list, i) => bytes[at + 2 * list * count + i] | bytes[at + (2 * list + 1) * count + i] << 8;
  for (let i = 0; i < count; i++) {
    const [height, radius, seed] = [6, 7, 8].map(list => bytes[at + list * count + i]);
    trees.push([two(0, i) / 10, two(1, i) / 10, seed, (two(2, i) << 16 >> 16) / 10, height / 5, radius / 10]);
  }
  return trees;
}
// The far file of a cell: its ground, its blocks and its trees.
export function readFar(bytes, kinds) {
  const [ground, vertices, corners, , trees] = [0, 4, 8, 12, 16].map(at => word(bytes, at)), blocks = readBlocks(bytes, 20 + ground, vertices, corners);
  return { ground: readGround(bytes, kinds, 20), blocks, trees: readTrees(bytes, blocks.at, trees) };
}

// The houses of a square in one mesh: what is solid, and then the clear glass. Each corner gets the colour and the finish of its
// material, as models.js gives them to a model of its own. A house says where its triangles end in both parts.
export function readPack(bytes) {
  const size = word(bytes, 0), { materials, houses } = JSON.parse(new TextDecoder().decode(bytes.subarray(4, 4 + size))), at = 4 + size;
  const vertices = word(bytes, at), split = word(bytes, at + 4), found = mesh(bytes, at + 12, vertices, split + word(bytes, at + 8)), { positions, index } = found;
  let next = unpack(bytes, found.at, index.length, vertices < 65536 ? 3 : 4, index);
  const normals = new Int8Array(4 * vertices), colour = new Uint16Array(4 * vertices), finish = new Uint8Array(4 * vertices);
  for (let k = 0; k < 3; k++) for (let i = 0; i < vertices; i++) normals[4*i+k] = bytes[next++];
  let from = 0;
  for (const part of [4, 5]) for (const house of houses) {
    for (const [material, count] of house[part]) for (const end = from + count; from < end; from++) {
      const [r, g, b, ...look] = materials[material], i = 4 * index[from];
      colour.set([r, g, b, 65535], i);
      finish.set(look, i);
    }
    house[part] = part === 4 ? from : from - split;
  }
  return { positions, normals, colour, finish, index, split, houses: houses.map(([key, name, rows, walls, solid, clear]) => ({ key, name, rows, walls, solid, clear })) };
}

// A square of the horizon, which horizon.py writes: its picture, the height of the ground at size by size points, and for
// each of the cells its tall blocks and a box for each other large building, as 14 numbers each.
export function readHorizon(bytes, cells, size) {
  const shown = bytes.slice(8, 8 + word(bytes, 0)), heights = new Int16Array(size * size);
  let at = 8 + shown.length;
  const counts = Array.from({ length: cells }, (_, i) => [0, 4, 8].map(k => word(bytes, at + 12 * i + k)));
  at = unpack(bytes, at + 12 * cells, heights.length, 2, heights);
  const solid = counts.map(([vertices, corners]) => {
    const blocks = readBlocks(bytes, at, vertices, corners);
    at = blocks.at;
    return blocks;
  });
  const all = counts.reduce((sum, [, , boxes]) => sum + boxes, 0), numbers = new Int32Array(14 * all);
  for (let k = 0; k < 4; k++) at = unpack(bytes, at, all, 2, numbers, k, 14);
  for (let k = 4; k < 14; k++) for (let i = 0; i < all; i++) numbers[14*i+k] = bytes[at++];
  let first = 0;
  return { shown, water: word(bytes, 4) > 0, heights, cells: solid.map((blocks, i) => ({ blocks, boxes: numbers.subarray(14 * first, 14 * (first += counts[i][2])) })) };
}
