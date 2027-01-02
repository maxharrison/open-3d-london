import { collect, glass, paint, rod, sweep } from './train-shape.js';

// A train of the Docklands Light Railway. It is made of bodies, and two that lean on one wheel set in the middle make a car of
// 28 m. A body faces +z, with its joint at z = 0 and its cab at the other end, and y is measured from the top of the rails.
export const BODY = 14, BOGIE = 10, GAP = .4, CARS = 3, FLOOR = .9, DOORS = [3.7, 9.5], DOOR = .75, SIDE = 1.325;
const INNER = 1.2, SILL = 1.72, TOP = 2.78, HIGH = 2.84, CEILING = 3.16, BACK = .12, FRONT = BODY - .25;
const RED = paint(0x86080c, .6), BLUE = paint(0x141d60, .6), TEAL = paint(0x1c7c7e, .6), DARK = paint(0x08090b, .5), FRAME = paint(0x15171a, .5),
  GLASS = { ...paint(0x10161a, .1), finish: [25, 0, 255, 0] }, STEEL = paint(0x6c6f72, .5, .3), ROOF = paint(0x8a8d90, .8), LAMP = paint(0xfff4dc, .4, 0, 60), TAIL = paint(0xc01008, .5, 0, 60);
const LINING = paint(0xd6d8d6, .6), FLOORING = paint(0x2b3038, .9), SEAT = paint(0x1b2a6b, .95), BACKREST = paint(0x243a8c, .95), POLE = paint(0xd8a400, .4), TUBE = paint(0xfffff0, .7, 0, 60);
// The cross-section, from the bottom of one side to the eaves, and over the roof.
const WALL = [[1.26, .32], [SIDE, .8], [SIDE, 2.9]], OVER = [[SIDE, 2.9], [1.27, 3.15], [1.08, 3.34], [.7, 3.46], [0, 3.51], [-.7, 3.46], [-1.08, 3.34], [-1.27, 3.15], [-SIDE, 2.9]];
// The wall between the doors, and the panes in it.
const BAYS = [[BACK, DOORS[0] - DOOR], [DOORS[0] + DOOR, DOORS[1] - DOOR], [DOORS[1] + DOOR, FRONT]];
const PANES = [[.55, 2.75], [4.65, 6.5], [6.6, 8.55], [10.45, 11.9], [12.05, 13.4]];

// Solid things inside, as [x0, x1, y0, y1, z0, z1]. Benches stand along the walls, and poles beside the doors.
export const SEATS = [], POLES = [];
for (const s of [-1, 1]) {
  for (const [a, b] of [[.75, 2.6], [4.95, 8.25], [10.7, 12.3]]) SEATS.push([...(s > 0 ? [.72, INNER] : [-INNER, -.72]), FLOOR, FLOOR + .92, a, b]);
  for (const z of [2.8, 4.7, 8.5, 10.45]) POLES.push([s * .74 - .02, s * .74 + .02, FLOOR, CEILING, z - .02, z + .02]);
}
for (const z of DOORS) POLES.push([-.02, .02, FLOOR, CEILING, z - .02, z + .02]);

// The best seats of the train look ahead through the windscreen.
export const FRONTS = [[-1.06, -.54], [.54, 1.06]].map(([x0, x1]) => [x0, x1, FLOOR, FLOOR + .92, 12.5, 13]);
const END = BODY - .2, SHIELD = [1.14, 1.5, 2.88], MULLIONS = [[-.4, -.35], [.35, .4]];
// The part of a wall across the train, given by its outline, that the windscreen leaves.
function around(outline, z, panel) {
  const [wide, low, high] = SHIELD;
  const cut = (points, inside) => points.flatMap((a, i) => {
    const b = points[(i + 1) % points.length], [u, v] = [inside(a), inside(b)], t = u / (u - v);
    return [...u >= 0 ? [a] : [], ...u * v < 0 ? [[a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])]] : []];
  });
  const middle = cut(cut(outline, ([, y]) => y - low), ([, y]) => high - y);
  for (const part of [cut(outline, ([, y]) => low - y), cut(outline, ([, y]) => y - high), cut(middle, ([x]) => -wide - x), cut(middle, ([x]) => x - wide),
    ...MULLIONS.map(([a, b]) => [[a, low], [b, low], [b, high], [a, high]])]) panel(part.map(([x, y]) => [x, y, z]));
}

// The outside. plain is the shape for a distance: the same outline in the same colours, without doors, wheels and bars. open is the
// shape for whoever stands near: with holes where the doors slide and the panes let one look in.
export function bodyShape(plain, open) {
  const { face, box, geometry } = collect();
  const side = (s, path) => s > 0 ? path : path.map(([x, y]) => [-x, y]).reverse();
  sweep(face, OVER, BACK, FRONT, RED);
  for (const s of [-1, 1]) {
    const across = (a, b) => s > 0 ? [a, b] : [-b, -a];
    const flat = (low, high, from, to, look, out = .006) => face((s > 0 ? [[1, low, to], [1, low, from], [1, high, from], [1, high, to]] : [[-1, low, from], [-1, low, to], [-1, high, to], [-1, high, from]])
      .map(([x, y, z]) => [x * (SIDE + out), y, z]), look);
    if (open) {
      sweep(face, side(s, [[1.26, .32], [SIDE, .8], [SIDE, FLOOR - .02]]), BACK, FRONT, RED);
      for (const [from, to] of BAYS) {
        sweep(face, side(s, [[SIDE, FLOOR - .02], [SIDE, SILL + .08]]), from, to, RED);
        // Dark bars between the panes.
        let last = from;
        for (const [a, b] of [...PANES.filter(([a]) => a > from && a < to), [to, to]]) {
          flat(SILL + .08, TOP - .08, last, a, FRAME, 0);
          last = b;
        }
      }
      flat(TOP - .08, 2.9, BACK, FRONT, FRAME, 0);
      // The sides of the holes of the doors.
      for (const z of DOORS) for (const way of [-1, 1]) {
        const at = z + way * DOOR, corners = [[INNER - .02, FLOOR], [SIDE, FLOOR], [SIDE, HIGH], [INNER - .02, HIGH]].map(([x, y]) => [s * x, y, at]);
        face(s * way < 0 ? corners : corners.reverse(), FRAME);
      }
    } else sweep(face, side(s, WALL), BACK, FRONT, RED);
    // One dark band holds the windows. A wave of blue with a pale edge runs below it.
    if (!open) flat(SILL, TOP, BACK + .25, FRONT - .2, plain ? GLASS : FRAME);
    const wave = (from, to, look, low, high, out) => {
      const at = k => from + (to - from) * k / 12;
      for (let k = 0; k < 12; k++) {
        if (open && DOORS.some(z => Math.abs((at(k) + at(k + 1)) / 2 - z) < DOOR)) continue;
        const top = [k, k + 1].map(i => low + (high - low) * (.5 + .5 * Math.cos(i * Math.PI / 12)));
        const corners = s * (to - from) > 0 ? [[low - .25, at(k + 1)], [low - .25, at(k)], [top[0], at(k)], [top[1], at(k + 1)]] : [[low - .25, at(k)], [low - .25, at(k + 1)], [top[1], at(k + 1)], [top[0], at(k)]];
        face(corners.map(([y, z]) => [s * (SIDE + out), y, z]), look);
      }
    };
    wave(FRONT - .1, DOORS[1] + DOOR + .09, TEAL, 1.05, 1.66, .004);
    wave(FRONT - .1, DOORS[1] + DOOR + .09, BLUE, .98, 1.55, .008);
    wave(BACK + .1, DOORS[0] - DOOR - .09, BLUE, .9, 1.4, .008);
    if (plain) continue;
    for (const z of DOORS) box(...across(SIDE - .05, SIDE + .12), FLOOR - .06, FLOOR - .01, z - DOOR, z + DOOR, STEEL);
    if (open) continue;
    for (const [from, to] of PANES) flat(SILL + .08, TOP - .08, from, to, GLASS, .012);
    for (const z of DOORS) {
      flat(FLOOR - .04, HIGH, z - DOOR - .08, z + DOOR + .08, FRAME, .012);
      for (const way of [-1, 1]) {
        const [from, to] = [z + way * .02, z + way * (DOOR - .01)].sort((a, b) => a - b);
        flat(FLOOR, 2.8, from, to, STEEL, .02);
        flat(1.15, 2.7, from + .09, to - .09, GLASS, .026);
      }
    }
  }
  const end = [...WALL, ...OVER.slice(1, -1), ...WALL.toReversed().map(([x, y]) => [-x, y])];
  // The cab is black within a red frame. Its edge leans back a little.
  const outer = end.map(([x, y]) => [x, y, FRONT]), inner = end.map(([x, y]) => [x * .9, 1.9 + (y - 1.9) * .93, BODY]);
  outer.forEach((corner, i) => {
    const j = (i + 1) % outer.length;
    face([corner, outer[j], inner[j], inner[i]], RED);
  });
  if (open) around(inner, BODY, part => face(part, DARK));
  else face(inner, DARK);
  if (!open) face(end.map(([x, y]) => [x, y, BACK]).reverse(), DARK);
  const panel = (x0, x1, y0, y1, out, look) => face([[x0, y0, BODY + out], [x1, y0, BODY + out], [x1, y1, BODY + out], [x0, y1, BODY + out]], look);
  if (!open) for (const [a, b] of [[-1.08, -.44], [-.34, .34], [.44, 1.08]]) panel(a, b, 1.6, 2.86, .01, GLASS);
  panel(-.62, .62, 2.98, 3.2, .01, LAMP);
  for (const s of [-1, 1]) {
    const lamp = (x, y, look) => panel(s * x - .07, s * x + .07, y - .07, y + .07, .015, look);
    lamp(.95, 1.12, LAMP);
    lamp(.95, 1.34, TAIL);
  }
  // The bellows, and what hangs below the floor.
  if (open) {
    for (const s of [-1, 1]) box(...(s > 0 ? [.68, 1.05] : [-1.05, -.68]), .7, 3.2, -.02, BACK + .01, DARK);
    box(-.68, .68, 2.95, 3.2, -.02, BACK + .01, DARK);
    box(-.68, .68, .7, FLOOR - .01, -.02, BACK + .01, DARK);
  } else box(-1.05, 1.05, .7, 3.2, -.02, BACK + .01, DARK);
  box(-1.12, 1.12, .42, .8, 2, BODY - 5.6, DARK);
  if (!plain) {
    box(-.8, .8, 3.48, 3.68, 3, 7, ROOF);
    box(-.18, .18, .42, .68, BODY - .1, BODY + GAP / 2, DARK);
    for (const z of [0, BOGIE]) {
      box(-1.02, 1.02, .3, .62, z + (z ? -1.25 : 0), z + 1.25, DARK);
      for (const axle of z ? [z - .9, z + .9] : [.9]) for (const x of [-.8, .67]) rod(face, 'x', x, .37, axle, .37, .13, STEEL);
    }
  }
  return geometry();
}

// What is inside: floor, walls, ceiling, benches, poles and lamps. It is lit by its own lamps, so it is a shape of its own.
export function roomShape() {
  const { face, box, geometry } = collect(), end = END;
  box(-SIDE + .03, SIDE - .03, FLOOR - .08, FLOOR, 0, end, FLOORING);
  sweep(face, [[-INNER, HIGH], [-1.08, 3.02], [-.8, CEILING], [.8, CEILING], [1.08, 3.02], [INNER, HIGH]], 0, end, LINING);
  for (const s of [-1, 1]) {
    const wall = (low, high, from, to, look, x = INNER) => {
      const corners = [[low, from], [low, to], [high, to], [high, from]].map(([y, z]) => [s * x, y, z]);
      face(s > 0 ? corners : corners.reverse(), look);
    };
    for (const [from, to] of BAYS) {
      const a = Math.max(0, from === BACK ? 0 : from), b = Math.min(end, to === FRONT ? end : to);
      wall(FLOOR, SILL + .08, a, b, LINING);
      wall(TOP - .08, HIGH, a, b, LINING);
      let last = a;
      for (const [c, d] of [...PANES.filter(([c]) => c > from && c < to), [b, b]]) {
        wall(SILL + .08, TOP - .08, last, c, LINING);
        last = d;
      }
    }
    for (let i = 0; i < 9; i++) box(...(s > 0 ? [.42, .6] : [-.6, -.42]), CEILING - .03, CEILING + .01, .3 + i * 1.5, 1.6 + i * 1.5, TUBE);
    rod(face, 'z', .74 * s, CEILING - .22, .3, .018, end - .6, POLE);
  }
  for (const [a, b, low, , from, to] of SEATS) {
    const s = Math.sign(a), count = Math.round((to - from) / .47), width = (to - from) / count;
    box(a, b, low + .12, low + .36, from, to, FRAME);
    for (let i = 0; i < count; i++) {
      const z = from + i * width;
      box(a, b, low + .36, low + .45, z + .01, z + width - .01, SEAT);
      box(...(s > 0 ? [b - .1, b - .01] : [a + .01, a + .1]), low + .45, low + .92, z + .01, z + width - .01, BACKREST);
    }
  }
  for (const [a, b, low, high, from, to] of POLES) rod(face, 'y', (a + b) / 2, low, (from + to) / 2, .018, high - low, POLE);
  // The wall behind the windscreen, with the seats in front of it, and the frame of the way into the other body.
  around([[-INNER, FLOOR], [INNER, FLOOR], [INNER, CEILING], [-INNER, CEILING]], end, part => face(part.reverse(), LINING));
  const [wide, low, high] = SHIELD;
  face([[-wide, low, end], [wide, low, end], [wide, low, BODY], [-wide, low, BODY]].reverse(), DARK);
  face([[-wide, high, end], [wide, high, end], [wide, high, BODY], [-wide, high, BODY]], DARK);
  for (const s of [-1, 1]) {
    const side = [[s * wide, low, end], [s * wide, high, end], [s * wide, high, BODY], [s * wide, low, BODY]];
    face(s > 0 ? side.reverse() : side, DARK);
  }
  for (const [a, b, bottom, , from, to] of FRONTS) {
    box(a, b, bottom + .12, bottom + .36, from, to, FRAME);
    box(a, b, bottom + .36, bottom + .45, from, to, SEAT);
    box(a, b, bottom + .45, bottom + .92, from, from + .09, BACKREST);
  }
  for (const s of [-1, 1]) {
    const [a, b] = s > 0 ? [.6, INNER] : [-INNER, -.6];
    face([[a, FLOOR, .02], [b, FLOOR, .02], [b, CEILING, .02], [a, CEILING, .02]], DARK);
  }
  face([[-.6, 2.95, .02], [.6, 2.95, .02], [.6, CEILING, .02], [-.6, CEILING, .02]], DARK);
  return geometry();
}

// One half of a door, seen from both sides, with its middle at z = 0. It hangs outside the wall, and slides along it.
export const LEAF = DOOR - .01;
export function leafShape() {
  const { box, geometry } = collect(), half = LEAF / 2, panel = (from, to, low, high) => box(-.02, .02, low, high, from, to, STEEL);
  panel(-half, half, FLOOR + .01, 1.2);
  panel(-half, half, 2.68, HIGH - .02);
  panel(-half, -half + .09, 1.2, 2.68);
  panel(half - .09, half, 1.2, 2.68);
  return geometry();
}
export const leafGlass = () => glass([[0, 1.2, 2.68, -LEAF / 2 + .09, LEAF / 2 - .09]]);
export const bodyGlass = () => glass([-1, 1].flatMap(s => PANES.map(([a, b]) => [1.26 * s, SILL + .08, TOP - .08, a, b])));

// The mouths of the tunnels: a dark opening in a wall. Each has its middle on the rails, the way that it looks to, and how far the
// walls are on its left and right, or 0 where the next track lies in the same tunnel.
export function portalShape(mouths) {
  const { face, geometry } = collect(), stone = paint(0x55524b, .9), black = paint(0x020202, 1), high = 4.1, low = -.4, over = .7;
  for (const { middle, yaw, sides: [left, right] } of mouths) {
    const sin = Math.sin(yaw), cos = Math.cos(yaw), at = (x, y, z) => [middle.x + x * cos + z * sin, middle.y + y, middle.z - x * sin + z * cos];
    const plate = (x0, x1, y0, y1, z, look) => face([at(x0, y0, z), at(x1, y0, z), at(x1, y1, z), at(x0, y1, z)], look);
    const a = -(right || 1.9), b = left || 1.9;
    plate(a, b, low, high, 0, black);
    plate(a - (right ? 1.4 : 0), b + (left ? 1.4 : 0), high, high + over, .25, stone);
    face([at(a, high, 0), at(b, high, 0), at(b, high, .25), at(a, high, .25)], stone);
    if (left) plate(b, b + 1.4, low, high, .25, stone);
    if (right) plate(a - 1.4, a, low, high, .25, stone);
    // The top, and the sides of the wall, for whoever looks from above.
    face([at(a - 1.4, high + over, .25), at(b + 1.4, high + over, .25), at(b + 1.4, high + over, -.35), at(a - 1.4, high + over, -.35)], stone);
    face([at(b + 1.4, high - 2, -.35), at(a - 1.4, high - 2, -.35), at(a - 1.4, high + over, -.35), at(b + 1.4, high + over, -.35)], stone);
  }
  return geometry();
}
