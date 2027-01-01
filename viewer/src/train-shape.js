import * as THREE from 'three';
import { linear } from './materials.js';

// A car faces +z, with +x to its left and y measured from rail level. DOORS gives the double door centres.
// SINGLES are closed in the shared body. To animate them, call carShape(false) and place one leaf at each
// centre, sliding towards z = 0. Omit the cab-end single on driving cars. All doors slide outside the shell.
export const CAR = 17.77, PITCH = 18.02, CARS = 6, FLOOR = .98, DOORS = [-3.15, 3.15], LEAF = .703, SIDE = 1.294;
export const SINGLES = [-7.97, 7.97];

export const paint = (hex, rough = .7, metal = 0, lamp = 0) => ({ colour: linear(hex).toArray(), finish: [255 * rough, 255 * metal, lamp, 0] });
const LINING = { colour: [.034, .031, .029], finish: [184, 0, 0, 0] }, STEEL = { colour: [.319, .319, .319], finish: [184, 89, 0, 0] },
  WOOD = { colour: [.067, .036, .023], finish: [184, 0, 0, 0] }, LAMP = { colour: [1, 1, .94], finish: [184, 0, 60, 0] };
const BODY = paint(0xcacac4, .45), DOOR = paint(0xbe060a, .42), BLUE = paint(0x020932), INSIDE = paint(0xcac7b5),
  FLOORING = paint(0x22232a, .9), SEAT = paint(0x050d34, .95), POLE = paint(0x02083b, .4), DARK = paint(0x050608),
  SCREEN = paint(0x020509, .15), RED = paint(0xc01008, .5, 0, 60), TRIM = paint(0x505359), ROOFING = paint(0x777872),
  THREAD = [paint(0x13469a), paint(0x561236), paint(0x386579)];

// Collect flat faces, with the attributes that models.js reads.
export function collect() {
  const position = [], normal = [], color = [], finish = [], index = [], a = new THREE.Vector3(), b = new THREE.Vector3();
  // The corners run anticlockwise, seen from the front.
  function face(corners, { colour, finish: look }, normals) {
    const first = position.length / 3;
    a.fromArray(corners[1]).sub(b.fromArray(corners[0]));
    b.fromArray(corners[2]).sub(new THREE.Vector3(...corners[0]));
    a.cross(b).normalize();
    for (const [i, corner] of corners.entries()) {
      position.push(...corner);
      if (normals) normal.push(...normals[i]);
      else normal.push(a.x, a.y, a.z);
      color.push(...colour.map(c => c * 65535), 65535);
      finish.push(...look);
    }
    for (let i = 2; i < corners.length; i++) index.push(first, first + i - 1, first + i);
  }
  function box(x0, x1, y0, y1, z0, z1, look) {
    face([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], look);
    face([[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]], look);
    face([[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]], look);
    face([[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]], look);
    face([[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], look);
    face([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], look);
  }
  function geometry() {
    const shape = new THREE.BufferGeometry();
    shape.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
    shape.setAttribute('normal', new THREE.Float32BufferAttribute(normal, 3));
    shape.setAttribute('color', new THREE.Uint16BufferAttribute(color, 4, true));
    shape.setAttribute('finish', new THREE.Uint8BufferAttribute(finish, 4, true));
    shape.setIndex(index);
    return shape;
  }
  return { face, box, geometry };
}

// The running tunnel and platform set the floor. Raise the crown above scale for standing passengers.
const END = CAR / 2, SILL = 1.82, TOP = 2.46;
const both = half => [...half, ...half.slice(0, -1).reverse().map(([x, y]) => [-x, y])];
const ROOF = both([[1.27, TOP], [1.24, 2.59], [1.105, 2.74], [.96, 2.87], [.74, 2.97], [.46, 3.04], [0, 3.08]]);
const CEILING = both([[1.13, 2.68], [1.04, 2.72], [.84, 2.81], [.54, 2.93], [0, 2.97]]);
const span = (s, a, b) => s > 0 ? [a, b] : [-b, -a];
const outer = SINGLES[1] - LEAF / 2, inner = DOORS[1] + LEAF, centre = DOORS[1] - LEAF;
const BAYS = [[-outer, -inner, 2], [-centre, centre, 3], [inner, outer, 2]];

// Solid boxes in box() order, [x0, x1, y0, y1, z0, z1]. The short folded cushions leave standing space.
export const SEATS = [], POLES = [], DIVIDERS = [];
for (const s of [-1, 1]) for (const [a, b] of BAYS) {
  const split = a + (b - a) / 4;
  if (a * b > 0) SEATS.push([...span(s, 1.04, 1.19), FLOOR, 1.89, a + .09, split]);
  SEATS.push([...span(s, .71, 1.19), FLOOR, 1.89, a * b > 0 ? split : a + .09, b - .09]);
  for (const z of [a + .06, b - .06]) {
    DIVIDERS.push([...span(s, .72, 1.19), FLOOR, 2.18, z - .025, z + .025]);
    POLES.push([s * .69 - .018, s * .69 + .018, FLOOR, 2.85, z - .018, z + .018]);
  }
}

// Extrude a section along the car, averaging the normals at each bend.
export function sweep(face, path, from, to, look) {
  const normals = path.map(([x, y], i) => {
    const [a, b] = path[i - 1] ?? [x, y], [c, d] = path[i + 1] ?? [x, y], length = Math.hypot(d - b, c - a);
    return [(d - b) / length, (a - c) / length, 0];
  });
  for (let i = 1; i < path.length; i++) {
    const a = path[i - 1], b = path[i], u = normals[i - 1], v = normals[i];
    face([[...a, to], [...a, from], [...b, from], [...b, to]], look, [u, u, v, v]);
  }
}

// Round stock along y, z or x.
export function rod(face, axis, x, y, z, radius, length, look) {
  const point = (a, b, c) => axis === 'y' ? [x + b, y + c, z + a] : axis === 'z' ? [x + a, y + b, z + c] : [x + c, y + a, z + b];
  const count = radius > .1 ? 16 : 8;
  for (let i = 0; i < count; i++) {
    const a = i * 2 * Math.PI / count, b = (i + 1) * 2 * Math.PI / count;
    const at = (angle, t) => point(radius * Math.cos(angle), radius * Math.sin(angle), t);
    const n = angle => point(Math.cos(angle), Math.sin(angle), 0).map((v, j) => v - [x, y, z][j]);
    face([at(a, 0), at(b, 0), at(b, length), at(a, length)], look, [n(a), n(b), n(b), n(a)]);
  }
}

function leaf({ box }, x, z) {
  const half = LEAF / 2;
  const panel = (a, b, low, high, look) => box(x - .02, x + .02, low, high, z + a, z + b, look);
  panel(-half, half, FLOOR, 1.65, DOOR);
  panel(-half, half, 2.49, z ? 2.56 : 2.61, DOOR);
  panel(-.23, .23, 1.65, 1.69, DARK);
  panel(-.23, .23, 2.45, 2.49, DARK);
  for (const s of [-1, 1]) {
    panel(...span(s, .23, half - .009), 1.65, 2.49, DOOR);
    panel(...span(s, .196, .23), 1.65, 2.49, DARK);
    panel(...span(s, half - .009, half), 1.65, 2.49, DARK);
    for (const y of [1.69, 2.41]) panel(...span(s, .176, .196), y, y + .04, DARK);
  }
}

export function leafShape() {
  const shape = collect();
  leaf(shape, 0, 0);
  return shape.geometry();
}

export function carShape(fixedSingles = true) {
  const shape = collect(), { face, box, geometry } = shape;
  box(-1.18, 1.18, .85, FLOOR, -END, END, FLOORING);
  for (const z of DOORS) box(-1.27, 1.27, FLOOR - .01, FLOOR + .001, z - .82, z + .82, DARK);
  for (const z of [-3, -1, 1, 3]) box(-1.05, 1.05, .41, .85, z - .93, z + .93, DARK);
  for (const z of [-5.562, 5.562]) {
    box(-.96, .96, .38, .8, z - 1.38, z + 1.38, DARK);
    for (const s of [-1, 1]) {
      box(...span(s, .94, 1.06), .29, .49, z - 1.34, z + 1.34, TRIM);
      for (const axle of [z - 1.025, z + 1.025]) {
        const [x, end] = span(s, .67, .81);
        rod(face, 'x', x, .385, axle, .385, end - x, STEEL);
        for (const side of [-1, 1]) face(Array.from({ length: 16 }, (_, i) => {
          const a = side * i * Math.PI / 8;
          return [side > 0 ? end : x, .385 + .385 * Math.cos(a), axle + .385 * Math.sin(a)];
        }), DARK);
        box(...span(s, .8, 1.1), .25, .53, axle - .14, axle + .14, TRIM);
      }
    }
  }
  sweep(face, ROOF.slice(2, -2), -END, END, ROOFING);
  sweep(face, CEILING.toReversed(), -END, END, INSIDE);
  for (const s of [-1, 1]) {
    const z = s * END, wall = [[-1.27, .85, z], [1.27, .85, z], ...ROOF.map(([x, y]) => [x, y, z])];
    face(s > 0 ? wall : wall.toReversed(), TRIM);
    const back = wall.map(([x, y]) => [x, y, z - .045 * s]);
    face(s > 0 ? back.reverse() : back, INSIDE);
    const end = (x, y, top, depth, look) => box(-x, x, y, top, ...span(s, END - depth, END - .04), look);
    end(.39, FLOOR, 2.83, .06, TRIM);
    end(.36, FLOOR, 2.8, .07, BODY);
    end(.25, 1.8, 2.62, .08, DARK);
    end(.22, 1.83, 2.59, .09, SCREEN);
    box(-.25, .25, .46, .7, ...span(s, END, PITCH / 2), DARK);
    for (const x of [-.47, .47]) box(x - .05, x + .05, .96, 2.67, ...span(s, END, END + .09), DARK);

    const shoulder = [[1.27, TOP], [1.25, 2.56], [1.17, 2.68], [1.105, 2.74]].map(([x, y]) => [s * x, y]);
    sweep(face, s > 0 ? shoulder.slice(2) : shoulder.slice(2).reverse(), -END, END, BODY);
    const side = (a, b, y, top, from, to, look) => box(...span(s, a, b), y, top, from, to, look);
    side(1.18, 1.27, .78, FLOOR - .002, -END, END, BLUE);
    side(1.13, 1.17, 2.68, 2.69, -END, END, BODY);
    for (const z of DOORS) {
      side(1.26, 1.42, FLOOR - .06, FLOOR, z - LEAF, z + LEAF, STEEL);
      const track = [[1.27, 2.61], [1.21, 2.68], [1.13, 2.68]].map(([x, y]) => [s * x, y]);
      sweep(face, s > 0 ? track : track.reverse(), z - LEAF, z + LEAF, TRIM);
      side(1.25, 1.27, 2.6, 2.61, z - LEAF, z + LEAF, DARK);
    }
    for (const z of SINGLES) {
      side(1.13, 1.24, 2.56, 2.61, z - LEAF / 2, z + LEAF / 2, TRIM);
      side(1.13, 1.17, 2.61, 2.68, z - LEAF / 2, z + LEAF / 2, BODY);
    }
    for (const z of SINGLES) if (fixedSingles) leaf(shape, s * SIDE, z);
    for (const [a, b, count] of [[-END, -outer - LEAF, 0], ...BAYS, [outer + LEAF, END, 0]]) {
      sweep(face, s > 0 ? shoulder.slice(0, 3) : shoulder.slice(0, 3).reverse(), a, b, BODY);
      side(1.18, 1.27, FLOOR, 1.1, a, b, BLUE);
      side(1.19, 1.27, 1.1, count ? SILL : TOP, a, b, BODY);
      side(1.13, 1.17, TOP, 2.68, a, b, INSIDE);
      if (!count) continue;
      side(1.175, 1.195, FLOOR, SILL, a, b, INSIDE);
      side(1.17, 1.27, SILL, SILL + .055, a, b, DARK);
      side(1.17, 1.27, TOP - .05, TOP, a, b, DARK);
      for (let i = 0; i <= count; i++) {
        const z = a + i * (b - a) / count, w = i && i < count ? .045 : .16;
        side(1.17, 1.27, SILL + .055, TOP - .05, Math.max(a, z - w), Math.min(b, z + w), DARK);
        side(1.16, 1.17, SILL, TOP, Math.max(a, z - w), Math.min(b, z + w), INSIDE);
      }
      side(1.135, 1.18, 1.79, 1.83, a, b, BODY);
      side(1.105, 1.13, 2.55, 2.655, a, b, DARK);
      for (let i = 0; i < 4; i++) side(1.097, 1.105, 2.56 + i * .024, 2.569 + i * .024, a, b, TRIM);
    }
    rod(face, 'z', .69 * s, 2.82, -END + .12, .019, CAR - .24, POLE);
    for (let i = 0; i < 14; i++) {
      const z = -END + .14 + i * 1.25;
      side(.31, .54, 2.896, 2.935, z, z + 1.23, LAMP);
      side(.29, .31, 2.89, 2.94, z, z + 1.23, TRIM);
    }
  }
  for (const z of [-6, -3, 0, 3, 6]) {
    box(-.12, .12, 2.947, 2.97, z - .12, z + .12, BODY);
    for (let i = -3; i <= 3; i++) box(i * .027 - .007, i * .027 + .007, 2.943, 2.947, z - .08, z + .08, TRIM);
  }
  for (const [a, b, , , from, to] of SEATS) {
    const s = Math.sign(a), folded = b - a < .2, count = Math.round((to - from) / .47), width = (to - from) / count;
    box(a, b, 1.12, 1.34, from, to, TRIM);
    for (let i = 0; i < count; i++) {
      const z = from + i * width, next = z + width - .012;
      box(a, b, 1.34, folded ? 1.67 : 1.43, z, next, SEAT);
      box(...span(s, 1.08, 1.17), folded ? 1.67 : 1.43, 1.81, z, next, SEAT);
      if (folded) continue;
      if (i) box(...span(s, .75, 1.105), 1.55, 1.59, z - .025, z + .025, DARK);
      // A staggered weave on the back and cushion, in the cloth's own plane.
      for (let j = 0; j < 5; j++) for (let k = 0; k < 4; k++) {
        const u = z + width * (.07 + k * .23 + j % 2 * .09), y = 1.459 + j * .073, x = .736 + j * .069;
        const thread = THREAD[(j + k * 2 + i) % 3];
        const patch = [[0, 0], [.021, .032], [.038, .032], [.017, 0]];
        const back = patch.map(([d, h]) => [1.079 * s, y + h, u + d]);
        face(s < 0 ? back : back.reverse(), thread);
        const pad = patch.map(([d, h]) => [s * (x + h), 1.431, u + d]);
        face(s < 0 ? pad : pad.reverse(), thread);
      }
    }
  }
  for (const [a, b, low, high, u, v] of DIVIDERS) {
    box(a, b, low, 1.61, u, v, INSIDE);
    box(a, b, 1.61, 1.65, u, v, TRIM);
    box(...span(Math.sign(a), 1.09, 1.17), 1.65, high, u, v, INSIDE);
  }
  for (const [a, b, low, high, u, v] of POLES) {
    const x = (a + b) / 2, z = (u + v) / 2;
    rod(face, 'y', x, low, z, .018, high - low, POLE);
    for (const y of [low, high - .075]) rod(face, 'y', x, y, z, .029, .075, STEEL);
  }
  return geometry();
}

// The glass of the windows, thin and pale, with two brighter streaks across each pane, as if it mirrored the lamps. The last
// number of a colour is how much of it covers what is behind.
export function glassMaterial() {
  return new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    blending: THREE.CustomBlending, blendEquationAlpha: THREE.MaxEquation });
}
export function glass(panes) {
  const position = [], color = [];
  for (const [x, y0, y1, z0, z1] of panes) {
    const wide = z1 - z0, lean = .45 * (y1 - y0);
    const band = (from, to, shade) => {
      const at = (share, top) => [x, top ? y1 : y0, Math.min(z1, Math.max(z0, z0 + share * wide + (top ? lean : 0)))];
      const [a, b, c, d] = [at(from), at(to), at(to, true), at(from, true)];
      for (const corner of [a, b, c, a, c, d]) {
        position.push(...corner);
        color.push(.62, .7, .72, shade);
      }
    };
    for (const y of [[0, 0, 1], [0, 1, 1]]) for (const k of y.keys()) {
      position.push(x, y[k] ? y1 : y0, [[z0, z1, z1], [z0, z1, z0]][Number(y[1])][k]);
      color.push(.5, .62, .66, .07);
    }
    band(.12, .3, .1);
    band(.36, .42, .08);
  }
  const shape = new THREE.BufferGeometry();
  shape.setAttribute('position', new THREE.Float32BufferAttribute(position, 3));
  shape.setAttribute('color', new THREE.Float32BufferAttribute(color, 4));
  return shape;
}
export const carGlass = () => glass([-1, 1].flatMap(s => BAYS.flatMap(([a, b, count]) => Array.from({ length: count }, (_, i) =>
  [1.22 * s, SILL + .055, TOP - .05, a + i * (b - a) / count + (i ? .045 : .16), a + (i + 1) * (b - a) / count - (i < count - 1 ? .045 : .16)]))));
export const leafGlass = () => glass([[0, 1.69, 2.45, -.196, .196]]);

// Rounded cab cheeks, black windscreen mask and central escape door.
export function noseShape(front) {
  const { face, box, geometry } = collect(), z = END + .31;
  const cap = [[-1.27, .8], [1.27, .8], ...ROOF];
  const rim = cap.map(([x, y]) => [x * .91, y * .96 + .04, z]);
  face(rim, DOOR);
  for (let i = 0; i < cap.length; i++) {
    const j = (i + 1) % cap.length;
    face([[...cap[i], END], [...cap[j], END], rim[j], rim[i]], DOOR);
  }
  const panel = (a, b, low, high, d, look) => box(a, b, low, high, z + d - .012, z + d, look);
  panel(-.36, .36, .89, 2.87, .02, DARK);
  panel(-.335, .335, .91, 1.5, .035, DOOR);
  panel(-.33, .33, 1.5, 2.72, .035, TRIM);
  panel(-.253, .253, 1.89, 2.67, .05, DARK);
  panel(-.22, .22, 1.93, 2.63, .065, SCREEN);
  panel(-.38, .38, 2.73, 2.91, .05, SCREEN);
  box(-1.14, 1.14, .61, .82, END, z, DARK);
  box(-.29, .29, .38, .68, END, z + .25, TRIM);
  panel(-.21, .21, .42, .64, .26, DARK);
  for (const s of [-1, 1]) {
    const glass = (points, d, look) => {
      const corners = points.map(([x, y]) => [s * x, y, z + d]);
      face(s > 0 ? corners : corners.reverse(), look);
    };
    glass([[.32, 1.49], [1.15, 1.69], [1.15, 2.37], [1.02, 2.62], [.73, 2.81], [.32, 2.88]], .01, DARK);
    glass([[.41, 1.92], [.59, 1.79], [1.075, 1.79], [1.075, 2.38], [.94, 2.6], [.41, 2.6]], .025, SCREEN);
    glass([[.44, 2.58], [.47, 2.58], [.98, 1.84], [.94, 1.84]].reverse(), .03, TRIM);
    panel(...span(s, .56, 1.05), 1.22, 1.46, .02, DARK);
    panel(...span(s, .59, .74), 1.26, 1.42, .035, TRIM);
    for (let i = 0; i < 5; i++) panel(...span(s, .77, 1.02), .9 + i * .05, .925 + i * .05, .02, DARK);
    face(Array.from({ length: 16 }, (_, i) => {
      const a = i * Math.PI / 8;
      return [s * .91 + .09 * Math.cos(a), 1.34 + .09 * Math.sin(a), z + .04];
    }), front ? LAMP : RED);
    box(...span(s, 1.24, 1.315), .84, 2.53, END - 1.34, END, DOOR);
    box(...span(s, 1.315, 1.316), 1.79, 2.49, END - 1.21, END - .83, SCREEN);
  }
  return geometry();
}

// A stretch of tunnel. frames holds, for each step along the line, a point on the top of the rails, the directions to the left
// and ahead, how far the bore lies to the left of the track, and how many times as wide it is. From inside, the lining, its ribs,
// the rails, the sleepers and the cables show.
const BORE = [[1.91, -.37], ...Array.from({ length: 13 }, (_, i) => [1.91 * Math.cos(i * Math.PI / 12), 1.46 + 1.91 * Math.sin(i * Math.PI / 12)]), [-1.91, -.37]];
const RIB = BORE.slice(1, -1).map(([x, y]) => [.985 * x, 1.46 + .985 * (y - 1.46)]);
// closed says whether a wall closes the first and the last frame, where a line ends, and joins whether a station goes on there.
export function tunnelShape(frames, side, closed, joins) {
  const { face, geometry } = collect(), at = ({ point, left, ahead }, x, y, z = 0) =>
    [point.x + x * left.x + z * ahead.x, point.y + y, point.z + x * left.z + z * ahead.z];
  // A strip of the wall, seen from inside. It can also end a little farther on in the same frame.
  const strip = (a, b, outline, look, z0 = 0, z1 = 0, c = x => x, d = c) => outline.slice(1).forEach(([x, y], i) => {
    const [u, v] = outline[i];
    face([at(a, c(x), y, z0), at(a, c(u), v, z0), at(b, d(u), v, z1), at(b, d(x), y, z1)], look);
  });
  const across = ({ shift, wide }) => x => x * wide + shift;
  const wall = (a, b, outline, look, z0, z1) => strip(a, b, outline, look, z0, z1, across(a), across(b));
  const bar = (a, b, x0, x1, y0, y1, look, how = strip) => how(a, b, [[x0, y0], [x0, y1], [x1, y1], [x1, y0]], look);
  frames.forEach((a, i) => {
    const b = frames[i + 1];
    if (!b) return;
    wall(a, b, [...BORE, BORE[0]], LINING);
    for (const x of [-.75, .75]) bar(a, b, x - .0325, x + .0325, -.18, 0, STEEL);
    for (const x of [0, -1.18 * side]) bar(a, b, x - .06, x + .06, -.06, .08, STEEL);
    // Cables on both walls, where the windows of a train pass them.
    for (const s of [-1, 1]) for (const [x, y, look] of [[1.83, 1.85, STEEL], [1.8, 1.99, WOOD], [1.76, 2.13, STEEL]]) bar(a, b, s * x - .03, s * x + .03, y - .03, y + .03, look, wall);
    wall(a, a, RIB, STEEL, 0, .075);
    for (let z = .3; z < 1.9; z += .76) strip(a, a, [[-1.32, -.17], [1.32, -.17]], WOOD, z, z + .18);
    // A lamp on the wall, every so often.
    if (a.lamp) for (const s of [-1, 1]) {
      const lamp = [[1.76, 2.2], [1.64, 2.2], [1.64, 2.32], [1.69, 2.32]].map(([x, y]) => [s * x, y]);
      wall(a, a, s > 0 ? lamp : lamp.reverse(), LAMP, .4, 1.3);
    }
  });
  if (closed[0]) face(BORE.map(([x, y]) => at(frames[0], across(frames[0])(x), y)), DARK);
  if (closed[1]) face(BORE.map(([x, y]) => at(frames.at(-1), across(frames.at(-1))(x), y)).reverse(), DARK);
  // The tunnel of a station can lie a hand beside this one. A collar round the end, a little behind the wall of a platform, keeps
  // the daylight out.
  joins.forEach((join, last) => {
    if (!join) return;
    const frame = frames.at(-last), wide = across(frame), out = ([x, y]) => [1.3 * x, y < 0 ? y - .5 : 1.46 + 1.3 * (y - 1.46)];
    BORE.slice(1).forEach((p, i) => {
      const q = BORE[i], ring = [p, q, out(q), out(p)].map(([x, y]) => at(frame, wide(x), y, last ? -.06 : .06));
      face(last ? ring : ring.reverse(), DARK);
    });
  });
  return geometry();
}

// A stretch of tunnel for the trains in the open, as tunnelShape has them for the Tube. walls says how far from the track the wall on
// the left and on the right is, or 0 where the next track lies in the same tunnel. box is for a short one below a road.
export function boreShape(frames, walls, box) {
  const { face, geometry } = collect(), at = ({ point, left, ahead }, x, y, z = 0) =>
    [point.x + x * left.x + z * ahead.x, point.y + y, point.z + x * left.z + z * ahead.z];
  const strip = (a, b, outline, look, z0 = 0, z1 = 0) => outline.slice(1).forEach(([x, y], i) => {
    const [u, v] = outline[i];
    face([at(a, x, y, z0), at(a, u, v, z0), at(b, u, v, z1), at(b, x, y, z1)], look);
  });
  const [left, right] = walls, high = 4.1, low = -.37, open = 2.35;
  // From the left wall over the roof to the right one.
  const outline = box || !left || !right ? [...left ? [[left, low], [left, high]] : [[open, high]], ...right ? [[-right, high], [-right, low]] : [[-open, high]]]
    : [[left * .84, low], ...Array.from({ length: 15 }, (_, i) => { const a = (i - .9) * Math.PI / 12.2; return [(Math.cos(a) > 0 ? left : right) * Math.cos(a), 1.62 + 2.35 * Math.sin(a)]; }), [-right * .84, low]];
  const wide = [left || open, right || open], concrete = box ? paint(0x6d6a63, .9) : LINING;
  const bar = (a, b, x0, x1, y0, y1, look) => strip(a, b, [[x0, y0], [x0, y1], [x1, y1], [x1, y0]], look);
  frames.forEach((a, i) => {
    const b = frames[i + 1];
    if (!b) return;
    strip(a, b, outline, concrete);
    strip(a, b, [[-wide[1], low], [wide[0], low]], LINING);
    for (const x of [-.75, .75]) bar(a, b, x - .0325, x + .0325, -.18, 0, STEEL);
    for (const [s, far] of [[1, left], [-1, right]]) if (far) for (const y of [1.2, 1.35]) bar(a, b, s * (far - .1) - .03, s * (far - .1) + .03, y - .03, y + .03, y > 1.3 ? WOOD : STEEL);
    if (!box && left && right) strip(a, a, outline.map(([x, y]) => [.985 * x, 1.62 + .985 * (y - 1.62)]), STEEL, 0, .09);
    for (let z = .3; z < 1.9; z += .76) strip(a, a, [[-1.25, -.17], [1.25, -.17]], WOOD, z, z + .18);
    if (a.lamp) for (const [s, far] of [[1, left], [-1, right]]) if (far) bar(a, { ...a, point: { x: a.point.x + 1.1 * a.ahead.x, y: a.point.y, z: a.point.z + 1.1 * a.ahead.z } }, s * (far - .16) - .05, s * (far - .16) + .05, 2.5, 2.62, LAMP);
  });
  return geometry();
}
