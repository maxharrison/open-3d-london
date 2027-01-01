import * as THREE from 'three';
import { detail } from './detail.js';
import { modelMaterial } from './models.js';
import { lay, place } from './rails.js';
import { read } from './read.js';
import { stocks } from './stocks.js';
import { BOGIE, DOOR, LEAF, SIDE, bodyGlass, bodyShape, leafGlass, leafShape, portalShape, roomShape } from './surface-shape.js';
import { legOf, trainAt } from './timetable.js';
import { glassMaterial } from './train-shape.js';

// The trains in the open. They run at all times, each by the clock alone. tiles/surface.js has the stretches of track once, and the
// services that run over them. generator/PIECES.md describes it. Whoever rides in one is in trains.js.
// Near the camera a train has an inside and doors that move, a little farther on only its outside, and then a plain shape.
const OPEN = 90, FINE = 220, FAR = 6000, MOST = 240, CHUNK = 60, IN = -.5;

export function setupSurface({ scene, prepare, west, north, redraw, trains }) {
  const outside = modelMaterial(3), inside = modelMaterial(2), pane = glassMaterial(), matrix = new THREE.Matrix4(), turned = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  const euler = new THREE.Euler(0, 0, 0, 'YXZ'), spot = new THREE.Vector3(), ball = new THREE.Sphere(new THREE.Vector3(), 9), leaf = new THREE.Matrix4(), seen = new THREE.Matrix4();
  const mesh = (shape, look, count = MOST) => {
    const made = new THREE.InstancedMesh(shape, look, count);
    if (look === outside) shape.setAttribute('dark', new THREE.InstancedBufferAttribute(new Float32Array(count), 1));
    return Object.assign(made, { frustumCulled: false, count: 1, raycast() {} });
  };
  const parts = {
    open: mesh(bodyShape(false, true), outside, 48), fine: mesh(bodyShape(false), outside), plain: mesh(bodyShape(true), outside),
    room: mesh(roomShape(), inside, 48), glass: mesh(bodyGlass(), pane, 48), leaf: mesh(leafShape(), outside, 48 * 8), leafGlass: mesh(leafGlass(), pane, 48 * 8)
  };
  // What is inside or hangs on a body moves with it.
  parts.room.instanceMatrix = parts.glass.instanceMatrix = parts.open.instanceMatrix;
  parts.leafGlass.instanceMatrix = parts.leaf.instanceMatrix;
  Object.assign(parts.open, { castShadow: true, receiveShadow: true });
  Object.assign(parts.fine, { castShadow: true, receiveShadow: true });
  parts.plain.receiveShadow = true;
  let rows = [], soon;

  const measure = points => points.reduce((along, point, i) => (along.push(i ? along.at(-1) + point.distanceTo(points[i-1]) : 0), along), []);
  // The box round a track on the plan, a little wider. Most questions come from elsewhere.
  const areaOf = points => points.reduce(([a, b, c, d], { x, z }) => [Math.min(a, x - 12), Math.min(b, z - 12), Math.max(c, x + 12), Math.max(d, z + 12)], [Infinity, Infinity, -Infinity, -Infinity]);
  Promise.all([read('tiles/surface.js', 'surface'), ...Object.values(parts).map(prepare)]).then(([[kinds, names, stretches, walls, services]]) => {
    const pieces = stretches.map(steps => {
      const points = [];
      for (let i = 0; i < steps.length; i++) steps[i] += i > 2 ? steps[i-3] : 0;
      for (let i = 0; i < steps.length; i += 3) points.push(new THREE.Vector3(steps[i] / 100 - west, steps[i+1] / 100, steps[i+2] / 100 - north));
      return points;
    });
    const tunnels = pieces.map(points => ({ points, along: measure(points), area: areaOf(points), chunks: [] }));
    const mouths = [];
    for (const [k, from, to, left, right, box] of walls) {
      const count = Math.ceil((to - from) / CHUNK), at = i => Math.min(tunnels[k].along.at(-1), from + (to - from) * i / count);
      for (let i = 0; i < count; i++) tunnels[k].chunks.push({ from: at(i), to: at(i + 1), ends: [from, to], walls: [left, right], box });
    }
    for (const row of tunnels) row.length = row.along.at(-1);
    for (const [k, from, to, left, right, , ...opens] of walls) opens.forEach((open, last) => {
      if (!open) return;
      // The ground is level with the track for a few metres more.
      const way = last ? -1 : 1, { middle, yaw } = lay(tunnels[k], (last ? to : from) + way * IN, 1);
      mouths.push({ middle, yaw: yaw + (last ? 0 : Math.PI), sides: last ? [left, right] : [right, left] });
    });
    if (mouths.length) {
      const portals = new THREE.Mesh(portalShape(mouths), modelMaterial());
      prepare(portals).then(() => scene.add(portals));
    }
    // A page does not know the trains of a newer map.
    for (const [line, kind, every, ways] of services) if (stocks[kinds[kind][0]]) {
      const [name, long, fast] = kinds[kind], stock = stocks[name], dark = [];
      const own = ways.map(([to, start, begin, finish, wait, refs, flat]) => {
        const points = [], stops = [];
        let total = 0;
        for (const ref of refs) {
          const next = pieces[Math.abs(ref) - 1], tunnel = tunnels[Math.abs(ref) - 1];
          for (const { from, to } of tunnel.chunks) dark.push(ref > 0 ? [total + from, total + to] : [total + tunnel.length - to, total + tunnel.length - from]);
          points.push(...(ref > 0 ? next : next.toReversed()).slice(points.length ? 1 : 0));
          total += tunnel.length;
        }
        for (let i = 0; i < flat.length; i += 4) stops.push({ name: names[flat[i]], at: flat[i+1], doors: flat[i+2], stand: flat[i+3] });
        const along = measure(points), leg = { stops, begin, finish, wait, fast };
        return { ...leg, line: names[line], to: names[to], points, along, length: along.at(-1), area: areaOf(points), stock, every, start, half: long / 2, cars: stock.cars, dark: dark.splice(0), course: legOf(leg) };
      });
      // A train that has come to the end goes back as the first one of the other way.
      // The times in the file are rounded, so let its first way last until the second one begins.
      if (own.length === 2) own.forEach((leg, k) => {
        leg.next = own[1-k];
        const left = ((leg.next.start - leg.start - leg.course.total) % every + every) % every;
        leg.course.total += left > every / 2 ? left - every : left;
      });
      rows.push(...own);
    }
    for (const part of Object.values(parts)) part.count = 0;
    scene.add(...Object.values(parts));
    trains.add(rows, tunnels.filter(({ chunks }) => chunks.length));
  }).catch(console.error);

  document.addEventListener('visibilitychange', () => { if (!document.hidden) redraw(); });
  return {
    // Put the trains in view where they are by now. They go on while all else rests, so ask for the next picture.
    update(camera, frustum) {
      const eye = camera.position, calm = seen.equals(camera.matrixWorld);
      seen.copy(camera.matrixWorld);
      const time = trains.clock(), counts = { open: 0, fine: 0, plain: 0, leaf: 0 };
      let wait = Infinity;
      for (const row of rows) for (let number = Math.ceil((time - row.start - row.course.total) / row.every); row.start + number * row.every <= time; number++) {
        const at = trainAt(row.course, time - row.start - number * row.every);
        if (!at || place(row, at.s, spot).distanceTo(eye) > Math.min(FAR, 3 * detail.far) + row.half) continue;
        for (let i = 0; i < row.cars; i++) {
          // A body turns about its joint.
          const way = i % 2 ? -1 : 1, joint = row.stock.joint(at.s, i), { middle, yaw, tilt } = lay(row, joint + way * BOGIE / 2, BOGIE / 2);
          ball.center.copy(middle).y += 2;
          const away = middle.distanceTo(eye);
          if (!frustum.intersectsSphere(ball)) continue;
          const kind = away < OPEN ? 'open' : away < FINE ? 'fine' : 'plain', part = parts[kind], n = counts[kind];
          if (n === part.instanceMatrix.count) continue;
          counts[kind]++;
          turned.setFromEuler(euler.set(-way * tilt, yaw + (way < 0 ? Math.PI : 0), 0));
          part.setMatrixAt(n, matrix.compose(place(row, joint, spot), turned, one));
          const dark = Number(row.dark.some(([from, to]) => joint + way * 7 > from && joint + way * 7 < to));
          part.geometry.attributes.dark.array[n] = dark;
          if (kind === 'open') for (const x of [-1, 1]) {
            // The doors on the left of the train are on the right of a body that looks back.
            const stop = row.stops[at.stop], moves = stop && stop.doors !== x * way, slide = moves ? at.doors * LEAF : 0;
            for (const { z } of row.stock.doors(row, 0)) for (const half of [-1, 1]) {
              parts.leaf.geometry.attributes.dark.array[counts.leaf] = dark;
              parts.leaf.setMatrixAt(counts.leaf++, leaf.makeTranslation(x * (SIDE + .03), 0, z + 7 + half * (DOOR / 2 + slide)).premultiply(matrix));
            }
          }
          // From farther away it takes a train longer to cross a pixel. One that stands needs few new pictures.
          wait = Math.min(wait, at.speed ? away / 20 : at.doors > 0 && at.doors < 1 && away < OPEN ? 0 : 250);
        }
      }
      counts.room = counts.glass = counts.open;
      counts.leafGlass = counts.leaf;
      for (const [name, part] of Object.entries(parts)) {
        part.count = counts[name];
        part.visible = part.count > 0;
        part.instanceMatrix.needsUpdate = true;
        if (part.geometry.attributes.dark) part.geometry.attributes.dark.needsUpdate = true;
      }
      if (document.hidden) return;
      // On Low, and so on phones, a train alone gets 15 pictures a second at most.
      if (detail.simple && calm) wait = Math.max(wait, 66);
      if (wait < 20) redraw();
      else if (wait < Infinity) soon ??= setTimeout(() => {
        soon = undefined;
        redraw();
      }, wait);
    },
    // For the tests.
    get rows() { return rows; },
    trainAt
  };
}
