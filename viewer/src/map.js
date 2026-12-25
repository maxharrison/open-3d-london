import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { setupCollision } from './collide.js';
import { setupControls } from './controls.js';
import { setupDoors } from './doors.js';
import { setupDriving } from './drive.js';
import { buildingLayer, hideRows, treeLayer } from './layers.js';
import { setupLight } from './light.js';
import { createSurfaces, release } from './materials.js';
import { setupInterface } from './interface.js';
import { setupMinimap } from './minimap.js';
import { setupModels } from './models.js';
import { setupOcclusion } from './occlusion.js';
import { setupRoaming } from './roam.js';
import { setupTrims } from './trims.js';

export function showMap(width, height, bounds, kinds, origin, area) {
  document.title = area.name + ' · 3D terrain';
  const ui = setupInterface();
  // Only the finished picture reaches the screen. occlusion.js smooths the edges before that.
  const renderer = new THREE.WebGLRenderer({ depth: false });
  let ratio = Math.min(devicePixelRatio, 2), slow = 0, previous;
  renderer.setPixelRatio(ratio);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene();
  // Canary Wharf by Andreas Mischok, CC0 https://polyhaven.com/a/canary_wharf
  new HDRLoader().load(scans.sky, sky => {
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromEquirectangular(sky).texture;
    sky.dispose();
    pmrem.dispose();
    redraw();
  });
  const camera = new THREE.PerspectiveCamera(40, 1, .1, 18000);
  const light = setupLight(renderer, scene, () => redraw());
  const render = setupOcclusion(renderer, scene, camera, light, redraw);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.screenSpacePanning = false;
  controls.maxPolarAngle = Math.PI * .47;
  controls.minDistance = 4;
  controls.maxDistance = 14000;

  const surfaces = createSurfaces(renderer, width, height, redraw);
  const materials = kinds.map(kind => surfaces[kind]);
  // Reload if the browser drops the GPU context, because release() empties the arrays to restore it from.
  renderer.domElement.addEventListener('webglcontextrestored', () => location.reload());

  // Each tile stores its vertex count, the index count of each material on the ground and then on decks,
  // local centimetre coordinates and triangle indices.
  async function decode(encoded) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer = await new Response(stream).arrayBuffer();
    const [count, ...sizes] = new Uint32Array(buffer, 0, 2 * kinds.length + 1);
    const start = 4 * (2 * kinds.length + 1);
    const coords = new Int16Array(buffer, start, count * 3);
    const Index = count < 65536 ? Uint16Array : Uint32Array;
    return { sizes, coords, index: new Index(buffer.slice(start + coords.byteLength)) };
  }
  // Positions are whole steps of a metre fraction, padded to the four bytes that GPUs align to.
  // Smooth the surfaces. Bridge structure and kerbs come last in both sets and stay sharp.
  const sum = list => list.reduce((total, size) => total + size, 0);
  const flat = kinds.indexOf('structure'), river = kinds.indexOf('river');
  // The walls of a river stand below its surface. Mark them with the height above their foot, in sixteenths of a
  // metre, for materials.js to draw as stone. Leave out the low sides of floating piers.
  function markBanks(positions, step, colour, index, sizes) {
    const height = i => positions[4*i+1] * step;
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
  function groundMesh(positions, step, colour, index, sizes, x, z) {
    const geometry = new THREE.BufferGeometry();
    const levels = [sizes.slice(0, kinds.length), sizes.slice(kinds.length)], split = sum(levels[0]);
    const smooth = levels.map((level, i) => index.subarray(i * split, i * split + sum(level.slice(0, flat))));
    markBanks(positions, step, colour, index, sizes);
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4, true));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
    geometry.setIndex([...smooth[0], ...smooth[1]]);
    geometry.computeVertexNormals();
    const normals = new Int8Array(positions.length);
    geometry.attributes.normal.array.forEach((n, i) => {
      normals[Math.floor(i / 3) * 4 + i % 3] = Math.round(n * 127);
    });
    geometry.setAttribute('normal', new THREE.BufferAttribute(normals, 4, true).onUpload(release));
    // Only decks cast shadows, so give them their own mesh over the same vertices.
    const [mesh, decks] = levels.map((level, i) => {
      const part = new THREE.BufferGeometry();
      Object.assign(part.attributes, geometry.attributes);
      part.setIndex(new THREE.BufferAttribute(i ? index.subarray(split) : index.subarray(0, split), 1));
      part.userData.kinds = kinds;
      let start = 0;
      level.forEach((size, kind) => {
        if (size) part.addGroup(start, size, kind);
        start += size;
      });
      return new THREE.Mesh(part, materials);
    });
    if (split < index.length) mesh.add(decks);
    decks.castShadow = decks.receiveShadow = true;
    mesh.userData.water = ['river', 'lake', 'fountain'].some(kind => sizes[kinds.indexOf(kind)]);
    mesh.position.set(x, 0, z);
    mesh.scale.setScalar(32767 * step);
    mesh.updateMatrixWorld();
    mesh.matrixAutoUpdate = false;
    mesh.receiveShadow = true;
    return mesh;
  }
  function tileMesh(tile, { sizes, coords, index }) {
    const count = coords.length / 3;
    const positions = new Int16Array(count * 4);
    const colour = new Uint8Array(count * 4).fill(255);
    for (let i = 0; i < count; i++) {
      positions[4*i] = coords[3*i];
      positions[4*i+1] = coords[3*i+2];
      positions[4*i+2] = coords[3*i+1];
      colour[4*i] = 0;
    }
    const split = sum(sizes.slice(0, kinds.length));
    for (const [end, size] of [[split, sizes[kinds.length-1]], [index.length, sizes.at(-1)]]) for (let i = end - size; i < end; i += 6) {
      for (const v of [index[i+2], index[i+5]]) {
        colour[4*v] = 191;
        colour[4*v+1] = 140;
      }
      colour[4*index[i]] = colour[4*index[i+1]] = 89;
    }
    return groundMesh(positions, .01, colour, index, sizes, tile.x, tile.z);
  }
  // Merge a block of coarse tiles for views from afar. Leave out kerbs, draw paint as road, snap vertices to
  // whole metres and drop the triangles that this flattens. Only vertices on a tile's edge snap to it,
  // at their highest point, so that both sides of the edge match and no cracks show.
  // Decks keep their own vertices, away from the ground under them. Their structure keeps its shape.
  const paint = new Set(['marking', 'yellow_marking', 'crossing']);
  function blockMesh(block, parts) {
    const x = block.x + SPAN / 2, z = block.z + SPAN / 2;
    const positions = [], faces = [...kinds, ...kinds].map(() => []);
    parts.forEach(({ sizes, coords, index }, k) => {
      const tile = block.tiles[k], ids = new Map();
      const snap = (c, size) => c % (size * 100) ? THREE.MathUtils.clamp(Math.round(c / 100), 1, size - 1) : c / 100;
      function vertex(i, level, exact) {
        const east = exact ? coords[3*i] / 100 : snap(coords[3*i], tile.box.max.x - tile.x);
        const south = exact ? coords[3*i+1] / 100 : snap(coords[3*i+1], tile.box.max.z - tile.z);
        const height = coords[3*i+2] / 2, key = exact ? -1 - i : (east * 1000 + south) * 2 + level;
        if (!ids.has(key)) {
          ids.set(key, positions.length / 4);
          positions.push((tile.x + east - x) * 50, height, (tile.z + south - z) * 50, 0);
        }
        const id = ids.get(key);
        positions[4*id+1] = Math.max(positions[4*id+1], height);
        return id;
      }
      let start = 0;
      sizes.forEach((size, kind) => {
        const level = Math.floor(kind / kinds.length), name = kinds[kind % kinds.length];
        const list = faces[paint.has(name) ? kinds.indexOf('road') + level * kinds.length : kind];
        if (name !== 'kerb') for (let i = start; i < start + size; i += 3) {
          const [a, b, c] = [0, 1, 2].map(j => vertex(index[i+j], level, name === 'structure'));
          if (a !== b && b !== c && a !== c) list.push(a, b, c);
        }
        start += size;
      });
    });
    const count = positions.length / 4, index = faces.flat();
    const colour = new Uint8Array(count * 4).fill(255);
    for (let i = 0; i < count; i++) colour[4*i] = 0;
    return groundMesh(new Int16Array(positions), .02, colour, new (count < 65536 ? Uint16Array : Uint32Array)(index),
      faces.map(f => f.length), x, z);
  }

  const box = (x, z, right, bottom) => new THREE.Box3(new THREE.Vector3(x, -40, z), new THREE.Vector3(right, 60, bottom));
  const tiles = bounds.map(([x, z, right, bottom]) => ({ x, z, name: x + '_' + z, box: box(x, z, right, bottom) }));
  const SPAN = 768, blocks = [];
  for (const tile of tiles) {
    const x = Math.floor(tile.x / SPAN) * SPAN, z = Math.floor(tile.z / SPAN) * SPAN;
    let block = blocks.find(b => b.x === x && b.z === z);
    if (!block) blocks.push(block = { x, z, box: new THREE.Box3(), tiles: [] });
    block.tiles.push(tile);
    block.box.union(tile.box);
  }
  const frustum = new THREE.Frustum();
  const ray = new THREE.Raycaster();
  ray.ray.direction.set(0, -1, 0);
  const settled = { target: new THREE.Vector3() };
  let queue = [], pending = 0, frame = 0;
  function redraw() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  const dispose = mesh => mesh.traverse(part => part.geometry.dispose());
  function unload(tile) {
    if (!tile.mesh) return;
    scene.remove(tile.mesh);
    dispose(tile.mesh);
    tile.mesh = null;
    world.updateGround();
  }
  function pump() {
    while (pending < 4 && queue.length) load(queue.shift());
  }
  function read(tile, step) {
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'tiles/' + tile.name + '_' + step + '.js';
      script.onerror = () => reject(new Error('Unable to load ' + script.src));
      script.tile = encoded => {
        script.remove();
        decode(encoded).then(resolve, reject);
      };
      document.head.append(script);
    });
  }
  // Load a tile at one of its two detail levels, or a whole block.
  async function load(item) {
    const step = item.wanted;
    item.loading = true;
    pending++;
    try {
      const mesh = item.tiles ? blockMesh(item, await Promise.all(item.tiles.map(tile => read(tile, 8))))
        : tileMesh(item, await read(item, step));
      if (item.wanted) {
        unload(item);
        item.mesh = mesh;
        item.step = step;
        scene.add(mesh);
        world.updateGround();
      } else dispose(mesh);
    } catch (error) {
      console.error(error);
      item.failed = true;
      ui.status('Tile load failed. Check the tiles folder beside map.html.');
    }
    pending--;
    item.loading = false;
    pump();
    redraw();
  }
  function update(now) {
    frame = 0;
    // At street level, turn off ambient occlusion and then lower the resolution
    // in steps until frames keep up with 48 fps.
    const street = driving.active || roaming.walking;
    if (street && previous) {
      slow = now - previous > 21 ? slow + 1 : Math.max(0, slow - 1);
      if (slow > 30) {
        if (!render.simplify() && ratio > 1) renderer.setPixelRatio(ratio = Math.max(1, ratio - .25));
        slow = 0;
      }
    }
    previous = street ? now : undefined;
    const target = controls.target;
    const ground = [...tiles, ...blocks].filter(t => t.mesh);
    const focus = ground.find(t => t.box.containsPoint(target));
    able = layers === 2 && (travel.active || ground.some(t => t.box.distanceToPoint(target) < 60));
    ui.ready(able);
    if (focus && !travel.active && !(focus.mesh === settled.mesh && target.equals(settled.target))) {
      ray.ray.origin.set(target.x, 100, target.z);
      // Choose the level nearest the target, so that it can rest on a street under a bridge.
      const away = hit => Math.abs(hit.point.y - target.y);
      const [hit] = ray.intersectObject(focus.mesh).filter(hit => hit.face.materialIndex < flat).sort((a, b) => away(a) - away(b));
      if (hit) {
        camera.position.y += hit.point.y - target.y;
        target.y = hit.point.y;
      }
      settled.mesh = focus.mesh;
      settled.target.copy(target);
    }
    // Preserve depth precision between the asphalt and deck as we zoom out.
    camera.near = roaming.active ? (roaming.walking ? .15 : .35) : Math.max(.1, controls.getDistance() * .01);
    // While driving or walking, draw only the nearest 1.6 km. Distant tiles then fall
    // outside the frustum, so they neither load nor draw.
    camera.far = street ? 1600 : 18000;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    queue = [];
    const want = t => {
      if (t.wanted && !t.loading && !t.failed && (!t.mesh || t.step !== t.wanted)) queue.push(t);
    };
    for (const block of blocks) {
      const far = block.box.distanceToPoint(camera.position) > (block.mesh ? 1400 : 1500);
      block.wanted = far && frustum.intersectsBox(block.box) ? SPAN : 0;
      want(block);
      for (const t of block.tiles) {
        const distance = t.box.distanceToPoint(camera.position);
        const visible = frustum.intersectsBox(t.box);
        const detailed = distance < (t.step === 1 ? 390 : 320);
        t.wanted = !far && (visible || distance < 180) ? (detailed ? 1 : 8) : 0;
        if (!t.wanted && distance > 460 && (!far || block.mesh || !visible)) unload(t);
        want(t);
      }
      // Show the block until all of its tiles in view can replace it.
      if (block.mesh && !far && block.tiles.every(t => t.mesh || !t.wanted)) unload(block);
      for (const t of block.tiles) if (t.mesh) t.mesh.visible = !block.mesh;
    }
    queue.sort((a, b) => a.box.distanceToPoint(target) - b.box.distanceToPoint(target));
    pump();
    const waiting = pending || layers < 2;
    if (!broken && ![...tiles, ...blocks].some(t => t.failed)) ui.status(waiting && !travel.active || arriving ? 'Loading…' : '');
    // Tests wait for this sign that the page shows all it has for this view.
    if (waiting) delete document.body.dataset.ready;
    else document.body.dataset.ready = 'true';
    updateModels?.(camera.position);
    details.forEach(detail => detail.update(camera.position));
    const distance = controls.getDistance();
    const { sun } = light;
    sun.castShadow = distance < 3200;
    const extent = Math.max(240, distance * .8);
    Object.assign(sun.shadow.camera, {
      left: -extent, right: extent, top: extent, bottom: -extent, near: 1, far: 400 + 2 * extent
    });
    sun.shadow.camera.updateProjectionMatrix();
    sun.target.position.copy(target);
    sun.position.copy(light.direction).setLength(350 + extent).add(target);
    // Move the haze back with the camera so the whole map stays legible from above.
    // At street level it hides the edge of what is drawn.
    const water = [...tiles, ...blocks].some(t => t.mesh?.visible && t.mesh.userData.water && frustum.intersectsBox(t.box));
    if (street) render(now, 100, 1500, water, 1500);
    else render(now, Math.max(0, distance - 400) * .3, distance + 2800, water);
    minimap.draw();
  }
  // Count the layers that have arrived, or failed. able says whether a trip can start here.
  let layers = 0, broken = false, able = false;
  function addLayer(name, create) {
    const script = document.createElement('script');
    script.src = 'tiles/' + name + '.js';
    script.loadLayer = rows => {
      const layer = create(rows);
      layer.traverse(mesh => {
        mesh.userData.kind = name;
        mesh.castShadow = mesh.receiveShadow = true;
      });
      scene.add(layer);
      layers++;
      script.remove();
      redraw();
    };
    script.onerror = () => {
      broken = true;
      layers++;
      ui.status('Unable to load the ' + name + '. Check the tiles folder beside map.html.');
      script.remove();
      redraw();
    };
    document.head.append(script);
  }
  addLayer('trees', treeLayer);
  let updateModels, details = [];
  addLayer('buildings', rows => {
    const layer = buildingLayer(rows), cells = [...layer.children];
    const doors = setupDoors(rows, redraw);
    details = [doors, setupTrims(rows, redraw)];
    layer.add(...details.map(detail => detail.group));
    layer.userData.doors = doors.group;
    updateModels = setupModels(layer, hidden => {
      cells.forEach(cell => hideRows(cell, hidden));
      details.forEach(detail => detail.hide(hidden));
    }, redraw);
    return layer;
  });
  const groundMeshes = () => tiles.filter(t => t.mesh).map(t => t.mesh);
  const world = setupCollision(scene, groundMeshes);
  // Move the view to a point and wait for its detailed tiles. Keep the current height, so that
  // a click on a viaduct prefers the same level.
  let arriving = false, arrivals = 0;
  function arrive(x, z, then) {
    const id = ++arrivals;
    arriving = true;
    controls.target.set(x, controls.target.y, z);
    camera.position.copy(controls.target).add(new THREE.Vector3(-24, 32, 34));
    controls.update();
    redraw();
    let frames = 0;
    (function wait() {
      if (id !== arrivals) return;
      if (++frames < 3 || pending || queue.length) return requestAnimationFrame(wait);
      arriving = false;
      then();
      redraw();
    })();
  }
  const driving = setupDriving({
    renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, getOut: () => roaming.getOut(), ui
  });
  const roaming = setupRoaming({
    renderer, scene, camera, controls, world, redraw, arrive, driving, ui, width, height
  });
  const travel = {
    get active() { return driving.active || roaming.active; },
    get flight() { return roaming.flying && roaming.flight; },
    get outlook() { return driving.heading ?? roaming.outlook; },
    get pos() { return roaming.active ? roaming.pos : controls.target; },
    get heading() { return driving.heading ?? roaming.heading; },
    stop() {
      driving.stop();
      roaming.stop();
    },
    teleport(x, z) {
      roaming.stop();
      driving.teleport(x, z);
    }
  };
  const minimap = setupMinimap({ travel, width, height, origin });
  const { view, places, stopFocus } = setupControls({ renderer, scene, camera, controls, width, height, kinds, origin, redraw, travel, ui });
  ui.connect({
    places, able: () => able,
    go(mode) {
      stopFocus();
      if (mode !== 'drive') roaming.go(mode);
      else if (!driving.active && !roaming.getIn()) {
        // From the place of the walk or the flight, or from the middle of the view.
        const { x, z } = travel.pos;
        roaming.stop();
        driving.start(x, z);
      }
    },
    kind: mode => mode === 'drive' ? driving.kind : mode === 'fly' ? roaming.kind : '',
    step(mode, by) {
      if (mode === 'drive') driving.step(by);
      else if (mode === 'fly') roaming.step(by);
    },
    place: name => view(name),
    leave: () => travel.stop(),
    resume: () => roaming.resume(),
    restart: () => driving.active ? driving.restart() : roaming.restart(),
    free: () => roaming.lookAround(),
    camera: () => ['Near', 'Middle', 'Far'][(driving.active ? driving : roaming).look.reach],
    nextCamera(by) {
      (driving.active ? driving : roaming).look.next(by);
      redraw();
    },
    light: () => light.chosen.title, nextLight: light.next,
    muted: () => driving.muted, mute: () => driving.mute()
  });
}
