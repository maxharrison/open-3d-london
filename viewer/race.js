// Time trial round a 1.9 km loop: east along Holborn Viaduct, Newgate Street and
// Cheapside, down New Change, west past St Paul's and down Ludgate Hill, north on
// Farringdon Street under the viaduct, then up Snow Hill to the start. Pass the
// checkpoints in order and cross the start line. The best lap and its ghost stay
// in this browser.
function setupRace({ scene, driving, button, panel }) {
  // Road centrelines from out/roads.gpkg in viewer metres, starting at the line.
  const route = [[791.9,775.9],[817.6,788.2],[837,801],[849.4,806.8],[990.8,861.7],[1024.2,877.1],[1050.9,886.8],[1080.8,895.5],
    [1130,913.5],[1131.8,919.1],[1144.6,926.2],[1155,934.2],[1162.3,940.9],[1176.8,957.9],[1182.5,958.5],[1185.6,962.5],
    [1187.8,968.8],[1186.7,991.5],[1188,1001],[1189.7,1006.2],[1192.7,1012.7],[1211.7,1039.1],[1217.9,1050.9],[1224.5,1071.2],
    [1227,1083.5],[1227.7,1097.8],[1226.2,1121.1],[1224.1,1142.4],[1220.9,1158.8],[1176.1,1146.3],[1096.6,1120.5],
    [1082.4,1119.1],[1048.5,1119.8],[1031,1118.6],[1013.7,1115.4],[995.4,1109.2],[982.3,1102.4],[973.5,1096.4],[957,1081],
    [947.7,1073.6],[936.3,1068.4],[891.1,1066.2],[866.5,1062.9],[812.1,1051.6],[762.9,1039.3],[755.8,1039.5],[744.9,1036.8],
    [740.2,1033.6],[725.3,1032.3],[667,1031.3],[663,978],[656.2,935.2],[646.4,880.7],[643.5,871.1],[631,804.8],[610.7,679.4],
    [605.7,652.9],[601.8,646.1],[599.8,634.8],[602.7,638.9],[607.8,641.8],[625.8,639.3],[636.1,641.7],[697.5,672.4],
    [703.7,674.1],[708.6,679.9],[732.1,690.4],[740.9,695.6],[755.7,710.9],[765.1,728.9],[767.2,736.2],[767.4,743.7],
    [760,760.3]];
  const lengths = [0];
  for (let i = 1; i <= route.length; i++) {
    const [ax, az] = route[i - 1], [bx, bz] = route[i % route.length];
    lengths.push(lengths[i - 1] + Math.hypot(bx - ax, bz - az));
  }
  const total = lengths.at(-1);
  function along(d) {
    d = (d % total + total) % total;
    let i = 0;
    while (lengths[i + 1] < d) i++;
    const [ax, az] = route[i], [bx, bz] = route[(i + 1) % route.length];
    const t = (d - lengths[i]) / (lengths[i + 1] - lengths[i]);
    return { x: ax + (bx - ax) * t, z: az + (bz - az) * t };
  }
  function pose(d) {
    const a = along(d), b = along(d - 8), c = along(d + 8);
    return { x: a.x, z: a.z, angle: Math.atan2(c.x - b.x, c.z - b.z) };
  }

  // Gate 0 is the start and finish line. Show the next gate brightly.
  function banner(text, finish) {
    const canvas = document.createElement('canvas');
    canvas.width = 1024;
    canvas.height = 80;
    const context = canvas.getContext('2d');
    context.fillStyle = '#10181e';
    context.fillRect(0, 0, 1024, 80);
    if (finish) for (let x = 0; x < 1024; x += 40) for (let y = 0; y < 80; y += 40) {
      context.fillStyle = (x + y) % 80 ? '#f4f3ea' : '#10181e';
      context.fillRect(x, y, 40, 40);
    }
    context.font = '800 52px system-ui';
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.lineWidth = 10;
    context.strokeStyle = '#10181e';
    context.fillStyle = '#fff';
    context.strokeText(text, 512, 42);
    context.fillText(text, 512, 42);
    const texture = new THREE.CanvasTexture(canvas);
    texture.encoding = THREE.sRGBEncoding;
    return texture;
  }
  const count = 10;
  const gates = Array.from({ length: count }, (_, i) => {
    const gate = { ...pose(i * total / count), y: undefined, mesh: new THREE.Group() };
    gate.posts = new THREE.MeshBasicMaterial();
    gate.sign = new THREE.MeshBasicMaterial({ map: banner(i ? 'CHECKPOINT ' + i : 'START · FINISH', !i) });
    for (const side of [-1, 1]) {
      const post = new THREE.Mesh(new THREE.BoxGeometry(.4, 5.4, .4), gate.posts);
      post.position.set(7.4 * side, 2.7, 0);
      gate.mesh.add(post);
    }
    const sign = new THREE.Mesh(new THREE.BoxGeometry(15.2, 1.2, .2), gate.sign);
    sign.position.y = 5.2;
    gate.mesh.add(sign);
    gate.mesh.position.set(gate.x, 0, gate.z);
    gate.mesh.rotation.y = gate.angle;
    gate.mesh.visible = false;
    return gate;
  });
  const track = new THREE.Group();
  for (const gate of gates) track.add(gate.mesh);

  // Ghostly chevrons float over the road every 30 m for the next 180 m. They
  // hover below the chase camera, tilt towards it and fade with distance.
  const spacing = 30, shown = 6;
  const arrows = Array.from({ length: Math.floor(total / spacing) }, (_, i) => ({ ...pose(i * spacing), y: undefined }));
  const chevron = new THREE.Shape([[0, 1.3], [1.6, -.4], [1.6, -1.2], [0, .45], [-1.6, -1.2], [-1.6, -.4]]
    .map(([x, y]) => new THREE.Vector2(x, y)));
  const guide = new THREE.InstancedMesh(new THREE.ShapeGeometry(chevron).rotateX(Math.PI / 2 - .3),
    new THREE.MeshBasicMaterial({ color: 0x7febff, transparent: true, opacity: .6, side: THREE.DoubleSide, toneMapped: false,
      depthWrite: false }), shown);
  guide.frustumCulled = false;
  track.add(guide);
  const slot = new THREE.Object3D(), shade = new THREE.Color();
  let nearest = 0;
  function guideTick(position) {
    // Follow the nearest arrow from frame to frame, and search them all after a jump.
    const distance = i => Math.hypot(arrows[i].x - position.x, arrows[i].z - position.z);
    let best = Infinity;
    for (let k = nearest - 3; k <= nearest + 6; k++) {
      const i = (k + arrows.length) % arrows.length;
      if (distance(i) < best) [best, nearest] = [distance(i), i];
    }
    if (best > 30) for (let i = 0; i < arrows.length; i++) if (distance(i) < best) [best, nearest] = [distance(i), i];
    for (let j = 0; j < shown; j++) {
      const k = (nearest + 1 + j) % arrows.length, arrow = arrows[k];
      if (distance(k) < 70) arrow.y = driving.ground(arrow.x, arrow.z, position.y, 4) ?? arrow.y;
      else arrow.y ??= driving.far(arrow.x, arrow.z, position.y, 20);
      slot.position.set(arrow.x, (arrow.y ?? 0) + 1.4 + .12 * Math.sin(clock * 3 - j * .6), arrow.z);
      slot.rotation.y = arrow.angle;
      slot.scale.setScalar(arrow.y === undefined ? 0 : 1);
      slot.updateMatrix();
      guide.setMatrixAt(j, slot.matrix);
      guide.setColorAt(j, shade.setScalar(1 - .5 * j / shown));
    }
    guide.instanceMatrix.needsUpdate = guide.instanceColor.needsUpdate = true;
  }

  // Formula One style track limits: red and white kerbs along each road edge,
  // wider on corners, with a white line inside them, closed across side
  // streets. The edges come from the road surface as its tiles load, so the
  // track draws in ahead of the car.
  const stride = 2, length = 40, reach = 9, red = new THREE.Color(0xd42020).convertSRGBToLinear();
  const samples = Array.from({ length: Math.floor(total / stride) }, (_, i) => {
    const a = pose(i * stride - 6), b = pose(i * stride + 6);
    return { ...pose(i * stride), turn: Math.abs(Math.atan2(Math.sin(b.angle - a.angle), Math.cos(b.angle - a.angle))) };
  });
  samples.forEach((sample, i) => {
    sample.corner = [-3, -2, -1, 0, 1, 2, 3].some(k => samples[(i + k + samples.length) % samples.length].turn > .25);
  });
  const sample = i => samples[(i % samples.length + samples.length) % samples.length];
  const chunks = Array.from({ length: Math.ceil(samples.length / length) }, () => false);
  const kerbs = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .55, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  function measure(position) {
    let budget = 12;
    for (const s of samples) {
      if (s.sides || Math.hypot(s.x - position.x, s.z - position.z) > 250) continue;
      if (!budget--) break;
      s.y ??= driving.far(s.x, s.z, position.y, 20);
      if (s.y === undefined) continue;
      const dx = Math.cos(s.angle), dz = -Math.sin(s.angle);
      const sides = [-1, 1].map(side => driving.edge(s.x, s.z, s.y, side * dx, side * dz, reach));
      if (sides.every(Boolean)) s.sides = sides;
    }
    chunks.forEach((built, c) => {
      if (built) return;
      for (let i = c * length - 15; i <= (c + 1) * length + 15; i++) if (!sample(i).sides) return;
      chunks[c] = true;
      build(c);
    });
  }
  // Fill open or doubtful edges from the nearest good neighbour, then take the
  // median of nine to drop bus stops and parking bays.
  function width(i, side) {
    const good = k => { const e = sample(k).sides[side]; return e.distance > 1.5 && e.distance < reach ? e : undefined; };
    const filled = k => { for (let j = 0; j <= 15; j++) { const e = good(k + j) ?? good(k - j); if (e) return e; } };
    const near = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map(k => filled(i + k)).filter(Boolean).sort((a, b) => a.distance - b.distance);
    return near[near.length >> 1];
  }
  function build(c) {
    const positions = [], colours = [];
    const point = (i, side, inset, lift) => {
      const s = sample(i), e = width(i, side), w = e.distance, sign = side ? 1 : -1;
      const y = e.y + (s.y - e.y) * inset / w + lift;
      return [s.x + sign * Math.cos(s.angle) * (w - inset), y, s.z - sign * Math.sin(s.angle) * (w - inset)];
    };
    const quad = (i, side, from, to, lift, colour) => {
      const a = point(i, side, from, lift), b = point(i, side, to, lift), c = point(i + 1, side, to, lift), d = point(i + 1, side, from, lift);
      positions.push(...a, ...b, ...c, ...a, ...c, ...d);
      for (let k = 0; k < 6; k++) colours.push(colour.r, colour.g, colour.b);
    };
    const white = new THREE.Color(0xf2f2f2);
    for (let i = c * length; i < Math.min((c + 1) * length, samples.length); i++) for (const side of [0, 1]) {
      if (!width(i, side) || !width(i + 1, side)) continue;
      const kerb = sample(i).corner ? .9 : .5;
      quad(i, side, .05, kerb, .05, i % 2 ? white : red);
      quad(i, side, kerb, kerb + .25, .03, white);
    }
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
    geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
    geometry.computeVertexNormals();
    const mesh = new THREE.Mesh(geometry, kerbs);
    mesh.receiveShadow = true;
    track.add(mesh);
  }

  const ghost = driving.ghost();
  // Start behind the line with the gate in view. The timer starts at the line.
  const start = pose(total - 12);
  const startPose = { position: new THREE.Vector3(start.x, 0, start.z), angle: start.angle };

  const key = 'city-time-trial-2';
  let best;
  try { best = JSON.parse(localStorage.getItem(key)); } catch {}
  const step = .1;
  let state = 'off', clock = 0, time = 0, next = 1, splits = [], recording = [], flashUntil = 0;
  const previous = new THREE.Vector2();
  const [timeText, info, flash] = panel.children;
  const format = t => Math.floor(t / 60) + ':' + (t % 60).toFixed(3).padStart(6, '0');
  const signed = t => (t < 0 ? '−' : '+') + Math.abs(t).toFixed(3);
  function show(text, seconds, tone = '') {
    flash.textContent = text;
    flash.className = tone;
    flashUntil = clock + seconds;
  }
  function paint() {
    gates.forEach((gate, i) => {
      const target = i === next % count;
      gate.posts.color.setHex(target ? (i ? 0x2fd9ff : 0xffffff) : 0x3d5662);
      gate.sign.color.setHex(target ? 0xffffff : 0x6f7f86);
    });
    info.textContent = 'Checkpoint ' + Math.min(next - 1, count - 1) + '/' + (count - 1) +
      (best ? ' · Best ' + format(best.time) : '');
  }
  function restart() {
    driving.place(startPose);
    previous.set(startPose.position.x, startPose.position.z);
    driving.frozen = true;
    state = 'countdown';
    clock = time = 0;
    next = 1;
    splits = [];
    recording = [];
    flash.textContent = '';
    ghost.visible = !!best;
    paint();
  }
  // Go back to the last gate passed, facing along the route. The clock keeps running.
  function respawn() {
    if (state !== 'racing' || next === 1) return restart();
    const gate = gates[next - 1];
    const y = gate.y ?? startPose.position.y;
    driving.place({ position: new THREE.Vector3(gate.x, y, gate.z), angle: gate.angle });
    previous.set(gate.x, gate.z);
  }
  function crossed(gate, position) {
    const dx = Math.sin(gate.angle), dz = Math.cos(gate.angle);
    const before = (previous.x - gate.x) * dx + (previous.y - gate.z) * dz;
    const after = (position.x - gate.x) * dx + (position.z - gate.z) * dz;
    const lateral = (position.x - gate.x) * dz - (position.z - gate.z) * dx;
    return before < 0 && after >= 0 && Math.abs(lateral) < 12 && !(Math.abs(position.y - gate.y) > 5);
  }
  function pass(position) {
    splits.push(time);
    const reference = best?.splits[splits.length - 1];
    driving.rumble(.2, .6, 120);
    if (next < count) {
      if (reference !== undefined) show(signed(time - reference), 2, time < reference ? 'ahead' : 'behind');
      next++;
      paint();
      return;
    }
    recording.push(+position.x.toFixed(2), +position.y.toFixed(2), +position.z.toFixed(2), +driving.heading.toFixed(3));
    if (!best || time < best.time) {
      show((best ? 'New best ' + signed(time - best.time) : 'Lap ') + ' ' + format(time), 4, 'ahead');
      best = { time, splits, ghost: recording };
      try { localStorage.setItem(key, JSON.stringify(best)); } catch {}
    } else show(format(time) + '  ' + signed(time - best.time), 4, 'behind');
    state = 'finished';
    clock = 0;
    flashUntil = 4;
    ghost.visible = false;
    paint();
  }
  // Place the ghost at the same race time on the best lap.
  function play(t) {
    const frames = best.ghost, i = Math.floor(t / step), f = t / step - i;
    if (4 * i + 7 >= frames.length) {
      ghost.visible = false;
      return;
    }
    const at = k => frames[4 * i + k] + (frames[4 * i + 4 + k] - frames[4 * i + k]) * f;
    const a = frames[4 * i + 3], b = frames[4 * i + 7];
    ghost.position.set(at(0), at(1), at(2));
    ghost.rotation.set(0, a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * f, 0);
  }
  function tick(dt, { position, yaw }) {
    clock += dt;
    // Gates near the car take their height from the road under it, so viaducts
    // are right. Further gates take a first height from any loaded tile.
    for (const gate of gates) {
      const distance = Math.hypot(gate.x - position.x, gate.z - position.z);
      if (distance > 800 || (distance > 70 && gate.y !== undefined)) continue;
      const y = distance > 70 ? driving.far(gate.x, gate.z, position.y, 20) : driving.ground(gate.x, gate.z, position.y, 4);
      if (y === undefined) continue;
      gate.y = y;
      gate.mesh.position.y = y;
      gate.mesh.visible = true;
    }
    if (state === 'countdown') {
      const n = 3 - Math.floor(clock / .6);
      flash.textContent = n > 0 ? n : '';
      flash.className = '';
      if (clock >= 1.8) {
        state = 'ready';
        driving.frozen = false;
        show('Go!', .8, 'ahead');
      }
    } else if (state === 'ready') {
      if (crossed(gates[0], position)) state = 'racing';
    }
    if (state === 'racing') {
      time += dt;
      if (recording.length / 4 * step <= time) {
        recording.push(+position.x.toFixed(2), +position.y.toFixed(2), +position.z.toFixed(2), +yaw.toFixed(3));
      }
      if (crossed(gates[next % count], position)) pass(position);
    } else if (state === 'finished' && clock > 4) restart();
    measure(position);
    if (best && state !== 'finished') play(time);
    guideTick(position);
    if (clock > flashUntil && state !== 'countdown') flash.textContent = '';
    timeText.textContent = format(time);
    previous.set(position.x, position.z);
  }
  function end() {
    state = 'off';
    driving.frozen = false;
    scene.remove(track, ghost);
    panel.hidden = true;
    button.textContent = 'Time trial';
  }
  const hooks = {
    begin() {
      scene.add(track, ghost);
      panel.hidden = false;
      button.textContent = 'Restart lap';
      restart();
    },
    tick, restart, respawn, stop: end
  };
  function begin() {
    button.blur();
    if (state !== 'off') return restart();
    driving.teleport(startPose.position.x, startPose.position.z, startPose);
    driving.hooks = hooks;
  }
  button.onclick = begin;
  // Options on a controller starts the time trial from the map.
  let options = false;
  setInterval(() => {
    const down = !!driving.gamepad()?.buttons[9]?.pressed;
    if (down && !options && !driving.active) begin();
    options = down;
  }, 100);
  return {
    route,
    get active() { return state !== 'off'; },
    get next() { return state === 'off' ? undefined : gates[next % count]; }
  };
}
