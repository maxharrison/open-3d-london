import * as THREE from 'three';
import { linear } from './materials.js';

// The shapes of a plain Tube train and of the tunnel between two stations. In a car, z is ahead, x is to the left, and y counts
// from the top of the rails. The tunnel has the section of the running tunnels in the station models.
export const CAR = 17.2, PITCH = 17.8, CARS = 6, FLOOR = .98, DOORS = [-4.4, 4.4], LEAF = .85, SIDE = 1.265;

const paint = (hex, rough = .7, metal = 0, lamp = 0) => ({ colour: linear(hex).toArray(), finish: [255 * rough, 255 * metal, lamp, 0] });
const LINING = { colour: [.034, .031, .029], finish: [184, 0, 0, 0] }, STEEL = { colour: [.319, .319, .319], finish: [184, 89, 0, 0] },
  WOOD = { colour: [.067, .036, .023], finish: [184, 0, 0, 0] }, LAMP = { colour: [1, 1, .94], finish: [184, 0, 60, 0] };
const BODY = paint(0x86806f, .5), DOOR = paint(0x04160f, .5), INSIDE = paint(0x86857a), FLOORING = paint(0x101113, .9), SEAT = paint(0x051a22, .95),
  POLE = paint(0xa05a06, .4), DARK = paint(0x040405, .8), SCREEN = paint(0x010202, .15), RED = paint(0xc01008, .5, 0, 60);

// Collect flat faces, with the attributes that models.js reads.
function collect() {
  const position = [], normal = [], color = [], finish = [], index = [], a = new THREE.Vector3(), b = new THREE.Vector3();
  // The corners run anticlockwise, seen from the front.
  function face(corners, { colour, finish: look }) {
    const first = position.length / 3;
    a.fromArray(corners[1]).sub(b.fromArray(corners[0]));
    b.fromArray(corners[2]).sub(new THREE.Vector3(...corners[0]));
    a.cross(b).normalize();
    for (const corner of corners) {
      position.push(...corner);
      normal.push(a.x, a.y, a.z);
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

// The outline of the roof from the left wall to the right one, outside and inside.
const both = half => [...half, ...half.slice(0, -1).reverse().map(([x, y]) => [-x, y])];
const ROOF = both([[1.3, 2.4], [1.2, 2.72], [.88, 2.95], [.42, 3.07], [0, 3.1]]), CEILING = both([[1.22, 2.4], [1.12, 2.66], [.82, 2.87], [0, 2.95]]);
const SILL = 1.72, TOP = 2.34, END = CAR / 2;
// What stands between the doors, with the edges of its windows.
const BAYS = [[-END, -5.25, 2], [-3.55, 3.55, 4], [5.25, END, 2]];

export function carShape() {
  const { face, box, geometry } = collect();
  box(-1.3, 1.3, .86, FLOOR, -END, END, FLOORING);
  box(-1.1, 1.1, .4, .86, -END + .6, END - .6, DARK);
  for (const z of [-6, 6]) box(-1, 1, .06, .5, z - 1.3, z + 1.3, DARK);
  for (const [outline, look, turn] of [[ROOF, BODY, 1], [CEILING, INSIDE, -1]]) outline.slice(1).forEach(([x, y], i) => {
    const [u, v] = outline[i], ring = [[u, v, END], [u, v, -END], [x, y, -END], [x, y, END]];
    face(turn > 0 ? ring : ring.reverse(), look);
  });
  for (const z of [-END, END]) {
    const s = Math.sign(z), wall = [[-1.3, .5, z], [1.3, .5, z], ...ROOF.map(([x, y]) => [x, y, z])], back = wall.map(([x, y]) => [x, y, z - .06 * s]);
    face(s > 0 ? wall : wall.reverse(), BODY);
    face(s > 0 ? back.reverse() : back, INSIDE);
    box(-.4, .4, FLOOR, 2.7, z - .08 * s - .01, z - .08 * s + .01, DOOR);
  }
  for (const s of [-1, 1]) {
    const wall = (y0, y1, z0, z1) => {
      box(...[1.24 * s, 1.3 * s].sort((a, b) => a - b), y0, y1, z0, z1, BODY);
      box(...[1.215 * s, 1.24 * s].sort((a, b) => a - b), y0, y1, z0, z1, INSIDE);
    };
    wall(.5, FLOOR, -END, END);
    wall(TOP, 2.41, -END, END);
    for (const [from, to, count] of BAYS) {
      wall(FLOOR, SILL, from, to);
      const wide = (to - from) / count;
      for (let i = 0; i <= count; i++) wall(SILL, TOP, Math.max(from, from + i * wide - (i % count ? .06 : .14)), Math.min(to, from + i * wide + (i % count ? .06 : .14)));
      const [low, high] = [from + .15, to - .15], seat = (x0, x1, y0, y1, look) => box(...[x0 * s, x1 * s].sort((a, b) => a - b), y0, y1, low, high, look);
      seat(.8, 1.215, FLOOR, 1.27, DARK);
      seat(.72, 1.215, 1.27, 1.42, SEAT);
      seat(1.12, 1.215, 1.42, SILL, SEAT);
      for (const z of [low, high]) if (Math.abs(z) < END - .5) box(.72 * s - .018, .72 * s + .018, FLOOR, 2.85, z - .018, z + .018, POLE);
    }
    box(.72 * s - .018, .72 * s + .018, 2.62, 2.656, -END + .1, END - .1, POLE);
    box(.42 * s - .09, .42 * s + .09, 2.86, 2.9, -END + .3, END - .3, LAMP);
  }
  return geometry();
}
// One leaf of a door, round its own middle. The same shape does for both sides.
export function leafShape() {
  const { box, geometry } = collect(), half = LEAF / 2;
  box(-.022, .022, FLOOR + .01, 1.5, -half, half, DOOR);
  box(-.022, .022, 2.32, 2.4, -half, half, DOOR);
  for (const s of [-1, 1]) box(-.022, .022, 1.5, 2.32, ...[half * s, .27 * s].sort((a, b) => a - b), DOOR);
  return geometry();
}
// The front of the first car, or the back of the last one.
export function noseShape(front) {
  const { face, box, geometry } = collect(), z = END + .05;
  for (const s of [-1, 1]) {
    face([[.5 * s - .42, 1.75, z], [.5 * s + .42, 1.75, z], [.5 * s + .36, 2.62, z], [.5 * s - .36, 2.62, z]], SCREEN);
    box(.95 * s - .13, .95 * s + .13, 1.12, 1.26, END, z, front ? LAMP : RED);
  }
  box(-1.3, 1.3, .5, 1, END, z - .02, DARK);
  box(-1.3, 1.3, 1, 1.68, END, z - .02, DOOR);
  return geometry();
}

// A stretch of tunnel. frames holds, for each step along the line, a point on the top of the rails and the directions to the left
// and ahead. From inside, the lining, its ribs, the rails, the sleepers and the cables show.
const BORE = [[1.91, -.37], ...Array.from({ length: 13 }, (_, i) => [1.91 * Math.cos(i * Math.PI / 12), 1.46 + 1.91 * Math.sin(i * Math.PI / 12)]), [-1.91, -.37]];
const RIB = BORE.slice(1, -1).map(([x, y]) => [.98 * x, 1.46 + .98 * (y - 1.46)]);
export function tunnelShape(frames, side) {
  const { face, geometry } = collect(), at = ({ point, left, ahead }, x, y, z = 0) =>
    [point.x + x * left.x + z * ahead.x, point.y + y, point.z + x * left.z + z * ahead.z];
  // A strip of the wall, seen from inside. It can also end a little farther on in the same frame.
  const strip = (a, b, outline, look, z0 = 0, z1 = 0) => outline.slice(1).forEach(([x, y], i) => {
    const [u, v] = outline[i];
    face([at(a, x, y, z0), at(a, u, v, z0), at(b, u, v, z1), at(b, x, y, z1)], look);
  });
  const bar = (a, b, x0, x1, y0, y1, look) => strip(a, b, [[x0, y0], [x0, y1], [x1, y1], [x1, y0]], look);
  frames.forEach((a, i) => {
    const b = frames[i + 1];
    if (!b) return;
    strip(a, b, [...BORE, BORE[0]], LINING);
    for (const x of [-.75, .75]) bar(a, b, x - .0325, x + .0325, -.18, 0, STEEL);
    for (const x of [0, -1.18 * side]) bar(a, b, x - .06, x + .06, -.06, .08, STEEL);
    // Cables on both walls, where the windows of a train pass them.
    for (const s of [-1, 1]) for (const [x, y, look] of [[1.83, 1.85, STEEL], [1.8, 1.99, WOOD], [1.76, 2.13, STEEL]]) bar(a, b, s * x - .03, s * x + .03, y - .03, y + .03, look);
    strip(a, a, RIB, STEEL, 0, .075);
    for (let z = .3; z < 1.9; z += .76) strip(a, a, [[-1.32, -.17], [1.32, -.17]], WOOD, z, z + .18);
    // A lamp on the wall, every so often.
    if (a.lamp) for (const s of [-1, 1]) {
      const lamp = [[1.75, 2.28], [1.6, 2.28], [1.6, 2.42], [1.7, 2.42]].map(([x, y]) => [s * x, y]);
      strip(a, a, s > 0 ? lamp : lamp.reverse(), LAMP, .4, 1.3);
    }
  });
  return geometry();
}
