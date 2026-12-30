import * as THREE from 'three';
import { vehicleSign } from '../vehicles.js';
import { BLACK, DEGREE, GREY, LIGHT, RED, SILVER, WHITE, both, box, finish, guard, loft, pedals, piece, slab, tub, tube, turned, wheel } from './shapes.js';

// An electric bike to hire: a deep white frame with its battery, a green front with a basket, and a cover over the rear
// wheel. Compared with two photos by Acabashi, CC BY-SA 4.0: "Lime bicycle electric motor cycle Broadwater Farm Estate
// Tottenham 01" and "03", on Wikimedia Commons.
export function createHireBike() {
  const GREEN = 0x257544, BATTERY = 0x4d5257, bike = new THREE.Group();
  const front = [0, .335, .585], rear = [0, .335, -.585], axle = [0, .3, -.13], tilt = 19 * DEGREE;
  const size = { radius: .335, tyre: .026, spokes: 20, rims: BLACK, wires: GREY, colour: GREY };
  const along = y => .535 - (y - .335) * Math.tan(tilt), seat = y => -.17 - (y - .4) * .32;      // the steering axis and the seat
  const frame = piece('frame'), steer = piece('steer', [0, .7, along(.7)], -tilt);

  // The main beam comes down from the head and runs on as two arms to the rear axle. The battery lies in its back.
  frame.add('paint', WHITE, tube([[0, .875, .3], [0, .72, .212], [0, .56, .115], [0, .44, .025], [0, .385, -.085], [0, .372, -.23]],
    [[.038, .066], [.047, .088], [.053, .1], [.053, .094], [.05, .066], [.036, .038]], 14, 20, 3.4));
  both(x => frame.add('paint', WHITE, tube([[.035 * x, .375, -.17], [.075 * x, .365, -.33], [.082 * x, .34, -.6]], [[.014, .034], [.013, .032], [.012, .03]], 8, 7, 3)));
  frame.add('paint', WHITE, tube([[0, .37, seat(.37)], [0, .52, seat(.52)], [0, .67, seat(.67)]], [[.04, .05], [.032, .036], [.026, .028]], 10, 5));
  frame.add('matt', BATTERY, tube([[0, .82, .155], [0, .565, .006]], [.04, .034], 12, 1, 5));
  frame.add('matt', BLACK, tube([[0, .715, along(.715) - .035], [0, .93, along(.93) - .035]], [.034, .04], 10, 1, 4), box(.05, .02, .05, 0, .555, -.008));

  // The cover hides the upper half of the rear wheel.
  frame.add('matt', BLACK, slab([[-.21, .44], [-.235, .62], [-.29, .705], [-.37, .745], [-.48, .755], [-.62, .745], [-.76, .715], [-.87, .66], [-.905, .61],
    [-.885, .56], [-.78, .475], [-.64, .42], [-.47, .385], [-.3, .385]].reverse(), .076, .022));
  frame.add('matt', GREY, guard(rear, .352, .049, 27, 168, 12));
  frame.add('matt', BLACK, box(.066, .048, .028, 0, .63, -.898));
  frame.add('lamp', RED, box(.054, .036, .012, 0, .63, -.916));
  frame.add('metal', SILVER, tube([[0, .64, seat(.64)], [0, .9, seat(.9)]], .0155, 8));
  frame.add('metal', GREY, tube([[0, .655, seat(.655)], [0, .69, seat(.69)]], .031, 10), tube([[.02, .675, seat(.675)], [.07, .67, seat(.675) + .03]], .006, 5),
    box(.09, .012, .1, 0, .878, -.34));
  frame.add('matt', BLACK, loft([[-.46, .922, .045, .012], [-.445, .925, .078, .026], [-.38, .918, .088, .034], [-.31, .912, .06, .034],
    [-.24, .91, .033, .027], [-.185, .908, .024, .02], [-.175, .906, .012, .012]], 2.4, 12));
  frame.add('matt', BLACK, turned([[-.06, .03], [-.06, .055], [.06, .055], [.06, .03]], axle, 14),
    tube([[-.068, .3, -.12], [-.07, .325, -.36], [-.074, .335, -.6]], [[.008, .05], [.008, .024], [.008, .036]], 8, 6));

  // The fork, the head and the cover of the bar are one green shape.
  steer.add('paint', GREEN, tube([[0, .69, along(.69)], [0, 1.05, along(1.05)]], [.046, .036], 12, 1, 4), tube([[-.075, .715, along(.715)], [.075, .715, along(.715)]], [.034, .03], 10, 1, 4));
  both(x => steer.add('paint', GREEN, tube([[.064 * x, .73, along(.73)], [.066 * x, .52, along(.52) + .004], [.064 * x, .325, .585]], [[.013, .034], [.012, .03], [.01, .018]], 8, 6, 3)));
  const bar = [[.19, 1.112, .19], [.1, 1.098, .247], [0, 1.062, .28]], mirror = points => [...points, ...points.slice(0, -1).reverse().map(([x, y, z]) => [-x, y, z])];
  steer.add('paint', GREEN, tube(mirror(bar), [[.017, .021], [.022, .028], [.03, .042], [.022, .028], [.017, .021]], 10, 14, 3));
  both(x => {
    steer.add('metal', GREY, tube([[.185 * x, 1.112, .194], [.235 * x, 1.111, .16]], .0175, 8));
    steer.add('matt', BLACK, tube([[.23 * x, 1.111, .163], [.335 * x, 1.103, .1]], .0185, 8));
    steer.add('matt', BLACK, tube([[.19 * x, 1.095, .215], [.24 * x, 1.08, .2], [.32 * x, 1.075, .155]], .0055, 5, 6));
    steer.add('matt', BLACK, tube([[.185 * x, 1.1, .21], [.11 * x, 1.02, .27], [.05 * x, .93, .275]], .004, 4, 7));
  });
  steer.add('paint', GREEN, tub([[.81, .095, .42, .58], [.82, .108, .41, .603], [.94, .132, .38, .655], [1.055, .152, .35, .7], [1.07, .16, .343, .71]], .007));
  steer.add('matt', BLACK, guard(front, .355, .044, 43, 155, 12), box(.22, .018, .18, 0, .834, .502));
  both(x => steer.add('paint', GREEN, tube([[.07 * x, .728, .3], [.098 * x, .826, .407], [.103 * x, .847, .577]], .012, 8, 6)));
  steer.add('matt', GREY, tube([[.154, 1.069, .355], [.157, 1.069, .689], [.13, 1.069, .713], [-.13, 1.069, .713], [-.157, 1.069, .689], [-.154, 1.069, .355]], .009, 8, 12));
  steer.add('matt', BLACK, loft([[.44, .75, .025, .025], [.5, .75, .034, .036], [.565, .75, .034, .036], [.575, .75, .026, .028]], 4, 10));
  steer.add('lamp', LIGHT, box(.044, .022, .004, 0, .764, .577), box(.03, .016, .004, 0, .735, .577));

  const crank = piece('crank', axle);
  pedals(crank, axle, .165, .095, GREY);
  crank.into(bike);
  // The motor sits in the front hub.
  wheel('frontWheel', front, { ...size, hub: .046, flange: .075 }).into(steer);
  wheel('rearWheel', rear, { ...size, hub: .045, flange: .035 }).into(bike);
  const stand = piece('stand', [.06, .29, -.2]);
  stand.add('matt', BLACK, tube([[.06, .29, -.2], [.085, .292, -.34], [.125, .287, -.485]], .01, 6, 4), box(.035, .012, .03, .128, .285, -.49));
  stand.into(bike);
  frame.into(bike);
  steer.into(bike);
  const number = vehicleSign('0482', .116, .043, '#212524', '#ebece1');
  number.position.set(0, .6, -.912);
  number.rotation.y = Math.PI;
  bike.add(number);
  return finish(bike, steer, { name: 'Hire bike', front, rear, wheel: size, crankLength: .165, gear: 2.2, standDown: -66 * DEGREE,
    saddle: [0, .95, -.35], grip: [.285, 1.122, .13] });
}
