import * as THREE from 'three';
import { lay, place } from './rails.js';
import { emus } from './emu.js';
import * as dlr from './surface-shape.js';
import { CAR, CARS, DIVIDERS, DOORS, FLOOR, LEAF, PITCH, POLES, SEATS, SINGLES } from './train-shape.js';

// What the page has to know about a train that people can ride in. A car here is a stiff part with a place of its own, and z counts
// from its middle, ahead along the track. x is to the left.
//   at      where a car of a train stands whose middle is so far along a track
//   doors   on each side of a car, with half their width
//   ends    how far the room of a car reaches. joined says which car one walks on into there, if any.
//   wall, skin   the inside and the outside of its sides
//   solid, seats  the things inside, as [x0, x1, z0, z1], and the places to sit, with 1 or -1 behind for one that looks along the car
//   roof    how high the camera may go above the floor
//   ducks   whether the doors are lower than a person
//   sealed  whether people can only look at it
// Those in the open also have what surface.js draws them with:
//   pose    how a body stands, with its origin and its part. back says that it looks back, and along is its place on the track
//   look    the shapes of each part, and of half a door. Doors reach gate metres to both sides, and shift is added to their z
const flat = list => list.map(([x0, x1, , , z0, z1]) => [x0, x1, z0, z1]), END = CAR / 2 - .1, WHEELS = 5.562;
export const tube = {
  cars: CARS, long: PITCH, body: CAR, floor: FLOOR, wall: 1.13, skin: 1.32, room: 1, ducks: true,
  at: (row, s, i) => lay(row, s + ((row.cars - 1) / 2 - i) * PITCH, WHEELS),
  // The driver's cab takes the place of the outermost single door.
  doors: (row, car) => [...DOORS.map(z => ({ z, half: LEAF })), ...SINGLES.filter(z => !(car === 0 && z > 0) && !(car === row.cars - 1 && z < 0)).map(z => ({ z, half: LEAF / 2 }))],
  ends: () => [-END, END], joined: () => undefined,
  solid: () => TUBE_SOLID, seats: () => TUBE_SEATS, roof: x => 1.86 - .22 * Math.abs(x)
};
const TUBE_SOLID = flat([...SEATS, ...DIVIDERS, ...POLES]), sit = list => flat(list.filter(([x0, x1]) => x1 - x0 > .2)), TUBE_SEATS = sit(SEATS);

// A train of the DLR has six bodies. In each pair the first one has its joint behind it, and the second one in front.
const { BODY, BOGIE, GAP } = dlr, MIDDLE = BODY / 2, UNIT = 2 * BODY + GAP, along = new THREE.Vector3();
const turn = ([x0, x1, z0, z1], back) => back ? [-x1, -x0, MIDDLE - z1, MIDDLE - z0] : [x0, x1, z0 - MIDDLE, z1 - MIDDLE];
const both = list => [false, true].map(back => list.map(box => turn(box, back)));
const JOINT = .6, SOLID = both([...flat([...dlr.SEATS, ...dlr.FRONTS, ...dlr.POLES]), [-2, -JOINT, -.1, .1], [JOINT, 2, -.1, .1]]), BENCHES = both(flat(dlr.SEATS)).map((list, i) => [...list, ...both(flat(dlr.FRONTS))[i].map(box => [...box, i ? -1 : 1])]),
  GATES = both(dlr.DOORS.map(z => [0, 0, z, z])).map(list => list.map(([, , z]) => ({ z, half: dlr.DOOR })));
export const b07 = {
  cars: 2 * dlr.CARS, long: BODY + GAP / 2, body: BODY, floor: dlr.FLOOR, wall: 1.2, skin: 1.33, room: 1.1, ducks: false,
  // The metres along the track to the joint of a body, which is where it turns.
  joint: (s, i) => s + ((dlr.CARS - 1) / 2 - (i >> 1)) * UNIT,
  at(row, s, i) {
    const way = i % 2 ? -1 : 1, joint = this.joint(s, i), car = lay(row, joint + way * BOGIE / 2, BOGIE / 2);
    // The wheels are at the joint and near the cab, and the middle of the body a little farther on.
    along.subVectors(car.middle, place(row, joint, along)).multiplyScalar(MIDDLE / (BOGIE / 2) - 1);
    car.middle.add(along);
    return car;
  },
  gate: dlr.DOOR, shift: MIDDLE,
  pose(row, s, i) {
    // A body turns about its joint.
    const way = i % 2 ? -1 : 1, joint = this.joint(s, i);
    return { ...lay(row, joint + way * BOGIE / 2, BOGIE / 2), origin: place(row, joint), back: way < 0, part: 'body', along: joint + way * MIDDLE };
  },
  look: () => ({
    parts: { body: { open: dlr.bodyShape(false, true), fine: dlr.bodyShape(false), plain: dlr.bodyShape(true), room: dlr.roomShape(), glass: dlr.bodyGlass() } },
    leaf: dlr.leafShape(), leafGlass: dlr.leafGlass()
  }),
  doors: (row, car) => GATES[car % 2],
  ends: car => car % 2 ? [-MIDDLE + .35, MIDDLE + 1] : [-MIDDLE - 1, MIDDLE - .35],
  joined: (car, z) => car % 2 ? z > MIDDLE ? car - 1 : undefined : z < -MIDDLE ? car + 1 : undefined,
  solid: car => SOLID[car % 2], seats: car => BENCHES[car % 2], roof: () => 2.1
};
export const stocks = { B07: b07, ...emus };
