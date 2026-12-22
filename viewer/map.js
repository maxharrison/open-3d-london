import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { setupControls } from './controls.js';
import { setupDriving } from './drive.js';
import { buildingLayer, treeLayer } from './layers.js';
import { createSurfaces, linear } from './materials.js';
import { setupMinimap } from './minimap.js';
import { setupOcclusion } from './occlusion.js';

export function showMap(width, height, bounds, kinds, decks, origin) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  let ratio = Math.min(devicePixelRatio, 2), slow = 0, previous;
  renderer.setPixelRatio(ratio);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = .46;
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
  scene.fog = new THREE.Fog(linear(0xdeddd4));
  const render = setupOcclusion(renderer, scene, camera, redraw);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.screenSpacePanning = false;
  controls.maxPolarAngle = Math.PI * .47;
  controls.minDistance = 4;
  controls.maxDistance = 14000;

  const surfaces = createSurfaces(renderer, width, height, redraw);
  const materials = kinds.map(kind => surfaces[kind]);
  const bridgeTops = [];
  for (const [kind, vertices] of Object.entries(decks)) {
    const geometry = new THREE.BufferGeometry();
    const count = vertices.length / 3;
    const uv = new Float32Array(count * 2);
    const colour = new Float32Array(vertices.length).fill(1);
    for (let i = 0; i < count; i++) {
      uv[2*i] = vertices[3*i];
      uv[2*i+1] = -vertices[3*i+2];
      colour[3*i] = 0;
    }
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 3));
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry, surfaces[kind] ?? new THREE.MeshStandardMaterial({
      color: new THREE.Color(0x897c70),
      side: THREE.DoubleSide, flatShading: true
    }));
    mesh.userData.kind = kind;
    mesh.castShadow = mesh.receiveShadow = true;
    if (surfaces[kind]) bridgeTops.push(mesh);
    scene.add(mesh);
  }
  scene.add(new THREE.HemisphereLight(linear(0xfff8ee), linear(0xc1ac92), .07 * Math.PI));
  const sun = new THREE.DirectionalLight(linear(0xffe1be), 1.85 * Math.PI);
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.normalBias = .055;
  sun.shadow.bias = -.00004;
  scene.add(sun, sun.target);

  // Each tile stores material counts, local centimetre coordinates and triangle indices.
  async function decode(encoded, tile) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer = await new Response(stream).arrayBuffer();
    const header = new Uint32Array(buffer, 0, kinds.length + 1);
    const [count, ...sizes] = header;
    const coords = new Int16Array(buffer, header.byteLength, count * 3);
    const Index = count < 65536 ? Uint16Array : Uint32Array;
    const index = new Index(buffer.slice(header.byteLength + coords.byteLength));
    const positions = new Float32Array(count * 3);
    const uv = new Float32Array(count * 2);
    const colour = new Float32Array(count * 3).fill(1);
    for (let i = 0; i < count; i++) {
      const x = tile.x + coords[3*i] / 100, z = tile.z + coords[3*i+1] / 100;
      positions[3*i] = x;
      positions[3*i+1] = coords[3*i+2] / 100;
      positions[3*i+2] = z;
      uv[2*i] = x;
      uv[2*i+1] = -z;
      colour[3*i] = 0;
    }
    // Weather the transition between bare ground and adjoining surfaces.
    const ground = new Uint8Array(count);
    for (let i = 0; i < sizes[0]; i++) ground[index[i]] = 1;
    for (let i = sizes[0]; i < index.length; i++) {
      if (ground[index[i]]) colour[3*index[i]] = .86;
    }
    for (let i = index.length - sizes.at(-1); i < index.length; i += 6) {
      for (const v of [index[i+2], index[i+5]]) {
        colour[3*v] = .75;
        colour[3*v+1] = .55;
      }
      colour[3*index[i]] = colour[3*index[i+1]] = .35;
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 3));
    // Keep the pavement top smooth and the vertical kerb face sharp.
    geometry.setIndex(new THREE.BufferAttribute(index.subarray(0, index.length - sizes.at(-1)), 1));
    geometry.computeVertexNormals();
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    geometry.userData.kinds = kinds;
    let start = 0;
    sizes.forEach((size, kind) => {
      if (size) geometry.addGroup(start, size, kind);
      start += size;
    });
    const mesh = new THREE.Mesh(geometry, materials);
    mesh.castShadow = mesh.receiveShadow = true;
    return mesh;
  }

  const tiles = bounds.map(([x, z, right, bottom]) => ({
    x, z, name: x + '_' + z, box: new THREE.Box3(
      new THREE.Vector3(x, -40, z), new THREE.Vector3(right, 40, bottom))
  }));
  const status = document.querySelector('#status');
  const hint = status.textContent;
  const frustum = new THREE.Frustum();
  const ray = new THREE.Raycaster();
  ray.ray.direction.set(0, -1, 0);
  let queue = [], pending = 0, frame = 0;
  function redraw() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function unload(tile) {
    if (!tile.mesh) return;
    scene.remove(tile.mesh);
    tile.mesh.geometry.dispose();
    tile.mesh = null;
    driving.updateGround();
  }
  function pump() {
    while (pending < 4 && queue.length) load(queue.shift());
  }
  function load(tile) {
    const step = tile.wanted;
    tile.loading = true;
    pending++;
    const script = document.createElement('script');
    script.src = 'tiles/' + tile.name + '_' + step + '.js';
    function finish() {
      script.remove();
      pending--;
      tile.loading = false;
      pump();
      redraw();
    }
    function fail(error) {
      console.error(script.src, error);
      tile.failed = true;
      status.textContent = 'Tile load failed. Check the tiles folder beside map.html.';
      finish();
    }
    script.onerror = fail;
    script.tile = async encoded => {
      try {
        const mesh = await decode(encoded, tile);
        if (tile.wanted) {
          unload(tile);
          tile.mesh = mesh;
          tile.step = step;
          scene.add(mesh);
          driving.updateGround();
        } else mesh.geometry.dispose();
        finish();
      } catch (error) { fail(error); }
    };
    document.head.append(script);
  }
  function update(now) {
    frame = 0;
    // While driving, turn off ambient occlusion and then lower the resolution
    // in steps until frames keep up with 48 fps.
    if (driving.active && previous) {
      slow = now - previous > 21 ? slow + 1 : Math.max(0, slow - 1);
      if (slow > 30) {
        const occlusion = document.querySelector('#occlusion');
        if (occlusion.checked) occlusion.checked = false;
        else if (ratio > 1) renderer.setPixelRatio(ratio = Math.max(1, ratio - .25));
        slow = 0;
      }
    }
    previous = driving.active ? now : undefined;
    const target = controls.target;
    const focus = tiles.find(t => t.mesh && t.box.containsPoint(target));
    driveButton.disabled = !driving.active && !tiles.some(t => t.mesh && t.box.distanceToPoint(target) < 60);
    if (focus && !driving.active) {
      ray.ray.origin.set(target.x, 100, target.z);
      let hit = ray.intersectObject(focus.mesh, false)[0];
      for (const deck of ray.intersectObjects(bridgeTops, false)) {
        if (!hit || Math.abs(deck.point.y - target.y) < Math.abs(hit.point.y - target.y)) hit = deck;
      }
      if (hit) {
        camera.position.y += hit.point.y - target.y;
        target.y = hit.point.y;
      }
    }
    // Preserve depth precision between the asphalt and deck as we zoom out.
    camera.near = Math.max(.1, controls.getDistance() * .01);
    // While driving, draw only the nearest 1.6 km. Distant tiles then fall
    // outside the frustum, so they neither load nor draw.
    camera.far = driving.active ? 1600 : 18000;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
    queue = [];
    for (const t of tiles) {
      const distance = t.box.distanceToPoint(camera.position);
      const visible = frustum.intersectsBox(t.box);
      const detailed = distance < (t.step === 1 ? 390 : 320);
      t.wanted = visible || distance < 180 ? (detailed ? 1 : 8) : 0;
      if (!t.wanted && distance > 460) unload(t);
      if (t.wanted && !t.loading && !t.failed && (!t.mesh || t.step !== t.wanted)) queue.push(t);
    }
    queue.sort((a, b) => a.box.distanceToPoint(target) - b.box.distanceToPoint(target));
    pump();
    if (!tiles.some(t => t.failed)) status.textContent = pending ? 'Loading terrain…' : hint;
    const distance = controls.getDistance();
    // Move the haze back with the camera so the whole map stays legible from above.
    scene.fog.near = driving.active ? 350 : Math.max(0, distance - 400);
    scene.fog.far = driving.active ? 1500 : distance + 2800;
    sun.castShadow = distance < 3200;
    const extent = Math.max(85, distance * .8);
    Object.assign(sun.shadow.camera, {
      left: -extent, right: extent, top: extent, bottom: -extent, near: 1, far: 400 + 2 * extent
    });
    sun.shadow.camera.updateProjectionMatrix();
    sun.target.position.copy(target);
    sun.position.set(70, 115, 95).setLength(350 + extent).add(target);
    render(now);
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
  toggleLayer('buildings', buildingLayer);
  const driveButton = document.querySelector('#drive');
  const driving = setupDriving({
    renderer, scene, camera, controls, redraw, bridgeTops,
    groundMeshes: () => tiles.filter(t => t.mesh).map(t => t.mesh),
    busy: () => pending > 0 || queue.length > 0,
    button: driveButton, hud: document.querySelector('#driveHud')
  });
  const minimap = setupMinimap({ camera, controls, driving });
  setupControls({ renderer, scene, camera, controls, width, height, kinds, origin, redraw, driving });
}
