import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { linear } from './materials.js';
import { glowTexture } from './vehicles.js';

// The middle of the main rotor above the skids, and its radius in metres.
export const MAST = 2.86, ROTOR = 4.2;

// A light helicopter with a round glass cabin. The skids stand at y = 0 and the nose points along +z.
export function buildHelicopter() {
  const craft = new THREE.Group(), painted = [];
  const teal = linear(0x06434d), cream = linear(0xd9d2bd), dark = linear(0x0c0e11), metal = linear(0x767d83), leather = linear(0x3a2013), skin = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: .38, metalness: .15, side: THREE.DoubleSide, shadowSide: THREE.BackSide });
  function add(colour, geometry) {
    const shape = geometry.index ? geometry.toNonIndexed() : geometry, count = shape.attributes.position.count;
    shape.deleteAttribute('uv');
    shape.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: count }, () => colour.toArray()).flat(), 3));
    painted.push(shape);
  }
  // Part of an egg. It is cut across an axis, from one angle to another.
  function egg(axis, from, to, [x, y, z], [a, b, c]) {
    const shape = new THREE.SphereGeometry(1, 32, 20, 0, 2 * Math.PI, from, to - from);
    if (axis === 'z') shape.rotateX(Math.PI / 2);
    if (axis === 'down') shape.rotateX(Math.PI);
    return shape.scale(a, b, c).translate(x, y, z);
  }
  function rod(a, b, thick, thin = thick, sides = 10) {
    const from = new THREE.Vector3(...a), way = new THREE.Vector3(...b).sub(from), length = way.length();
    return new THREE.CylinderGeometry(thin, thick, length, sides).translate(0, length / 2, 0)
      .applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), way.divideScalar(length))).translate(...a);
  }
  const box = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z);
  // A thin upright or level fin between two edges: [height or distance out, front, rear] each.
  function fin([p, a, b], [q, c, d], flat, at) {
    const shape = new THREE.BoxGeometry(1, 1, 1), points = shape.attributes.position;
    for (let i = 0; i < points.count; i++) {
      const far = points.getX(i) > 0, z = points.getZ(i) > 0 ? far ? c : a : far ? d : b, out = far ? q : p, thick = points.getY(i) * .035;
      points.setXYZ(i, flat ? out : thick, flat ? at + thick : out, z);
    }
    shape.computeVertexNormals();
    return shape;
  }

  const cabin = [0, 1.36, .5], size = [.8, .84, 1.28];
  const grown = by => size.map(v => v * by);
  add(teal, egg('z', 1.72, Math.PI, cabin, grown(1.004)));
  add(teal, egg('down', 0, 1.04, cabin, grown(1.008)));
  add(cream, egg('down', 1.04, 1.16, cabin, grown(1.012)));
  // The engine behind the cabin, and the cover of the mast.
  add(teal, egg('z', 0, Math.PI, [0, 1.42, -.85], [.55, .58, 1.05]));
  add(cream, egg('z', 0, Math.PI, [0, 2.06, -.3], [.24, .42, .62]));
  add(dark, rod([.3, 1.12, -1.35], [.42, 1.02, -1.78], .06));
  for (const side of [-1, 1]) for (let i = 0; i < 4; i++) add(dark, box(.03, .035, .42, side * .545, 1.36 + i * .085, -.8));
  add(metal, rod([0, 2.3, -.05], [0, MAST, -.05], .05));
  // Frames of the glass: over the nose and round the doors.
  add(dark, new THREE.TorusGeometry(1, .016, 6, 40, 2.1).rotateY(-Math.PI / 2).scale(1, .85, 1.29).translate(...cabin));
  for (const z of [.12, .74]) {
    const r = Math.sqrt(1 - (z / 1.28) ** 2);
    add(dark, new THREE.TorusGeometry(r, .019, 6, 40, Math.PI + .5).rotateZ(-.25).scale(.808, .848, 1).translate(0, 1.36, .5 + z));
  }
  // Two seats, the panel and a pilot.
  for (const x of [-.36, .36]) {
    add(leather, box(.5, .14, .5, x, .98, .42));
    add(leather, box(.5, .66, .12, x, 1.32, .13));
  }
  add(dark, box(.5, .34, .2, 0, 1.0, 1.32));
  add(dark, box(.62, .07, .26, 0, 1.2, 1.3));
  const shirt = linear(0x24344a), face = linear(0x7a4a30);
  add(shirt, egg('z', 0, Math.PI, [.36, 1.34, .3], [.2, .3, .14]));
  for (const s of [-1, 1]) {
    add(shirt, rod([.36 + s * .19, 1.5, .3], [.36 + s * .2, 1.2, .62], .055));
    add(dark, rod([.36 + s * .1, 1.08, .4], [.36 + s * .1, 1.06, .86], .08));
    add(dark, rod([.36 + s * .1, 1.06, .86], [.36 + s * .1, .72, 1.05], .06));
  }
  add(face, egg('z', 0, Math.PI, [.36, 1.79, .33], [.1, .13, .115]));
  add(cream, egg('z', 1.3, Math.PI, [.36, 1.82, .32], [.125, .14, .14]));

  // The boom, the fins and the guard of the tail rotor.
  add(teal, rod([0, 1.5, -1.45], [0, 1.74, -4.95], .21, .085, 14));
  add(cream, rod([0, 1.655, -3.7], [0, 1.69, -4.2], .134, .119, 14));
  add(teal, fin([1.7, -4.55, -5.05], [2.62, -5.02, -5.34]));
  add(teal, fin([1.75, -4.6, -5.02], [1.02, -4.92, -5.2]));
  add(cream, fin([2.62, -5.02, -5.34], [2.74, -5.09, -5.36]));
  add(cream, fin([-.82, -4.06, -4.4], [.82, -4.06, -4.4], true, 1.72));
  add(metal, rod([0, 1.08, -5.0], [0, .92, -5.45], .018));
  add(metal, rod([-.16, 1.78, -4.93], [.2, 1.78, -4.93], .035));

  // Skids. They bend up in front.
  for (const side of [-1, 1]) {
    const x = side * .96;
    add(metal, rod([x, .045, -1.25], [x, .045, 1.5], .045));
    add(metal, rod([x, .045, 1.5], [x, .16, 1.76], .045));
    add(metal, rod([x, .16, 1.76], [x, .33, 1.88], .045));
    for (const z of [-.62, .98]) {
      add(teal, rod([side * .3, .78, z], [side * .74, .56, z], .042));
      add(teal, rod([side * .74, .56, z], [x, .05, z], .042));
    }
  }
  const body = new THREE.Mesh(mergeGeometries(painted), skin);
  body.castShadow = body.receiveShadow = true;
  craft.add(body);
  const bubble = new THREE.Mesh(egg('z', 0, 1.72, cabin, size), new THREE.MeshStandardMaterial({ color: linear(0x12212b), roughness: .05,
    metalness: .3, transparent: true, opacity: .42, depthWrite: false }));
  craft.add(bubble);

  // A turning blade fades into a disc.
  const fading = colour => new THREE.MeshBasicMaterial({ color: colour, transparent: true, side: THREE.DoubleSide, forceSinglePass: true, depthWrite: false });
  function rotor(radius, chord, parent, colour) {
    const turning = new THREE.Group(), blades = new THREE.Mesh(mergeGeometries([0, Math.PI].map(turn =>
      new THREE.BoxGeometry(radius - .1, .025, chord).translate(radius / 2 + .05, 0, 0).rotateY(turn))), new THREE.MeshStandardMaterial({
      color: colour, roughness: .6, transparent: true }));
    const disc = new THREE.Mesh(new THREE.RingGeometry(radius * .06, radius, 56).rotateX(-Math.PI / 2), fading(linear(0x2a2e33)));
    blades.castShadow = true;
    turning.add(blades);
    parent.add(turning, disc);
    return { turning, blades, disc };
  }
  const top = new THREE.Group(), back = new THREE.Group();
  top.position.set(0, MAST, -.05);
  back.position.set(.2, 1.78, -4.93);
  back.rotation.z = Math.PI / 2;
  craft.add(top, back);
  const main = rotor(ROTOR, .19, top, linear(0x17191c)), tail = rotor(.62, .1, back, linear(0x9a9c98));
  const hub = new THREE.Mesh(mergeGeometries([new THREE.CylinderGeometry(.09, .12, .14, 14), new THREE.BoxGeometry(.7, .06, .12)]), new THREE.MeshStandardMaterial({ color: metal, roughness: .4, metalness: .5 }));
  main.turning.add(hub);

  // Red and green at the sides, white at the tail and a red flash on top.
  const lamps = new THREE.BufferGeometry(), colours = new THREE.Float32BufferAttribute([6,.02,.01, .01,5,.28, 2,2,2, 0,0,0], 3);
  lamps.setAttribute('position', new THREE.Float32BufferAttribute([.8,1.3,.3, -.8,1.3,.3, 0,1.74,-5.4, 0,2.5,-.62], 3));
  lamps.setAttribute('color', colours);
  craft.add(new THREE.Points(lamps, new THREE.PointsMaterial({ vertexColors: true, size: .5, map: glowTexture('#ffffffff', '#ffffff00'),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })));

  let time = 0;
  // spin is the speed of the rotor, from 0 to 1. The disc leans the way the craft is pushed.
  function animate(dt, spin, lean, tilt) {
    time += dt;
    main.turning.rotation.y += dt * 38 * spin;
    tail.turning.rotation.y += dt * 90 * spin;
    top.rotation.set(tilt * .25, 0, lean * .25);
    const blur = THREE.MathUtils.smoothstep(spin, .25, .8);
    for (const { blades, disc } of [main, tail]) {
      blades.material.opacity = 1 - .72 * blur;
      disc.material.opacity = .2 * blur;
      disc.visible = blur > 0;
    }
    colours.setXYZ(3, spin && time % 1.2 < .13 ? 9 : .25, 0, 0);
    colours.needsUpdate = true;
  }
  animate(0, 0, 0, 0);
  return { craft, animate };
}
