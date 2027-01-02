import * as THREE from 'three';
import { buildingPart, facadeTable } from './buildings.js';
import { doors } from './doors.js';
import { readFar, readGround, readHorizon, readPack } from './format.js';
import { indexBuildings, indexGround } from './grid.js';
import { shapeGround } from './ground.js';
import { shapeHorizon } from './horizon-shape.js';
import { addLamps } from './lamps.js';
import { builder } from './parts.js';
import { bytesOf, fetchAll } from './read.js';
import { trims } from './trims.js';

// Unpack tiles and cells, and work out their shapes, away from the page. So the page never waits for them.
// It gets plain arrays, ready for the graphics card.

const CELL = 768, PART = CELL / 2, GROVE = CELL / 4, KINDS = { doors, trims };
// What the loaded cells hold, for the detail near the camera.
const cells = new Map();

// From a server, fetch a file here, and decode its base64 without making strings. The page would keep the text of each for
// long. From disk only the page can read, and passes on what it got.
const DIGITS = new Uint8Array(128);
[...'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'].forEach((digit, i) => { DIGITS[digit.charCodeAt(0)] = i; });
async function bytesAt(url) {
  const text = await fetchAll(url), quote = 34, equals = 61;
  let from = text.indexOf(quote) + 1, to = text.lastIndexOf(quote);
  while (text[to-1] === equals) to--;
  const bytes = new Uint8Array(Math.floor((to - from) * 3 / 4));
  for (let at = 0; from < to; from += 4) {
    const four = DIGITS[text[from]] << 18 | DIGITS[text[from+1]] << 12 | (from + 2 < to ? DIGITS[text[from+2]] << 6 : 0) | (from + 3 < to ? DIGITS[text[from+3]] : 0);
    bytes[at++] = four >> 16;
    bytes[at++] = four >> 8;
    bytes[at++] = four;
  }
  return bytes;
}
async function open(file) {
  const { url, encoded } = file, start = performance.now(), bytes = url ? await bytesAt(url) : bytesOf(encoded);
  // For the speed test.
  file.fetched = performance.now() - start;
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}
function plain(geometry) {
  const attributes = {};
  for (const [name, { array, itemSize, normalized }] of Object.entries(geometry.attributes)) attributes[name] = { array, itemSize, normalized };
  geometry.computeBoundingBox();
  // WebGL reserves 65535 for primitive restart. Keep wide indices for larger meshes.
  const index = geometry.index.array;
  return { attributes, index: geometry.attributes.position.count < 65536 ? new Uint16Array(index) : index, bounds: boundsOf(geometry) };
}
// The box round a shape, so that the page does not have to walk through its points.
function boundsOf({ boundingBox: { min, max } }) { return [min.x, min.y, min.z, max.x, max.y, max.z]; }
// Sort things into squares by where they stand. Return [x, z, things] with the middle of each square.
function squares(things, place, size) {
  const found = new Map();
  for (const thing of things) {
    const [x, z] = place(thing).map(v => Math.min(CELL / size - 1, Math.max(0, Math.floor(v / size)))), key = x * 1000 + z;
    if (!found.has(key)) found.set(key, [(x + .5) * size, (z + .5) * size, []]);
    found.get(key)[2].push(thing);
  }
  return [...found.values()];
}

const transform = new THREE.Object3D(), tint = new THREE.Color();
function copies(count) {
  const matrices = new Float32Array(16 * count), colours = new Float32Array(3 * count);
  return {
    matrices, colours,
    place(i, x, y, z, radius, height, angle) {
      transform.position.set(x, y, z);
      transform.rotation.y = angle;
      transform.scale.set(radius, height, radius);
      transform.updateMatrix();
      transform.matrix.toArray(matrices, 16 * i);
    },
    paint: (i, h, l) => tint.setHSL(h + .01, .48, .52 * l).toArray(colours, 3 * i)
  };
}
// One crown for a whole tree. LiDAR height and crown radius where measured. The five crowns span 1.16 radii.
function crown(into, i, x, y, z, seed, height, radius) {
  into.place(i, x, y + height * .66, z, radius * 1.08, height * .34, seed);
  into.paint(i, .235 + .045 * Math.sin(seed), .128 + .043 * Math.cos(seed * .53));
}
function plant([x0, z0, trees]) {
  const trunk = copies(trees.length), leaves = copies(5 * trees.length), whole = copies(trees.length);
  trees.forEach(([east, south, seed, y, measured, spread], i) => {
    const x = east - x0, z = south - z0, h = measured ?? 5.5 + 8 * Math.abs(Math.sin(seed * .017));
    const radius = spread ? spread / 1.16 : h * (.23 + .11 * Math.abs(Math.cos(seed)));
    trunk.place(i, x, y + h * .23 - .35, z, h * .019, h * .54 + .7, seed);
    crown(whole, i, x, y, z, seed, h, radius);
    for (let j = 0; j < 5; j++) {
      const angle = seed + j * Math.PI / 2, out = j ? radius * .52 : 0;
      leaves.place(i * 5 + j, x + Math.cos(angle) * out, y + h * (j ? .59 + .07 * Math.sin(angle) : .75),
        z + Math.sin(angle) * out, radius * (j ? .64 : .8), h * .25, angle);
      leaves.paint(i * 5 + j, .235 + .045 * Math.sin(seed), .104 + .043 * Math.cos(seed * .53) + (j ? .015 : .058));
    }
  });
  const arrays = ({ matrices, colours }) => ({ matrices, colours });
  return { x: x0, z: z0, trunk: { matrices: trunk.matrices }, leaves: arrays(leaves), whole: arrays(whole) };
}

// A share of the trees, the same ones near and far.
const some = (trees, share) => trees.filter(([, , seed]) => seed % 4 < 4 * share);

const jobs = {
  async tile({ file, kinds, layer, detailed }) {
    const bytes = await open(file), ground = readGround(bytes, kinds.length), guide = detailed && bytes.length - ground.at === 3 * 192 ** 2;
    let guides;
    if (guide) {
      guides = new Uint8Array(4 * 192 ** 2);
      for (let k = 0; k < 3; k++) for (let i = 0; i < 192 ** 2; i++) guides[4*i+k] = bytes[ground.at++];
    }
    const shape = shapeGround(ground, .01, kinds, guide ? layer : 0, !detailed);
    return { ...shape, guides, solid: indexGround(shape, kinds) };
  },
  async far({ file, kinds, share }) {
    const { ground, blocks, trees: all } = readFar(await open(file), kinds.length), trees = some(all, share);
    const whole = copies(trees.length);
    trees.forEach(([x, z, seed, y, height, spread], i) => crown(whole, i, x - CELL / 2, y, z - CELL / 2, seed, height, spread / 1.16));
    const box = [1, 1, 1, -1, -1, -1];
    blocks.positions.forEach((v, i) => {
      if (i % 4 === 3) return;
      box[i%4] = Math.min(box[i%4], v / 32767);
      box[i%4+3] = Math.max(box[i%4+3], v / 32767);
    });
    return { ground: shapeGround(ground, .02, kinds), blocks: { positions: blocks.positions, colour: blocks.colour, index: blocks.index, step: .02, bounds: box },
      trees: { matrices: whole.matrices, colours: whole.colours } };
  },
  async horizon({ file, cells }) {
    return shapeHorizon(readHorizon(await open(file), cells.length, 97), cells);
  },
  async near({ file, name, share, replaced }) {
    const [styles, rows, plants, facades, doors, stacks, trees] = JSON.parse(new TextDecoder().decode(await open(file)));
    const data = { styles, rows, plant: plants, facades, doors, stacks };
    // A door on a corner has no distance along its wall. Stand it just beside the corner.
    for (const door of Object.values(data.doors).flat()) door[1] ||= door[2] / 2 + .3;
    cells.set(name, data);
    const ids = data.rows.map((_, id) => id), spot = id => data.rows[id][0][0], gone = new Set(replaced);
    const parts = squares(ids, spot, PART).map(([, , list]) => {
      const { walls, details, stacks, ...rest } = buildingPart(data, list.map(id => [id, data.rows[id]]));
      const corners = walls.attributes.position.array;
      // The triangles of the buildings that a model replaces, or of all others.
      const pick = wanted => walls.index.array.filter(((row, at) => (_, i) => {
        while (i >= rest.starts[row + 1][0]) row++;
        return gone.has(rest.rows[row]) === wanted;
      })(0));
      const [solid, ghosts] = list.some(id => gone.has(id)) ? [pick(false), pick(true)] : [walls.index.array, []];
      return { ...rest, walls: plain(walls), details: plain(details), solid: { ...indexBuildings(corners, solid, stacks), ghosts: indexBuildings(corners, ghosts, []).roofs } };
    });
    return { parts, table: facadeTable(data.facades, data.styles), trees: squares(some(trees, share), tree => tree, GROVE).map(plant),
      squares: Object.entries(KINDS).flatMap(([kind, { size, wanted }]) => squares(ids.filter(id => wanted(data, id)), spot, size)
        .map(([x, z, ids]) => ({ kind, x, z, ids }))) };
  },
  async pack({ file }) {
    const pack = addLamps(readPack(await open(file))), bounds = [Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity];
    pack.positions.forEach((v, i) => {
      if (i % 4 === 3) return;
      bounds[i%4] = Math.min(bounds[i%4], v);
      bounds[i%4+3] = Math.max(bounds[i%4+3], v);
    });
    return { ...pack, bounds };
  },
  async square({ name, kind, ids, hidden }) {
    const data = cells.get(name), out = new Set(hidden), parts = builder();
    if (!data) return;
    for (const id of ids) if (!out.has(id)) KINDS[kind].draw(data, parts, id);
    const { geometry, walls } = parts.geometry();
    return { ...plain(geometry), walls };
  },
  async forget({ name }) { cells.delete(name); }
};

// Hand the large arrays over instead of copying them.
function buffers(value, found = new Set()) {
  if (ArrayBuffer.isView(value)) found.add(value.buffer);
  else if (value && typeof value === 'object') for (const part of Object.values(value)) buffers(part, found);
  return found;
}
onmessage = async ({ data: { id, job, ...rest } }) => {
  if (job === 'ping') return postMessage({});
  try {
    const start = performance.now(), result = await jobs[job](rest), fetched = rest.file?.fetched ?? 0;
    postMessage({ id, result, fetched, worked: performance.now() - start - fetched }, [...buffers(result)]);
  } catch (error) {
    postMessage({ id, error: String(error.stack ?? error) });
  }
};
