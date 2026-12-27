import * as THREE from 'three';
import { BLACK, DEGREE, GREY, LIGHT, RED, SILVER, both, box, finish, guard, loft, pedals, piece, tube, turned, wheel } from './shapes.js';

// A folding bike with small wheels, a long low main tube and a high seat post.
export function createFoldingBike() {
  const GREEN = 0x021a0d, bike = new THREE.Group(), sides = 10, thin = 7;
  const front = [0, .21, .525], rear = [0, .21, -.52], axle = [0, .29, -.11], tilt = 17 * DEGREE, size = { radius: .21, tyre: .018, spokes: 20 };
  const along = y => .497 - (y - .21) * Math.tan(tilt), seat = y => -.11 - (y - .29) * .31;
  const frame = piece('frame'), steer = piece('steer', [0, .5, along(.5)], -tilt);

  // The main tube bends down to the seat tube. Two collars and a lever make the hinge.
  const main = [[0, .575, along(.575) - .01], [0, .565, .26], [0, .52, .11], [0, .44, -.04], [0, .36, -.14]];
  frame.add('paint', GREEN, tube(main, [.026, .029], sides, 14), tube([[0, .265, seat(.265)], [0, .56, seat(.56)]], .0225, sides),
    tube([[0, .5, along(.5)], [0, .635, along(.635)]], .0245, sides));
  frame.add('metal', SILVER, tube([[0, .5585, .222], [0, .5525, .2]], [.034, .036], sides), tube([[0, .551, .196], [0, .544, .174]], [.034, .036], sides));
  both(x => frame.add('paint', GREEN, tube([[.028 * x, .235, -.155], [.052 * x, .21, -.52]], .0095, thin),
    tube([[.014 * x, .475, -.205], [.048 * x, .4, -.31], [.054 * x, .215, -.52]], .008, thin, 6)));
  frame.add('matt', BLACK, tube([[0, .475, seat(.475) - .02], [0, .472, seat(.475) - .062]], .021, 10));
  frame.add('metal', SILVER, tube([[0, .55, seat(.55)], [0, .885, seat(.905)]], .016, 10));
  frame.add('matt', BLACK, loft([[-.43, .91, .04, .012], [-.415, .914, .072, .024], [-.35, .908, .078, .03], [-.285, .904, .05, .028],
    [-.215, .902, .026, .022], [-.15, .899, .02, .017], [-.142, .897, .01, .01]], 2.4, 12));
  frame.add('matt', BLACK, guard(rear, .234, .027, 35, 188, 14));
  frame.add('paint', RED, box(.03, .03, .008, 0, .36, -.735));
  frame.add('matt', BLACK, turned([[-.034, .012], [-.034, .024], [.034, .024], [.034, .012]], axle, 12));
  frame.add('metal', SILVER, tube([[.036, .556, .21], [.05, .545, .19], [.05, .5, .165]], .006, 5, 5));
  frame.add('metal', GREY, tube([[0, .545, seat(.545)], [0, .572, seat(.572)]], .027, 10), tube([[.02, .558, seat(.558)], [.03, .553, -.13]], .005, 5));
  frame.add('metal', GREY, box(.03, .03, .05, 0, .873, -.3), box(.012, .008, .2, .022, .88, -.3), box(.012, .008, .2, -.022, .88, -.3));
  both(x => frame.add('metal', SILVER, tube([[.03 * x, .3, -.735], [.055 * x, .21, -.52]], .002, 3)));
  frame.add('metal', SILVER, box(.02, .035, .02, 0, .36, -.725));
  // The bag hangs on a block on the frame, so it does not turn with the bar.
  frame.add('matt', GREY, box(.045, .07, .05, 0, .56, along(.56) + .045));
  const BAG = 0x33281a, FLAP = 0x241c12;
  frame.add('matt', BAG, loft([[.44, .59, .125, .1], [.452, .59, .138, .113], [.55, .59, .138, .113], [.578, .586, .125, .1]], 6, 16));
  frame.add('matt', FLAP, loft([[.436, .678, .132, .036], [.448, .678, .144, .041], [.556, .678, .144, .041], [.59, .666, .132, .041]], 6, 16));
  both(x => frame.add('matt', BLACK, box(.02, .105, .006, .07 * x, .632, .59)));
  both(x => frame.add('metal', SILVER, box(.028, .018, .008, .07 * x, .595, .592)));
  frame.add('matt', BLACK, tube([[.055, .715, .5], [.045, .738, .5], [-.045, .738, .5], [-.055, .715, .5]], .006, 5, 8));

  both(x => steer.add('paint', GREEN, tube([[.02 * x, .475, along(.475)], [.044 * x, .445, along(.445)], [.046 * x, .21, .525]], [.0095, .0125], thin, 6)));
  steer.add('paint', GREEN, tube([[0, .655, along(.655)], [0, .94, along(.94)]], .0195, sides));
  steer.add('metal', SILVER, tube([[0, .635, along(.635)], [0, .672, along(.672)]], .031, sides));
  // The middle of the bar is low and the ends rise.
  const half = [[.275, 1.045, .205], [.17, 1.055, .232], [.115, 1.04, .243], [.075, .985, .258], [.045, .948, .268]];
  steer.add('metal', SILVER, tube([...half, ...half.slice().reverse().map(([x, y, z]) => [-x, y, z])], .0115, 7, 30));
  both(x => {
    steer.add('matt', BLACK, tube([[.285 * x, 1.044, .2025], [.175 * x, 1.0545, .231]], .0165, 8));
    steer.add('metal', GREY, tube([[.165 * x, 1.045, .247], [.2 * x, 1.03, .26], [.27 * x, 1.022, .243]], .0045, 5, 6));
    steer.add('matt', BLACK, tube([[.16 * x, 1.045, .25], [.1 * x, .97, .36], [.04 * x, .75, .37], [.03 * x, .6, .33]], .0035, 4, 9));
  });
  steer.add('matt', BLACK, guard(front, .234, .027, 72, 192, 12));
  steer.add('metal', GREY, box(.05, .05, .022, 0, .465, along(.465) + .045));
  steer.add('metal', SILVER, tube([[.03, .655, along(.655)], [.045, .66, .34], [.045, .71, .33]], .005, 5, 5));
  steer.add('matt', BLACK, tube([[0, .455, .5], [0, .455, .555]], .02, 10));
  steer.add('lamp', LIGHT, tube([[0, .455, .5555], [0, .455, .558]], .017, 10));

  // The chain runs on the right, over a large ring and a small cog.
  const crank = piece('crank', axle);
  crank.add('metal', SILVER, turned([[-.046, .098], [-.042, .098], [-.042, .084], [-.046, .084]], axle, 28, false));
  for (let k = 0; k < 5; k++) {
    const a = k * 2 * Math.PI / 5;
    crank.add('metal', SILVER, tube([[-.044, .29, -.11], [-.044, .29 + .088 * Math.cos(a), -.11 + .088 * Math.sin(a)]], [.003, .009], 4));
  }
  frame.add('metal', GREY, tube([[-.044, .384, -.13], [-.044, .243, -.525]], [.003, .005], 4), tube([[-.044, .196, -.13], [-.044, .178, -.52]], [.003, .005], 4));
  pedals(crank, axle, .17, .075, SILVER);
  crank.into(bike);
  wheel('frontWheel', front, { ...size, hub: .036, flange: .02 }).into(steer);
  const back = wheel('rearWheel', rear, { ...size, hub: .042, flange: .03 });
  back.add('metal', GREY, turned([[-.047, .01], [-.047, .034], [-.041, .034], [-.041, .01]], rear, 12));
  back.into(bike);
  frame.into(bike);
  steer.into(bike);
  return finish(bike, steer, { name: 'Folding bike', front, rear, wheel: size, crankLength: .17, gear: 3.4,
    saddle: [0, .937, -.32], grip: [.23, 1.066, .216] });
}
