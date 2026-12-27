import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { box, skin, tube } from './bikes/shapes.js';
import { linear } from './materials.js';

// Light models of what stands in the streets of London, for thousands of copies. Metres, the origin on the ground, the
// front towards +z. Each kind has near and far, one indexed geometry each with position, normal, color and glow. glow goes from
// 0 to 1 and marks what shines at night. Below 0 it is the share of the light that does not reach a dark place. solid is what a
// car hits: [half width, half depth, height] of a box round the origin, or null. Everything is plain: no names, no cyphers, no
// signs and no adverts.

const RED = 0x8c0405, BLACK = 0x050607, IRON = 0x0b0d0e, STEEL = 0x3a3f43, GREY = 0x23282b, WHITE = 0xc8c8c0, GLASS = 0x18262c,
  WARM = 0xffd9a0, COOL = 0xf4f7ff, WOOD = 0x35200f, AMBER = 0xff5a00, STONE = 0x6b675f, BLUE = 0x02124a;

// Something round and upright, from [radius, height] pairs, from the ground up.
const post = (profile, sides = 8, x = 0, z = 0) => skin(profile.map(([r, y]) => Array.from({ length: sides }, (_, j) => {
  const a = (j + .5) * 2 * Math.PI / sides;
  return new THREE.Vector3(x + r * Math.cos(a), y, z - r * Math.sin(a));
})));
// Something square and upright, from [height, half width, half depth]. Its faces stay flat.
function stack(rings, x = 0, z = 0) {
  const shape = skin(rings.map(([y, w, d = w]) => [[w, -d], [-w, -d], [-w, d], [w, d]].map(([a, b]) => new THREE.Vector3(x + a, y, z + b))));
  shape.computeVertexNormals();
  return shape;
}
// The sides of a square or three-sided shape alone, from [height, half width, half depth], for the far levels.
const shaft = (rings, x = 0, z = 0, sides = 4) => {
  const corner = ([y, w, d = w], j) => {
    const a = (j + .5) * 2 * Math.PI / sides, k = sides === 4 ? Math.SQRT2 : 1;
    return new THREE.Vector3(x + k * w * Math.cos(a), y, z - k * d * Math.sin(a));
  };
  const shape = new THREE.BufferGeometry().setFromPoints(rings.slice(1).flatMap((top, i) => Array.from({ length: sides }, (_, j) => {
    const [a, b, c, d] = [corner(rings[i], j), corner(rings[i], j + 1), corner(top, j + 1), corner(top, j)];
    return [a, b, c, a, c, d];
  }).flat()));
  shape.computeVertexNormals();
  return shape;
};
// A flat plate that looks along x, z or up. way is 'x', 'z' or 'y', with a minus for the other side.
const plate = (way, w, h, x, y, z) => {
  const shape = new THREE.PlaneGeometry(w, h), back = way[0] === '-';
  if (way.endsWith('x')) shape.rotateY(back ? -Math.PI / 2 : Math.PI / 2);
  else if (way.endsWith('y')) shape.rotateX(back ? Math.PI / 2 : -Math.PI / 2);
  else if (back) shape.rotateY(Math.PI);
  return shape.translate(x, y, z);
};
const beam = (a, b, r, sides = 4) => tube([a, b], r, sides);

// Join parts of [colour, glow, ...shapes] to one geometry.
function join(...parts) {
  return mergeVertices(mergeGeometries(parts.flatMap(([colour, glow, ...shapes]) => shapes.map(shape => {
    const flat = shape.index ? shape.toNonIndexed() : shape, at = flat.attributes.position, count = at.count, tint = linear(colour).toArray();
    // Everything that touches the ground goes on below it, because streets slope.
    for (let i = 0; i < count; i++) if (at.getY(i) < .012) at.setY(i, -.2);
    flat.deleteAttribute('uv');
    flat.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: count }, () => tint).flat(), 3));
    return flat.setAttribute('glow', new THREE.Float32BufferAttribute(new Float32Array(count).fill(glow), 1));
  }))));
}
// The same shapes on the left and on the right.
const pair = make => [1, -1].flatMap(make);

export { post, stack, shaft, plate, join, pair };

function phoneBox() {
  const half = .455, bars = [];
  // The door and two sides have eight rows of panes, with narrow ones at the edges. The back is closed.
  for (const turn of [0, 1, -1]) {
    const put = (w, h, u, y) => box(w, h, .03, u, y, half - .03).rotateY(turn * Math.PI / 2);
    for (let k = 1; k < 8; k++) bars.push(put(.7, .022, 0, .42 + k * .207));
    bars.push(put(.022, 1.66, -.21, 1.25), put(.022, 1.66, .21, 1.25), put(.74, .32, 0, .26));
  }
  return {
    near: join([RED, 0, stack([[0, half + .01], [.1, half + .01], [.1, half - .01], [.13, half - .01]]),
      ...pair(x => pair(z => box(.1, 2, .1, x * (half - .05), 1.12, z * (half - .05)))), box(.8, 1.95, .03, 0, 1.12, .03 - half), ...bars,
      stack([[2.08, half], [2.13, half + .025], [2.16, half + .025], [2.16, half - .01], [2.32, half - .01], [2.34, half + .015], [2.37, half + .01], [2.45, .33], [2.5, .14], [2.51, .01]])],
      [GLASS, .12, box(.8, 1.72, .8, 0, 1.24, .01)],
      [WHITE, .6, box(.62, .1, .92, 0, 2.24, 0), box(.92, .1, .62, 0, 2.24, 0)]),
    far: join([RED, 0, shaft([[0, half], [2.4, half], [2.51, .1]])], [GLASS, .12, shaft([[.46, .33, .465], [2.06, .33, .465]]), shaft([[.46, .465, .33], [2.06, .465, .33]])]),
    solid: [.46, .46, 2.5]
  };
}

// The glass of a kiosk or a shelter is not drawn, only its frame.
function phoneNew() {
  const h = .4;
  return {
    near: join([GREY, 0, ...pair(x => pair(z => box(.06, 2.1, .06, x * h, 1.05, z * h))), box(.8, 1.75, .05, 0, 1.2, -h),
      ...pair(x => [box(.03, .05, .8, x * h, .32, 0), box(.03, .05, .8, x * h, 1.15, 0)]), box(.8, .05, .03, 0, .32, h), box(.8, .05, .03, 0, 1.15, h),
      stack([[2.1, .45], [2.26, .45], [2.32, .38]])],
      [BLACK, 0, box(.34, .62, .12, 0, 1.3, -.32), beam([-.21, 1.5, -.26], [-.21, 1.26, -.26], .028)], [STEEL, 0, box(.26, .3, .02, .02, 1.38, -.255), box(.6, .03, .22, 0, .95, -.28)],
      [COOL, .8, box(.5, .012, .5, 0, 2.095, 0)]),
    far: join([GREY, 0, shaft([[2.1, .45], [2.3, .42]]), plate('y', .84, .84, 0, 2.3, 0), ...pair(x => [shaft([[0, .035], [2.1, .035]], x * h, h)]), shaft([[0, .43, .03], [2.1, .43, .03]], 0, -h)]),
    solid: [.44, .44, 2.3]
  };
}

const postBox = () => ({
  near: join([BLACK, 0, post([[.25, 0], [.25, .17], [.225, .2]], 16)],
    [RED, 0, post([[.225, .2], [.215, .23], [.215, 1.38], [.235, 1.41], [.27, 1.44], [.275, 1.5], [.26, 1.55], [.18, 1.6], [.08, 1.625], [.001, 1.63]], 16),
      // The door, and a hood over the slot.
      box(.27, .74, .05, 0, .72, .2), box(.29, .03, .07, 0, 1.31, .2), box(.07, .07, .03, .08, .82, .235)],
    [BLACK, 0, box(.23, .045, .03, 0, 1.265, .208)], [WHITE, 0, box(.13, .17, .03, 0, 1.13, .208)]),
  far: join([RED, 0, shaft([[.15, .23], [1.4, .22], [1.48, .27], [1.62, .08]], 0, 0, 5)], [BLACK, 0, shaft([[0, .25], [.17, .25]], 0, 0, 5)]),
  solid: [.24, .24, 1.6]
});

const lampOld = () => ({
  near: join([IRON, 0, post([[.17, 0], [.17, .12], [.13, .18], [.12, .5], [.14, .55], [.09, .66], [.075, .8], [.06, 2], [.05, 3.05], [.075, 3.08], [.075, 3.13], [.04, 3.17], [.04, 3.3], [.09, 3.38]], 8),
      beam([-.36, 3, 0], [.36, 3, 0], .016), ...pair(x => [post([[.001, 2.965], [.03, 3], [.001, 3.035]], 6, .37 * x)]),
      // The lantern: four bars, a lid with its chimney, and a point on top.
      ...pair(x => pair(z => beam([.1 * x, 3.38, .1 * z], [.19 * x, 3.86, .19 * z], .013))), stack([[3.36, .11], [3.4, .115]]),
      stack([[3.85, .22], [3.88, .225], [4.02, .1], [4.02, .075], [4.1, .075], [4.1, .1], [4.15, .03], [4.26, .008]])],
    [WARM, 1, stack([[3.4, .095], [3.85, .18]])]),
  far: join([IRON, 0, shaft([[0, .13], [.6, .07], [3.38, .045]]), shaft([[3.85, .22], [4.2, .02]])], [WARM, 1, shaft([[3.4, .1], [3.85, .19]])]),
  solid: [.17, .17, 4.2]
});

// There can be hundreds of thousands of these, so they are the lightest.
const lampNew = () => ({
  near: join([STEEL, 0, post([[.09, 0], [.085, 1.25], [.05, 1.35], [.036, 6.75]], 6), beam([0, 6.7, 0], [0, 7, .42], .03), stack([[6.99, .11, .3], [7.06, .07, .24]], 0, .68)],
    [COOL, 1, new THREE.PlaneGeometry(.17, .46).rotateX(Math.PI / 2).translate(0, 6.985, .68)]),
  far: join([STEEL, 0, skin([[0, .075], [6.98, .04]].map(([y, w]) => [0, 1, 2].map(k => new THREE.Vector3(w * Math.cos(2.1 * k), y, -w * Math.sin(2.1 * k))))),
      box(.2, .08, .95, 0, 7.05, .48)],
    [COOL, 1, new THREE.PlaneGeometry(.2, .6).rotateX(Math.PI / 2).translate(0, 7, .66)]),
  solid: [.1, .1, 6.7]
});

const flag = x => [[RED, 0, box(.045, .3, .42, x, 2.72, .25)], [WHITE, 0, box(.045, .17, .42, x, 2.48, .25)]];
const stopPole = x => [[STEEL, 0, post([[.045, 0], [.045, 2.95], [.03, 2.98]], 8, x)], ...flag(x), [GREY, 0, box(.07, .62, .36, x, 1.45, .2)],
  [WHITE, 0, box(.078, .54, .29, x, 1.45, .2)]];
const busStop = () => ({
  near: join(...stopPole(0), [GREY, 0, post([[.1, 0], [.1, .03], [.05, .06]], 8)]),
  far: join([STEEL, 0, stack([[0, .045], [2.95, .045]])], [RED, 0, box(.05, .46, .42, 0, 2.64, .25)], [GREY, 0, box(.08, .6, .34, 0, 1.45, .2)]),
  solid: [.08, .08, 2.9]
});

// Black steel with a red bench. The bays are open, because the glass is not drawn. The panel at the end and the frame in the
// middle bay hold posters in the street, but are blank here.
function busShelter() {
  const L = 1.95, back = -.62, front = .5, seat = back + .28;
  return {
    near: join([BLACK, 0, ...[-L, -L / 3, L / 3, L].map(x => box(.07, 2.32, .07, x, 1.16, back)), box(.07, 2.32, .07, L, 1.16, front - .1),
      ...[[.3, .1], [1.04, .08], [2.24, .06]].map(([y, h]) => box(3.9, h, .04, 0, y, back)), box(.72, 1.08, .05, 0, 1.6, back),
      box(.12, 1.95, 1.04, -L, 1.2, -.08), ...[-.5, .34].map(z => box(.07, .24, .07, -L, .12, z)),
      // The roof hangs over at both ends and falls a little towards the back.
      box(4.6, .07, 1.5, -.1, 2.37, .02).rotateX(-.03), box(4.62, .15, .05, -.1, 2.41, front + .27)],
      [RED, 0, beam([-1.53, .52, seat], [1.33, .52, seat], .032, 6), ...[-1.5, 1.3].map(x => beam([x, 0, seat], [x, .52, seat], .03, 6)), box(.24, .09, .02, 1.95, 2.41, front + .295)],
      [WHITE, .12, plate('z', .6, .96, 0, 1.6, back + .03), plate('-z', .6, .96, 0, 1.6, back - .03), ...pair(x => plate(x > 0 ? 'x' : '-x', .88, 1.7, -L + .065 * x, 1.24, -.08))],
      [COOL, .9, ...pair(x => box(.9, .02, .12, x * .95, 2.325, .1))], ...stopPole(L + .5)),
    far: join([BLACK, 0, box(4.6, .14, 1.5, -.1, 2.4, .04), plate('x', 1.04, 2.2, -L, 1.1, -.08), plate('-x', 1.04, 2.2, -L, 1.1, -.08), shaft([[0, .05], [2.36, .05]], L, back, 3)],
      [STEEL, 0, shaft([[0, .06], [2.95, .05]], L + .5, 0, 3)],
      [RED, 0, plate('z', 2.8, .1, -.1, .52, seat), plate('x', .42, .46, L + .53, 2.64, .25), plate('-x', .42, .46, L + .47, 2.64, .25)]),
    solid: [2, .7, 2.4]
  };
}

// The head for the traffic looks along +z. The road is on the +x side, so the people who cross it see the small head there.
function trafficLight() {
  const disc = (r, y, z, sides = 10) => new THREE.CircleGeometry(r, sides).translate(0, y, z);
  // A round hood over each lamp keeps the sun off. It is open below.
  const hood = (r, y, z, long) => pair(way => {
    const shape = new THREE.CylinderGeometry(r, r, long, 7, 1, true, -.68 * Math.PI, 1.36 * Math.PI).rotateX(-Math.PI / 2).translate(0, y, z + long / 2);
    if (way < 0) { shape.index.array.reverse(); shape.attributes.normal.array.forEach((v, i, all) => { all[i] = -v; }); }
    return [shape];
  });
  const head = (heights, r, wide) => {
    const top = heights[0] + r + .05, low = heights.at(-1) - r - .05;
    return [box(wide, top - low, .13, 0, (top + low) / 2, .13), ...heights.flatMap(y => hood(r + .012, y, .19, r * 1.7))];
  };
  const side = shape => shape.rotateY(Math.PI / 2);
  return {
    near: join([IRON, 0, post([[.057, 0], [.057, 3.36], [.03, 3.39]], 8)], [WHITE, 0, plate('z', .56, 1.13, 0, 2.77, .08)],
      [BLACK, 0, box(.56, 1.13, .02, 0, 2.77, .069), box(.49, 1.06, .02, 0, 2.77, .08), ...head([3.05, 2.77, 2.49], .1, .27), ...head([2.62, 2.38], .085, .24).map(side), box(.1, .3, .18, -.115, 1.1, 0)],
      [0xe00200, 1, disc(.1, 3.05, .197), side(disc(.05, 2.62, .197, 6).scale(.55, 1, 1))], [0x3a1500, 0, disc(.1, 2.77, .197)], [0x003010, 0, disc(.1, 2.49, .197), side(disc(.08, 2.38, .197, 8))],
      // The box with the button is black, with a yellow back.
      [0xc08a00, 0, box(.035, .31, .19, -.065, 1.1, 0)], [WHITE, 0, plate('-x', .14, .07, -.167, 1.19, 0)], [WHITE, .5, plate('-x', .14, .05, -.167, 1.115, 0)], [STEEL, 0, plate('-x', .035, .035, -.167, .99, 0)]),
    far: join([IRON, 0, shaft([[0, .06], [3.36, .06]], 0, 0, 3)], [WHITE, 0, plate('z', .56, 1.13, 0, 2.77, .07)],
      [BLACK, 0, plate('-z', .56, 1.13, 0, 2.77, .06), box(.47, 1.04, .1, 0, 2.77, .1)], [0xe00200, 1, plate('z', .17, .17, 0, 3.05, .16)], [0xc08a00, 0, plate('-x', .18, .3, -.08, 1.1, 0), plate('z', .1, .3, -.1, 1.1, .08)]),
    solid: [.07, .07, 3.3]
  };
}

function beacon() {
  const bands = 9, tall = 2.55, at = k => k * tall / bands;
  const ball = (y, r, sides, rows) => post(Array.from({ length: rows + 1 }, (_, k) => [Math.max(.001, r * Math.sin(k * Math.PI / rows)), y - r * Math.cos(k * Math.PI / rows)]), sides);
  return {
    near: join(...Array.from({ length: bands }, (_, k) => [k % 2 ? WHITE : BLACK, 0, post([[.05, at(k)], [.05, at(k + 1)]], 8)]),
      [BLACK, 0, post([[.05, tall], [.07, tall + .02], [.07, tall + .06], [.04, tall + .08]], 8)], [AMBER, .8, ball(tall + .22, .16, 10, 7)]),
    far: join(...Array.from({ length: 5 }, (_, k) => [k % 2 ? WHITE : BLACK, 0, shaft([[k * .52, .05], [(k + 1) * .52, .05]], 0, 0, 3)]), [AMBER, .8, new THREE.OctahedronGeometry(.18).translate(0, tall + .2, 0)]),
    solid: [.06, .06, 2.7]
  };
}

const bench = () => ({
  near: join([WOOD, 0, ...[-.14, -.03, .08, .19].map(z => box(1.62, .035, .085, 0, .44, z)), ...[.56, .67, .78].map((y, k) => box(1.62, .085, .03, 0, y, -.21 - .025 * k))],
    [IRON, 0, ...pair(x => [box(.05, .44, .06, .72 * x, .22, .2), box(.05, .44, .06, .72 * x, .22, -.2), box(.05, .05, .44, .72 * x, .4, 0), box(.05, .43, .045, .72 * x, .62, -.255),
      box(.05, .03, .42, .72 * x, .64, 0), box(.05, .22, .04, .72 * x, .53, .19)])]),
  far: join([WOOD, 0, box(1.62, .05, .42, 0, .43, .02), box(1.62, .32, .04, 0, .67, -.23)], [IRON, 0, box(1.4, .38, .05, 0, .2, 0)]),
  solid: [.82, .27, .8]
});

const bollard = () => ({
  near: join([IRON, 0, post([[.095, 0], [.09, .1], [.072, .13], [.058, .78], [.08, .82], [.05, .87], [.07, .93], [.05, .99]], 9)], [WHITE, 0, post([[.066, .68], [.0645, .74]], 9)]),
  far: join([IRON, 0, stack([[0, .08], [1, .055]])]),
  solid: [.09, .09, 1]
});

const bin = () => ({
  near: join([IRON, 0, stack([[0, .24], [.05, .24], [.05, .26], [.78, .27]]), ...pair(x => pair(z => box(.05, .24, .05, .24 * x, .89, .24 * z))), box(.4, .24, .4, 0, .89, 0),
      stack([[1, .285], [1.05, .285], [1.1, .2], [1.13, .06]])],
    [STEEL, 0, stack([[.76, .276], [.79, .278]]), box(.03, .03, .02, .18, .5, .268)], [BLACK, 0, box(.4, .16, .42, 0, .89, 0), box(.42, .16, .4, 0, .89, 0), box(.44, .6, .01, 0, .4, .267)]),
  far: join([IRON, 0, stack([[0, .25], [1.02, .28], [1.12, .08]])]),
  solid: [.28, .28, 1.1]
});

function tubeEntrance() {
  const w = 1.35, l = 2.4, rails = [], steps = [];
  // Railings on three sides stand on a kerb. The stair between them gets darker towards the bottom. It is only painted, and
  // rises to the top of the kerb, because the pavement slopes and would cover it.
  const step = (k, from, long) => [STONE, -Math.min(.98, .3 + .1 * k), box(2 * w, .3, long, 0, Math.min(.27, .05 + .055 * k) - .15, from - long / 2)];
  const row = (a, b, count) => {
    for (let k = 0; k <= count; k++) rails.push(box(.022, .85, .022, a[0] + (b[0] - a[0]) * k / count, .6, a[1] + (b[1] - a[1]) * k / count));
    rails.push(beam([a[0], 1.05, a[1]], [b[0], 1.05, b[1]], .028), beam([a[0], .38, a[1]], [b[0], .38, b[1]], .016));
  };
  row([w, l], [w, -l], 12); row([-w, l], [-w, -l], 12); row([-w, -l], [w, -l], 7);
  for (let k = 0; k < 8; k++) steps.push(step(k, l - .3 * k, .3));
  steps.push(step(8, 0, l));
  return {
    near: join(...steps, [STONE, 0, ...pair(x => [box(.16, .3, 2 * l + .16, x * w, .15, 0)]), box(2 * w, .3, .16, 0, .15, -l)], [BLUE, 0, ...rails],
      [BLUE, .3, box(2 * w + .1, .34, .07, 0, 2.55, l)], [IRON, 0, ...pair(x => [box(.09, 2.75, .09, x * w, 1.375, l)])], [WHITE, .5, box(2 * w - .1, .02, .08, 0, 2.36, l)]),
    far: join([STONE, -.9, plate('y', 2 * w, 2 * l, 0, .27, 0)], [BLUE, 0, ...pair(x => ['x', '-x'].map(way => plate(way, 2 * l, .5, x * w, .8, 0))), ...['z', '-z'].map(way => plate(way, 2 * w, .5, 0, .8, -l)),
      box(2 * w, .34, .07, 0, 2.55, l)], [IRON, 0, ...pair(x => [shaft([[0, .06], [2.7, .06]], x * w, l, 3)])]),
    solid: [1.45, 2.5, 1.1]
  };
}

const cycleStand = () => ({
  near: join([STEEL, 0, tube([[-.375, 0, 0], [-.375, .3, 0], [-.372, .66, 0], [-.27, .775, 0], [0, .785, 0], [.27, .775, 0], [.372, .66, 0], [.375, .3, 0], [.375, 0, 0]], .025, 5, 12)]),
  far: join([STEEL, 0, ...pair(x => [box(.05, .78, .05, .375 * x, .39, 0)]), box(.75, .05, .05, 0, .765, 0)]),
  solid: [.4, .04, .78]
});

// The names are those in the files of the generator.
const makers = { lamp: lampNew, lamp_guess: lampNew, lamp_old: lampOld, signal: trafficLight, beacon, bus_stop: busStop, bus_shelter: busShelter, phone_red: phoneBox, phone: phoneNew,
  post_box: postBox, bench, bollard, bin, cycle_stand: cycleStand, tube_entrance: tubeEntrance };

export const createFurniture = () => Object.fromEntries(Object.entries(makers).map(([kind, make]) => [kind, make()]));
