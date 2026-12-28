import * as THREE from 'three';
import { linear, sky } from './materials.js';
import { read } from './read.js';

const PAINTS = [0x8c1208, 0xa86a00, 0x9a9a94, 0x14406a].map(hex => linear(hex).toArray());
// The mast starts on its base. The jib starts here, from where the mast ends: how high, and how far in front.
const BASE = 1.4, RISE = 2.1, ROOT = 1.4;

// From afar a crane is a few lines. None gets thinner than a pixel. It gets fainter instead, so that cranes stay in the skyline
// and do not flicker. from and to are the ends, and wide is the width in metres, with how dense the lattice is.
function lineMaterial(near) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendEquationAlpha: THREE.MaxEquation,
    uniforms: { ...sky, pixel: { value: .001 }, near: { value: near } },
    vertexShader: `
      attribute vec3 from, to, paint, foot;
      attribute vec2 wide;
      uniform float pixel, near;
      varying vec4 tint;
      void main() {
        vec3 spot = mix(from, to, position.y), sight = cameraPosition - spot, along = to - from;
        float away = length(sight), reach = .5 * max(wide.x, 1.5 * pixel * away);
        vec3 side = normalize(cross(along, sight) + vec3(.00001, 0, 0));
        // Near the camera the real lattice takes over.
        float shown = step(near, distance(cameraPosition.xz, foot.xz));
        // Half of a lattice lies in its own shade. Pale paint would else be lost before the sky.
        vec3 dim = paint * (1.0 - .6 * smoothstep(.45, .6, dot(paint, vec3(.2, .7, .1))));
        tint = vec4(dim, shown * wide.y * wide.x / (2.0 * reach) * exp(-away / 9000.0));
        gl_Position = projectionMatrix * viewMatrix * vec4(spot + side * reach * position.x * shown, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 horizon, zenith, sunshine;
      varying vec4 tint;
      void main() {
        if (tint.a < .01) discard;
        gl_FragColor = vec4(tint.rgb * (horizon * .35 + zenith * .25 + sunshine * .16), tint.a);
      }
    `
  });
}

// All tower cranes of the map, from one small file. Close to the camera they are made of the parts in site-parts.js.
export function setupCranes({ scene, west, north, near, renew }) {
  let cranes = [];
  read('tiles/cranes.js', 'cranes').then(rows => {
    cranes = rows.map(([x, y, z, height, jib, angle, colour]) => {
      const spot = Math.abs(Math.round(7 * x + 13 * z)), sections = Math.round((height - BASE - RISE) / 3), bays = Math.max(4, Math.round((jib - ROOT - 1.2) / 4));
      // Most jibs in London slant up, because they may not swing over the neighbours.
      const crane = { x: x - west, y, z: z - north, turn: Math.PI / 2 - angle, sections, bays, tilt: spot % 10 < 7 ? (50 + spot % 21) * Math.PI / 180 : 0, colour: PAINTS[colour % 4], spot };
      crane.top = y + BASE + 3 * sections;
      return crane;
    });
    const lists = { from: [], to: [], wide: [], paint: [], foot: [] };
    const line = (crane, from, to, wide, dense) => {
      for (const [name, value] of Object.entries({ from, to, wide: [wide, dense], paint: crane.colour, foot: [crane.x, crane.y, crane.z] })) lists[name].push(...value);
    };
    for (const crane of cranes) {
      const { x, z, y, top, tilt, bays } = crane, long = 4 * bays + 1.2, high = top + RISE + .7;
      const ahead = (far, up) => [x + far * Math.sin(crane.turn), up, z + far * Math.cos(crane.turn)];
      line(crane, [x, y, z], [x, top + 1, z], 1.9, .75);
      const tip = tilt ? ahead(ROOT + long * Math.cos(tilt), high + long * Math.sin(tilt)) : ahead(ROOT + long, high);
      line(crane, ahead(ROOT, high), tip, 1.5, .7);
      line(crane, ahead(0, top + RISE), ahead(tilt ? -7 : -14, top + RISE), 1.6, .8);
      line(crane, [x, top, z], ahead(tilt ? -3.4 : 0, top + 9.3), .9, .6);
      line(crane, ahead(tilt ? -3.4 : 0, top + 9.3), tilt ? tip : ahead(17.4, high), .12, 1);
    }
    const shape = new THREE.InstancedBufferGeometry();
    shape.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
    shape.setIndex([0, 1, 2, 0, 2, 3]);
    for (const [name, list] of Object.entries(lists)) shape.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(list), name === 'wide' ? 2 : 3));
    const lines = new THREE.Mesh(shape, lineMaterial(near));
    lines.frustumCulled = false;
    lines.raycast = () => {};
    lines.onBeforeRender = (renderer, _, camera) => {
      lines.material.uniforms.pixel.value = 2 * Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) / renderer.getDrawingBufferSize(new THREE.Vector2()).y;
    };
    if (cranes.length) scene.add(lines);
    renew();
  }).catch(console.error);
  function parts({ x, y, z, turn, sections, bays, tilt, colour, top, spot }) {
    const at = (kind, up, ahead = 0, more) => ({ kind, things: [{ x: x + ahead * Math.sin(turn), y: up, z: z + ahead * Math.cos(turn), turn, colour, ...more }] });
    const found = [at('crane_base', y), at(tilt ? 'crane_top_luffing' : 'crane_top', top)];
    for (let i = 0; i < sections; i++) found.push(at('crane_mast', y + BASE + 3 * i));
    // A section has its bars above its own origin. Turned about the foot of the jib, that origin moves back.
    const [sin, cos] = [Math.sin(tilt), Math.cos(tilt)], along = far => [top + RISE + far * sin - RISE * cos, ROOT + far * cos + RISE * sin];
    for (let i = 0; i <= bays; i++) found.push(at(i < bays ? 'crane_jib' : 'crane_tip', ...along(4 * i), { tilt }));
    const end = 4 * bays + 1.2;
    found.push(tilt ? at('crane_hook', top + end * sin, ROOT + end * cos) : at('crane_hook', top, ROOT + 6 + spot % Math.round(end - 8)));
    return found;
  }
  const close = (point, reach) => cranes.filter(({ x, z }) => Math.hypot(x - point.x, z - point.z) < reach);
  return {
    near: eye => close(eye, near).flatMap(parts),
    sides: (point, reach) => close(point, reach).flatMap(({ x, y, z, top }) => [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]].map(([a, b, c, d]) => [x + a, z + b, x + c, z + d, y, top + 9]))
  };
}
