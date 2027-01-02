import * as THREE from 'three';
import { detail } from './detail.js';
import { armShape } from './emu.js';
import { modelMaterial } from './models.js';
import { lay, place } from './rails.js';
import { read } from './read.js';
import { stocks } from './stocks.js';
import { portalShape } from './surface-shape.js';
import { legOf, trainAt } from './timetable.js';
import { glassMaterial } from './train-shape.js';
import { PART } from './trains.js';

// The trains in the open. They run at all times, each by the clock alone. tiles/surface.js has the stretches of track once, and the
// services that run over them. generator/PIECES.md describes it. Whoever rides in one is in trains.js.
// Near the camera a train has an inside and doors that move, a little farther on only its outside, and then a plain shape.
const OPEN = 90, FINE = 220, FAR = 6000, MOST = 240, CHUNK = 60, IN = -.5;
// How far one can look into a tunnel. Beyond that, a train that nobody can ride needs no tunnel and no picture.
const DEEP = 200;

export function setupSurface({ scene, prepare, west, north, area: map, redraw, trains }) {
  const outside = modelMaterial(3), inside = modelMaterial(2), pane = glassMaterial(), matrix = new THREE.Matrix4(), turned = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1);
  const euler = new THREE.Euler(0, 0, 0, 'YXZ'), spot = new THREE.Vector3(), ball = new THREE.Sphere(new THREE.Vector3(), 9), leaf = new THREE.Matrix4(), seen = new THREE.Matrix4();
  const mesh = (shape, look, count = MOST) => {
    const made = new THREE.InstancedMesh(shape, look, count);
    if (look === outside) shape.setAttribute('dark', new THREE.InstancedBufferAttribute(new Float32Array(count), 1));
    return Object.assign(made, { frustumCulled: false, count: 1, raycast() {} });
  };
  // The shapes of a stock, in a list for each part. open, room and glass share their places, and so do the two halves of a leaf.
  const arms = mesh(armShape(), modelMaterial()), looks = new Map(), every = [arms];
  function shapesOf(stock) {
    const { parts, leaf, leafGlass } = stock.look(), look = { parts: {}, leaf: mesh(leaf, outside, 48 * 12), leafGlass: mesh(leafGlass, pane, 48 * 12) };
    look.leafGlass.instanceMatrix = look.leaf.instanceMatrix;
    for (const [name, { open, fine, plain, room, glass }] of Object.entries(parts)) {
      const part = look.parts[name] = { open: mesh(open, outside, 48), fine: mesh(fine, outside), plain: mesh(plain, outside), room: mesh(room, inside, 48), glass: mesh(glass, pane, 48) };
      // What is inside or hangs on a body moves with it.
      part.room.instanceMatrix = part.glass.instanceMatrix = part.open.instanceMatrix;
      Object.assign(part.open, { castShadow: true, receiveShadow: true });
      Object.assign(part.fine, { castShadow: true, receiveShadow: true });
      part.plain.receiveShadow = true;
      every.push(...Object.values(part));
    }
    every.push(look.leaf, look.leafGlass);
    return look;
  }
  let rows = [], soon;

  // Beyond the edge of the map there is nothing to stand on.
  const off = ({ x, z }) => x < map.west || x > map.east || z < map.north || z > map.south;
  const measure = points => points.reduce((along, point, i) => (along.push(i ? along.at(-1) + point.distanceTo(points[i-1]) : 0), along), []);
  // The box round a track on the plan, a little wider. Most questions come from elsewhere.
  const areaOf = points => points.reduce(([a, b, c, d], { x, z }) => [Math.min(a, x - 12), Math.min(b, z - 12), Math.max(c, x + 12), Math.max(d, z + 12)], [Infinity, Infinity, -Infinity, -Infinity]);
  const partsOf = points => Array.from({ length: Math.ceil((points.length - 1) / PART) }, (_, i) => areaOf(points.slice(i * PART, (i + 1) * PART + 1)));
  read('tiles/surface.js', 'surface').then(async ([kinds, names, stretches, walls, services]) => {
    // A page does not know the trains of a newer map.
    services = services.filter(([, kind]) => stocks[kinds[kind][0]]);
    for (const [, kind] of services) if (!looks.has(stocks[kinds[kind][0]])) looks.set(stocks[kinds[kind][0]], shapesOf(stocks[kinds[kind][0]]));
    await Promise.all(every.map(prepare));
    const pieces = stretches.map(steps => {
      const points = [];
      for (let i = 0; i < steps.length; i++) steps[i] += i > 2 ? steps[i-3] : 0;
      for (let i = 0; i < steps.length; i += 3) points.push(new THREE.Vector3(steps[i] / 100 - west, steps[i+1] / 100, steps[i+2] / 100 - north));
      return points;
    });
    const tunnels = pieces.map(points => ({ points, along: measure(points), area: areaOf(points), parts: partsOf(points), chunks: [] }));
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
      if (off(middle)) return;
      mouths.push({ middle, yaw: yaw + (last ? 0 : Math.PI), sides: last ? [left, right] : [right, left] });
    });
    if (mouths.length) {
      const portals = new THREE.Mesh(portalShape(mouths), modelMaterial());
      prepare(portals).then(() => scene.add(portals));
    }
    for (const row of tunnels) for (const chunk of row.chunks) {
      const middle = place(row, (chunk.from + chunk.to) / 2);
      chunk.deep = !mouths.some(({ middle: mouth }) => mouth.distanceTo(middle) < DEEP);
    }
    const ridden = new Set();
    for (const [line, kind, every, ways] of services) {
      const [name, long, fast] = kinds[kind], stock = stocks[name], dark = [];
      const own = ways.map(([to, start, begin, finish, wait, refs, flat]) => {
        const points = [], stops = [];
        let total = 0;
        for (const ref of refs) {
          const next = pieces[Math.abs(ref) - 1], tunnel = tunnels[Math.abs(ref) - 1];
          if (!stock.sealed) ridden.add(tunnel);
          for (const { from, to, deep } of tunnel.chunks) dark.push(ref > 0 ? [total + from, total + to, deep] : [total + tunnel.length - to, total + tunnel.length - from, deep]);
          points.push(...(ref > 0 ? next : next.toReversed()).slice(points.length ? 1 : 0));
          total += tunnel.length;
        }
        for (let i = 0; i < flat.length; i += 4) stops.push({ name: names[flat[i]], at: flat[i+1], doors: flat[i+2], stand: flat[i+3] });
        const along = measure(points), leg = { stops, begin, finish, wait, fast };
        return { ...leg, line: names[line], to: names[to], points, along, length: along.at(-1), area: areaOf(points), parts: partsOf(points), stock, every, start, half: long / 2, cars: stock.cars, dark: dark.splice(0), course: legOf(leg) };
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
    for (const part of every) part.count = 0;
    scene.add(...every);
    for (const row of tunnels) if (!ridden.has(row)) row.chunks = row.chunks.filter(({ deep }) => !deep);
    trains.add(rows, tunnels.filter(({ chunks }) => chunks.length));
  }).catch(console.error);

  document.addEventListener('visibilitychange', () => { if (!document.hidden) redraw(); });
  return {
    // Put the trains in view where they are by now. They go on while all else rests, so ask for the next picture.
    update(camera, frustum) {
      const eye = camera.position, calm = seen.equals(camera.matrixWorld);
      seen.copy(camera.matrixWorld);
      const time = trains.clock(), near = detail.simple ? .5 : 1;
      let wait = Infinity;
      for (const part of every) part.count = 0;
      for (const row of rows) for (let number = Math.ceil((time - row.start - row.course.total) / row.every); row.start + number * row.every <= time; number++) {
        const at = trainAt(row.course, time - row.start - number * row.every);
        if (!at) continue;
        ball.center.copy(place(row, at.s, spot));
        ball.radius = row.half + 5;
        if (spot.distanceTo(eye) > Math.min(FAR, 3 * detail.far) + row.half || !frustum.intersectsSphere(ball)) continue;
        const { stock } = row, look = looks.get(stock);
        ball.radius = stock.long / 2 + 2;
        for (let i = 0; i < row.cars; i++) {
          const { middle, origin, yaw, tilt, back, part: name, along } = stock.pose(row, at.s, i);
          ball.center.copy(middle).y += 2;
          const away = middle.distanceTo(eye);
          if (!frustum.intersectsSphere(ball) || off(middle)) continue;
          const tunnel = row.dark.find(([from, to]) => along > from && along < to), dark = Number(Boolean(tunnel));
          if (stock.sealed && tunnel?.[2]) continue;
          const kind = away < OPEN * near ? 'open' : away < FINE * near ? 'fine' : 'plain', part = look.parts[name][kind];
          if (part.count === part.instanceMatrix.count) continue;
          turned.setFromEuler(euler.set(back ? tilt : -tilt, yaw + (back ? Math.PI : 0), 0));
          matrix.compose(origin, turned, one);
          part.geometry.attributes.dark.array[part.count] = dark;
          part.setMatrixAt(part.count++, matrix);
          if (kind !== 'plain' && stock.arms?.(i)) arms.setMatrixAt(arms.count++, matrix);
          if (kind === 'open') for (const x of [-1, 1]) {
            // The doors on the left of the train are on the right of a body that looks back.
            const stop = row.stops[at.stop], moves = stop && stop.doors !== (back ? -x : x), slide = moves ? at.doors * (stock.gate - .01) : 0;
            for (const { z } of stock.doors(row, 0)) for (const half of [-1, 1]) {
              look.leaf.geometry.attributes.dark.array[look.leaf.count] = dark;
              look.leaf.setMatrixAt(look.leaf.count++, leaf.makeTranslation(x * (stock.skin + .025), 0, z + stock.shift + half * (stock.gate / 2 + slide)).premultiply(matrix));
            }
          }
          // From farther away it takes a train longer to cross a pixel. One that stands needs few new pictures.
          wait = Math.min(wait, at.speed ? away / 20 : at.doors > 0 && at.doors < 1 && away < OPEN ? 0 : 250);
        }
      }
      for (const { parts, leaf, leafGlass } of looks.values()) {
        for (const { open, room, glass } of Object.values(parts)) room.count = glass.count = open.count;
        leafGlass.count = leaf.count;
      }
      for (const part of every) {
        part.visible = part.count > 0;
        if (!part.visible) continue;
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
