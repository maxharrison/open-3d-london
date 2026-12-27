import * as THREE from 'three';
import { setupCopies, thingMaterial } from './copies.js';
import { setupCranes } from './cranes.js';
import { addFrame, frameBuilder } from './frames.js';
import { daylight, linear } from './materials.js';
import { readJson } from './read.js';
import { createSiteParts } from './site-parts.js';

// How far away fine and simple parts still show, from where on the files load, and what a car can hit, in metres.
const NEAR = 70, FAR = 700, LOAD = 1100, SOLID = 60;
// Paint in two near shades for each site, and for cabins and cranes.
const HOARDINGS = [[0x9a9a94, 0x8c8c87], [0x1d3a5a, 0x18324e], [0x1f4a2c, 0x1a4026], [0x5e6266, 0x54585c]].map(pair => pair.map(hex => linear(hex).toArray()));
const PAINTS = [0x9a9a94, 0x1d3a5a, 0x1f4a2c, 0x8c1a08].map(hex => linear(hex).toArray());

const frameMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, shadowSide: THREE.DoubleSide });
frameMaterial.onBeforeCompile = shader => {
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 net;\nvarying vec3 mesh;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nmesh = net;');
  // A net is full of small holes, which one only sees from close by.
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 mesh;').replace('#include <color_fragment>', `
    #include <color_fragment>
    if (mesh.z > .5) {
      vec2 hole = abs(fract(mesh.xy / .11) - .5);
      if (max(hole.x, hole.y) < .3 && fwidth(mesh.x) + fwidth(mesh.y) < .09) discard;
      // It hangs in folds from one pole to the next.
      diffuseColor.rgb *= .85 + .15 * cos(mesh.x * 2.618);
    }
  `).replace('#include <lights_fragment_maps>', daylight);
};

// Draw the construction sites round the camera: hoardings, unfinished buildings, pits and what stands about, and the cranes of
// the whole map. generator/PIECES.md describes the files.
export function setupSites({ scene, prepare, west, north, nearby, redraw }) {
  const files = new Map(), kinds = createSiteParts(), before = new THREE.Vector3(Infinity), stood = new THREE.Vector3(Infinity);
  let stale = true, changes = 0, counted, corners = [];
  const renew = () => {
    stale = true;
    changes++;
    redraw();
  };
  const material = thingMaterial(true), copies = setupCopies({ scene, prepare, kinds, material, near: NEAR, far: FAR, redraw: renew });
  const cranes = setupCranes({ scene, west, north, near: 240, renew });
  function things(site, cell) {
    const [hoardings, gate, buildings, props] = site, found = new Map(), seed = Math.abs(Math.round(hoardings[0]?.[0] ?? 0));
    const put = (kind, thing) => (found.get(kind) ?? found.set(kind, []).get(kind)).push(thing);
    const points = hoardings.flatMap(line => Array.from({ length: line.length / 3 }, (_, i) => [line[3*i], line[3*i+2]]));
    const middle = [0, 1].map(k => points.reduce((sum, p) => sum + p[k] / points.length, 0)), shades = HOARDINGS[seed % HOARDINGS.length];
    // The way a line looks that runs along [dx, dz], away from the middle of the site.
    const outwards = (x, z, dx, dz) => {
      const turn = Math.atan2(-dz, dx);
      return (x - middle[0]) * Math.sin(turn) + (z - middle[1]) * Math.cos(turn) < 0 ? turn + Math.PI : turn;
    };
    let panels = 0;
    for (const line of hoardings) {
      const along = [0];
      for (let i = 3; i < line.length; i += 3) along.push(along.at(-1) + Math.hypot(line[i] - line[i-3], line[i+2] - line[i-1]));
      const at = d => {
        let i = 1;
        while (i < along.length - 1 && along[i] < d) i++;
        const t = (d - along[i-1]) / (along[i] - along[i-1] || 1);
        return [0, 1, 2].map(k => line[3*i-3+k] + (line[3*i+k] - line[3*i-3+k]) * t);
      };
      // The last panel overlaps the one before it.
      for (let d = 0; d < along.at(-1) - .3; d += 2.4) {
        const start = Math.max(0, Math.min(d, along.at(-1) - 2.4)), [p, q] = [at(start), at(Math.min(along.at(-1), start + 2.4))];
        const [x, z] = [(p[0] + q[0]) / 2, (p[2] + q[2]) / 2];
        put('hoarding', { x, y: (p[1] + q[1]) / 2, z, turn: outwards(x, z, q[0] - p[0], q[2] - p[2]), colour: shades[panels++ % 2] });
      }
    }
    if (gate) put('gate', { x: gate[0], y: gate[1], z: gate[2], turn: outwards(gate[0], gate[2], Math.cos(gate[3]), Math.sin(gate[3])) });
    for (const [kind, x, y, z, angle, number] of props) {
      const turn = Math.PI / 2 - angle, colour = PAINTS[number % PAINTS.length];
      if (kind === 0) {
        // Two rows of two cabins, one on the other, with stairs to the upper one in front.
        const line = -angle, spot = (right, up, ahead) => ({ x: x + right * Math.cos(line) + ahead * Math.sin(line), y: y + up, z: z - right * Math.sin(line) + ahead * Math.cos(line), turn: line, colour });
        for (const ahead of [0, -2.6]) for (const up of [0, 2.6]) put('cabin', spot(0, up, ahead));
        put('cabin_stairs', spot(-3.4, 0, 1.25));
      } else put(['', 'digger', 'lorry', 'materials_' + number % 4, 'heap'][kind], { x, y, z, turn, colour });
    }
    for (const list of found.values()) for (const thing of list) {
      thing.x += cell.x;
      thing.z += cell.z;
    }
    return [...found].map(([kind, things]) => ({ kind, things }));
  }
  async function load(cell) {
    const file = { groups: [], sides: [] };
    files.set(cell, file);
    const sites = await readJson(`tiles/${cell.piece}/sites_${cell.name}.js`, 'sites'), build = frameBuilder();
    for (const site of sites) {
      file.groups.push(...things(site, cell));
      for (const building of site[2]) for (const [a, b, c, d, ...heights] of addFrame(build, building)) file.sides.push([a + cell.x, b + cell.z, c + cell.x, d + cell.z, ...heights]);
    }
    const geometry = build.geometry();
    if (geometry.attributes.position.count) {
      const mesh = new THREE.Mesh(geometry, frameMaterial);
      mesh.position.set(cell.x, 0, cell.z);
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.userData.kind = 'site';
      await prepare(mesh);
      file.mesh = mesh;
      scene.add(mesh);
    }
    renew();
  }
  const near = (point, reach) => nearby(point, reach).map(cell => files.get(cell)).filter(Boolean);
  return {
    update(eye) {
      // The far file of a cell has blocks for the bare floors, so they show only with the near one.
      for (const [cell, { mesh }] of files) if (mesh) mesh.visible = cell.shown === 'near';
      if (!stale && before.distanceTo(eye) < 5) return;
      before.copy(eye);
      stale = false;
      for (const cell of nearby(eye, LOAD)) if (!files.has(cell)) load(cell).catch(console.error);
      copies.draw(eye, [...near(eye, FAR).flatMap(file => file.groups), ...cranes.near(eye)]);
    },
    // The sides of what stands near a point. The list is a new one once it changes.
    solids(point) {
      if (stood.distanceTo(point) < SOLID / 2 && counted === changes) return corners;
      stood.copy(point);
      counted = changes;
      const close = ([a, b, c, d]) => {
        const dx = c - a, dz = d - b, t = Math.min(1, Math.max(0, ((point.x - a) * dx + (point.z - b) * dz) / (dx * dx + dz * dz || 1)));
        return Math.hypot(a + t * dx - point.x, b + t * dz - point.z) < SOLID;
      };
      return corners = [...copies.edges(point, near(point, SOLID).flatMap(file => file.groups), SOLID), ...near(point, 2 * SOLID).flatMap(file => file.sides.filter(close)), ...cranes.sides(point, SOLID)];
    }
  };
}
