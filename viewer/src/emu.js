import * as THREE from 'three';
import { lay } from './rails.js';
import { collect, glass, paint, rod, sweep } from './train-shape.js';

// The electric trains that people see but cannot ride yet: one way to build them, and a list of what differs. A car stands with its
// middle at z = 0, and a driving car looks to +z. y is measured from the top of the rails.
// bands are the colours of a side from the bottom up, as [to y, colour]. nose has the rows of a front from the bottom up, each with four
// letters from the middle to the edge. lean is how far the top of the front lies behind its foot.
const GLASS = { ...paint(0x10161a, .1), finish: [25, 0, 255, 0] }, DARK = paint(0x08090b, .5), FRAME = paint(0x15171a, .5), STEEL = paint(0x6c6f72, .5, .3), LAMP = paint(0xfff4dc, .4, 0, 60),
  TAIL = paint(0xc01008, .5, 0, 60), SIGN = paint(0xd07808, .5, 0, 40), LINING = paint(0xd6d8d6, .6), FLOORING = paint(0x2b3038, .9), TUBE = paint(0xfffff0, .7, 0, 60), POLE = paint(0xc8cacc, .4);
const WHITE = paint(0x989a9a, .5), GREY = paint(0x3c4044, .7), BLACK = paint(0x0a0c0e, .4), BLUE = paint(0x061856, .5), ORANGE = paint(0x8c2806, .5), YELLOW = paint(0xa06c04, .5),
  PURPLE = paint(0x120e38, .5), VIOLET = paint(0x24124e, .5), NAVY = paint(0x0b111c, .5), PINK = paint(0x5c083a, .5), PALE = paint(0x888c90, .5);
const LETTERS = { w: WHITE, k: BLACK, g: GLASS, b: BLUE, o: ORANGE, y: YELLOW, n: NAVY, p: PINK, r: GREY };
const LEVELS = [.35, .8, 1.1, 1.45, 1.8, 2.05, 2.9, 3.15, 3.45, 3.74], COLUMNS = [0, .36, .7, .88, 1];
const FLOOR = 1.12, LOW = .78, EAVES = 3, TOP = 2.92, SILL = 1.82, HIGH = 2.7;
// How far the side stands in from its widest line, by height.
const INSET = [[.35, .2], [LOW, .05], [1.25, 0], [2.4, .01], [EAVES, .09], [3.3, .3], [3.55, .62], [3.7, 1], [3.77, 1.4]];
const panes = (from, to, count) => Array.from({ length: count }, (_, i) => [from + (to - from) * i / count + .05, from + (to - from) * (i + 1) / count - .05]);
const mirror = list => [...list.map(([a, b]) => [-b, -a]).reverse(), ...list];

const OVERGROUND = [[1.02, BLUE], [1.09, ORANGE], [1.72, WHITE], [2.8, BLACK], [EAVES, WHITE]];
const KINDS = {
  378: { cars: 5, long: 20.25, half: 1.4, lean: .3, doors: [-4.9, 4.9], gate: .75, windows: mirror([...panes(.1, 3.95, 2), ...panes(5.85, 9.5, 2)]), bands: OVERGROUND, roof: GREY, door: ORANGE, seat: paint(0x4a2410, .95),
    nose: 'bbbb bbbb yyyy yyyk gggk gggk kkkk nnnn nnnn', arms: [2] },
  710: { cars: 4, long: 20.72, half: 1.385, lean: 1, doors: [-5, 5], gate: .8, windows: mirror([...panes(.1, 4, 2), ...panes(6, 9.7, 2)]), bands: OVERGROUND, roof: GREY, door: ORANGE, seat: paint(0x4a2410, .95),
    nose: 'kbbb bbbb oooo oooo ggko ggko ggko kkko nnnn', arms: [1] },
  345: { cars: 9, long: 22.75, half: 1.385, lean: 1, doors: [-7.1, 0, 7.1], gate: .8, windows: mirror([...panes(1, 6.1, 3), ...panes(8.1, 10.9, 2)]), bands: [[1.35, PURPLE], [1.6, VIOLET], [2.8, BLACK], [EAVES, WHITE]], roof: WHITE, door: PALE,
    seat: paint(0x241a4c, .95), nose: 'kkkk wwww kkkw kkkw ggkw ggkw ggkw kkkw kkkk', arms: [2, 6] },
  357: { cars: 4, long: 20.4, half: 1.4, lean: .6, doors: [-3.7, 3.7], gate: .7, windows: mirror([...panes(.1, 2.9, 1), ...panes(4.6, 9.5, 3)]), bands: [[1.76, WHITE], [2.76, FRAME], [EAVES, WHITE]], roof: GREY, door: PINK, seat: paint(0x2a2440, .95),
    nose: 'kwww wwww yyyw yyyw gggp gggp gggp nnnn nnnn', arms: [1] },
  720: { cars: 5, long: 24.4, half: 1.385, lean: 1, doors: [-5.6, 5.6], gate: .75, windows: mirror([...panes(.2, 4.7, 4), ...panes(6.6, 11.5, 4)]), bands: [[EAVES, WHITE]], roof: NAVY, door: PINK, seat: paint(0x1c2a44, .95),
    nose: 'kwww yyyw yyyw yyyw ggkp ggkp ggkp kkkp nnnn', arms: [1, 3] }
};

// Half the width of a car at a height.
function width(half, y) {
  const k = Math.max(1, INSET.findIndex(([high]) => high >= y)), [a, u] = INSET[k-1], [b, v] = INSET[k];
  return half - u - (v - u) * (y - a) / (b - a);
}
const nose = kind => kind.lean + 1.1;

// A car. detail is 'plain' for a distance, 'fine' for the middle, and 'open' with holes for its doors and windows.
function carShape(kind, cab, detail) {
  const { face, box, geometry } = collect(), { half, doors, gate, windows, bands } = kind, end = kind.long / 2 - .17, front = cab ? end - nose(kind) : end, plain = detail === 'plain', open = detail === 'open';
  const w = y => width(half, y), shown = windows.filter(([, b]) => b < front - (cab ? 1.1 : 0)), across = (s, a, b) => s > 0 ? [a, b] : [-b, -a];
  const wall = (s, low, high, from, to, look, out = 0) => {
    const corners = [[low, to], [low, from], [high, from], [high, to]].map(([y, z]) => [s * (w(y) + out), y, z]);
    face(s > 0 ? corners : corners.reverse(), look);
  };
  const cuts = [...new Set([-end, front, ...doors.flatMap(z => [z - gate, z + gate]), ...(plain ? [] : shown.flat())])].sort((a, b) => a - b);
  const levels = [...new Set([LOW, 1.25, FLOOR - .04, TOP, EAVES, ...bands.map(([y]) => y), ...(plain ? [1.85, 2.65] : [SILL, HIGH])])].sort((a, b) => a - b);
  const within = (z, list) => list.some(([a, b]) => z > a && z < b), gates = doors.map(z => [z - gate, z + gate]), windowed = [[windows[0][0], windows.at(-1)[1]]];
  for (let i = 1; i < levels.length; i++) {
    const low = levels[i-1], high = levels[i], y = (low + high) / 2, band = bands.find(([top]) => y < top)[1];
    const at = z => within(z, gates) && y > FLOOR - .04 && y < TOP ? open ? undefined : kind.door
      : plain && y > 1.85 && y < 2.65 && within(z, windowed) && z < front - 1 ? GLASS
      : !plain && y > SILL && y < HIGH && within(z, shown) ? open ? undefined : GLASS : band;
    for (let k = 1, from = 0; k < cuts.length; k++) {
      const look = at((cuts[k] + cuts[k-1]) / 2);
      if (k + 1 < cuts.length && at((cuts[k] + cuts[k+1]) / 2) === look) continue;
      if (look) for (const s of [-1, 1]) wall(s, low, high, cuts[from], cuts[k], look);
      from = k;
    }
  }
  // The roof, and the ends with the way through to the next car.
  const over = [EAVES, 3.3, 3.55, 3.7].map(y => [w(y), y]), arch = [...over, [0, 3.77], ...over.toReversed().map(([x, y]) => [-x, y])];
  sweep(face, arch, -end, front, kind.roof);
  const outline = [[w(LOW), LOW], [half, 1.25], ...arch, [-half, 1.25], [-w(LOW), LOW]];
  face(outline.map(([x, y]) => [x, y, -end]).reverse(), DARK);
  if (!cab) face(outline.map(([x, y]) => [x, y, end]), DARK);
  box(-.75, .75, .9, 3.3, -end - .18, -end, DARK);
  if (!cab) box(-.75, .75, .9, 3.3, end, end + .18, DARK);
  // What hangs below the floor.
  const wheels = kind.long * .35;
  box(-1.2, 1.2, .38, LOW + .02, -wheels + 1.9, wheels - 1.9, DARK);
  for (const z of [-wheels, wheels]) {
    box(-1.1, 1.1, .32, .74, z - 1.7, z + 1.7, DARK);
    if (!plain) for (const axle of [z - 1.25, z + 1.25]) for (const x of [-.82, .69]) rod(face, 'x', x, .42, axle, .42, .13, STEEL);
  }
  if (!plain) {
    for (const z of [-wheels, 0, cab ? 2 : wheels]) box(-.75, .75, 3.68, 3.84, z - 1.3, z + 1.3, kind.roof);
    for (const z of doors) for (const s of [-1, 1]) {
      box(...across(s, half - .05, half + .09), FLOOR - .08, FLOOR - .02, z - gate, z + gate, STEEL);
      if (open) for (const way of [-1, 1]) {
        const corners = [[half - .13, FLOOR], [half, FLOOR], [w(TOP), TOP], [half - .13, TOP]].map(([x, y]) => [s * x, y, z + way * gate]);
        face(s * way < 0 ? corners : corners.reverse(), FRAME);
      } else for (const way of [-1, 1]) {
        const [a, b] = [z + way * .12, z + way * (gate - .12)].sort((a, b) => a - b);
        wall(s, 1.5, HIGH, a, b, GLASS, .012);
      }
      if (!open) wall(s, FLOOR, TOP, z - .015, z + .015, DARK, .012);
    }
  }
  if (!cab) return geometry();
  // The front is a net of rows and columns, which bends back to the sides and the roof.
  const rows = kind.nose.split(' '), edge = y => y < 3.7 ? w(y) * .94 : .34, point = (y, u) => [u * edge(y), y, end - kind.lean * Math.max(0, (y - 1.45) / 2.3) ** 1.3 - .3 * u * u - (y < .8 ? .12 : 0)];
  const plate = (y0, y1, u0, u1, look, out = 0) => face([[y0, u0], [y0, u1], [y1, u1], [y1, u0]].map(([y, u]) => { const [x, h, z] = point(y, u); return [x, h, z + out]; }), look);
  rows.forEach((row, i) => {
    const low = LEVELS[i], high = LEVELS[i+1];
    for (const s of [-1, 1]) {
      // Join columns of one colour, except where the front bends.
      for (let c = 0; c < 4; c++) plate(low, high, ...across(s, COLUMNS[c], COLUMNS[c+1]), LETTERS[row[c]]);
      const corners = [[...point(low, s)], [s * w(low), low, front - .02], [s * Math.max(.3, w(high)), high, front - .02], [...point(high, s)]];
      face(s > 0 ? corners : corners.reverse(), LETTERS[row[3]]);
    }
  });
  face([point(3.74, -1), point(3.74, 1), [.34, 3.77, front], [-.34, 3.77, front]], LETTERS[rows.at(-1)[0]]);
  for (const s of [-1, 1]) plate(2.88, 3.06, ...across(s, 0, .36), SIGN, .02);
  for (const s of [-1, 1]) {
    plate(1.17, 1.38, ...across(s, .66, .82), LAMP, .02);
    plate(1.4, 1.52, ...across(s, .68, .8), TAIL, .02);
  }
  if (!plain) box(-.2, .2, .6, .9, end - .1, end + .2, DARK);
  return geometry();
}

// What shows through the windows: a floor, a ceiling with lamps, walls and seats.
function roomShape(kind, cab) {
  const { face, box, geometry } = collect(), { half, doors, gate, windows } = kind, back = -kind.long / 2 + .2, front = cab ? kind.long / 2 - nose(kind) - 1 : -back, x = half - .12;
  box(-x, x, FLOOR - .06, FLOOR, back, front, FLOORING);
  sweep(face, [[-x, 2.9], [-x + .25, 3.15], [x - .25, 3.15], [x, 2.9]], back, front, LINING);
  const holes = [...doors.map(z => [z - gate, z + gate, FLOOR, TOP]), ...windows.filter(([, b]) => b < front).map(([a, b]) => [a, b, SILL, HIGH])].sort((a, b) => a[0] - b[0]);
  for (const s of [-1, 1]) {
    const wall = (low, high, from, to) => {
      const corners = [[low, from], [low, to], [high, to], [high, from]].map(([y, z]) => [s * x, y, z]);
      if (high > low && to > from) face(s > 0 ? corners : corners.reverse(), LINING);
    };
    let last = back;
    for (const [a, b, low, high] of holes) {
      wall(FLOOR, 2.9, last, a);
      wall(FLOOR, low, a, b);
      wall(high, 2.9, a, b);
      last = b;
    }
    wall(FLOOR, 2.9, last, front);
    for (let z = back + .3; z < front - 1.5; z += 1.7) box(...(s > 0 ? [.4, .58] : [-.58, -.4]), 3.1, 3.15, z, z + 1.5, TUBE);
    // Benches stand between the doors.
    const bays = [back + .5, ...doors.flatMap(z => [z - gate - .35, z + gate + .35]), front - .3];
    for (let i = 0; i < bays.length; i += 2) if (bays[i+1] - bays[i] > .6) {
      box(...(s > 0 ? [x - .5, x] : [-x, -x + .5]), FLOOR + .15, FLOOR + .47, bays[i], bays[i+1], kind.seat);
      box(...(s > 0 ? [x - .12, x] : [-x, -x + .12]), FLOOR + .47, FLOOR + .98, bays[i], bays[i+1], kind.seat);
    }
    for (const z of doors) for (const way of [-1, 1]) rod(face, 'y', s * (x - .5), FLOOR, z + way * (gate + .2), .02, 2.02, POLE);
  }
  for (const [z, way] of [[back, 1], [front, -1]]) {
    const plate = (wide, low, high, off, look) => face((way > 0 ? [-wide, wide] : [wide, -wide]).flatMap((u, i) => (i ? [high, low] : [low, high]).map(y => [u, y, z + way * off])).toReversed(), look);
    plate(x, FLOOR, 3.15, 0, LINING);
    plate(.5, FLOOR, 2.95, .02, DARK);
  }
  return geometry();
}

// Half a door, which hangs outside the wall and slides along it, with its middle at z = 0.
function leafShape({ gate, door }) {
  const { box, geometry } = collect(), half = gate / 2 - .005, panel = (a, b, low, high) => box(-.02, .02, low, high, a, b, door);
  panel(-half, half, FLOOR, 1.5);
  panel(-half, half, HIGH, TOP);
  panel(-half, -half + .1, 1.5, HIGH);
  panel(half - .1, half, 1.5, HIGH);
  return geometry();
}

// The arms on the roof, folded down. The map has no wires yet.
export function armShape() {
  const { box, geometry } = collect();
  for (const s of [-1, 1]) box(s * .5 - .04, s * .5 + .04, 3.84, 3.98, -1.1, 1.1, STEEL);
  box(-.6, .6, 3.96, 4.02, -1.05, -.9, STEEL);
  box(-.8, .8, 4.02, 4.07, .75, .85, DARK);
  box(-.8, .8, 4.02, 4.07, 1.05, 1.15, DARK);
  box(-.05, .05, 3.98, 4.04, -1, 1.1, STEEL);
  return geometry();
}

// A stock for surface.js and trains.js, see stocks.js. units is how many trains are coupled.
function emu(name, units = 1) {
  const kind = KINDS[name], cars = kind.cars * units, body = kind.long - .34, gates = kind.doors.map(z => ({ z, half: kind.gate })), own = i => i % kind.cars, back = i => own(i) === kind.cars - 1, cab = i => own(i) === 0 || back(i);
  return {
    sealed: true, cars, long: kind.long, body, floor: FLOOR, wall: kind.half - .12, skin: kind.half, room: 1.1, ducks: false, gate: kind.gate, shift: 0, arms: i => kind.arms.includes(own(i)),
    at: (row, s, i) => lay(row, s + ((cars - 1) / 2 - i) * kind.long, kind.long * .35),
    pose(row, s, i) {
      const { middle, yaw, tilt } = this.at(row, s, i);
      return { middle, origin: middle, yaw, tilt, back: back(i), part: cab(i) ? 'cab' : 'car', along: s + ((cars - 1) / 2 - i) * kind.long };
    },
    doors: () => gates, ends: () => [-body / 2, body / 2], joined: () => undefined, solid: () => [], seats: () => [], roof: () => 2,
    look: () => ({
      parts: Object.fromEntries(['cab', 'car'].map(part => [part, {
        open: carShape(kind, part === 'cab', 'open'), fine: carShape(kind, part === 'cab', 'fine'), plain: carShape(kind, part === 'cab', 'plain'), room: roomShape(kind, part === 'cab'),
        glass: glass([-1, 1].flatMap(s => kind.windows.filter(([, b]) => part === 'car' || b < kind.long / 2 - nose(kind) - 1.27).map(([a, b]) => [s * (kind.half - .04), SILL, HIGH, a, b])))
      }])),
      leaf: leafShape(kind), leafGlass: glass([[0, 1.5, HIGH, -kind.gate / 2 + .1, kind.gate / 2 - .1]])
    })
  };
}
export const emus = { 378: emu(378), 710: emu(710), '710 x2': emu(710, 2), 345: emu(345), '357 x2': emu(357, 2), 720: emu(720) };
