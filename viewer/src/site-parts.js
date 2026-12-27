import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { box } from './bikes/shapes.js';
import { join, pair, plate, post, shaft, stack } from './furniture.js';
import { linear } from './materials.js';

// Light parts of building sites, for many copies, in the same form as the street furniture. The front looks towards +z.
// Each geometry has one more attribute than the furniture. paint is 1 where a part takes the colour of its copy, and 0 elsewhere:
// the crane, the hoarding, the cabins, the cab of the lorry and the netting have it. Without a colour they are off-white.
// How the parts fit together:
//   crane      crane_base on the ground, crane_mast every 4 m from 1.4 m up, one of the crane_top parts on the last of them
//   hoarding   one panel every 2.4 m. Its face looks at the street, and the posts stand behind it.
//   scaffold   one bay every 2.4 m along a wall and every 2 m up. The wall is on the -z side. netting hangs before a bay.
//   form       one panel every 2.5 m round the top of a concrete core. The core is on the -z side.
//   cabin      any number beside and on top of each other. cabin_stairs leads to the second row.

const PAINT = 0xc4c4bc, STEEL = 0x2a2e31, DARK = 0x0c0e0f, BLACK = 0x050607, GLASS = 0x18262c, CONCRETE = 0x4e4b45, EARTH = 0x23170c,
  YELLOW = 0x9a5200, ORANGE = 0x9c2402, WOOD = 0x4a3216, PLY = 0x3a2410, BRICK = 0x4a1a0d, PALE = 0x74726b, WHITE = 0xc8c8c0, RUST = 0x2c120a, GALVANISED = 0x43484b;

// A bar with three or four sides and open ends, for lattices.
function rod(a, b, r = .05, sides = 3) {
  const [p, q] = [a, b].map(v => new THREE.Vector3(...v)), along = q.clone().sub(p).normalize();
  const side = new THREE.Vector3(0, 1, 0); if (Math.abs(along.y) > .9) side.set(1, 0, 0);
  side.cross(along).normalize(); const up = along.clone().cross(side), at = [];
  const corner = (v, j) => v.clone().addScaledVector(side, r * Math.cos((j + .5) * 2 * Math.PI / sides)).addScaledVector(up, r * Math.sin((j + .5) * 2 * Math.PI / sides));
  for (let j = 0; j < sides; j++) { const [m, n, o, t] = [corner(p, j), corner(p, j + 1), corner(q, j + 1), corner(q, j)]; at.push(m, n, o, m, o, t); }
  const shape = new THREE.BufferGeometry().setFromPoints(at); shape.computeVertexNormals(); return shape;
}
// A block from its side, a list of [z, y] that runs round it, with a width. For cabs, buckets and arms.
function block(side, x0, x1) {
  const shape = new THREE.ExtrudeGeometry(new THREE.Shape(side.map(([z, y]) => new THREE.Vector2(-z, y))), { depth: x1 - x0, bevelEnabled: false });
  return shape.rotateY(Math.PI / 2).translate(x0, 0, 0);
}
// A wheel on an axle along x.
const wheel = (x, z, r, w, sides = 10) => new THREE.CylinderGeometry(r, r, w, sides).rotateZ(Math.PI / 2).translate(x, r, z);
// Shapes below the origin: join pulls everything near the ground down, so build them high up and lower them.
const hung = (...parts) => join(...parts.map(([colour, glow, ...shapes]) => [colour, glow, ...shapes.map(s => s.translate(0, 100, 0))])).translate(0, -100, 0);

const craneBase = () => ({
  near: join([PAINT, 0, box(.5, .5, 6.4, 0, .45, 0).rotateY(Math.PI / 4), box(.5, .5, 6.4, 0, .45, 0).rotateY(-Math.PI / 4), ...pair(x => pair(z => box(.22, 1.2, .22, .9 * x, .9, .9 * z))),
    ...pair(x => pair(z => rod([2.1 * x, .7, 2.1 * z], [.9 * x, 1.4, .9 * z], .08)))], [CONCRETE, 0, ...pair(x => [box(1.1, 1.1, 5, 2.2 * x, .65, 0)]), ...pair(z => box(2.8, 1.1, 1.1, 0, .65, 1.9 * z))], [DARK, 0, box(6, .12, 6, 0, .06, 0)]),
  far: join([CONCRETE, 0, shaft([[0, 2.9], [1.2, 2.7]]), plate('y', 5.4, 5.4, 0, 1.2, 0)]),
  solid: [3, 3, 1.4]
});

function craneMast() {
  const w = .84, h = 4, bars = [];
  // On each side the slanting bars go to and fro in two steps.
  for (const turn of [0, 1, 2, 3]) for (const shape of [rod([-w, 0, w], [w, 2, w], .045), rod([w, 2, w], [-w, 4, w], .045), rod([-w, 2, w], [w, 2, w], .045), rod([-w, 4, w], [w, 4, w], .06)]) bars.push(shape.rotateY(turn * Math.PI / 2));
  return {
    near: join([PAINT, 0, ...pair(x => pair(z => rod([w * x, -.02, w * z], [w * x, h, w * z], .12, 4))), ...bars], [STEEL, 0, ...pair(x => [rod([.2 * x, 0, -.5], [.2 * x, h, -.5], .03)])]),
    far: join([PAINT, 0, ...pair(x => pair(z => shaft([[0, .1], [h, .1]], w * x, w * z, 3)))]),
    solid: [.95, .95, h]
  };
}

// The turning part of a crane, with its origin on top of the mast. The jib points towards +z.
const craneTop = long => () => {
  const y0 = 2.1, y1 = 3.6, w = .7, tail = -13.6, top = 9.4, n = Math.round(long / 3.7), step = (long - 1.4) / n, lattice = [];
  const mid = k => [0, k === n ? y0 + .5 : y1, 1.4 + k * step];
  for (let k = 0; k < n; k++) {
    const a = 1.4 + k * step, b = a + step, m = [0, y1 - (k === n - 1 ? .5 : 0), (a + b) / 2];
    lattice.push(...pair(x => [rod([w * x, y0, a], m, .045), rod(m, [w * x, y0, b], .045)]), rod([-w, y0, a], [w, y0, a], .045), rod([-w, y0, a], [w, y0, b], .035));
  }
  const at = .62 * long, hook = -8;
  return {
    near: hung([PAINT, 0, ...pair(x => [rod([w * x, y0, 0], [w * x, y0, long], .09, 4), rod([.62 * x, y0, tail], [.62 * x, y0, 0], .13, 4)]), rod([0, y1, 1.4 + step / 2], [0, y1, long - step * 1.5], .1, 4), ...lattice,
      // The head above the mast, and the bars that hold both arms.
      ...pair(x => [rod([.75 * x, 1, .75], [.12 * x, top, 0], .11, 4), rod([.75 * x, 1, -.75], [.12 * x, top, 0], .11, 4)]), ...[2.6, 4.9, 7].map((y, k) => box(1.3 - .38 * k, .1, 1.3 - .38 * k, 0, y, 0)),
      rod([0, top, 0], [0, y1, .36 * long], .05), rod([0, top, 0], [0, y1, .78 * long], .05), ...pair(x => [rod([.12 * x, top, 0], [.55 * x, y0, tail + 1.5], .05)]), stack([[.35, 1], [1.1, .95]])],
      [DARK, 0, stack([[-.05, 1.05], [.35, 1.1]]), box(1.2, .06, 13, 0, y0 + .02, -7), box(1.1, .9, 1.8, 0, y0 + .5, -8.6), box(.9, .28, 1.3, 0, y0 - .25, at)],
      [CONCRETE, 0, ...[0, 1, 2].map(k => box(1.3, 2.5, .75, 0, y0 - .5, tail + .5 + .85 * k))],
      [WHITE, 0, box(1.15, .5, 1.7, 1.5, .6, .9), box(1.2, .12, 1.8, 1.5, 2.25, .9)], [GLASS, 0, box(1.1, 1.4, 1.6, 1.5, 1.5, .9)],
      [BLACK, 0, ...pair(z => rod([0, y0 - .3, at + .3 * z], [0, hook, at + .12 * z], .025))], [YELLOW, 0, box(.35, .7, .5, 0, hook - .3, at)], [STEEL, 0, rod([0, hook - .6, at], [0, hook - 1.1, at], .06)],
      // Rails along the short arm.
      [GALVANISED, 0, ...pair(x => [rod([.6 * x, y0 + 1.05, tail], [.6 * x, y0 + 1.05, -1], .025)])]),
    far: hung([PAINT, 0, new THREE.CylinderGeometry(.42, .42, long, 3, 1, true).rotateX(Math.PI / 2).translate(0, y0 + .5, long / 2), box(1.2, .3, 13.6, 0, y0, -6.8), rod([0, 0, 0], [0, top, 0], .5), rod([0, top, 0], [0, y1, .78 * long], .06)],
      [CONCRETE, 0, shaft([[y0 - 1.8, .65, 1.25], [y0 + .75, .65, 1.25]], 0, tail + 1.3)]),
    solid: null
  };
};

function digger() {
  const track = x => block([[-1.75, .1], [1.75, .1], [2, .45], [1.75, .85], [-1.75, .85], [-2, .45]], x - .28, x + .28);
  return {
    near: join([DARK, 0, track(1.02), track(-1.02), box(1.5, .4, 1.6, 0, .75, 0), post([[.75, .95], [.75, 1.1]], 10)],
      [YELLOW, 0, block([[-2.05, 1.1], [.9, 1.1], [.9, 1.5], [-.4, 1.75], [-.5, 2.1], [-1.8, 2.1], [-2.05, 1.9]], -1.25, 1.25), box(1.02, .1, 1.62, .72, 3.02, .55), box(1, .55, 1.55, .72, 1.6, .5),
        // The boom bends in the middle. The arm hangs from its end.
        block([[.6, 1.4], [.9, 1.25], [2.6, 3.35], [4.75, 3.15], [4.85, 3.45], [2.5, 3.95], [2.2, 3.8]], -.42, -.1), block([[4.5, 3.75], [4.95, 3.6], [6.1, 1.5], [5.85, 1.35]], -.38, -.14)],
      [GLASS, 0, box(.94, 1.3, 1.5, .72, 2.35, .55)], [DARK, 0, ...pair(x => pair(z => box(.07, 1.3, .07, .72 + .47 * x, 2.35, .55 + .76 * z))), box(.7, .25, .5, -.6, 2.2, -1.3), rod([-.7, 2.1, -.9], [-.7, 2.7, -.9], .06, 4)],
      [GALVANISED, 0, ...pair(x => [rod([-.26 + .24 * x, 1.6, 1.2], [-.26 + .24 * x, 3.1, 2.5], .07, 4)]), rod([-.26, 4, 2.7], [-.26, 3.65, 4.8], .07, 4), rod([-.26, 3.3, 5.3], [-.26, 1.95, 6.2], .05, 4)],
      [STEEL, 0, block([[5.65, 1.55], [6.15, 1.6], [6.6, 1.05], [6.35, .25], [5.7, .35], [5.45, .8], [5.8, .6], [6.2, .65], [6.25, 1.05]], -.75, .25)]),
    far: join([DARK, 0, shaft([[0, 1.3, 1.9], [.85, 1.3, 1.9]])], [YELLOW, 0, shaft([[.9, 1.25, 1.45], [2.1, 1.25, 1.4]], 0, -.55), plate('y', 2.5, 2.8, 0, 2.1, -.55), rod([-.26, 1.4, .8], [-.26, 3.8, 3.4], .24), rod([-.26, 3.8, 3.4], [-.26, .8, 6.1], .22)], [GLASS, 0, shaft([[1.5, .5, .75], [3, .5, .75]], .72, .55)]),
    solid: [1.35, 2, 3.1]
  };
}

function tipper() {
  const axles = [2.75, 1.35, -2.2, -3.5];
  return {
    near: join([DARK, 0, box(.9, .3, 7.8, 0, .85, -.15), ...axles.flatMap(z => pair(x => [wheel(x * 1.02, z, .52, .34)])), box(2.4, .35, .3, 0, .6, 4.05), box(2.2, .6, .1, 0, .75, -4.15)],
      [GALVANISED, 0, ...axles.flatMap(z => pair(x => [plate(x > 0 ? 'x' : '-x', .42, .42, x * 1.2, .52, z)]))],
      [PAINT, 0, block([[2.35, 1.05], [4.15, 1.05], [4.2, 1.9], [3.98, 2.9], [2.35, 3]], -1.18, 1.18)],
      [GLASS, 0, plate('z', 2.1, .85, 0, 2.38, 4.13).rotateX(0), ...pair(x => [plate(x > 0 ? 'x' : '-x', .95, .75, x * 1.19, 2.35, 3.35)])], [WHITE, .4, ...pair(x => [box(.35, .2, .06, x * .9, 1.25, 4.2)])],
      // The body for the load: sloping ends, ribs on its sides, and earth in it.
      [STEEL, 0, block([[-4.25, 1.75], [-3.8, 1.15], [1.75, 1.15], [2.1, 2.75], [2.3, 2.95], [1.4, 2.95], [-4.3, 2.75]], -1.22, 1.22), ...[-3.4, -2.2, -1, .2, 1.2].flatMap(z => pair(x => [box(.08, 1.5, .14, x * 1.24, 2, z)])), box(2.5, .1, 2.2, 0, 3, 1.95)],
      [EARTH, 0, new THREE.SphereGeometry(1, 8, 3, 0, 2 * Math.PI, 0, Math.PI / 2).scale(1.1, .45, 2.5).translate(0, 2.75, -1.35)]),
    far: join([DARK, 0, box(2.3, 1.1, 7.6, 0, .55, -.1)], [PAINT, 0, shaft([[1.05, 1.18, .9], [2.95, 1.18, .85]], 0, 3.25), plate('y', 2.36, 1.75, 0, 2.95, 3.25)], [GLASS, 0, plate('z', 2.1, .85, 0, 2.38, 4.2)], [STEEL, 0, shaft([[1.1, 1.22, 2.95], [2.85, 1.24, 3.2]], 0, -1.1), plate('y', 2.4, 6.3, 0, 2.85, -1.1)]),
    solid: [1.25, 4.25, 3]
  };
}

// The door and the windows look towards +z.
const cabin = () => ({
  near: join([PAINT, 0, box(7.1, 2.3, 2.4, 0, 1.3, 0), box(7.2, .16, 2.5, 0, .15, 0), box(7.2, .16, 2.5, 0, 2.52, 0), ...pair(x => pair(z => box(.14, 2.5, .14, 3.53 * x, 1.3, 1.18 * z)))],
    [STEEL, 0, box(.95, 2.05, .05, -2.6, 1.28, 1.21), ...[-.3, 2].map(x => box(1.7, 1.15, .05, x, 1.55, 1.21)), box(.04, .14, .08, -2.25, 1.2, 1.24)], [GLASS, .25, ...[-.3, 2].map(x => box(1.5, .95, .06, x, 1.55, 1.215)), plate('x', 1, .8, 3.56, 1.6, 0)]),
  far: join([PAINT, 0, shaft([[0, 3.6, 1.25], [2.6, 3.6, 1.25]]), plate('y', 7.2, 2.5, 0, 2.6, 0)], [GLASS, .25, plate('z', 4, .95, .85, 1.55, 1.27)], [STEEL, 0, plate('z', .95, 2.05, -2.6, 1.28, 1.27)]),
  solid: [3.6, 1.25, 2.6]
});

// It climbs towards +x along the front of the cabins, to a landing before the door of the second row.
function cabinStairs() {
  const n = 9, high = 2.62, z = .5, steps = Array.from({ length: n }, (_, k) => box(.3, .05, .9, -2.4 + .27 * k, high * (k + 1) / (n + 1), z));
  const rails = [.02, .98].flatMap(q => [rod([-2.6, 1, q], [0, high + 1, q], .025), rod([-2.6, .1, q], [0, high, q], .06, 4)]);
  return {
    near: join([GALVANISED, 0, ...steps, ...rails, box(1.6, .06, 1, .8, high, z), ...[.05, 1.55].map(x => rod([x, 0, .96], [x, high + 1, .96], .04, 4)), rod([0, high + 1, .98], [1.6, high + 1, .98], .025), rod([0, high + .5, .98], [1.6, high + .5, .98], .02), rod([1.58, high + 1, 0], [1.58, high + 1, .98], .025)]),
    far: join([GALVANISED, 0, box(1.6, .08, 1, .8, high, z), rod([-2.6, .1, z], [0, high, z], .22), rod([1.5, 0, .9], [1.5, high, .9], .05)]),
    solid: null
  };
}

const hoarding = () => ({
  near: join([PAINT, 0, box(2.4, 2.36, .025, 0, 1.2, 0), box(2.4, .04, .09, 0, 2.39, -.02)], [WOOD, 0, ...pair(x => [box(.09, 2.3, .09, .6 * x, 1.15, -.06)]), ...[.45, 1.9].map(y => box(2.4, .09, .045, 0, y, -.035))]),
  far: join([PAINT, 0, plate('z', 2.4, 2.4, 0, 1.2, .01), plate('-z', 2.4, 2.4, 0, 1.2, -.01)]),
  solid: [1.2, .06, 2.4]
});

// Two leaves of steel mesh, shut, 8 m wide.
function gate() {
  const bars = pair(x => [...Array.from({ length: 17 }, (_, k) => rod([x * (.22 + .22 * k), .25, 0], [x * (.22 + .22 * k), 2.3, 0], .012)), ...[.2, 1.25, 2.35].map(y => box(3.8, .07, .06, 2 * x, y, 0)),
    ...[.1, 3.88].map(q => box(.07, 2.2, .06, q * x, 1.27, 0)), rod([.12 * x, 2.3, 0], [3.85 * x, .22, 0], .03)]);
  return {
    near: join([GALVANISED, 0, ...bars], [STEEL, 0, ...pair(x => [box(.2, 3, .2, 4 * x, 1.5, 0), box(.26, .05, .26, 4 * x, 3.02, 0)])], [ORANGE, 0, ...pair(x => [box(1.2, .35, .02, 2 * x, 1.6, .04)])]),
    far: join([STEEL, 0, ...pair(x => [shaft([[0, .1], [3, .1]], 4 * x, 0, 3)])], [GALVANISED, 0, ...pair(x => [...[.2, 1.25, 2.35].map(y => plate('z', 3.8, .09, 2 * x, y, 0)), plate('-z', 3.8, .09, 2 * x, 2.35, 0)]), ...pair(x => [plate('z', .06, 2.2, 1.3 * x, 1.27, 0), plate('z', .06, 2.2, 2.6 * x, 1.27, 0)])]),
    solid: [4.1, .1, 3]
  };
}

// The posts stand at x = 0, so that the next bay closes this one. One bay is 2.4 m long, 1.3 m deep and 2 m high.
const scaffold = () => ({
  near: join([GALVANISED, 0, ...[0, 1.3].map(z => rod([0, 0, z], [0, 2, z], .03, 4)), ...[0, 1.3].map(z => rod([0, 1.92, z], [2.4, 1.92, z], .025)), rod([0, 1.88, -.1], [0, 1.88, 1.4], .025), ...[.5, 1].map(y => rod([0, y, 1.34], [2.4, y, 1.34], .022)), rod([0, 0, 1.36], [2.4, 2, 1.36], .022)],
    [WOOD, 0, box(2.4, .05, 1.15, 1.2, 1.97, .65), box(2.4, .2, .03, 1.2, .12, 1.28)]),
  far: join([GALVANISED, 0, ...[0, 1.3].map(z => shaft([[0, .035], [2, .035]], 0, z, 3)), plate('z', 2.4, .05, 1.2, 1, 1.32)], [WOOD, 0, box(2.4, .09, 1.2, 1.2, 1.96, .65)]),
  solid: null
});
// A sheet of 2.4 by 2 m before a bay. The page draws its fine holes.
const netting = () => {
  const at = [[0, 0], [.6, .04], [1.2, .055], [1.8, .04], [2.4, 0]], sheet = [];
  for (let k = 0; k < 4; k++) { const [[a, p], [b, q]] = [at[k], at[k + 1]], m = [[a, 0, p], [b, 0, q], [b, 2, q], [a, 2, p]].map(([x, y, z]) => new THREE.Vector3(x, y, z + 1.4)); sheet.push(m[0], m[1], m[2], m[0], m[2], m[3], m[0], m[2], m[1], m[0], m[3], m[2]); }
  const shape = new THREE.BufferGeometry().setFromPoints(sheet); shape.computeVertexNormals();
  return { near: hung([PAINT, 0, shape]), far: hung([PAINT, 0, plate('z', 2.4, 2, 1.2, 1, 1.42), plate('-z', 2.4, 2, 1.2, 1, 1.42)]), solid: null };
};

// The rail at the edge of a new floor, 2.4 m long.
const edgeScreen = () => ({
  near: join([ORANGE, 0, box(2.4, .86, .02, 0, .62, 0)], [DARK, 0, ...pair(x => [box(.05, 1.15, .05, 1.17 * x, .57, -.04)]), box(2.4, .04, .04, 0, 1.08, -.03)]),
  far: join([ORANGE, 0, plate('z', 2.4, .9, 0, .62, 0), plate('-z', 2.4, .9, 0, .62, 0)]),
  solid: null
});

// It climbs with the core. The origin is the top of the finished concrete, and a platform hangs below it.
const form = () => ({
  near: hung([ORANGE, 0, box(2.48, 3.6, .1, 0, 1.6, .06), ...[-.8, 0, .8].map(x => box(.12, 3.5, .16, x, 1.6, .18))], [STEEL, 0, ...[.4, 1.6, 2.8].map(y => box(2.48, .14, .12, 0, y, .3)), ...pair(x => [rod([.9 * x, -1.5, .1], [.9 * x, -.2, 1.5], .05), rod([.9 * x, -2.2, .1], [.9 * x, -.2, .1], .05)])],
    [PLY, 0, box(2.5, .07, 1.5, 0, -.2, .85), box(2.5, .07, 1, 0, 2.6, .75)], [YELLOW, 0, ...[.35, .9].map(y => rod([-1.25, y, 1.55], [1.25, y, 1.55], .03)), ...[3.1, 3.65].map(y => rod([-1.25, y, 1.22], [1.25, y, 1.22], .03)), ...pair(x => [rod([1.2 * x, -.2, 1.55], [1.2 * x, .95, 1.55], .03), rod([1.2 * x, 2.6, 1.22], [1.2 * x, 3.7, 1.22], .03)])]),
  far: hung([ORANGE, 0, box(2.5, 3.6, .2, 0, 1.6, .1)], [PLY, 0, box(2.5, .1, 1.5, 0, -.2, .85), box(2.5, .1, 1, 0, 2.6, .75)]),
  solid: null
});

// The top of a column that still has to grow.
const starter = () => ({
  near: join([CONCRETE, 0, box(.45, .3, .45, 0, .15, 0)], [RUST, 0, ...[-1, 0, 1].flatMap(x => [-1, 0, 1].filter(z => x || z).map(z => rod([.17 * x, .3, .17 * z], [.17 * x, 1.5, .17 * z], .018)))]),
  far: join([RUST, 0, shaft([[0, .19], [1.4, .19]], 0, 0, 3)]),
  solid: null
});

const heap = () => {
  // A mound with two tops and a ragged foot. The numbers are made up, but the same for every copy.
  const rings = [[1, 0], [.86, .35], [.6, 1.15], [.33, 1.85], [.12, 2.2]], sides = 14, bump = (k, j) => 1 + .13 * Math.sin(j * 2.3 + k) + .08 * Math.sin(j * 5.1 + 2 * k);
  const build = (every, count) => {
    const rows = rings.filter((_, k) => k % every === 0).map(([r, y], k) => Array.from({ length: count }, (_, j) => { const a = 2 * Math.PI * j / count, q = bump(k * every, j * sides / count); return new THREE.Vector3(3.6 * r * q * Math.cos(a) + .5 * y, y * (1 + .1 * Math.cos(a)), -2.7 * r * q * Math.sin(a)); }));
    const at = []; rows.slice(1).forEach((top, k) => rows[k].forEach((_, j) => { const [a, b, c, d] = [rows[k][j], rows[k][(j + 1) % count], top[(j + 1) % count], top[j]]; at.push(a, b, c, a, c, d); }));
    const end = rows.at(-1), tip = end.reduce((s, p) => s.add(p), new THREE.Vector3()).divideScalar(count); tip.y += .08; end.forEach((p, j) => at.push(p, end[(j + 1) % count], tip));
    const shape = mergeVertices(new THREE.BufferGeometry().setFromPoints(at)); shape.computeVertexNormals(); return shape;
  };
  return { near: join([EARTH, 0, build(1, sides)]), far: join([EARTH, 0, build(2, 7)]), solid: [3, 2.3, 1.6] };
};

const planks = () => ({
  near: join([DARK, 0, ...[-1.1, 0, 1.1].map(x => box(.1, .1, 1.3, x, .05, 0))], [WOOD, 0, ...[0, 1, 2, 3].flatMap(k => [-.42, 0, .42].map((z, j) => box(3 - .12 * ((k + j) % 3), .26, .4, .04 * ((k * 2 + j) % 3), .24 + .3 * k, z)))], [DARK, 0, ...[1, 2, 3].map(k => box(.08, .04, 1.25, -1 + .9 * (k % 2), .09 + .3 * k, 0))]),
  far: join([WOOD, 0, shaft([[0, 1.5, .62], [1.25, 1.45, .62]]), plate('y', 2.9, 1.24, 0, 1.25, 0)]),
  solid: [1.5, .65, 1.25]
});
const bricks = () => ({
  near: join([WOOD, 0, ...pair(x => [box(1.2, .12, 1.1, .75 * x, .06, 0)])], [BRICK, 0, ...pair(x => [box(1.1, .95, 1, .75 * x, .6, 0)]), box(1.1, .5, 1, -.75, 1.33, 0)], [WHITE, 0, ...pair(x => [-.25, .25].map(z => box(1.12, .97, .03, .75 * x, .6, z))), box(1.02, .03, .03, -.75, 1.59, 0)]),
  far: join([BRICK, 0, shaft([[0, 1.3, .5], [1.05, 1.3, .5]]), plate('y', 2.6, 1, 0, 1.05, 0), box(1.1, .5, 1, -.75, 1.33, 0)]),
  solid: [1.35, .55, 1.5]
});
const pipes = () => {
  const at = [[-.45, 0], [0, 0], [.45, 0], [-.22, .39], [.22, .39], [0, .78]];
  return {
    near: join([PALE, 0, ...at.map(([z, y]) => new THREE.CylinderGeometry(.21, .21, 3, 9, 1, true).rotateZ(Math.PI / 2).translate(0, .33 + y, z))], [DARK, 0, ...at.flatMap(([z, y]) => pair(x => [new THREE.CircleGeometry(.205, 8).rotateY(x * Math.PI / 2).translate(1.47 * x, .33 + y, z)])), ...pair(x => [box(.12, .12, 1.4, 1 * x, .06, 0), ...pair(z => box(.1, .7, .08, x, .4, .7 * z))])]),
    far: join([PALE, 0, skinTent(1.5, .68, 1.3)]),
    solid: [1.5, .7, 1.3]
  };
};
// A long tent, for a pile from afar.
function skinTent(half, deep, high) {
  const p = [[-half, 0, deep], [half, 0, deep], [half, high, .1], [-half, high, .1], [-half, 0, -deep], [half, 0, -deep], [half, high, -.1], [-half, high, -.1]].map(v => new THREE.Vector3(...v)), at = [];
  for (const [a, b, c, d] of [[0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 6, 2], [4, 0, 3, 7], [3, 2, 6, 7]]) at.push(p[a], p[b], p[c], p[a], p[c], p[d]);
  const shape = new THREE.BufferGeometry().setFromPoints(at); shape.computeVertexNormals(); return shape;
}
const steel = () => ({
  near: join([WOOD, 0, ...[-1.1, 1.1].map(x => box(.12, .12, 1.3, x, .06, 0))], [RUST, 0, ...[-.45, 0, .45].flatMap(z => [box(3, .03, .3, .05 * z, .15, z), box(3, .26, .03, .05 * z, .29, z), box(3, .03, .3, .05 * z, .43, z)]), ...Array.from({ length: 7 }, (_, k) => rod([-1.45 + .05 * (k % 3), .52 + .05 * (k % 2), -.3 + .1 * k], [1.4 + .05 * (k % 2), .52 + .05 * (k % 2), -.3 + .1 * k], .03, 4))]),
  far: join([RUST, 0, box(3, .45, 1.2, 0, .3, 0)]),
  solid: [1.5, .65, .6]
});

// The steel wall of a pit. The front looks into the pit. One panel is 2.4 m wide and 5 m high, from the bottom of the pit up.
const sheetPile = () => {
  const line = [[-1.2, 0], [-1, 0], [-.8, -.3], [-.4, -.3], [-.2, 0], [.2, 0], [.4, -.3], [.8, -.3], [1, 0], [1.2, 0]], at = [];
  for (let k = 0; k < line.length - 1; k++) { const [[a, p], [b, q]] = [line[k], line[k + 1]], m = [[a, 0, p], [b, 0, q], [b, 5, q], [a, 5, p]].map(v => new THREE.Vector3(...v)); at.push(m[0], m[1], m[2], m[0], m[2], m[3], m[0], m[2], m[1], m[0], m[3], m[2]); }
  const shape = new THREE.BufferGeometry().setFromPoints(at); shape.computeVertexNormals();
  return { near: join([RUST, 0, shape], [STEEL, 0, box(2.4, .35, .35, 0, 3.6, .2)]), far: join([RUST, 0, plate('z', 2.4, 5, 0, 2.5, 0), plate('-z', 2.4, 5, 0, 2.5, -.01)]), solid: [1.2, .2, 5] };
};

const makers = { crane_base: craneBase, crane_mast: craneMast, crane_top_28: craneTop(28), crane_top_38: craneTop(38), crane_top_48: craneTop(48), digger, tipper, cabin, cabin_stairs: cabinStairs,
  hoarding, gate, scaffold, netting, edge_screen: edgeScreen, form, starter, heap, planks, bricks, pipes, steel, sheet_pile: sheetPile };

// The painted faces are those in the colour of the paint.
function painted(shape) {
  const colour = shape.attributes.color, tint = linear(PAINT).toArray();
  const paint = Float32Array.from({ length: colour.count }, (_, i) => tint.every((v, k) => Math.abs(colour.getComponent(i, k) - v) < 1e-4) ? 1 : 0);
  return shape.setAttribute('paint', new THREE.Float32BufferAttribute(paint, 1));
}
export const createSiteParts = () => Object.fromEntries(Object.entries(makers).map(([kind, make]) => {
  const { near, far, solid } = make();
  return [kind, { near: painted(near), far: painted(far), solid }];
}));
