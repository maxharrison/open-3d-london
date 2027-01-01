import * as THREE from 'three';
import { indexSolid, wallGrid } from './grid.js';

// Sample the visible ground triangles, including their smoothed heights, and the building walls.
// worker.js sorts them into squares. Ask only what lies near.
export function setupCollision(stream, models, copies, trains) {
  const made = new WeakMap();
  let parked, known = 0, grounded = true;
  // Each source has its walls or triangles, and where its own corner lies, which is a multiple of 4 m.
  let nearby = [], walls = [], posts = [], floors = [], ceilings = [], roofs = [], centre = new THREE.Vector3(Infinity, 0, Infinity);
  function once(thing, make) {
    if (!made.has(thing)) made.set(thing, make());
    return made.get(thing);
  }
  const lines = list => wallGrid(list.flat());
  // Make a parked car solid. Call it with nothing once the car moves again.
  function park(x, z, yaw, halfWidth, halfLength, low, high) {
    parked = undefined;
    if (x === undefined) return;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) =>
      [x + a * halfWidth * fz + b * halfLength * fx, z - a * halfWidth * fx + b * halfLength * fz]);
    parked = { x: 0, z: 0, ...lines(corners.map((corner, i) => [...corner, ...corners[(i + 1) % 4], low, high])) };
  }
  // List the walls within r metres of a point that reach between two heights.
  function wallsNear(x, z, r, low, high, sources = walls) {
    const found = [], seen = sources.map(() => new Set());
    for (let u = Math.floor((x - r) / 4); u <= Math.floor((x + r) / 4); u++) for (let v = Math.floor((z - r) / 4); v <= Math.floor((z + r) / 4); v++) {
      sources.forEach(({ x: east, z: south, walls: list, grid: { west, north, across, down, starts, items } }, n) => {
        const a = u - east / 4 - west, b = v - south / 4 - north;
        if (a < 0 || b < 0 || a >= across || b >= down) return;
        for (let i = starts[b * across + a]; i < starts[b * across + a + 1]; i++) {
          const w = 6 * items[i];
          if (list[w+4] >= high || list[w+5] <= low || seen[n].has(w)) continue;
          seen[n].add(w);
          found.push([list[w] + east, list[w+1] + south, list[w+2] + east, list[w+3] + south, list[w+4], list[w+5]]);
        }
      });
    }
    return found;
  }
  // Push a turned box out of the walls it overlaps, along the shortest way for each.
  // Return where it ends up, what it touched, and whether it is now free of every wall.
  function pushOut(x, z, yaw, halfWidth, halfLength, low, high, things = true) {
    const fx = Math.sin(yaw), fz = Math.cos(yaw), hits = [];
    const near = wallsNear(x, z, Math.hypot(halfWidth, halfLength) + .5, low, high, things ? [...walls, ...posts] : walls);
    for (let pass = 0; pass < 8; pass++) {
      let free = true;
      for (const w of near) {
        // Work in the box's own axes, to its left and ahead.
        const local = (px, pz) => [(px - x) * fz - (pz - z) * fx, (px - x) * fx + (pz - z) * fz];
        const a = local(w[0], w[1]), b = local(w[2], w[3]);
        const d = [b[0] - a[0], b[1] - a[1]], half = [halfWidth, halfLength];
        let t0 = 0, t1 = 1;
        for (const i of [0, 1]) {
          if (Math.abs(d[i]) < 1e-9) {
            if (Math.abs(a[i]) >= half[i]) t1 = -1;
            continue;
          }
          const u = (-half[i] - a[i]) / d[i], v = (half[i] - a[i]) / d[i];
          t0 = Math.max(t0, Math.min(u, v));
          t1 = Math.min(t1, Math.max(u, v));
        }
        if (t1 - t0 < 1e-6) continue;
        const length = Math.hypot(d[0], d[1]), n = [d[1] / length, -d[0] / length];
        const offset = a[0] * n[0] + a[1] * n[1], away = offset > 0 ? -1 : 1;
        const ways = [
          [halfWidth * Math.abs(n[0]) + halfLength * Math.abs(n[1]) - Math.abs(offset), n[0] * away, n[1] * away],
          [halfWidth - Math.min(a[0], b[0]), -1, 0], [halfWidth + Math.max(a[0], b[0]), 1, 0],
          [halfLength - Math.min(a[1], b[1]), 0, -1], [halfLength + Math.max(a[1], b[1]), 0, 1]
        ];
        const [depth, left, ahead] = ways.reduce((best, way) => way[0] < best[0] ? way : best);
        const middle = (t0 + t1) / 2, nx = left * fz + ahead * fx, nz = ahead * fz - left * fx;
        hits.push({ nx, nz, x: w[0] + (w[2] - w[0]) * middle, z: w[1] + (w[3] - w[1]) * middle });
        x += nx * (depth + .002);
        z += nz * (depth + .002);
        free = false;
      }
      if (free) return { x, z, hits, free };
    }
    return { x, z, hits, free: false };
  }
  // Move a ball from one point towards another and stop before it touches a wall or a deck overhead.
  function sweep(from, to, radius) {
    const steps = Math.ceil(from.distanceTo(to) / .15);
    const middle = from.clone().lerp(to, .5);
    const near = wallsNear(middle.x, middle.z, from.distanceTo(to) / 2 + radius,
      Math.min(from.y, to.y) - radius, Math.max(from.y, to.y) + radius);
    const p = new THREE.Vector3(), last = from.clone();
    for (let i = 1; i <= steps; i++) {
      p.lerpVectors(from, to, i / steps);
      if (ceiling(p.x, p.z, from.y) < p.y + radius) return last;
      for (const w of near) {
        if (w[4] > p.y + radius || w[5] < p.y - radius) continue;
        const dx = w[2] - w[0], dz = w[3] - w[1];
        const t = THREE.MathUtils.clamp(((p.x - w[0]) * dx + (p.z - w[1]) * dz) / (dx * dx + dz * dz), 0, 1);
        if (Math.hypot(w[0] + t * dx - p.x, w[1] + t * dz - p.z) < radius) return last;
      }
      last.copy(p);
    }
    return last;
  }
  function near(mesh, point) {
    if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
    const box = mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrixWorld);
    return box.distanceToPoint(new THREE.Vector3(point.x, box.min.y, point.z)) < 100;
  }
  const corner = mesh => ({ x: mesh.matrixWorld.elements[12], z: mesh.matrixWorld.elements[14] });
  // Gather what is near a point. Leave out the ground when high above it.
  function prepare(point, ground = true) {
    const { solids } = models, blocks = stream.nearby(point, 100).flatMap(cell => cell.parts).filter(mesh => near(mesh, point)).map(mesh => {
      const { roofs, walls, ghosts } = mesh.userData.index, points = { ...corner(mesh), list: mesh.geometry.attributes.position.array, width: 3, step: 1 };
      return { roofs: { ...points, ...roofs }, ghosts: { ...points, ...ghosts }, walls: { ...corner(mesh), ...walls } };
    });
    if (centre.distanceTo(point) >= 30 || known !== solids.length || grounded !== ground) {
      centre.copy(point);
      known = solids.length;
      grounded = ground;
      const place = (index, at, points) => ({ surfaces: { ...at, ...points, ...index.surfaces }, ceilings: { ...at, ...points, ...index.ceilings }, walls: { ...at, ...index.walls } });
      nearby = [...(ground ? stream.detailed() : []).filter(mesh => near(mesh, point)).map(mesh =>
        place(mesh.userData.index, corner(mesh), { list: mesh.geometry.attributes.position.array, width: 4, step: mesh.scale.y / 32767 })),
      ...solids.filter(mesh => near(mesh, point)).map(mesh => {
        // A bridge does not start at the edge of a square, so take its points to the coordinates of the map first.
        const { list, index } = once(mesh, () => {
          const point = new THREE.Vector3(), list = Float64Array.from(mesh.geometry.attributes.position.array);
          for (let i = 0; i < list.length; i += 3) point.fromArray(list, i).applyMatrix4(mesh.matrixWorld).toArray(list, i);
          return { list, index: indexSolid(list) };
        });
        // Only people walk into a model that goes below ground.
        return { ...place(index, { x: 0, z: 0 }, { list, width: 3, step: 1 }), stairs: Boolean(mesh.userData.below) };
      })];
    }
    walls = [...blocks, ...nearby].map(block => block.walls);
    const tops = blocks.map(block => block.roofs);
    // The free camera also stays above the buildings that models replace, so that it does not get into the models.
    roofs = [...tops, ...blocks.map(block => block.ghosts)];
    floors = [...nearby.map(tile => tile.surfaces), ...tops];
    ceilings = [...tops, ...nearby.map(tile => tile.ceilings)];
    // The columns of porches near by.
    for (const mesh of stream.porches.children) if (near(mesh, point)) walls.push({ ...corner(mesh), ...once(mesh, () => lines(mesh.userData.walls)) });
    // Hand-made models add their own walls, such as a railing in front of the building.
    for (const model of [...models.near(point), ...stream.walled(point)]) walls.push({ x: 0, z: 0, ...once(model, () => lines(model.walls)) });
    if (parked) walls.push(parked);
    const cars = trains.walls(point);
    if (cars.length) walls.push({ x: 0, z: 0, ...once(cars, () => lines(cars)) });
    // Lamps, post boxes and construction sites stop a car, but the camera goes past them.
    posts = copies.map(part => part.solids(point)).filter(things => things.length).map(things => ({ x: 0, z: 0, ...once(things, () => lines(things)) }));
  }
  // Call then with the height of each triangle above or below a point, and what it is.
  function heights(sources, x, z, then) {
    for (const { x: east, z: south, list, width, step, corners, kinds, grid: { west, north, across, down, starts, items } } of sources) {
      const px = x - east, pz = z - south, u = Math.floor(px / 4) - west, v = Math.floor(pz / 4) - north;
      if (u < 0 || v < 0 || u >= across || v >= down) continue;
      for (let i = starts[v * across + u]; i < starts[v * across + u + 1]; i++) {
        const t = items[i], a = width * corners[3*t], b = width * corners[3*t+1], c = width * corners[3*t+2];
        const ax = list[a] * step, az = list[a+2] * step, bx = list[b] * step - ax, bz = list[b+2] * step - az, cx = list[c] * step - ax, cz = list[c+2] * step - az;
        const det = bx * cz - cx * bz, dx = px - ax, dz = pz - az;
        if (!det) continue;
        const s = (dx * cz - dz * cx) / det, r = (dz * bx - dx * bz) / det;
        if (s >= -1e-6 && r >= -1e-6 && s + r <= 1.000001) then(step * (list[a+1] + s * (list[b+1] - list[a+1]) + r * (list[c+1] - list[a+1])), kinds[t]);
      }
    }
  }
  // Choose the surface closest to the previous height, so crossing beneath a
  // viaduct doesn't teleport the car to its deck. Take the upper one where a ramp rises out of the ground.
  function height(x, z, y, limit = .85, roadsOnly = false) {
    let best;
    const off = h => h > y + .35 ? h - y : Math.max(0, y - h);
    heights(nearby.filter(tile => !tile.stairs).map(tile => tile.surfaces), x, z, (h, kind) => {
      if (kind & 2 || (roadsOnly && !(kind & 1))) return;
      if (Math.abs(h - y) < limit && !(off(h) > off(best) || (off(h) === off(best) && h < best))) best = h;
    });
    return best;
  }
  function stairs(x, z, y) {
    let found = false;
    heights(nearby.map(tile => tile.surfaces), x, z, (h, kind) => { found ||= kind & 4 && Math.abs(h - y) < .85; });
    return found;
  }
  // Find the highest ground, water or roof that is no higher than a limit. While the ground there is missing, a floor far below
  // can be a tunnel under it, and does not count.
  function floor(x, z, limit) {
    let best;
    heights(floors, x, z, (h, kind) => {
      if (h <= limit && !(h <= best?.height)) best = { height: h, wet: Boolean(kind & 2), sound: kind >> 3 };
    });
    return best?.height < limit - 3 && !stream.there(x, z) ? undefined : best;
  }
  // Find the floor for feet at a height. While the ground is missing, nothing lower than a step counts, because it can be a hall
  // under the street. Just below a street, the floor is the street and not that hall. buried says so.
  function footing(x, z, y) {
    const found = floor(x, z, y + .5);
    if (!(found?.height < y - .6)) return found;
    if (!stream.there(x, z)) return;
    const street = height(x, z, y, 1.5);
    return street > y ? { height: street, wet: false, buried: true } : found;
  }
  // Find the lowest deck or roof overhead that is higher than a limit.
  function ceiling(x, z, limit) {
    let best;
    heights(ceilings, x, z, h => {
      if (h > limit && !(h >= best)) best = h;
    });
    return best;
  }
  // How low a free camera may go at a point: above the ground or deck below it, and above the roof of a building.
  function lowest(point) {
    const { x, y, z } = point, box = new THREE.Box3(new THREE.Vector3(x - 2, -1e4, z - 2), new THREE.Vector3(x + 2, 1e4, z + 2));
    if (y > stream.highest(box) + 2) return -Infinity;
    // What lies near is still known from a few metres ago.
    if (centre.distanceTo(point) >= 30) prepare(point);
    let low = -Infinity;
    for (const [u, v] of [[x, z], [x - 1, z], [x + 1, z], [x, z - 1], [x, z + 1]]) {
      low = Math.max(low, (floor(u, v, y) ?? floor(u, v, Infinity))?.height ?? low);
      heights(roofs, u, v, h => { low = Math.max(low, h); });
    }
    return low + 2;
  }
  // Forget the last place, so that the next prepare() picks up new tiles.
  function updateGround() {
    centre.x = Infinity;
  }
  return { near, prepare, updateGround, height, stairs, floor, footing, lowest, ceiling, park, pushOut, sweep, get stale() { return centre.x === Infinity; } };
}
