import * as THREE from 'three';
import { daylight, release, windows } from './materials.js';
import { wallRuns } from './layers.js';

export const STONE = 0xcfc6b4, GLASS = 0x2a3a42;

// Boxes and faces that stand on a wall. Points are metres along the wall, up, and out from it.
function builder() {
  const positions = [], colours = [], glass = [], indices = [], walls = [], colour = new THREE.Color();
  let origin, along, out, base;
  const place = ([s, y, o]) => [origin.x + along.x * s + out.x * o, base + y, origin.y + along.y * s + out.y * o];
  function face(points, shade = 1, pane = 0) {
    const n = positions.length / 3;
    for (const p of points) {
      positions.push(...place(p));
      colours.push(colour.r * shade, colour.g * shade, colour.b * shade);
      glass.push(pane);
    }
    for (let i = 2; i < points.length; i++) indices.push(n, n + i, n + i - 1);
  }
  const front = (s0, s1, y0, y1, o, shade, pane) => face([[s0, y0, o], [s1, y0, o], [s1, y1, o], [s0, y1, o]], shade, pane);
  // Leave out the face against the wall, and the one below unless it can be seen.
  function box(s0, s1, y0, y1, o0, o1, below = false) {
    front(s0, s1, y0, y1, o1);
    face([[s0, y0, o0], [s0, y0, o1], [s0, y1, o1], [s0, y1, o0]]);
    face([[s1, y0, o1], [s1, y0, o0], [s1, y1, o0], [s1, y1, o1]]);
    face([[s0, y1, o1], [s1, y1, o1], [s1, y1, o0], [s0, y1, o0]]);
    if (below) face([[s0, y0, o0], [s1, y0, o0], [s1, y0, o1], [s0, y0, o1]]);
  }
  // Half a ring from one side of an arch to the other, or a filled one.
  function arch(middle, foot, inner, outer, o, shade, pane) {
    const at = (r, k) => [middle + r * Math.cos(k * Math.PI / 10), foot + r * Math.sin(k * Math.PI / 10), o];
    if (!inner) return face([...Array(11).keys()].map(k => at(outer, k)), shade, pane);
    for (let k = 0; k < 10; k++) face([at(inner, k), at(outer, k), at(outer, k + 1), at(inner, k + 1)], shade, pane);
  }
  function column(s, o, radius, height) {
    const at = (k, y) => [s + radius * Math.sin(k * Math.PI / 4), y, o + radius * Math.cos(k * Math.PI / 4)];
    for (let k = 0; k < 8; k++) face([at(k, 0), at(k + 1, 0), at(k + 1, height), at(k, height)]);
    box(s - radius * 1.4, s + radius * 1.4, 0, .14, o - radius * 1.4, o + radius * 1.4);
    box(s - radius * 1.4, s + radius * 1.4, height - .14, height, o - radius * 1.4, o + radius * 1.4);
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => place([s + a * radius, 0, o + b * radius]));
    corners.forEach(([x, y, z], i) => {
      const [u, , w] = corners[(i + 1) % 4];
      walls.push([x, z, u, w, y - 1, y + height]);
    });
  }
  return {
    face, front, box, arch, column,
    on(start, end, y) {
      origin = start;
      along = end.clone().sub(start).normalize();
      out = new THREE.Vector2(along.y, -along.x);
      base = y;
    },
    paint: hex => colour.set(Math.abs(hex)),
    mesh(material) {
      const geometry = new THREE.BufferGeometry();
      geometry.setIndex(indices);
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
      geometry.setAttribute('pane', new THREE.Float32BufferAttribute(glass, 1));
      geometry.computeVertexNormals();
      for (const name of ['color', 'pane', 'normal']) geometry.attributes[name].onUpload(release);
      const mesh = new THREE.Mesh(geometry, material);
      mesh.userData.walls = walls;
      return mesh;
    }
  };
}

// Paint that shows glass where pane is 1, with a lamp behind it at dusk. A pane up to .4 lies out of the sun.
const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, polygonOffset: true,
  polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
material.onBeforeCompile = shader => {
  Object.assign(shader.uniforms, windows);
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float pane;\nvarying float glazed;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nglazed = pane;');
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float glazed;\nuniform float lit, lamp;')
    .replace('#include <lights_fragment_maps>', daylight + '\niblIrradiance *= vec3(1.18, 1.05, .93);')
    .replace('#include <lights_fragment_end>', `
      #include <lights_fragment_end>
      if (glazed < .5) reflectedLight.directDiffuse *= 1.0 - 2.5 * glazed;
    `)
    .replace('#include <emissivemap_fragment>', `
      #include <emissivemap_fragment>
      if (glazed > .5) {
        roughnessFactor = .12;
        totalEmissiveRadiance += vec3(.23, .135, .06) * lamp * lit;
      }
    `);
};

// Work out where a front's walls, bays and floors are, as the wall shader does.
export function measure(row, style, facade, doors = []) {
  const [rings, bottom, top, base, , , , , sides, tall, , , rise = 0] = row, [, , bay, , , , , , , , , band, upper] = style;
  const walls = [];
  for (const ring of rings) {
    const path = [], first = walls.length;
    for (let i = 0; i < ring.length; i += 2) {
      path.push(Object.assign(new THREE.Vector2(ring[i], ring[i+1]), { side: sides[first + i / 2] ?? 'f' }));
    }
    const runs = wallRuns(path, () => bay);
    path.forEach((a, i) => {
      const b = path[(i + 1) % path.length], [u, next, scale] = runs[i];
      walls.push({ a, b, length: a.distanceTo(b), front: a.side === 'f', u, next, scale, ring: first, corner: i, size: path.length });
    });
  }
  const eaves = top - rise - base, end = eaves - (band ? Math.min(upper, eaves * .3) : 0), foot = bottom - base;
  let at = 0;
  const floors = facade[1].map(([share, ...window], level) => {
    const from = at * tall;
    at += share;
    // A low wing squeezes the ground floor under its own roof.
    return { from, height: level ? share * tall : Math.min(share * tall, end), top: at * tall, window };
  });
  // Bays that have a door instead of a window.
  const taken = new Set();
  for (const [wall, along, width] of doors) {
    const { u, scale } = walls[wall], middle = u + along * scale, half = Math.max(0, width * scale / 2 - .02);
    for (let k = Math.floor(middle - half); k <= Math.floor(middle + half); k++) taken.add(wall + ',' + k);
  }
  return { walls, floors, eaves, end, foot, taken };
}

// Detail near the camera, built in squares and dropped behind it. draw() adds one building.
export function setupSquares(rows, { size, near, far, wanted, draw }, redraw) {
  const group = new THREE.Group(), squares = new Map(), hidden = new Set();
  rows.forEach((row, id) => {
    if (!wanted(id)) return;
    const [x, z] = row[0][0], key = Math.floor(x / size) + ',' + Math.floor(z / size);
    if (!squares.has(key)) squares.set(key, { x: (Math.floor(x / size) + .5) * size, z: (Math.floor(z / size) + .5) * size, rows: [] });
    squares.get(key).rows.push(id);
  });
  function drop(square) {
    square.mesh.removeFromParent();
    square.mesh.geometry.dispose();
    square.mesh = null;
  }
  function build(square) {
    const parts = builder();
    for (const id of square.rows) if (!hidden.has(id)) draw(parts, id);
    const mesh = square.mesh = parts.mesh(material);
    mesh.userData.kind = 'buildings';
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return {
    group,
    update(eye) {
      let built = 0;
      for (const square of squares.values()) {
        const distance = Math.hypot(square.x - eye.x, square.z - eye.z, eye.y - 20);
        if (square.mesh && distance > far) drop(square);
        else if (!square.mesh && distance < near) {
          // Build two a frame, so that a fast plane does not wait for them.
          if (built++ < 2) build(square);
          else return redraw();
        }
        if (square.mesh) square.mesh.castShadow = distance < 140;
      }
    },
    hide(ids) {
      hidden.clear();
      for (const id of ids) hidden.add(id);
      for (const square of squares.values()) if (square.mesh) drop(square);
    }
  };
}
