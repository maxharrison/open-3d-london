function showMap(width, height, bounds, kinds, sigmas, decks) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, .1, 18000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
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
    geometry.setAttribute('uv2', geometry.attributes.uv);
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 3));
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry, surfaces[kind] ?? new THREE.MeshStandardMaterial({
      color: new THREE.Color(0x897c70).convertSRGBToLinear(),
      side: THREE.DoubleSide, flatShading: true
    }));
    mesh.userData.kind = kind;
    mesh.castShadow = mesh.receiveShadow = true;
    if (surfaces[kind]) bridgeTops.push(mesh);
    scene.add(mesh);
  }
  scene.add(new THREE.HemisphereLight(0xeaf6ff, 0xc1ac92, .68));
  const sun = new THREE.DirectionalLight(0xffefd5, .82);
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -60, right: 60, top: 60, bottom: -60, near: 1, far: 400 });
  sun.shadow.camera.updateProjectionMatrix();
  sun.shadow.normalBias = .025;
  sun.shadow.bias = -.00008;
  scene.add(sun, sun.target);

  const smoothing = document.querySelector('#smoothing');
  for (const sigma of sigmas) smoothing.add(new Option(`Smoothing · ${sigma} m`, sigma));
  smoothing.value = '2';
  smoothing.addEventListener('keydown', e => e.stopPropagation());
  smoothing.onchange = () => {
    for (const tile of tiles) if (tile.mesh) applyTerrain(tile.mesh.geometry);
    redraw();
  };
  function applyTerrain(geometry) {
    const {coords, offsets, surface} = geometry.userData;
    const {position} = geometry.attributes;
    const shift = (smoothing.selectedIndex - 1) * position.count;
    for (let i = 0; i < position.count; i++) {
      position.setY(i, (coords[3*i+2] + (shift < 0 ? 0 : offsets[shift+i])) / 100);
    }
    position.needsUpdate = true;
    geometry.boundingSphere = null;
    // Keep the pavement top smooth and the vertical kerb face sharp.
    const full = geometry.index;
    geometry.setIndex(surface);
    geometry.computeVertexNormals();
    geometry.setIndex(full);
  }

  // Tile layout: counts, local centimetre coordinates, triangle indices,
  // then one block of centimetre height offsets per smoothing level.
  async function decode(encoded, tile) {
    const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'));
    const buffer = await new Response(stream).arrayBuffer();
    const header = new Uint32Array(buffer, 0, kinds.length + 1);
    const [count, ...sizes] = header;
    const coords = new Int16Array(buffer, header.byteLength, count * 3);
    const Index = count < 65536 ? Uint16Array : Uint32Array;
    const startOffsets = buffer.byteLength - sigmas.length * count * Int16Array.BYTES_PER_ELEMENT;
    const index = new Index(buffer.slice(header.byteLength + coords.byteLength, startOffsets));
    const offsets = new Int16Array(buffer, startOffsets);
    const positions = new Float32Array(count * 3);
    const uv = new Float32Array(count * 2);
    const colour = new Float32Array(count * 3).fill(1);
    for (let i = 0; i < count; i++) {
      const x = tile.x + coords[3*i] / 100, z = tile.z + coords[3*i+1] / 100;
      positions[3*i] = x;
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
    geometry.setAttribute('uv2', geometry.attributes.uv);
    geometry.setAttribute('color', new THREE.BufferAttribute(colour, 3));
    geometry.setIndex(new THREE.BufferAttribute(index, 1));
    const surface = new THREE.BufferAttribute(index.subarray(0, index.length - sizes.at(-1)), 1);
    geometry.userData = {coords, offsets, surface};
    applyTerrain(geometry);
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
        } else mesh.geometry.dispose();
        finish();
      } catch (error) { fail(error); }
    };
    document.head.append(script);
  }
  function update() {
    frame = 0;
    const target = controls.target;
    const focus = tiles.find(t => t.mesh && t.box.containsPoint(target));
    if (focus) {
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
    sun.castShadow = distance < 320;
    const extent = Math.max(60, distance * .62);
    Object.assign(sun.shadow.camera, { left: -extent, right: extent, top: extent, bottom: -extent });
    sun.shadow.camera.updateProjectionMatrix();
    sun.target.position.copy(target);
    sun.position.copy(target).add(new THREE.Vector3(-95, 125, -70));
    renderer.render(scene, camera);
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
        layer = create(rows, smoothing);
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
  }
  toggleLayer('trees', treeLayer);
  toggleLayer('buildings', buildingLayer);
  setupControls({ renderer, scene, camera, controls, width, height, kinds, redraw });
}
