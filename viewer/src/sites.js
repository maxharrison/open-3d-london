import * as THREE from 'three';
import { setupCopies, thingMaterial } from './copies.js';
import { setupCranes } from './cranes.js';
import { addFrame, frameBuilder } from './frames.js';
import { daylight, linear } from './materials.js';
import { readJson } from './read.js';
import { createSiteParts } from './site-parts.js';

// How far away fine and simple parts still show, from where on the files load, and what a car can hit, in metres.
const NEAR = 70, FAR = 700, LOAD = 1100, SOLID = 60;
// How far a site can reach out of the cell that it belongs to.
const REACH = 500;
// Paint in two near shades for each site, and for cabins and cranes.
const HOARDINGS = [[0x9a9a94, 0x8c8c87], [0x1d3a5a, 0x18324e], [0x1f4a2c, 0x1a4026], [0x5e6266, 0x54585c]].map(pair => pair.map(hex => linear(hex).toArray()));
const PAINTS = [0x9a9a94, 0x1d3a5a, 0x1f4a2c, 0x8c1a08].map(hex => linear(hex).toArray());

const frameMaterial = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, shadowSide: THREE.DoubleSide });
frameMaterial.onBeforeCompile = shader => {
  shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', daylight);
};
// Nets on scaffolding. They keep the larger alpha, like the glass of models.
const netMaterial = new THREE.MeshStandardMaterial({
  vertexColors: true, roughness: 1, transparent: true, depthWrite: false, blending: THREE.CustomBlending,
  blendEquation: THREE.AddEquation, blendEquationAlpha: THREE.MaxEquation
});
netMaterial.onBeforeCompile = shader => {
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 net;\nvarying vec2 sheet;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nsheet = net;');
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `
    #include <common>
    varying vec2 sheet;
    // How much of a pixel the lines at whole numbers cover, where part is half their width.
    vec2 seams(vec2 at, vec2 part, vec2 pixel) {
      vec2 wide = max(part, pixel * .5);
      return clamp((wide - abs(fract(at + .5) - .5)) / pixel + .5, 0.0, 1.0) * part / wide;
    }
  `).replace('#include <color_fragment>', `
    #include <color_fragment>
    // One sheet is 2.4 m wide and 4 m high.
    vec2 pixel = max(fwidth(sheet), .0001), sewn = seams(sheet, vec2(.035, .02), pixel);
    float seam = max(sewn.x, sewn.y), tone = fract(sin(dot(floor(sheet), vec2(12.9898, 78.233))) * 43758.5453);
    // Threads, 3 cm apart, which one only sees from close by.
    vec2 thread = cos(sheet * vec2(2.4, 4.0) * 209.4);
    float close = 1.0 - smoothstep(.004, .012, max(pixel.x * 2.4, pixel.y * 4.0));
    diffuseColor.a = mix(.72 + .12 * tone - .14 * close * thread.x * thread.y, .92, seam);
    diffuseColor.rgb *= (.86 + .1 * tone + .08 * cos(sheet.x * 6.2832)) * (1.0 - .25 * seam);
  `).replace('#include <lights_fragment_maps>', daylight);
};

// Cut a line of [x, y, z, x, y, z, ...] into points, and into rows where it turns sharply.
function rows(line) {
  const points = Array.from({ length: line.length / 3 }, (_, i) => line.slice(3 * i, 3 * i + 3)), found = [[points[0]]];
  const way = i => Math.atan2(points[i+1][2] - points[i][2], points[i+1][0] - points[i][0]);
  for (let i = 1; i < points.length; i++) {
    found.at(-1).push(points[i]);
    if (i < points.length - 1 && Math.cos(way(i) - way(i - 1)) < .9) found.push([points[i]]);
  }
  return found;
}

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
  const cranes = setupCranes({ scene, west, north, near: 400, renew });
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
    // Begin a new row of panels at each sharp corner.
    for (const run of hoardings.flatMap(rows)) {
      const along = [0];
      for (let i = 1; i < run.length; i++) along.push(along[i-1] + Math.hypot(run[i][0] - run[i-1][0], run[i][2] - run[i-1][2]));
      const long = along.at(-1), at = d => {
        let i = 1;
        while (i < along.length - 1 && along[i] < d) i++;
        const t = (d - along[i-1]) / (along[i] - along[i-1] || 1);
        return run[i].map((v, k) => run[i-1][k] + (v - run[i-1][k]) * t);
      };
      // The last panel overlaps the one before it.
      for (let d = 0; d < long - .3; d += 2.4) {
        const start = Math.max(0, Math.min(d, long - 2.4)), [p, q] = [at(start), at(Math.min(long, start + 2.4))], [x, y, z] = p.map((v, k) => (v + q[k]) / 2);
        put('hoarding', { x, y, z, turn: outwards(x, z, q[0] - p[0], q[2] - p[2]), colour: shades[panels++ % 2] });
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
    const file = { groups: [], sides: [], meshes: [] };
    files.set(cell, file);
    const sites = await readJson(`tiles/${cell.piece}/sites_${cell.name}.js`, 'sites'), build = frameBuilder(), nets = frameBuilder();
    for (const site of sites) {
      file.groups.push(...things(site, cell));
      for (const building of site[2]) for (const [a, b, c, d, ...heights] of addFrame(build, nets, building)) file.sides.push([a + cell.x, b + cell.z, c + cell.x, d + cell.z, ...heights]);
    }
    for (const [builder, material] of [[build, frameMaterial], [nets, netMaterial]]) {
      const geometry = builder.geometry();
      if (!geometry.attributes.position.count) continue;
      const mesh = new THREE.Mesh(geometry, material);
      mesh.position.set(cell.x, 0, cell.z);
      mesh.castShadow = builder === build;
      mesh.receiveShadow = true;
      mesh.userData.kind = 'site';
      await prepare(mesh);
      file.meshes.push(mesh);
      scene.add(mesh);
    }
    renew();
  }
  const near = (point, reach) => nearby(point, reach).map(cell => files.get(cell)).filter(Boolean);
  return {
    update(eye) {
      // The far file of a cell has blocks for the bare floors, so they show only with the near one.
      for (const [cell, { meshes }] of files) for (const mesh of meshes) mesh.visible = cell.shown === 'near';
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
      const around = near(point, REACH);
      return corners = [...copies.edges(point, around.flatMap(file => file.groups), SOLID), ...around.flatMap(file => file.sides.filter(close)), ...cranes.sides(point, SOLID)];
    }
  };
}
