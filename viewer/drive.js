// Sample the visible road triangles, including their smoothed heights. Index only
// nearby meshes, and let old indices go when the viewer swaps or unloads a tile.
function setupDriving({ renderer, scene, camera, controls, redraw, groundMeshes, bridgeTops, button, hud }) {
  const roads = new Set(['road', 'paved_road', 'sett_road', 'crossing', 'marking']);
  const indices = new WeakMap();
  let nearby = [], centre = new THREE.Vector3(Infinity, 0, Infinity);
  function updateGround() {
    centre.x = Infinity;
  }
  function indexRoads(mesh) {
    const geometry = mesh.geometry;
    if (indices.has(geometry)) return indices.get(geometry);
    const cells = new Map();
    const xyz = geometry.attributes.position.array;
    const ids = geometry.index?.array;
    const groups = ids ? geometry.groups : [{ start: 0, count: xyz.length / 3 }];
    for (const group of groups) {
      if (!roads.has(mesh.userData.kind ?? geometry.userData.kinds[group.materialIndex])) continue;
      for (let i = group.start; i < group.start + group.count; i += 3) {
        const a = 3 * (ids ? ids[i] : i), b = 3 * (ids ? ids[i+1] : i+1), c = 3 * (ids ? ids[i+2] : i+2);
        const x = xyz[a], z = xyz[a+2], bx = xyz[b] - x, bz = xyz[b+2] - z, cx = xyz[c] - x, cz = xyz[c+2] - z;
        const det = bx * cz - cx * bz;
        if (!det) continue;
        const tri = [x, z, cz / det, -cx / det, -bz / det, bx / det, xyz[a+1], xyz[b+1] - xyz[a+1], xyz[c+1] - xyz[a+1]];
        const x0 = Math.floor(Math.min(x, xyz[b], xyz[c]) / 4), x1 = Math.floor(Math.max(x, xyz[b], xyz[c]) / 4);
        const z0 = Math.floor(Math.min(z, xyz[b+2], xyz[c+2]) / 4), z1 = Math.floor(Math.max(z, xyz[b+2], xyz[c+2]) / 4);
        for (let u = x0; u <= x1; u++) for (let v = z0; v <= z1; v++) {
          const key = u * 65536 + v;
          if (!cells.has(key)) cells.set(key, []);
          cells.get(key).push(tri);
        }
      }
    }
    indices.set(geometry, cells);
    return cells;
  }
  function prepare(point) {
    if (centre.distanceTo(point) < 30) return;
    centre.copy(point);
    nearby = [...groundMeshes(), ...bridgeTops].filter(mesh => {
      if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
      return mesh.geometry.boundingBox.distanceToPoint(point) < 100;
    }).map(indexRoads);
  }
  // Choose the road closest to the previous height, so crossing beneath a
  // viaduct doesn't teleport the car to its deck.
  function height(x, z, y, limit = .85) {
    let best;
    const key = Math.floor(x / 4) * 65536 + Math.floor(z / 4);
    for (const cells of nearby) {
      const tris = cells.get(key);
      if (!tris) continue;
      for (const t of tris) {
        const dx = x - t[0], dz = z - t[1];
        const u = dx*t[2] + dz*t[3], v = dx*t[4] + dz*t[5];
        if (u < -1e-6 || v < -1e-6 || u + v > 1.000001) continue;
        const h = t[6] + u*t[7] + v*t[8];
        if (Math.abs(h - y) < limit) {
          limit = Math.abs(h - y);
          best = h;
        }
      }
    }
    return best;
  }

  // Look for a straight run of road near the selected point. Prefer a heading
  // close to the current view when both directions are open.
  function findStart() {
    const p = controls.target;
    prepare(p);
    const heading = Math.atan2(p.x - camera.position.x, p.z - camera.position.z);
    let best, score = -Infinity;
    for (let r = 0; r <= 60; r += 1.5) {
      const count = Math.max(1, Math.ceil(4 * r));
      for (let i = 0; i < count; i++) {
        const a = 2 * Math.PI * i / count;
        const x = p.x + r * Math.sin(a), z = p.z + r * Math.cos(a);
        const y = height(x, z, p.y, Infinity);
        if (y === undefined) continue;
        for (let j = 0; j < 32; j++) {
          const angle = heading + j * Math.PI / 16;
          const dx = Math.sin(angle), dz = Math.cos(angle);
          if ([-1, 1].some(k => height(x + k * dz, z - k * dx, y) === undefined)) continue;
          let distance = 0;
          for (const d of [-2, 2, 4, 7, 11, 16, 22]) {
            if (height(x + d * dx, z + d * dz, y, 1 + Math.abs(d) * .15) === undefined) break;
            distance = d;
          }
          const rank = distance + 3 * Math.cos(angle - heading) - r - 2 * Math.abs(y - p.y);
          if (distance >= 4 && rank > score) {
            best = { position: new THREE.Vector3(x, y, z), angle };
            score = rank;
          }
        }
      }
      if (best && r >= 6) break;
    }
    if (!best) return;
    // Refine the heading with both front tyres, so a long straight bridge
    // doesn't start with the car pointing a few degrees towards the kerb.
    const { x, y, z } = best.position;
    const coarse = best.angle;
    let run = 0;
    for (let j = -12; j <= 12; j++) {
      const angle = coarse + j * Math.PI / 180;
      const dx = Math.sin(angle), dz = Math.cos(angle);
      let h = y;
      for (let d = 1; d <= 60; d++) {
        const px = x + dx * d, pz = z + dz * d;
        h = height(px, pz, h);
        if (h === undefined || height(px + dz * .8, pz - dx * .8, h) === undefined ||
            height(px - dz * .8, pz + dx * .8, h) === undefined) break;
        if (d - Math.abs(j) * .05 > run) {
          run = d - Math.abs(j) * .05;
          best.angle = angle;
        }
      }
    }
    return best;
  }

  const car = new THREE.Group();
  const body = new THREE.MeshStandardMaterial({ color: 0x0758bb, metalness: .36, roughness: .32 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x050e17, roughness: .22 });
  const rubber = new THREE.MeshStandardMaterial({ color: 0x171c21 });
  const tail = new THREE.MeshBasicMaterial({ color: 0xc72825 });
  const white = new THREE.MeshBasicMaterial({ color: 0xfff1cd });
  function part(geometry, material, x, y, z) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    car.add(mesh);
    return mesh;
  }
  function box(material, w, h, l, x, y, z) {
    return part(new THREE.BoxGeometry(w, h, l), material, x, y, z);
  }
  // Join bevelled horizontal sections to give the body sloping shoulders and glass.
  function shell(material, sections) {
    const vertices = [], faces = [];
    for (const [y, w, rear, front, bevel] of sections) {
      const n = vertices.length / 3;
      for (const [x, z] of [[-w+bevel,rear], [w-bevel,rear], [w,rear+bevel], [w,front-bevel],
                            [w-bevel,front], [-w+bevel,front], [-w,front-bevel], [-w,rear+bevel]]) {
        vertices.push(x, y, z);
      }
      if (n) for (let i = 0; i < 8; i++) {
        const a = n+i, b = n+(i+1)%8;
        faces.push(a-8, a, b, a-8, b, b-8);
      }
    }
    const top = vertices.length / 3 - 8;
    for (let i = 1; i < 7; i++) faces.push(top, top+i+1, top+i);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setIndex(faces);
    const panels = geometry.toNonIndexed();
    panels.computeVertexNormals();
    part(panels, material, 0, 0, 0);
  }
  shell(body, [[.24,.79,-1.91,1.9,.19], [.49,.88,-2,2,.16], [.84,.86,-1.95,1.92,.16], [.96,.8,-1.77,1.46,.2]]);
  shell(glass, [[.96,.79,-1.69,1.24,.16], [1.43,.67,-1.17,.52,.14]]);
  shell(body, [[1.43,.69,-1.25,.54,.14], [1.49,.62,-1.08,.43,.17]]);
  box(rubber, 1.48, .13, .09, 0, .34, -1.97);
  box(rubber, 1.44, .17, .095, 0, .75, -1.94);
  box(tail, .48, .035, .05, 0, 1.425, -1.25);
  box(new THREE.MeshBasicMaterial({ color: 0xf7bd31 }), .49, .12, .045, 0, .53, -2);
  const rim = new THREE.MeshStandardMaterial({ color: 0x879098, metalness: .6 });
  for (const side of [-1, 1]) {
    box(tail, .43, .08, .05, .52 * side, .77, -1.98);
    box(tail, .085, .13, .05, .7 * side, .73, -1.98);
    box(white, .39, .12, .07, .56 * side, .76, 1.95);
    box(rubber, .045, .49, .1, .73 * side, 1.19, -.32).rotation.z = side * .24;
    box(body, .21, .11, .15, .87 * side, 1.03, .73);
    for (const axle of [-1.24, 1.24]) {
      part(new THREE.CylinderGeometry(.33, .33, .22, 20), rubber, .8 * side, .33, axle).rotation.z = Math.PI / 2;
      part(new THREE.CylinderGeometry(.205, .205, .025, 16), rim, .91 * side, .33, axle).rotation.z = Math.PI / 2;
    }
  }

  const keys = new Set();
  const pos = car.position;
  const eye = new THREE.Vector3(), aim = new THREE.Vector3();
  let active = false, start, frame, last, yaw, speed, steer, blocked;
  function follow(dt) {
    const x = Math.sin(yaw), z = Math.cos(yaw);
    const front = height(pos.x + x * 1.24, pos.z + z * 1.24, pos.y) ?? pos.y;
    const back = height(pos.x - x * 1.24, pos.z - z * 1.24, pos.y) ?? pos.y;
    car.rotation.set(-Math.atan2(front - back, 2.48), yaw, 0, 'YXZ');
    controls.target.copy(pos);
    eye.set(pos.x - x * 8.7, pos.y + 3.8, pos.z - z * 8.7);
    camera.position.lerp(eye, 1 - Math.exp(-10 * dt));
    camera.lookAt(aim.set(pos.x + x * 3, pos.y + .95, pos.z + z * 3));
    hud.textContent = Math.round(Math.abs(speed) * 2.237) + ' mph' + (speed < 0 ? ' · Reverse' : '') +
      (blocked ? ' · Road edge' : '') + ' · WASD / arrows · Space brake · R reset · Esc exit';
    redraw();
  }
  function reset() {
    pos.copy(start.position);
    yaw = start.angle;
    speed = steer = 0;
    blocked = false;
    prepare(pos);
    follow(1);
  }
  function tick(now) {
    const dt = Math.min(.05, (now - last) / 1000);
    last = now;
    if (!speed && !keys.size && centre.x !== Infinity && camera.position.distanceToSquared(eye) < .00001) {
      steer = 0;
      frame = requestAnimationFrame(tick);
      return;
    }
    const throttle = Number(keys.has('KeyW') || keys.has('ArrowUp')) - Number(keys.has('KeyS') || keys.has('ArrowDown'));
    const turn = Number(keys.has('KeyA') || keys.has('ArrowLeft')) - Number(keys.has('KeyD') || keys.has('ArrowRight'));
    const braking = keys.has('Space') || speed * throttle < 0;
    tail.color.setHex(braking ? 0xff5141 : 0xc72825);
    steer += (turn - steer) * (1 - Math.exp(-9 * dt));
    if (braking || !throttle) speed = Math.sign(speed) * Math.max(0, Math.abs(speed) - (braking ? 12 : 2.7) * dt);
    else speed = THREE.MathUtils.clamp(speed + throttle * 6 * dt, -7, 25);
    prepare(pos);
    const ground = height(pos.x, pos.z, pos.y, 2);
    if (ground !== undefined) pos.y = ground;
    // Substeps keep tyres from skipping narrow kerbs even at low frame rates.
    const steps = Math.ceil(Math.abs(speed) * dt / .32);
    for (let i = 0; i < steps; i++) {
      const d = speed * dt / steps;
      const angle = yaw + d * steer * .23 / (1 + Math.abs(speed) * .09);
      const dx = Math.sin(angle), dz = Math.cos(angle);
      const x = pos.x + d * dx, z = pos.z + d * dz;
      const y = height(x, z, pos.y);
      const nose = Math.sign(d) * 1.24;
      blocked = y === undefined || [-.68, .68].some(side =>
        height(x + dx * nose + dz * side, z + dz * nose - dx * side, y) === undefined);
      if (blocked) {
        speed = 0;
        break;
      }
      yaw = angle;
      pos.set(x, y, z);
    }
    follow(dt);
    frame = requestAnimationFrame(tick);
  }
  function stop() {
    if (!active) return;
    cancelAnimationFrame(frame);
    keys.clear();
    active = false;
    scene.remove(car);
    controls.enabled = true;
    camera.position.copy(pos).add(eye.set(-24, 32, 34));
    controls.update();
    button.textContent = 'Drive';
    button.setAttribute('aria-pressed', 'false');
    hud.hidden = true;
    redraw();
  }
  button.onclick = () => {
    if (active) return stop();
    start = findStart();
    hud.hidden = false;
    if (!start) {
      hud.textContent = 'No road nearby. Focus on a loaded road and try again.';
      setTimeout(() => { if (!active) hud.hidden = true; }, 4000);
      return;
    }
    active = true;
    button.blur();
    button.textContent = 'Exit drive';
    button.setAttribute('aria-pressed', 'true');
    controls.enabled = false;
    scene.add(car);
    reset();
    last = performance.now();
    frame = requestAnimationFrame(tick);
  };
  const commands = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Space', 'KeyR', 'Escape']);
  addEventListener('keydown', e => {
    if (!active || !commands.has(e.code)) return;
    e.preventDefault();
    if (e.code === 'Escape') stop();
    else if (e.code === 'KeyR') reset();
    else keys.add(e.code);
  });
  addEventListener('keyup', e => keys.delete(e.code));
  addEventListener('blur', () => keys.clear());
  return { get active() { return active; }, stop, updateGround };
}
