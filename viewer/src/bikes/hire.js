import * as THREE from 'three';
import { BLACK, DEGREE, GREY, LIGHT, RED, SILVER, WHITE, both, box, finish, guard, loft, pedals, piece, tube, turned, wheel } from './shapes.js';

// An electric bike to hire: a deep step-through frame, fat tyres and a basket.
export function createHireBike() {
  const LIME = 0x5fc20a, bike = new THREE.Group(), sides = 10, thin = 7;
  const front = [0, .33, .56], rear = [0, .33, -.56], axle = [0, .29, -.1], tilt = 20 * DEGREE, size = { radius: .33, tyre: .028, spokes: 20 };
  const along = y => .512 - (y - .33) * Math.tan(tilt);     // the steering axis
  const frame = piece('frame'), steer = piece('steer', [0, .66, along(.66)], -tilt);
  const seat = y => -.1 - (y - .29) * .36;

  frame.add('paint', LIME, tube([[0, .745, along(.745) - .01], [0, .645, .27], [0, .535, .185], [0, .41, .095], [0, .325, -.01], [0, .3, -.12]],
    [[.032, .042], [.037, .05], [.044, .058], [.05, .066], [.052, .066], [.028, .036]], 12, 20));
  frame.add('paint', WHITE, tube([[0, .27, seat(.27)], [0, .45, seat(.45)], [0, .67, seat(.67)]], [[.036, .05], [.029, .036], [.027, .03]], sides, 6));
  frame.add('paint', LIME, tube([[0, .675, along(.675)], [0, .835, along(.835)]], .034, sides));
  both(x => frame.add('paint', WHITE, tube([[.03 * x, .3, -.13], [.066 * x, .315, -.36], [.074 * x, .33, -.56]], [.011, .017], thin, 5),
    tube([[.026 * x, .65, seat(.62)], [.062 * x, .6, -.36], [.074 * x, .34, -.56]], .011, thin, 6)));
  // A long housing covers the chain. The box over the rear wheel holds the lock.
  frame.add('matt', GREY, tube([[-.07, .29, -.05], [-.074, .305, -.3], [-.078, .33, -.585]], [[.012, .058], [.012, .05], [.012, .042]], 8, 6));
  frame.add('paint', WHITE, loft([[-.262, .72, .034, .045], [-.29, .74, .062, .062], [-.38, .752, .068, .066], [-.5, .745, .062, .052], [-.535, .737, .048, .036], [-.545, .735, .036, .024]], 4, 14),
    guard(rear, .362, .043, 28, 192, 18));
  frame.add('paint', RED, box(.062, .03, .012, 0, .735, -.548));
  frame.add('matt', BLACK, turned([[-.055, .03], [-.055, .05], [.055, .05], [.055, .03]], axle, 14));
  frame.add('metal', SILVER, tube([[0, .64, seat(.64)], [0, .885, seat(.885)]], .0155, 8));
  frame.add('matt', BLACK, loft([[-.47, .912, .045, .012], [-.455, .915, .08, .026], [-.39, .908, .09, .034], [-.32, .902, .062, .034],
    [-.25, .9, .034, .027], [-.195, .898, .024, .02], [-.185, .896, .012, .012]], 2.4, 12));
  frame.add('paint', LIME, tube([[0, .655, seat(.655)], [0, .69, seat(.69)]], .033, 10));
  frame.add('metal', SILVER, tube([[.02, .675, seat(.675) - .03], [.075, .672, seat(.675) - .028]], .006, 5));
  // Springs under the saddle.
  both(x => frame.add('metal', GREY, tube([[.05 * x, .845, -.43], [.055 * x, .89, -.435]], .014, 6)));
  frame.add('metal', GREY, box(.11, .012, .1, 0, .862, -.37));

  // The fork, the stem and a wide bar that sweeps back.
  steer.add('paint', LIME, tube([[-.062, .69, along(.69)], [0, .7, along(.7)], [.062, .69, along(.69)]], .02, 7, 2));
  both(x => steer.add('paint', LIME, tube([[.06 * x, .695, along(.695)], [.063 * x, .5, along(.5) + .006], [.062 * x, .33, .56]],
    [[.015, .02], [.014, .019], [.011, .014]], 7, 5)));
  steer.add('matt', BLACK, tube([[0, .83, along(.83)], [0, 1.045, along(1.045)]], [.022, .026], 8));
  const bar = [[.315, 1.085, .075], [.2, 1.09, .125], [.09, 1.055, .22], [0, 1.045, .245]];
  steer.add('matt', GREY, tube([...bar, ...bar.slice(0, 3).reverse().map(([x, y, z]) => [-x, y, z])], .0125, 7, 18));
  both(x => {
    steer.add('matt', BLACK, tube([[.325 * x, 1.0845, .071], [.205 * x, 1.0905, .123]], .0185, 8));
    // Brake levers and their cables.
    steer.add('metal', GREY, tube([[.19 * x, 1.082, .14], [.23 * x, 1.07, .155], [.31 * x, 1.062, .13]], .005, 5, 6));
    steer.add('matt', BLACK, tube([[.185 * x, 1.085, .15], [.12 * x, 1.06, .33], [.04 * x, .93, .37], [.02 * x, .84, .36]], .004, 4, 9));
  });
  steer.add('matt', BLACK, loft([[.2, 1.08, .045, .012], [.225, 1.085, .05, .016], [.285, 1.07, .045, .014]], 4, 10));
  steer.add('paint', WHITE, guard(front, .362, .043, 52, 195, 16));

  // The basket: slats between three hoops.
  const wall = (h, u) => {      // h from the bottom to the top, u once round it
    const w = .14 + .045 * h, near_ = .4 - .03 * h, far = .64 + .06 * h, y = .755 + .23 * h;
    const [k, f] = [Math.floor(u) % 4, u % 1], corners = [[-w, near_], [w, near_], [w, far], [-w, far]], [a, b] = [corners[k], corners[(k + 1) % 4]];
    return [a[0] + (b[0] - a[0]) * f, y, a[1] + (b[1] - a[1]) * f];
  };
  for (const h of [0, .5, 1]) for (let k = 0; k < 4; k++) steer.add('matt', BLACK, tube([wall(h, k), wall(h, k + .9999)], h === 1 ? .009 : .006, 4));
  for (let k = 0; k < 28; k++) steer.add('matt', BLACK, tube([wall(0, k / 7), wall(1, k / 7)], [.0045, .0045], 3));
  steer.add('matt', BLACK, box(.28, .012, .24, 0, .752, .52));
  both(x => steer.add('metal', GREY, tube([[.07 * x, .35, .56], [.11 * x, .75, .6]], .006, 5)));
  steer.add('paint', WHITE, box(.2, .1, .008, 0, .885, .694));
  steer.add('matt', BLACK, loft([[.6, .715, .025, .02], [.63, .715, .036, .028], [.668, .715, .036, .028]], 4, 10));
  steer.add('lamp', LIGHT, box(.054, .036, .004, 0, .715, .67));

  const crank = piece('crank', axle);
  pedals(crank, axle, .165, .095, GREY);
  crank.into(bike);
  // The motor sits in the front hub.
  wheel('frontWheel', front, { ...size, hub: .042, flange: .085, colour: GREY }).into(steer);
  wheel('rearWheel', rear, { ...size, hub: .045, flange: .04, colour: GREY }).into(bike);
  const stand = piece('stand', [.06, .275, -.17]);
  stand.add('metal', GREY, tube([[.06, .275, -.17], [.085, .277, -.32], [.125, .272, -.455]], .009, 6, 4), box(.035, .012, .03, .128, .27, -.46));
  stand.into(bike);
  frame.into(bike);
  steer.into(bike);
  return finish(bike, steer, { name: 'Hire bike', front, rear, wheel: size, crankLength: .165, gear: 2.2, standDown: -66 * DEGREE,
    saddle: [0, .94, -.36], grip: [.265, 1.1, .097] });
}
