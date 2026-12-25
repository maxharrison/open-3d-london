import * as THREE from 'three';
import { blocksMesh } from './far.js';
import { bound, buildingPart, crowns, crownShapes, facadeMaterial, hideRows, treePart } from './layers.js';
import { release } from './materials.js';
import { setupSquares } from './squares.js';

const CELL = 768, TILE = 192, FILES = 8, NONE = new Set();

// Hold only what is near the camera in full, and the rest of the map as one simple file for each cell of 768 m.
// A tile is a square of 192 m of ground, in steps of 1 m near the camera and of 8 m beyond.
export function setupStream({ scene, cells: list, pieces, kinds, west, north, surfaces, ui, redraw, changed }) {
  const materials = [...kinds.map(kind => surfaces[kind]), surfaces.distant(kinds)], flat = kinds.indexOf('structure');
  const wet = ['river', 'lake', 'fountain'].map(kind => kinds.indexOf(kind));
  const cells = new Map();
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
  }

  // Two workers, so that the ground does not wait for the buildings.
  const code = URL.createObjectURL(new Blob([workerCode], { type: 'text/javascript' })), asked = new Map();
  const workers = [0, 1].map(() => {
    const worker = new Worker(code);
    worker.onmessage = ({ data: { id, result, error } }) => {
      const { resolve, reject } = asked.get(id);
      asked.delete(id);
      if (error) reject(new Error(error));
      else resolve(result);
    };
    return worker;
  });
  let asks = 0;
  function ask(which, job, data) {
    return new Promise((resolve, reject) => {
      asked.set(++asks, { resolve, reject });
      workers[which].postMessage({ id: asks, job, ...data });
    });
  }
  // Each file calls the script that holds it, with what it is: tile, near or far.
  function read(piece, name, kind) {
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'tiles/' + piece + '/' + name + '.js';
      script.onerror = () => {
        script.remove();
        reject(new Error('Unable to load ' + script.src));
      };
      script[kind] = encoded => {
        script.remove();
        resolve(encoded);
      };
      document.head.append(script);
    });
  }

  function groundMesh({ positions, colour, normals, index, levels, split, step, distant, bounds }, x, z) {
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
    decks.castShadow = decks.receiveShadow = true;
    mesh.userData.water = levels.some(level => wet.some(kind => level[kind]));
    mesh.position.set(x, 0, z);
    mesh.scale.setScalar(32767 * step);
    mesh.updateMatrixWorld();
    mesh.matrixAutoUpdate = false;
    mesh.receiveShadow = true;
    return mesh;
  }
  const dispose = mesh => mesh.traverse(part => part.geometry?.dispose());
  // Free places in the street guide, one for each detailed tile.
  const layers = Array.from({ length: surfaces.guideLayers }, (_, i) => i + 1);

  function drop(item) {
    if (!item.mesh) return;
    scene.remove(item.mesh);
    dispose(item.mesh);
    if (item.layer) layers.push(item.layer);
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
    changed();
  }
  const makers = {
    async tile(tile, step) {
      const detailed = step === 1, layer = detailed ? layers.pop() : 0;
      const found = await ask(0, 'tile', { encoded: await read(tile.cell.piece, tile.name + '_' + step, 'tile'), kinds, layer, detailed });
      if (found.guides && layer) surfaces.setGuide(layer, found.guides);
      return () => {
        drop(tile);
        tile.layer = layer;
        tile.mesh = groundMesh(found, tile.x, tile.z);
        tile.mesh.visible = !tile.cell.away;
        tile.mesh.userData.index = found.solid;
      };
    },
    async far({ cell }) {
      const found = await ask(0, 'far', { encoded: await read(cell.piece, 'far_' + cell.name, 'far'), kinds });
      return () => {
        const mesh = cell.far.mesh = new THREE.Group(), x = cell.x + CELL / 2, z = cell.z + CELL / 2;
        cell.far.ground = groundMesh(found.ground, x, z);
        mesh.add(cell.far.ground);
        if (found.blocks.index.length) {
          cell.far.blocks = blocksMesh(found.blocks);
          cell.far.blocks.position.set(x, 0, z);
          mesh.add(cell.far.blocks);
        }
        if (found.trees.matrices.length) {
          const trees = crowns(found.trees);
          trees.computeBoundingSphere();
          for (const list of [trees.instanceMatrix, trees.instanceColor]) list.onUpload(release);
          trees.raycast = () => {};
          trees.position.set(x, 0, z);
          mesh.add(cell.far.trees = trees);
          trees.userData.all = trees.count;
        }
        mesh.visible = Boolean(cell.away);
      };
    },
    async near({ cell }) {
      const found = await ask(1, 'near', { encoded: await read(cell.piece, 'near_' + cell.name, 'near'), name: cell.name });
      return () => {
        const mesh = cell.near.mesh = new THREE.Group();
        const facade = cell.near.facade = facadeMaterial(found.table);
        cell.near.table = facade.userData.table;
        cell.parts = found.parts.map(part => buildingPart(part, facade));
        mesh.add(...cell.parts, ...found.trees.map(treePart));
        mesh.position.set(cell.x, 0, cell.z);
        mesh.updateMatrixWorld();
        mesh.visible = !cell.away;
        cell.squares = found.squares;
        if (cell.hidden.size) for (const part of cell.parts) hideRows(part, cell.hidden);
      };
    }
  };
  const squares = setupSquares((cell, { kind, ids }, hidden) => ask(1, 'square', { name: cell.name, kind, ids, hidden }), redraw);
  scene.add(squares.group);

  let queue = [], pending = 0, failed = false;
  async function load(item) {
    const step = item.wanted;
    item.loading = true;
    pending++;
    try {
      const put = await makers[item.job](item, step);
      put();
      item.step = step;
      scene.add(item.mesh);
      changed();
      // It may be out of range again by now.
      if (!item.wanted) drop(item);
    } catch (error) {
      console.error(error);
      item.failed = failed = true;
      ui.status('Tile load failed. Check the tiles folder beside map.html.');
    }
    pending--;
    item.loading = false;
    pump();
    redraw();
  }
  function pump() {
    while (pending < FILES && queue.length) load(queue.shift());
  }

  // Decide what to show and what to load. Go on with the simple version of a cell until all of the full one is there.
  function update(eye, frustum) {
    queue = [];
    const want = (item, wanted, distance) => {
      item.wanted = wanted;
      if (wanted && !item.loading && !item.failed && (!item.mesh || item.job === 'tile' && item.step !== wanted)) queue.push([distance, item]);
    };
    for (const cell of cells.values()) {
      const distance = cell.box.distanceToPoint(eye), seen = frustum.intersectsBox(cell.box);
      const close = cell.close = distance < (cell.close ? 1080 : 950), late = seen ? 0 : 4000;
      want(cell.far, true, distance + late + (close ? 3000 : 0));
      want(cell.near, close, distance + late);
      for (const tile of cell.tiles) {
        const away = tile.box.distanceToPoint(eye), looked = frustum.intersectsBox(tile.box);
        const detailed = away < (tile.step === 1 ? 390 : 320) && (looked || away < 180);
        // Turning round finds coarse ground everywhere, and detailed ground a moment later.
        want(tile, close && (detailed || tile.step === 1 && away < 390 ? 1 : 8), away + (looked ? 0 : 4000) + (detailed && tile.mesh ? 100 : 0));
      }
      const full = cell.near.mesh && cell.tiles.every(tile => tile.mesh), simple = cell.far.mesh;
      const away = close ? !full && Boolean(simple) : Boolean(simple) || !full;
      if (away !== cell.away) {
        cell.away = away;
        for (const item of [cell.near, ...cell.tiles]) if (item.mesh) item.mesh.visible = !away;
        if (simple) simple.visible = away;
        changed();
      }
      if (cell.far.blocks) cell.far.blocks.geometry.setDrawRange(0, distance > 5000 ? cell.far.blocks.userData.large : Infinity);
      if (cell.far.trees) {
        const { trees } = cell.far;
        trees.geometry = distance > 2000 ? crownShapes.speck : crownShapes.blob;
        // The tallest come first.
        trees.count = Math.ceil(trees.userData.all * (distance > 5000 ? .5 : 1));
      }
      if (!close && away) for (const item of [cell.near, ...cell.tiles]) drop(item);
    }
    queue = queue.sort((a, b) => a[0] - b[0]).map(([, item]) => item);
    pump();
    squares.update(eye, [...cells.values()].filter(cell => cell.near.mesh && !cell.away && cell.box.distanceToPoint(eye) < 400));
  }
  const nearby = (point, reach) => [...cells.values()].filter(cell => cell.box.distanceToPoint(new THREE.Vector3(point.x, cell.box.min.y, point.z)) < reach);

  return {
    cells, update, nearby, porches: squares.group,
    get pending() { return pending + queue.length; },
    get failed() { return failed; },
    // Whether everything for this view has arrived. The far files behind the camera can still be on their way.
    settled(frustum) {
      return ![...cells.values()].some(cell => frustum.intersectsBox(cell.box) &&
        (cell.close ? cell.away || cell.tiles.some(tile => tile.step !== tile.wanted) : !cell.far.mesh));
    },
    ground: () => [...cells.values()].flatMap(cell => cell.away ? [cell.far.ground] : cell.tiles.map(tile => tile.mesh)).filter(Boolean),
    detailed: () => [...cells.values()].flatMap(cell => cell.away ? [] : cell.tiles.map(tile => tile.mesh)).filter(Boolean),
    // The highest point of the cells that a box crosses.
    highest: box => Math.max(0, ...[...cells.values()].filter(cell => cell.box.intersectsBox(box)).map(cell => cell.high)),
    // Leave out the buildings that models replace now: a map from a cell's name to its rows.
    hide(rows) {
      for (const cell of cells.values()) {
        const hidden = rows.get(cell.name) ?? NONE;
        if (hidden.size === cell.hidden.size && [...hidden].every(id => cell.hidden.has(id))) continue;
        cell.hidden = hidden;
        for (const part of cell.parts) hideRows(part, hidden);
        for (const square of cell.squares) square.stale = true;
      }
      redraw();
    },
    // What kind of ground a ray has hit.
    kindOf({ object, faceIndex }) {
      let left = 3 * faceIndex;
      return object.userData.sizes.findIndex(size => (left -= size) < 0);
    },
    flat
  };
}
