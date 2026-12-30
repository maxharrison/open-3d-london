import * as THREE from 'three';
import { BLACK, DEGREE, GREY, LIGHT, RED, SILVER, both, box, finish, guard, loft, pedals, piece, tube, turned, wheel } from './shapes.js';

// A folding bike with small wheels, a long flat main tube, a slim stem and a very long seat post. Compared with two photos,
// CC BY-SA 4.0 on Wikimedia Commons: "0x-brompton-li.jpg" by Oxensepp and "Brompton B75 0660.jpg" by Ashley Pomeroy.
export function createFoldingBike() {
  const GREEN = 0x021a0d, bike = new THREE.Group(), sides = 10;
  const front = [0, .21, .53], rear = [0, .21, -.53], axle = [0, .275, -.13], tilt = 16 * DEGREE, size = { radius: .21, tyre: .018, spokes: 20, rims: SILVER };
  const along = y => .386 - (y - .495) * Math.tan(tilt), seat = y => -.212 - (y - .47) * .31;     // the steering axis and the seat
  const frame = piece('frame'), steer = piece('steer', [0, .455, along(.455)], -tilt);

  // The main tube is a flat bow that meets the seat tube high up. A short strut below it runs down to the crank.
  frame.add('paint', GREEN, tube([[0, .497, along(.497)], [0, .504, .265], [0, .505, .13], [0, .487, -.01], [0, .455, -.12], [0, .425, -.2]], .0235, sides, 18),
    tube([[0, .448, -.052], [0, .41, -.083], [0, .36, -.1], [0, .285, -.115]], [.0125, .015], 8, 9),
    tube([[0, .262, seat(.262)], [0, .485, seat(.485)]], .0215, sides), tube([[0, .455, along(.455)], [0, .54, along(.54)]], .023, sides));
  // Two collars and a lever make the hinge.
  frame.add('paint', GREEN, tube([[0, .504, .272], [0, .5045, .247]], [.029, .034], sides), tube([[0, .5047, .243], [0, .505, .218]], [.029, .034], sides));
  frame.add('metal', GREY, tube([[.03, .515, .245], [.042, .5, .242], [.04, .455, .225]], .005, 5, 5));
  // The rear triangle turns under the crank and rests on a rubber block.
  both(x => frame.add('paint', GREEN, tube([[.03 * x, .25, -.225], [.054 * x, .21, -.53]], .0095, 7),
    tube([[.016 * x, .432, -.302], [.046 * x, .36, -.4], [.056 * x, .215, -.53]], .008, 7, 6)));
  frame.add('paint', GREEN, tube([[0, .425, -.31], [0, .25, -.225]], .0095, 7), tube([[-.034, .25, -.225], [.034, .25, -.225]], .014, 8), tube([[0, .255, -.225], [0, .27, -.15]], .014, 7));
  frame.add('matt', BLACK, tube([[-.022, .443, -.305], [.022, .443, -.305]], .021, 10));
  frame.add('metal', SILVER, tube([[0, .443, -.29], [0, .45, seat(.45) - .015]], .011, 8));

  frame.add('metal', SILVER, tube([[0, .47, seat(.47)], [0, .873, seat(.873)]], .0162, 10), box(.02, .035, .034, 0, .36, -.724));
  frame.add('matt', BLACK, tube([[0, .47, seat(.47)], [0, .497, seat(.497)]], .0265, 10), tube([[.02, .483, seat(.483)], [.03, .478, -.14]], .005, 5),
    box(.03, .035, .045, 0, .865, seat(.865)));
  frame.add('metal', GREY, box(.012, .008, .19, .022, .878, -.32), box(.012, .008, .19, -.022, .878, -.32));
  frame.add('matt', BLACK, loft([[-.463, .914, .045, .012], [-.447, .916, .07, .022], [-.385, .906, .076, .027], [-.315, .9, .05, .026],
    [-.245, .9, .027, .021], [-.185, .898, .02, .017], [-.175, .895, .01, .01]], 2.4, 12));
  frame.add('metal', SILVER, guard(rear, .232, .026, 40, 172, 12));
  frame.add('matt', BLACK, box(.052, .041, .025, 0, .36, -.746));
  frame.add('lamp', RED, box(.042, .03, .009, 0, .36, -.761));
  both(x => frame.add('metal', SILVER, tube([[.026 * x, .3, -.745], [.056 * x, .21, -.53]], .002, 3)));
  frame.add('matt', BLACK, turned([[-.034, .012], [-.034, .024], [.034, .024], [.034, .012]], axle, 12));

  // The bag hangs on a block on the frame, so it does not turn with the bar.
  const BAG = 0x33281a, FLAP = 0x241c12;
  frame.add('matt', BLACK, box(.045, .06, .05, 0, .505, along(.505) + .04));
  frame.add('matt', BAG, loft([[.445, .575, .115, .085], [.456, .575, .127, .098], [.545, .575, .127, .098], [.57, .572, .115, .085]], 6, 16));
  frame.add('matt', FLAP, loft([[.441, .648, .121, .034], [.452, .648, .133, .039], [.551, .648, .133, .039], [.582, .638, .121, .038]], 6, 16));
  both(x => frame.add('matt', BLACK, box(.018, .09, .006, .065 * x, .608, .582)));
  both(x => frame.add('metal', SILVER, box(.026, .016, .008, .065 * x, .575, .584)));
  frame.add('matt', BLACK, tube([[.05, .684, .5], [.04, .705, .5], [-.04, .705, .5], [-.05, .684, .5]], .006, 5, 8));

  // The fork bends forward to the axle.
  steer.add('paint', GREEN, tube([[-.043, .432, along(.432)], [.043, .432, along(.432)]], .0145, 8));
  both(x => steer.add('paint', GREEN, tube([[.043 * x, .437, along(.437)], [.046 * x, .33, along(.33) + .004], [.047 * x, .255, .49], [.047 * x, .205, .532]], [.0095, .0135], 7, 8)));
  steer.add('metal', SILVER, tube([[0, .54, along(.54)], [0, .565, along(.565)]], .021, sides));
  steer.add('paint', GREEN, tube([[0, .565, along(.565)], [0, .59, along(.59)]], [.026, .032], sides), tube([[0, .59, along(.59)], [0, .865, along(.865)]], .0165, sides));
  steer.add('metal', GREY, tube([[.024, .578, along(.578)], [.042, .582, .345], [.042, .64, .325]], .005, 5, 5));
  // The middle of the bar is low and the ends rise.
  const half = [[.27, 1.018, .193], [.165, 1.025, .224], [.112, 1.01, .25], [.078, .955, .272], [.045, .885, .279]];
  steer.add('metal', SILVER, tube([...half, ...half.slice().reverse().map(([x, y, z]) => [-x, y, z])], .0115, 7, 30), tube([[-.025, .872, .281], [.025, .872, .281]], .018, 8));
  both(x => {
    steer.add('matt', BLACK, tube([[.28 * x, 1.017, .19], [.17 * x, 1.0245, .2225]], .0165, 8));
    steer.add('metal', GREY, tube([[.16 * x, 1.015, .252], [.195 * x, 1, .262], [.265 * x, .992, .243]], .0045, 5, 6));
    steer.add('matt', BLACK, tube([[.155 * x, 1.015, .256], [.1 * x, .93, .385], [.04 * x, .7, .392], [.028 * x, .54, .36]], .0035, 4, 9));
  });
  steer.add('metal', SILVER, guard(front, .232, .026, 78, 178, 10));
  steer.add('matt', BLACK, loft([[.3, .2, .026, .002], [.304, .2, .026, .035], [.31, .2, .026, .035], [.314, .2, .026, .002]], 4, 6));
  steer.add('metal', GREY, box(.05, .05, .022, 0, .445, along(.445) + .035));
  steer.add('matt', BLACK, tube([[0, .455, .49], [0, .455, .56]], .02, 10));
  steer.add('lamp', LIGHT, tube([[0, .455, .5605], [0, .455, .563]], .017, 10));

  // The chain runs on the right, over a large ring and a small cog.
  const crank = piece('crank', axle), [, y, z] = axle;
  crank.add('metal', SILVER, turned([[-.046, .09], [-.042, .09], [-.042, .077], [-.046, .077]], axle, 28, false));
  for (let k = 0; k < 5; k++) {
    const a = k * 2 * Math.PI / 5;
    crank.add('metal', SILVER, tube([[-.044, y, z], [-.044, y + .081 * Math.cos(a), z + .081 * Math.sin(a)]], [.003, .009], 4));
  }
  frame.add('metal', GREY, tube([[-.044, .361, -.15], [-.044, .243, -.535]], [.003, .005], 4), tube([[-.044, .189, -.15], [-.044, .178, -.53]], [.003, .005], 4));
  pedals(crank, axle, .17, .075, SILVER);
  crank.into(bike);
  wheel('frontWheel', front, { ...size, hub: .036, flange: .02 }).into(steer);
  const back = wheel('rearWheel', rear, { ...size, hub: .042, flange: .03 });
  back.add('metal', GREY, turned([[-.047, .01], [-.047, .034], [-.041, .034], [-.041, .01]], rear, 12));
  back.into(bike);
  frame.into(bike);
  steer.into(bike);
  return finish(bike, steer, { name: 'Folding bike', front, rear, wheel: size, crankLength: .17, gear: 3.4,
    saddle: [0, .927, -.345], grip: [.225, 1.037, .206] });
}
