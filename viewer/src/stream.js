import * as THREE from 'three';
import { detail } from './detail.js';
import { blocksMesh } from './far.js';
import { bound, buildingPart, crowns, crownShapes, facadeMaterial, hideRows, treePart } from './layers.js';
import { horizonMesh, show } from './horizon.js';
import { release } from './materials.js';
import { clearMaterial, modelMaterial } from './models.js';
import { read, within } from './read.js';
import { setupSquares } from './squares.js';

const CELL = 768, TILE = 192, SQUARE = 8, FILES = 8, LATE = 10000, LOT = 96, STEP = .004, NONE = new Set();

// Hold only what is near the camera in full, the cells of 768 m round that as one simple file each, and the whole map as
// a horizon.
// A tile is a square of 192 m of ground, in steps of 1 m near the camera and of 8 m beyond.
export function setupStream({ renderer, scene, prepare: build, cells: list, packs: lots = [], pieces, kinds, west, north, landmarks, surfaces, ui, redraw, changed }) {
  const materials = [...kinds.map(kind => surfaces[kind]), surfaces.distant(kinds)], flat = kinds.indexOf('structure');
  const wet = ['river', 'lake', 'fountain'].map(kind => kinds.indexOf(kind));
  const cells = new Map(), horizon = new Map();
  for (const [column, row, piece, tiles, x0, z0, x1, z1, low, high] of list) {
    const x = column * CELL, z = row * CELL;
    const cell = { name: column + '_' + row, piece: pieces[piece], x: x - west, z: z - north, high, hidden: NONE, squares: [], parts: [],
      box: new THREE.Box3(new THREE.Vector3(x - west + x0, low, z - north + z0), new THREE.Vector3(x - west + x1, high, z - north + z1)) };
    cell.near = { cell, job: 'near' };
    cell.far = { cell, job: 'far' };
    cell.tiles = [...Array(16).keys()].filter(i => tiles >> i & 1).map(i => {
      const tx = x + i % 4 * TILE, tz = z + (i >> 2) * TILE;
      return { cell, job: 'tile', name: tx / TILE + '_' + tz / TILE, x: tx - west, z: tz - north,
        box: new THREE.Box3(new THREE.Vector3(tx - west, low, tz - north), new THREE.Vector3(tx - west + TILE, high, tz - north + TILE)) };
    });
    cells.set(cell.name, cell);
    const name = Math.floor(column / SQUARE) + '_' + Math.floor(row / SQUARE);
    if (!horizon.has(name)) horizon.set(name, { job: 'horizon', name, cells: [], places: [], box: new THREE.Box3(),
      x: (Math.floor(column / SQUARE) + .5) * SQUARE * CELL - west, z: (Math.floor(row / SQUARE) + .5) * SQUARE * CELL - north });
    const square = cell.square = horizon.get(name);
    square.cells.push(cell);
    square.places.push([column % SQUARE, row % SQUARE]);
    square.box.union(cell.box);
  }

  // The houses of a square of 96 m that are modelled by hand, as one mesh and another for clear glass.
  const packs = lots.map(([column, row, piece, level]) => {
    const x = column * LOT - west, z = row * LOT - north;
    return { job: 'pack', name: column + '_' + row, piece: pieces[piece], cell: cells.get(Math.floor(column * LOT / CELL) + '_' + Math.floor(row * LOT / CELL)),
      x: x + LOT / 2, y: level, z: z + LOT / 2, box: new THREE.Box3(new THREE.Vector3(x, level, z), new THREE.Vector3(x + LOT, level + 15, z + LOT)) };
  });
  const houses = packs.length && modelMaterial(0, STEP, true), panes = packs.length && clearMaterial();

  // Two workers, so that the ground does not wait for the buildings.
  const code = URL.createObjectURL(new Blob([workerCode], { type: 'text/javascript' })), asked = new Map();
  const workers = [], silent = [0, 0];
  function hire(which) {
    const worker = workers[which] = new Worker(code);
    silent[which] = 0;
    worker.onmessage = ({ data: { id, result, error, fetched, worked } }) => {
      silent[which] = 0;
      if (!asked.has(id)) return;
      const { resolve, reject } = asked.get(id);
      asked.delete(id);
      if (fetched) {
        spent.files++;
        spent.fetched += fetched;
        spent.worked += worked;
      }
      if (error) reject(new Error(error));
      else resolve(result);
    };
  }
  hire(0);
  hire(1);
  // The browser can end a worker without a word when memory runs out. So ask for a sign of life while something waits. After
  // 20 seconds without one, start a new worker. load() then asks for the files again.
  setInterval(() => {
    for (const which of [0, 1]) {
      const waiting = [...asked].filter(([, ask]) => ask.which === which);
      if (!waiting.length) silent[which] = 0;
      else if (silent[which]++ < 4) workers[which].postMessage({ job: 'ping' });
      else {
        workers[which].terminate();
        hire(which);
        // The new one does not know the buildings of the old one.
        if (which) for (const { near } of cells.values()) drop(near);
        for (const [id, { reject }] of waiting) {
          asked.delete(id);
          reject(new Error('A worker has died'));
        }
      }
    }
  }, 5000);
  let asks = 0;
  // For the speed test: how many files came, and the milliseconds that all of them took to come, to unpack, and to wait for
  // their shaders.
  const spent = { files: 0, fetched: 0, worked: 0, built: 0 };
  async function prepare(mesh) {
    const start = performance.now();
    await build(mesh);
    spent.built += performance.now() - start;
  }
  function ask(which, job, data) {
    return new Promise((resolve, reject) => {
      asked.set(++asks, { which, resolve, reject });
      workers[which].postMessage({ id: asks, job, ...data });
    });
  }
  // Only a script can read a file from disk. From a server the worker fetches it.
  const source = async (path, kind) => location.protocol === 'file:' ? { encoded: await read(path, kind) } : { url: new URL(path, document.baseURI).href };
  function groundMesh({ positions, colour, normals, index, levels, split, step, distant, bounds, kerbs }, x, z) {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4, true));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
    geometry.setAttribute('normal', new THREE.BufferAttribute(normals, 4, true).onUpload(release));
    // Only decks cast shadows, so give them their own mesh over the same vertices.
    const [mesh, decks] = levels.map((level, i) => {
      const part = new THREE.BufferGeometry();
      bound(part, bounds);
      Object.assign(part.attributes, geometry.attributes);
      part.setIndex(new THREE.BufferAttribute(i ? index.subarray(split) : index.subarray(0, split), 1));
      let start = 0;
      level.forEach((size, kind) => {
        const own = !distant || kind === flat || wet.includes(kind) ? kind : kinds.length, last = part.groups.at(-1);
        if (last?.materialIndex === own) last.count += size;
        else if (size) part.addGroup(start, size, own);
        start += size;
      });
      const mesh = new THREE.Mesh(part, materials);
      mesh.userData.sizes = level;
      return mesh;
    });
    if (split < index.length) mesh.add(decks);
    if (kerbs) {
      // Visual only. Discard the CPU copy once the graphics card has the stone profiles.
      const strip = new THREE.BufferGeometry();
      bound(strip, bounds);
      strip.setAttribute('position', new THREE.BufferAttribute(kerbs.positions, 3, true).onUpload(release));
      strip.setAttribute('color', new THREE.BufferAttribute(kerbs.colour, 3, true).onUpload(release));
      strip.setIndex(new THREE.BufferAttribute(kerbs.index, 1).onUpload(release));
      const stones = new THREE.Mesh(strip, surfaces.kerb);
      stones.raycast = () => {};
      stones.receiveShadow = true;
      mesh.add(stones);
    }
    decks.castShadow = decks.receiveShadow = true;
    mesh.userData.water = levels.some(level => wet.some(kind => level[kind]));
    mesh.position.set(x, 0, z);
    mesh.scale.setScalar(32767 * step);
    mesh.updateMatrixWorld();
    mesh.matrixAutoUpdate = false;
    mesh.receiveShadow = true;
    return mesh;
  }
  const dispose = mesh => mesh.traverse(part => part.isInstancedMesh ? part.dispose() : part.geometry?.dispose());
  // Free places in the street guide, one for each detailed tile.
  const layers = Array.from({ length: surfaces.guideLayers }, (_, i) => i + 1);

  function drop(item) {
    if (!item.mesh) return;
    scene.remove(item.mesh);
    dispose(item.mesh);
    if (item.layer) layers.push(item.layer);
    if (item.job === 'far') item.ground = item.trees = null;
    if (item.job === 'near') {
      const { cell } = item;
      squares.drop(cell);
      cell.squares = [];
      cell.parts = [];
      item.facade.dispose();
      item.table.dispose();
      ask(1, 'forget', { name: cell.name });
    }
    item.mesh = item.layer = null;
    item.step = 0;
    if (item.job === 'pack') leaveOut();
    changed();
  }
  const makers = {
    async tile(tile, step) {
      const detailed = step === 1, layer = detailed ? layers.pop() : 0;
      const found = await ask(0, 'tile', { file: await source(`tiles/${tile.cell.piece}/${tile.name}_${step}.js`, 'tile'), kinds, layer, detailed });
      if (found.guides && layer) surfaces.setGuide(layer, found.guides);
      const mesh = groundMesh(found, tile.x, tile.z);
      await prepare(mesh);
      return () => {
        drop(tile);
        tile.layer = layer;
        tile.mesh = mesh;
        tile.mesh.visible = tile.cell.shown === 'near';
        tile.mesh.userData.index = found.solid;
      };
    },
    async far({ cell }) {
      const found = await ask(0, 'far', { file: await source(`tiles/${cell.piece}/far_${cell.name}.js`, 'far'), kinds, share: detail.trees });
      const mesh = new THREE.Group(), x = cell.x + CELL / 2, z = cell.z + CELL / 2, ground = groundMesh(found.ground, x, z);
      let trees;
      mesh.add(ground);
      if (found.blocks.index.length) {
        const blocks = blocksMesh(found.blocks);
        blocks.position.set(x, 0, z);
        mesh.add(blocks);
      }
      if (found.trees.matrices.length) {
        trees = crowns(found.trees);
        trees.computeBoundingSphere();
        for (const list of [trees.instanceMatrix, trees.instanceColor]) list.onUpload(release);
        trees.raycast = () => {};
        trees.position.set(x, 0, z);
        mesh.add(trees);
      }
      await prepare(mesh);
      return () => {
        Object.assign(cell.far, { mesh, ground, trees });
        mesh.visible = cell.shown === 'far';
      };
    },
    async horizon(square) {
      const found = await ask(0, 'horizon', { file: await source(`horizon/${square.name}.js`, 'horizon'), cells: square.places });
      const mesh = await horizonMesh(found, renderer);
      await prepare(mesh);
      return () => {
        square.mesh = mesh;
        mesh.position.set(square.x, 0, square.z);
        square.stale = true;
      };
    },
    async near({ cell }) {
      const file = await source(`tiles/${cell.piece}/near_${cell.name}.js`, 'near');
      // A model with a simple file is solid itself, so nobody runs into the buildings that it replaces.
      const replaced = (await landmarks).flatMap(([, , , , , , , , simple, rows]) => simple ? rows[cell.name] ?? [] : []);
      const found = await ask(1, 'near', { file, name: cell.name, share: detail.trees, replaced });
      const mesh = new THREE.Group(), facade = facadeMaterial(found.table), parts = found.parts.map(part => buildingPart(part, facade));
      // Where each tree stands and how wide its crown is, because the graphics chip takes the rest.
      const crowns = found.trees.flatMap(({ x, z, whole: { matrices: m } }) => Array.from({ length: m.length / 16 }, (_, i) =>
        [cell.x + x + m[16*i+12], cell.z + z + m[16*i+14], Math.hypot(m[16*i], m[16*i+2])]));
      for (const part of [...parts, ...found.trees.map(treePart)]) mesh.add(part);
      mesh.position.set(cell.x, 0, cell.z);
      mesh.updateMatrixWorld();
      await prepare(mesh);
      return () => {
        Object.assign(cell.near, { mesh, facade, table: facade.userData.table });
        cell.parts = parts;
        cell.crowns = crowns;
        mesh.visible = cell.shown === 'near';
        cell.squares = found.squares;
        if (cell.hidden.size) for (const part of cell.parts) hideRows(part, cell.hidden);
      };
    }
  };
  makers.pack = async pack => {
    const found = await ask(1, 'pack', { file: await source(`tiles/${pack.piece}/pack_${pack.name}.js`, 'pack') });
    const attributes = { position: new THREE.BufferAttribute(found.positions, 4), normal: new THREE.BufferAttribute(found.normals, 4, true).onUpload(release),
      color: new THREE.BufferAttribute(found.colour, 4, true).onUpload(release), finish: new THREE.BufferAttribute(found.finish, 4, true).onUpload(release) };
    const [mesh, glass] = [found.index.subarray(0, found.split), found.index.subarray(found.split)].map((index, clear) => {
      const part = new THREE.BufferGeometry();
      bound(part, found.bounds);
      Object.assign(part.attributes, attributes);
      part.setIndex(new THREE.BufferAttribute(index, 1));
      const mesh = new THREE.Mesh(part, clear ? panes : houses);
      mesh.castShadow = mesh.receiveShadow = !clear;
      mesh.userData = { kind: 'model', houseAt: face => found.houses.find(house => 3 * face < (clear ? house.clear : house.solid)) };
      return mesh;
    });
    if (found.split < found.index.length) mesh.add(glass);
    mesh.position.set(pack.x, pack.y, pack.z);
    mesh.scale.setScalar(STEP);
    mesh.updateMatrixWorld();
    for (const house of found.houses) house.walls = house.walls.map(([a, b, c, d, low, high]) => [a - west, b - north, c - west, d - north, low, high]);
    await prepare(mesh);
    return () => {
      pack.mesh = mesh;
      pack.houses = found.houses;
      mesh.visible = pack.cell.shown === 'near';
      leaveOut();
    };
  };
  // Leave out the buildings that models and packs replace now. replaced is a map from a cell's name to its rows.
  let replaced = new Map();
  function leaveOut() {
    const gone = new Map(replaced);
    for (const { mesh, houses } of packs) if (mesh) for (const { rows } of houses) for (const [cell, ids] of Object.entries(rows)) gone.set(cell, new Set([...gone.get(cell) ?? [], ...ids]));
    for (const cell of cells.values()) {
      const hidden = gone.get(cell.name) ?? NONE;
      if (hidden.size === cell.hidden.size && [...hidden].every(id => cell.hidden.has(id))) continue;
      cell.hidden = hidden;
      for (const part of cell.parts) hideRows(part, hidden);
      for (const square of cell.squares) square.stale = true;
    }
    redraw();
  }
  const squares = setupSquares((cell, { kind, ids }, hidden) => within(ask(1, 'square', { name: cell.name, kind, ids, hidden })).catch(console.error), redraw);
  scene.add(squares.group);

  // lost holds what has failed again and again.
  let queue = [], pending = 0, soon;
  const lost = new Set();
  async function load(item) {
    const step = item.wanted;
    item.loading = true;
    pending++;
    try {
      const put = await within(makers[item.job](item, step));
      put();
      item.step = step;
      item.tries = 0;
      lost.delete(item);
      scene.add(item.mesh);
      changed();
      // It may be out of range again by now.
      if (!item.wanted) drop(item);
    } catch (error) {
      console.error(error);
      // A line can drop, so go on trying, less and less often. A trip can only start once all is there.
      item.failed = true;
      item.tries = (item.tries ?? 0) + 1;
      if (item.tries > 3) lost.add(item);
      setTimeout(() => {
        item.failed = false;
        redraw();
      }, Math.min(20000, 1500 * item.tries));
    }
    pending--;
    item.loading = false;
    pump();
    redraw();
  }
  function pump() {
    while (pending < FILES && queue.length) load(queue.shift());
  }

  const previous = new THREE.Vector3(), ahead = new THREE.Vector3();
  let last = 0;
  // Decide what to show and what to load. Go on with the simple version of a cell until all of the full one is there.
  function update(eye, frustum) {
    // Ask for fine ground half a second ahead, up to 80 m. Ignore jumps and the first frame after a rest.
    const now = performance.now(), elapsed = now - last;
    const moving = elapsed > 0 && elapsed < 100 && eye.distanceToSquared(previous) < 100;
    if (moving) ahead.subVectors(eye, previous).multiplyScalar(500 / elapsed).clampLength(0, 80).add(eye);
    previous.copy(eye);
    last = now;
    queue = [];
    const want = (item, wanted, distance) => {
      item.wanted = wanted;
      if (!wanted) lost.delete(item);
      if (wanted && !item.loading && !item.failed && (!item.mesh || item.job === 'tile' && item.step !== wanted)) queue.push([distance, item]);
    };
    // The horizon is small and shows the whole city, so it comes first.
    for (const square of horizon.values()) want(square, true, square.box.distanceToPoint(eye) + (frustum.intersectsBox(square.box) ? 0 : LATE));
    for (const cell of cells.values()) {
      const distance = cell.distance = cell.box.distanceToPoint(eye), late = frustum.intersectsBox(cell.box) ? 0 : LATE;
      const close = cell.close = distance < detail.full * (cell.close ? 1.14 : 1) || Boolean(soon) && cell.box.distanceToPoint(soon) < 120;
      want(cell.far, distance < detail.far * (cell.far.mesh ? 1.1 : 1), distance + late + (close ? 3000 : 0));
      want(cell.near, close, distance + late);
      for (const tile of cell.tiles) {
        const away = tile.box.distanceToPoint(eye), looked = frustum.intersectsBox(tile.box);
        const keep = tile.step === 1 && away < 1.22 * detail.fine;
        const detailed = (keep || away < detail.fine) && (looked || away < 180);
        // A cell shows once all of its tiles are there. Turning round finds coarse ground everywhere, and detailed ground a
        // moment later.
        tile.ahead = !detailed && !keep && (Boolean(soon) && tile.box.distanceToPoint(soon) < 120 ||
          moving && close && looked && away < detail.fine + 80 && tile.box.distanceToPoint(ahead) < detail.fine);
        want(tile, close && (detailed || keep || tile.ahead ? 1 : 8), (tile.ahead ? LATE - 1000 : away + late) + (detailed && tile.mesh ? 100 : 0));
      }
      const full = cell.near.mesh && cell.tiles.every(tile => tile.mesh), simple = cell.far.mesh;
      const shown = full && (close || !simple) ? 'near' : simple && cell.far.wanted ? 'far' : 'horizon';
      if (shown !== cell.shown) {
        cell.shown = shown;
        for (const item of [cell.near, ...cell.tiles]) if (item.mesh) item.mesh.visible = shown === 'near';
        if (simple) simple.visible = shown === 'far';
        cell.square.stale = true;
        changed();
      }
      if (cell.far.trees) cell.far.trees.geometry = distance > 2000 ? crownShapes.speck : crownShapes.blob;
      if (!close && shown !== 'near') for (const item of [cell.near, ...cell.tiles]) drop(item);
      if (!cell.far.wanted) drop(cell.far);
    }
    // Packs come after the buildings of their cell, and go a little farther out.
    for (const pack of packs) {
      const distance = pack.box.distanceToPoint(eye);
      want(pack, distance < detail.packs * (pack.mesh ? 1.2 : 1), distance + 300 + (frustum.intersectsBox(pack.box) ? 0 : LATE));
      if (!pack.wanted) drop(pack);
      else if (pack.mesh) pack.mesh.visible = pack.cell.shown === 'near';
    }
    for (const square of horizon.values()) if (square.stale && square.mesh) {
      show(square.mesh, square.cells.map(cell => cell.shown === 'horizon'));
      square.stale = false;
    }
    queue = queue.sort((a, b) => a[0] - b[0]).map(([, item]) => item);
    pump();
    squares.update(eye, [...cells.values()].filter(cell => cell.shown === 'near' && cell.box.distanceToPoint(eye) < 400));
  }
  // All that a view needs, or only what is near, each true once it is there.
  const needs = (frustum, near) => [...cells.values()].filter(cell => frustum.intersectsBox(cell.box)).flatMap(cell =>
    cell.close ? [cell.shown === 'near', cell.near.mesh, ...cell.tiles.map(tile => tile.step === tile.wanted || tile.ahead)] :
      near || (cell.far.wanted && cell.distance < 2500 ? cell.far.mesh : cell.square.mesh));
  const has = (x, z) => [...cells.values()].some(cell => x >= cell.x && x < cell.x + CELL && z >= cell.z && z < cell.z + CELL);
  // Whether all of the ground at a place is there. A cell can go for a moment, such as when the setting changes.
  const there = (x, z) => cells.get(Math.floor((x + west) / CELL) + '_' + Math.floor((z + north) / CELL))?.shown === 'near';
  const nearby = (point, reach) => [...cells.values()].filter(cell => cell.box.distanceToPoint(new THREE.Vector3(point.x, cell.box.min.y, point.z)) < reach);

  return {
    cells, update, nearby, has, there, spent,
    // Where a trip will probably start, so that it is there by then. It comes after what is in sight.
    expect(point) { soon = point && new THREE.Vector3(point.x, point.y, point.z); }, porches: squares.group,
    get pending() { return pending + queue.length; },
    get failed() { return lost.size > 0; },
    // Whether this view is complete, or at least what is near. Simple blocks beyond 2.5 km can still be on their way, because
    // the horizon shows nearly the same.
    settled: (frustum, near = false) => needs(frustum, near).every(Boolean),
    needs,
    ground: () => [...[...cells.values()].flatMap(cell => cell.shown === 'far' ? [cell.far.ground] : cell.shown === 'near' ? cell.tiles.map(tile => tile.mesh) : []),
      ...[...horizon.values()].filter(square => square.mesh?.visible).map(square => square.mesh.children[0])].filter(Boolean),
    detailed: () => [...cells.values()].flatMap(cell => cell.shown === 'near' ? cell.tiles.map(tile => tile.mesh) : []).filter(Boolean),
    // Load buildings and trees again, after a change of the setting.
    refresh() { for (const { near, far } of cells.values()) for (const item of [near, far]) drop(item); },
    // Whether a crown reaches into a circle.
    shaded: (x, z, r) => nearby({ x, z }, r + 10).some(cell => cell.crowns?.some(([u, v, wide]) => Math.hypot(u - x, v - z) < wide + r)),
    // The highest point of the cells that a box crosses.
    highest: box => Math.max(0, ...[...cells.values()].filter(cell => cell.box.intersectsBox(box)).map(cell => cell.high)),
    // Leave out the buildings that models replace now: a map from a cell's name to its rows.
    hide(rows) {
      replaced = rows;
      leaveOut();
    },
    // The houses in packs near a point that bring walls of their own, such as an awning.
    walled: point => packs.filter(({ mesh, box }) => mesh && box.distanceToPoint(point) < 150).flatMap(({ houses }) => houses.filter(({ walls }) => walls.length)),
    // What kind of ground a ray has hit.
    kindOf({ object, faceIndex }) {
      let left = 3 * faceIndex;
      return object.userData.sizes.findIndex(size => (left -= size) < 0);
    },
    flat
  };
}
