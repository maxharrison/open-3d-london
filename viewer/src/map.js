import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { setupCollision } from './collide.js';
import { setupControls } from './controls.js';
import { setupDriving } from './drive.js';
import { buildingLayer, hideRows, treeLayer } from './layers.js';
import { setupLight } from './light.js';
import { createSurfaces, release } from './materials.js';
import { setupMinimap } from './minimap.js';
import { setupModels } from './models.js';
import { setupOcclusion } from './occlusion.js';
import { setupRoaming } from './roam.js';

export function showMap(width, height, bounds, kinds, decks, origin, area) {
  document.title = area.name + ' · 3D terrain';
  document.querySelector('h1').textContent = area.name;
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
  const bridgeTops = [];
  for (const [kind, vertices] of Object.entries(decks)) {
    const geometry = new THREE.BufferGeometry();
    const colour = new Uint8Array(vertices.length / 3 * 4).fill(255);
    for (let i = 0; i < colour.length; i += 4) colour[i] = 0;
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
    geometry.computeVertexNormals();
    geometry.attributes.normal.onUpload(release);
    const mesh = new THREE.Mesh(geometry, surfaces[kind] ?? new THREE.MeshStandardMaterial({
      color: new THREE.Color(0x897c70),
      side: THREE.DoubleSide, flatShading: true
    }));
    mesh.userData.kind = kind;
    mesh.castShadow = mesh.receiveShadow = true;
    if (surfaces[kind]) bridgeTops.push(mesh);
    scene.add(mesh);
  }

  // Each tile stores material counts, local centimetre coordinates and triangle indices.
  async function decode(encoded) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer = await new Response(stream).arrayBuffer();
    const [count, ...sizes] = new Uint32Array(buffer, 0, kinds.length + 1);
    const start = 4 * (kinds.length + 1);
    const coords = new Int16Array(buffer, start, count * 3);
    const Index = count < 65536 ? Uint16Array : Uint32Array;
    return { sizes, coords, index: new Index(buffer.slice(start + coords.byteLength)) };
  }
  // Positions are whole steps of a metre fraction, padded to the four bytes that GPUs align to.
  // Smooth the first triangles and leave the vertical kerb faces after them sharp.
  function groundMesh(positions, step, colour, index, sizes, smooth, x, z) {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4, true));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
    geometry.setIndex(new THREE.BufferAttribute(index.subarray(0, smooth), 1));
    geometry.computeVertexNormals();
    const normals = new Int8Array(positions.length);
    geometry.attributes.normal.array.forEach((n, i) => {
      normals[Math.floor(i / 3) * 4 + i % 3] = Math.round(n * 127);
    });
    geometry.setAttribute('normal', new THREE.BufferAttribute(normals, 4, true).onUpload(release));
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    geometry.userData.kinds = kinds;
    let start = 0;
    sizes.forEach((size, kind) => {
      if (size) geometry.addGroup(start, size, kind);
      start += size;
    });
    const mesh = new THREE.Mesh(geometry, materials);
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
    const smooth = index.length - sizes.at(-1);
    for (let i = smooth; i < index.length; i += 6) {
      for (const v of [index[i+2], index[i+5]]) {
        colour[4*v] = 191;
        colour[4*v+1] = 140;
      }
      colour[4*index[i]] = colour[4*index[i+1]] = 89;
    }
    return groundMesh(positions, .01, colour, index, sizes, smooth, tile.x, tile.z);
  }
  // Merge a block of coarse tiles for views from afar. Leave out kerbs, draw paint as road, snap vertices to
  // whole metres and drop the triangles that this flattens. Only vertices on a tile's edge snap to it,
  // at their highest point, so that both sides of the edge match and no cracks show.
  const paint = new Set(['marking', 'yellow_marking', 'crossing']);
  function blockMesh(block, parts) {
    const x = block.x + SPAN / 2, z = block.z + SPAN / 2;
    const positions = [], faces = kinds.map(() => []);
    parts.forEach(({ sizes, coords, index }, k) => {
      const tile = block.tiles[k], ids = new Map(), remap = new Map();
      const snap = (c, size) => c % (size * 100) ? THREE.MathUtils.clamp(Math.round(c / 100), 1, size - 1) : c / 100;
      function vertex(i) {
        if (remap.has(i)) return remap.get(i);
        const east = snap(coords[3*i], tile.box.max.x - tile.x), south = snap(coords[3*i+1], tile.box.max.z - tile.z);
        const height = coords[3*i+2] / 2, key = east * 1000 + south;
        if (!ids.has(key)) {
          ids.set(key, positions.length / 4);
          positions.push((tile.x + east - x) * 50, height, (tile.z + south - z) * 50, 0);
        }
        const id = ids.get(key);
        positions[4*id+1] = Math.max(positions[4*id+1], height);
        remap.set(i, id);
        return id;
      }
      let start = 0;
      sizes.forEach((size, kind) => {
        const list = faces[paint.has(kinds[kind]) ? kinds.indexOf('road') : kind];
        if (kinds[kind] !== 'kerb') for (let i = start; i < start + size; i += 3) {
          const a = vertex(index[i]), b = vertex(index[i+1]), c = vertex(index[i+2]);
          if (a !== b && b !== c && a !== c) list.push(a, b, c);
        }
        start += size;
      });
    });
    const count = positions.length / 4, index = faces.flat();
    const colour = new Uint8Array(count * 4).fill(255);
    for (let i = 0; i < count; i++) colour[4*i] = 0;
    return groundMesh(new Int16Array(positions), .02, colour, new (count < 65536 ? Uint16Array : Uint32Array)(index),
      faces.map(f => f.length), index.length, x, z);
  }

  const box = (x, z, right, bottom) => new THREE.Box3(new THREE.Vector3(x, -40, z), new THREE.Vector3(right, 40, bottom));
  const tiles = bounds.map(([x, z, right, bottom]) => ({ x, z, name: x + '_' + z, box: box(x, z, right, bottom) }));
  const SPAN = 768, blocks = [];
  for (const tile of tiles) {
    const x = Math.floor(tile.x / SPAN) * SPAN, z = Math.floor(tile.z / SPAN) * SPAN;
    let block = blocks.find(b => b.x === x && b.z === z);
    if (!block) blocks.push(block = { x, z, box: new THREE.Box3(), tiles: [] });
    block.tiles.push(tile);
    block.box.union(tile.box);
  }
  const status = document.querySelector('#status');
  const hint = status.textContent;
  const frustum = new THREE.Frustum();
  const ray = new THREE.Raycaster();
  ray.ray.direction.set(0, -1, 0);
  const settled = { target: new THREE.Vector3() };
  let queue = [], pending = 0, frame = 0;
  function redraw() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function unload(tile) {
    if (!tile.mesh) return;
    scene.remove(tile.mesh);
    tile.mesh.geometry.dispose();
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
      } else mesh.geometry.dispose();
    } catch (error) {
      console.error(error);
      item.failed = true;
      status.textContent = 'Tile load failed. Check the tiles folder beside map.html.';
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
        const occlusion = document.querySelector('#occlusion');
        if (occlusion.checked) occlusion.checked = false;
        else if (ratio > 1) renderer.setPixelRatio(ratio = Math.max(1, ratio - .25));
        slow = 0;
      }
    }
    previous = street ? now : undefined;
    const target = controls.target;
    const ground = [...tiles, ...blocks].filter(t => t.mesh);
    const focus = ground.find(t => t.box.containsPoint(target));
    buttons.drive.disabled = buttons.walk.disabled = !travel.active && !ground.some(t => t.box.distanceToPoint(target) < 60);
    if (focus && !travel.active && !(focus.mesh === settled.mesh && target.equals(settled.target))) {
      ray.ray.origin.set(target.x, 100, target.z);
      let hit = ray.intersectObject(focus.mesh, false)[0];
      for (const deck of ray.intersectObjects(bridgeTops, false)) {
        if (!hit || Math.abs(deck.point.y - target.y) < Math.abs(hit.point.y - target.y)) hit = deck;
      }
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
    if (![...tiles, ...blocks].some(t => t.failed)) status.textContent = pending ? 'Loading terrain…' : hint;
    updateModels?.(camera.position);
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
  const feature = document.querySelector('#feature');
  function toggleLayer(name, create) {
    const input = document.getElementById(name);
    let layer;
    input.onchange = () => {
      feature.textContent = 'Click a surface to identify it';
      if (layer) {
        if (input.checked) scene.add(layer);
        else scene.remove(layer);
        redraw();
        return;
      }
      input.disabled = true;
      const script = document.createElement('script');
      script.src = 'tiles/' + name + '.js';
      script.loadLayer = rows => {
        layer = create(rows);
        layer.traverse(mesh => {
          mesh.userData.kind = name;
          mesh.castShadow = mesh.receiveShadow = true;
        });
        scene.add(layer);
        input.disabled = false;
        script.remove();
        redraw();
      };
      script.onerror = () => {
        input.checked = input.disabled = false;
        feature.textContent = 'Unable to load ' + name + '. Check the tiles folder.';
        script.remove();
      };
      document.head.append(script);
    };
    if (input.checked) input.onchange();
  }
  toggleLayer('trees', treeLayer);
  let updateModels;
  toggleLayer('buildings', rows => {
    const layer = buildingLayer(rows), cells = [...layer.children];
    updateModels = setupModels(layer, hidden => cells.forEach(cell => hideRows(cell, hidden)), redraw);
    return layer;
  });
  const groundMeshes = () => tiles.filter(t => t.mesh).map(t => t.mesh);
  const world = setupCollision(scene, groundMeshes, bridgeTops);
  const buttons = Object.fromEntries(['drive', 'walk', 'fly'].map(name => [name, document.getElementById(name)]));
  const hud = document.querySelector('#travelHud');
  // Move the view to a point and wait for its detailed tiles. Keep the current height, so that
  // a click on a viaduct prefers the same level.
  let arriving = 0;
  function arrive(x, z, then) {
    const id = ++arriving;
    controls.target.set(x, controls.target.y, z);
    camera.position.copy(controls.target).add(new THREE.Vector3(-24, 32, 34));
    controls.update();
    redraw();
    hud.hidden = false;
    hud.textContent = 'Loading streets…';
    let frames = 0;
    (function wait() {
      if (id !== arriving) return;
      if (++frames < 3 || pending || queue.length) return requestAnimationFrame(wait);
      hud.hidden = true;
      then();
    })();
  }
  const driving = setupDriving({
    renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, getOut: () => roaming.getOut(), button: buttons.drive, hud
  });
  const roaming = setupRoaming({
    renderer, scene, camera, controls, world, redraw, arrive, driving, buttons, hud, width, height
  });
  buttons.drive.addEventListener('click', () => roaming.stop(), { capture: true });
  const travel = {
    get active() { return driving.active || roaming.active; },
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
  const minimap = setupMinimap({ camera, controls, travel, width, height });
  setupControls({ renderer, scene, camera, controls, width, height, kinds, origin, redraw, travel });
}
