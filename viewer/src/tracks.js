import * as THREE from 'three';
import { daylight } from './materials.js';
import { readJson } from './read.js';

// How far away tracks still show, and where the real rails give way to painted ones, in metres.
const FAR = 900, REAL = 100;
// Half of the gauge, the width and height of a rail, and half of the length of a sleeper.
const GAUGE = .7175, HEAD = .07, RAIL = .15, SLEEPER = 1.3;

// A flat band on the ballast has the sleepers and, from afar, the rails painted on it. The shader knows how much of a pixel
// each one covers, so nothing flickers. Real rails stand on it near the camera.
// track is the distance along the line, the one across it, and what it is: 1 for all, 2 for a road, where only rails show,
// 3 for a real rail and 4 for its worn top.
const material = new THREE.MeshStandardMaterial({
  transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendEquationAlpha: THREE.MaxEquation
});
material.onBeforeCompile = shader => {
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 track;\nvarying vec3 rail;\nvarying float far;')
    .replace('#include <begin_vertex>', `
      #include <begin_vertex>
      rail = track;
      vec3 sight = cameraPosition - (modelMatrix * vec4(position, 1.0)).xyz;
      float away = length(sight);
      far = smoothstep(${REAL - 30}.0, ${REAL}.0, away);
      if (track.z > 2.5) transformed.y -= .4 * far;
      // The ground is simpler from afar, so come forward a little. That does not move it on the screen.
      transformed += sight * .004;
    `);
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `
    #include <common>
    varying vec3 rail;
    varying float far;
    // The length of all sleepers up to here.
    float sleepers(float x) { return floor(x / .65) * .26 + min(mod(x, .65), .26); }
    // How much of a pixel as wide as w lies between two lines.
    float between(float at, float w, float a, float b) { return clamp((min(at + .5 * w, b) - max(at - .5 * w, a)) / w, 0.0, 1.0); }
  `).replace('#include <map_fragment>', `
    vec2 wide = max(fwidth(rail.xy), vec2(.001));
    const vec3 RUST = vec3(.085, .052, .035), STEEL = vec3(.3, .29, .28);
    if (rail.z > 2.5) diffuseColor.rgb = rail.z > 3.5 ? STEEL : RUST;
    else {
      float across = abs(rail.y);
      float wood = rail.z > 1.5 ? 0.0 : (sleepers(rail.x + .5 * wide.x) - sleepers(rail.x - .5 * wide.x)) / wide.x * between(across, wide.y, 0.0, ${SLEEPER});
      float steel = far * between(across, wide.y, ${GAUGE}, ${GAUGE + HEAD});
      // Concrete is paler than ballast, or one would lose it in the shade.
      diffuseColor = vec4(mix(vec3(.255, .24, .215), mix(RUST, STEEL, .6), steel / max(steel + wood, .001)), max(wood * .9, steel));
      if (diffuseColor.a < .01) discard;
    }
  `).replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rail.z > 3.5 ? .4 : .9;')
    .replace('#include <lights_fragment_maps>', daylight);
};

// The tracks of a cell as one shape. generator/PIECES.md describes the file.
function shape(tracks) {
  const position = [], normal = [], track = [], index = [];
  for (const [, , , , , , , drawn, steps] of tracks) {
    if (!drawn) continue;
    const points = [];
    for (let i = 0; i < steps.length; i++) points[i] = steps[i] / 100 + (i > 2 ? points[i-3] : 0);
    const count = points.length / 3, sides = [], along = [0];
    for (let i = 0; i < count; i++) {
      const a = 3 * Math.max(0, i - 1), b = 3 * Math.min(count - 1, i + 1), dx = points[b] - points[a], dz = points[b+1] - points[a+1], long = Math.hypot(dx, dz) || 1;
      sides.push([-dz / long, dx / long]);
      if (i) along.push(along[i-1] + Math.hypot(points[3*i] - points[3*i-3], points[3*i+1] - points[3*i-2]));
    }
    // A strip from one line beside the track to another, each as its distance from the middle and its height.
    const strip = ([from, low], [to, high], kind) => {
      const start = position.length / 3;
      for (let i = 0; i < count; i++) for (const [out, up] of [[from, low], [to, high]]) {
        position.push(points[3*i] + sides[i][0] * out, points[3*i+2] + up, points[3*i+1] + sides[i][1] * out);
        if (low === high) normal.push(0, 1, 0);
        else normal.push(Math.sign(high - low) * -sides[i][0], 0, Math.sign(high - low) * -sides[i][1]);
        track.push(along[i], out, kind);
      }
      for (let i = start; i < start + 2 * count - 2; i += 2) index.push(i, i + 2, i + 1, i + 1, i + 2, i + 3);
    };
    strip([SLEEPER + .1, .02], [-SLEEPER - .1, .02], drawn);
    for (const left of [GAUGE, -GAUGE - HEAD]) {
      strip([left + HEAD, -.05], [left + HEAD, RAIL], 3);
      strip([left + HEAD, RAIL], [left, RAIL], 4);
      strip([left, RAIL], [left, -.05], 3);
    }
  }
  if (!index.length) return;
  const geometry = new THREE.BufferGeometry();
  for (const [name, list] of Object.entries({ position, normal, track })) geometry.setAttribute(name, new THREE.Float32BufferAttribute(list, 3));
  geometry.setIndex(index);
  return geometry;
}

// Draw the rails and sleepers round the camera. The ballast is part of the ground.
export function setupTracks({ scene, prepare, nearby, redraw }) {
  const cells = new Map();
  async function load(cell) {
    cells.set(cell, null);
    const [, tracks] = await readJson(`tiles/${cell.piece}/tracks_${cell.name}.js`, 'tracks'), geometry = shape(tracks);
    if (!geometry) return;
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(cell.x, 0, cell.z);
    mesh.receiveShadow = true;
    mesh.userData.kind = 'track';
    await prepare(mesh);
    cells.set(cell, mesh);
    scene.add(mesh);
    redraw();
  }
  return {
    update(eye) {
      const near = new Set(nearby(eye, FAR));
      for (const cell of near) if (!cells.has(cell)) load(cell).catch(console.error);
      for (const [cell, mesh] of cells) if (mesh) mesh.visible = near.has(cell);
    }
  };
}
