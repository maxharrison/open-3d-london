import * as THREE from 'three';

// Sample the visible ground triangles, including their smoothed heights, and the building walls.
// Index only nearby meshes, and let old indices go when the viewer swaps or unloads a tile.
export function setupCollision(scene, groundMeshes) {
  const roads = new Set(['road', 'paved_road', 'sett_road', 'bus_lane', 'cycleway', 'paved_cycleway', 'crossing', 'marking', 'yellow_marking']);
  const water = new Set(['river', 'lake', 'fountain']);
  const indices = new WeakMap();
  let barriers, fences, bridges = 0;
  const parked = new Map();
  let nearby = [], centre = new THREE.Vector3(Infinity, 0, Infinity);
  // Add a triangle to each 4 m square that it touches, with what it takes to find a height on it.
  function addTriangle(cells, xyz, a, b, c, drivable, wet) {
    const x = xyz[a], z = xyz[a+2], bx = xyz[b] - x, bz = xyz[b+2] - z, cx = xyz[c] - x, cz = xyz[c+2] - z;
    const det = bx * cz - cx * bz;
    if (!det) return;
    const tri = [x, z, cz / det, -cx / det, -bz / det, bx / det, xyz[a+1], xyz[b+1] - xyz[a+1], xyz[c+1] - xyz[a+1],
                 drivable, wet];
    const x0 = Math.floor(Math.min(x, xyz[b], xyz[c]) / 4), x1 = Math.floor(Math.max(x, xyz[b], xyz[c]) / 4);
    const z0 = Math.floor(Math.min(z, xyz[b+2], xyz[c+2]) / 4), z1 = Math.floor(Math.max(z, xyz[b+2], xyz[c+2]) / 4);
    for (let u = x0; u <= x1; u++) for (let v = z0; v <= z1; v++) {
      const key = u * 65536 + v;
      if (!cells.has(key)) cells.set(key, []);
      cells.get(key).push(tri);
    }
  }
  // Split an upright face of a parapet or pier into level walls, half a metre of slope at a time.
  function addFace(cells, xyz, [a, b, c, , , d]) {
    const at = (from, to, i, t) => xyz[from+i] + (xyz[to+i] - xyz[from+i]) * t;
    const parts = Math.max(1, Math.ceil(2 * Math.max(Math.abs(xyz[a+1] - xyz[b+1]), Math.abs(xyz[c+1] - xyz[d+1]))));
    for (let i = 0; i < parts; i++) {
      const from = i / parts, to = (i + 1) / parts;
      addWall(cells, [at(a, b, 0, from), at(a, b, 2, from), at(a, b, 0, to), at(a, b, 2, to),
        Math.min(at(a, b, 1, from), at(a, b, 1, to)), Math.max(at(d, c, 1, from), at(d, c, 1, to))]);
    }
  }
  function indexGround(mesh) {
    const geometry = mesh.geometry;
    if (indices.has(geometry)) return indices.get(geometry);
    const index = { surfaces: new Map(), walls: new Map(), ceilings: new Map() };
    const p = geometry.attributes.position;
    // Ground tiles hold local coordinates, scaled and placed by their mesh.
    const xyz = new Float64Array(p.count * 3);
    for (let i = 0; i < p.count; i++) {
      xyz[3*i] = p.getX(i) * mesh.scale.x + mesh.position.x;
      xyz[3*i+1] = p.getY(i) * mesh.scale.y;
      xyz[3*i+2] = p.getZ(i) * mesh.scale.z + mesh.position.z;
    }
    for (const { geometry } of [mesh, ...mesh.children]) for (const group of geometry.groups) {
      const kind = geometry.userData.kinds[group.materialIndex], ids = geometry.index.array;
      if (kind === 'kerb') continue;
      for (let i = group.start; i < group.start + group.count; i += 3) {
        const [a, b, c] = [3 * ids[i], 3 * ids[i+1], 3 * ids[i+2]];
        if (kind !== 'structure') addTriangle(index.surfaces, xyz, a, b, c, roads.has(kind), water.has(kind));
        else if (xyz[b] === xyz[c] && xyz[b+2] === xyz[c+2]) {
          // Upright faces take two triangles: two bottom corners, then the top of the second and of the first.
          addFace(index.walls, xyz, [...ids.subarray(i, i + 6)].map(id => 3 * id));
          i += 3;
        } else if ((xyz[b] - xyz[a]) * (xyz[c+2] - xyz[a+2]) > (xyz[c] - xyz[a]) * (xyz[b+2] - xyz[a+2])) {
          // The undersides of decks face down.
          addTriangle(index.ceilings, xyz, a, b, c, false, false);
        }
      }
    }
    indices.set(geometry, index);
    return index;
  }
  // Index the bottom edge of each building wall, so visible façades stop the car.
  // Each wall quad starts with two base corners and then the top of the second.
  let walls = [], roofs = [], ceilings = [];
  // A wall is a straight line on the plan and two heights: [x, z, x, z, bottom, top].
  function addWall(cells, wall) {
    for (let u = Math.floor(Math.min(wall[0], wall[2]) / 4); u <= Math.floor(Math.max(wall[0], wall[2]) / 4); u++) {
      for (let v = Math.floor(Math.min(wall[1], wall[3]) / 4); v <= Math.floor(Math.max(wall[1], wall[3]) / 4); v++) {
        const key = u * 65536 + v;
        if (!cells.has(key)) cells.set(key, []);
        cells.get(key).push(wall);
      }
    }
  }
  function indexBuildings(mesh) {
    const geometry = mesh.geometry;
    if (indices.has(geometry)) return indices.get(geometry);
    const index = { walls: new Map(), roofs: new Map() };
    const xyz = geometry.attributes.position.array;
    const ids = geometry.index.array;
    for (let i = 0; i < ids.length; i += 3) {
      const a = 3 * ids[i], b = 3 * ids[i+2], c = 3 * ids[i+1];
      if (xyz[a+1] === xyz[b+1] && xyz[b] === xyz[c] && xyz[b+2] === xyz[c+2] && xyz[c+1] > xyz[b+1]) {
        addWall(index.walls, [xyz[a], xyz[a+2], xyz[b], xyz[b+2], xyz[a+1], xyz[c+1]]);
      } else addTriangle(index.roofs, xyz, a, b, c, false, false);
    }
    for (const wall of mesh.userData.stacks) addWall(index.walls, wall);
    indices.set(geometry, index);
    return index;
  }
  // Read a bridge's simple model. Its undersides are ceilings, its tops are floors to walk and land on, and the
  // rest are walls. Cut those into level strips, which follow an arch.
  function indexSolid(mesh) {
    if (indices.has(mesh.geometry)) return indices.get(mesh.geometry);
    const index = { surfaces: new Map(), walls: new Map(), ceilings: new Map() };
    const xyz = Float64Array.from(mesh.geometry.attributes.position.array, (v, i) => v + mesh.position.getComponent(i % 3));
    const corners = [0, 1, 2].map(() => new THREE.Vector3()), edge = new THREE.Vector3(), up = new THREE.Vector3();
    for (let i = 0; i < xyz.length; i += 9) {
      corners.forEach((corner, k) => corner.fromArray(xyz, i + 3 * k));
      const [a, b, c] = corners;
      up.subVectors(b, a).cross(edge.subVectors(c, a)).normalize();
      if (Math.abs(up.y) > .5) {
        addTriangle(up.y > 0 ? index.surfaces : index.ceilings, xyz, i, i + 3, i + 6, false, false);
        continue;
      }
      // Stop short of the top, or a plane rolling over a joint would hit the face under it.
      const low = Math.min(a.y, b.y, c.y), high = Math.max(a.y, b.y, c.y), strips = Math.ceil((high - low) / .4);
      for (let s = 0; s < strips; s++) {
        const y = low + (s + .5) * (high - low) / strips, cut = [];
        corners.forEach((p, k) => {
          const q = corners[(k + 1) % 3];
          if ((p.y > y) !== (q.y > y)) cut.push(p.x + (q.x - p.x) * (y - p.y) / (q.y - p.y), p.z + (q.z - p.z) * (y - p.y) / (q.y - p.y));
        });
        if (Math.hypot(cut[2] - cut[0], cut[3] - cut[1]) < .01) continue;
        addWall(index.walls, [...cut, low + s * (high - low) / strips, Math.min(high - .1, low + (s + 1) * (high - low) / strips)]);
      }
    }
    indices.set(mesh.geometry, index);
    return index;
  }
  function indexPorches(mesh) {
    if (!indices.has(mesh.geometry)) {
      const cells = new Map();
      for (const wall of mesh.userData.walls) addWall(cells, wall);
      indices.set(mesh.geometry, cells);
    }
    return indices.get(mesh.geometry);
  }
  // Make a parked car solid. Call it with nothing once the car moves again.
  function park(x, z, yaw, halfWidth, halfLength, low, high) {
    parked.clear();
    if (x === undefined) return;
    const fx = Math.sin(yaw), fz = Math.cos(yaw);
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) =>
      [x + a * halfWidth * fz + b * halfLength * fx, z - a * halfWidth * fx + b * halfLength * fz]);
    corners.forEach((corner, i) => addWall(parked, [...corner, ...corners[(i + 1) % 4], low, high]));
  }
  // List the walls within r metres of a point that reach between two heights.
  function wallsNear(x, z, r, low, high) {
    const found = new Set();
    for (let u = Math.floor((x - r) / 4); u <= Math.floor((x + r) / 4); u++) {
      for (let v = Math.floor((z - r) / 4); v <= Math.floor((z + r) / 4); v++) {
        for (const cells of walls) for (const w of cells.get(u * 65536 + v) ?? []) {
          if (w[4] < high && w[5] > low) found.add(w);
        }
      }
    }
    return found;
  }
  // Push a turned box out of the walls it overlaps, along the shortest way for each.
  // Return where it ends up, what it touched, and whether it is now free of every wall.
  function pushOut(x, z, yaw, halfWidth, halfLength, low, high) {
    const fx = Math.sin(yaw), fz = Math.cos(yaw), hits = [];
    const near = wallsNear(x, z, Math.hypot(halfWidth, halfLength) + .5, low, high);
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
  // Index what is near a point. Leave out the ground when high above it.
  function prepare(point, ground = true) {
    const buildings = scene.children.find(child => child.userData.kind === 'buildings');
    const solids = buildings?.userData.solids ?? [];
    const blocks = (buildings?.children ?? []).filter(mesh => mesh.geometry && near(mesh, point)).map(indexBuildings);
    if (!ground) {
      nearby = [];
      centre.x = Infinity;
    } else if (centre.distanceTo(point) >= 30 || bridges !== solids.length) {
      centre.copy(point);
      bridges = solids.length;
      nearby = [...groundMeshes().filter(mesh => near(mesh, point)).map(indexGround), ...solids.filter(mesh => near(mesh, point)).map(indexSolid)];
    }
    walls = [...blocks, ...nearby].map(block => block.walls);
    roofs = blocks.map(block => block.roofs);
    ceilings = [...roofs, ...nearby.map(tile => tile.ceilings)];
    // The columns of porches near by.
    for (const mesh of buildings?.userData.doors.children ?? []) if (near(mesh, point)) walls.push(indexPorches(mesh));
    // Hand-made models add their own walls, such as a railing in front of the building.
    if (barriers !== buildings?.userData.barriers) {
      barriers = buildings?.userData.barriers;
      fences = new Map();
      for (const wall of barriers ?? []) addWall(fences, wall);
    }
    if (barriers) walls.push(fences);
    walls.push(parked);
  }
  // Read a triangle's height at a point, or nothing if the point is outside it.
  function heightOn(t, x, z) {
    const dx = x - t[0], dz = z - t[1];
    const u = dx*t[2] + dz*t[3], v = dx*t[4] + dz*t[5];
    if (u >= -1e-6 && v >= -1e-6 && u + v <= 1.000001) return t[6] + u*t[7] + v*t[8];
  }
  // Choose the surface closest to the previous height, so crossing beneath a
  // viaduct doesn't teleport the car to its deck. Take the upper one where a ramp rises out of the ground.
  function height(x, z, y, limit = .85, roadsOnly = false) {
    let best;
    const key = Math.floor(x / 4) * 65536 + Math.floor(z / 4), off = h => h > y + .35 ? h - y : Math.max(0, y - h);
    for (const { surfaces } of nearby) {
      const tris = surfaces.get(key);
      if (!tris) continue;
      for (const t of tris) {
        if (t[10] || (roadsOnly && !t[9])) continue;
        const h = heightOn(t, x, z);
        if (Math.abs(h - y) < limit && !(off(h) > off(best) || (off(h) === off(best) && h < best))) best = h;
      }
    }
    return best;
  }
  // Find the highest ground, water or roof that is no higher than a limit.
  function floor(x, z, limit) {
    let best;
    const key = Math.floor(x / 4) * 65536 + Math.floor(z / 4);
    for (const cells of [...nearby.map(tile => tile.surfaces), ...roofs]) for (const t of cells.get(key) ?? []) {
      const h = heightOn(t, x, z);
      if (h <= limit && !(h <= best?.height)) best = { height: h, wet: t[10] };
    }
    return best;
  }
  // Find the lowest deck or roof overhead that is higher than a limit.
  function ceiling(x, z, limit) {
    let best;
    const key = Math.floor(x / 4) * 65536 + Math.floor(z / 4);
    for (const cells of ceilings) for (const t of cells.get(key) ?? []) {
      const h = heightOn(t, x, z);
      if (h > limit && !(h >= best)) best = h;
    }
    return best;
  }
  // Forget the last place, so that the next prepare() picks up new tiles.
  function updateGround() {
    centre.x = Infinity;
  }
  return { near, prepare, updateGround, height, floor, ceiling, park, pushOut, sweep, get stale() { return centre.x === Infinity; } };
}
