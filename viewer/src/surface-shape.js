import { collect, paint, rod, sweep } from './train-shape.js';

// A train of the Docklands Light Railway, for the trial of trains in the open. It is made of bodies, and two that lean on one
// wheel set in the middle make a car of 28 m. A body faces +z, with its joint at z = 0 and its cab at the other end, and y is
// measured from the top of the rails.
export const BODY = 14, BOGIE = 10, GAP = .4, CARS = 3;
const SIDE = 1.325, FLOOR = 1, DOORS = [3.7, 9.5], DOOR = .75;
const RED = paint(0x86080c, .6), BLUE = paint(0x141d60, .6), TEAL = paint(0x1c7c7e, .6), DARK = paint(0x08090b, .5), FRAME = paint(0x15171a, .5),
  GLASS = { ...paint(0x10161a, .1), finish: [25, 0, 200, 0] }, STEEL = paint(0x6c6f72, .5, .3), ROOF = paint(0x8a8d90, .8), LAMP = paint(0xfff4dc, .4, 0, 60), TAIL = paint(0xc01008, .5, 0, 60);
// The cross-section, from the bottom of one side to the eaves, and over the roof.
const WALL = [[1.26, .32], [SIDE, .8], [SIDE, 2.9]], TOP = [[SIDE, 2.9], [1.27, 3.15], [1.08, 3.34], [.7, 3.46], [0, 3.51], [-.7, 3.46], [-1.08, 3.34], [-1.27, 3.15], [-SIDE, 2.9]];

// plain is the shape for a distance: the same outline in the same colours, without doors, wheels and bars.
export function bodyShape(plain) {
  const { face, box, geometry } = collect(), back = .12, front = BODY - .25;
  const side = (s, path) => s > 0 ? path : path.map(([x, y]) => [-x, y]).reverse();
  sweep(face, TOP, back, front, RED);
  for (const s of [-1, 1]) {
    const across = (a, b) => s > 0 ? [a, b] : [-b, -a];
    const flat = (low, high, from, to, look, out = .006) => face((s > 0 ? [[1, low, to], [1, low, from], [1, high, from], [1, high, to]] : [[-1, low, from], [-1, low, to], [-1, high, to], [-1, high, from]])
      .map(([x, y, z]) => [x * (SIDE + out), y, z]), look);
    sweep(face, side(s, WALL), back, front, RED);
    // One dark band holds the windows. A wave of blue with a pale edge runs below it.
    flat(1.72, 2.78, back + .25, front - .2, plain ? GLASS : FRAME);
    const wave = (from, to, look, low, high, out) => {
      const at = k => from + (to - from) * k / 6;
      for (let k = 0; k < 6; k++) {
        const top = [k, k + 1].map(i => low + (high - low) * (.5 + .5 * Math.cos(i * Math.PI / 6)));
        const corners = s * (to - from) > 0 ? [[low - .25, at(k + 1)], [low - .25, at(k)], [top[0], at(k)], [top[1], at(k + 1)]] : [[low - .25, at(k)], [low - .25, at(k + 1)], [top[1], at(k + 1)], [top[0], at(k)]];
        face(corners.map(([y, z]) => [s * (SIDE + out), y, z]), look);
      }
    };
    wave(front - .1, front - 5.5, TEAL, .95, 1.66, .004);
    wave(front - .1, front - 5, BLUE, .9, 1.55, .008);
    wave(back + .1, back + 3.4, BLUE, .9, 1.4, .008);
    if (plain) continue;
    const panes = [[.55, 2.7], [4.65, 6.5], [6.6, 8.55], [10.45, 11.9], [12.05, 13.4]];
    for (const [from, to] of panes) flat(1.8, 2.7, from, to, GLASS, .012);
    for (const z of DOORS) {
      flat(FLOOR - .04, 2.84, z - DOOR - .08, z + DOOR + .08, FRAME, .012);
      for (const way of [-1, 1]) {
        const [from, to] = [z + way * .02, z + way * (DOOR - .01)].sort((a, b) => a - b);
        flat(FLOOR, 2.8, from, to, STEEL, .02);
        flat(1.15, 2.7, from + .09, to - .09, GLASS, .026);
      }
      box(...across(SIDE - .05, SIDE + .09), FLOOR - .06, FLOOR - .02, z - DOOR, z + DOOR, STEEL);
    }
  }
  const end = [...WALL, ...TOP.slice(1, -1), ...WALL.toReversed().map(([x, y]) => [-x, y])];
  const cap = (z, look, ahead, scale = 1) => {
    const corners = end.map(([x, y]) => [x * scale, 1.9 + (y - 1.9) * scale, z]);
    face(ahead ? corners : corners.reverse(), look);
  };
  // The cab is black within a red frame. Its edge leans back a little.
  const outer = end.map(([x, y]) => [x, y, front]), inner = end.map(([x, y]) => [x * .9, 1.9 + (y - 1.9) * .93, BODY]);
  outer.forEach((corner, i) => {
    const j = (i + 1) % outer.length;
    face([corner, outer[j], inner[j], inner[i]], RED);
  });
  face(inner, DARK);
  cap(back, DARK, false);
  const panel = (x0, x1, y0, y1, out, look) => face([[x0, y0, BODY + out], [x1, y0, BODY + out], [x1, y1, BODY + out], [x0, y1, BODY + out]], look);
  for (const [a, b] of [[-1.08, -.44], [-.34, .34], [.44, 1.08]]) panel(a, b, 1.6, 2.86, .01, GLASS);
  panel(-.62, .62, 2.98, 3.2, .01, LAMP);
  for (const s of [-1, 1]) {
    const lamp = (x, y, look) => panel(s * x - .07, s * x + .07, y - .07, y + .07, .015, look);
    lamp(.95, 1.12, LAMP);
    lamp(.95, 1.34, TAIL);
  }
  // The bellows, and what hangs below the floor.
  box(-1.05, 1.05, .7, 3.2, -.02, back + .01, DARK);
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
