import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clear } from './aircraft.js';
import { linear } from './materials.js';
import { glowTexture } from './vehicles.js';

// Dimensions in metres, with the helicopter on its skids and the nose along +z.
export const MAST = 3.16, ROTOR = 5.1, SKID = 1.02, SKID_FRONT = 1.76, SKID_REAR = -1.59;
const red = linear(0xc00911), dark = linear(0x212830), warm = linear(0xe8c32a), teal = linear(0x167b72), metal = linear(0x8a9297), blue = linear(0x101a23);
const seat = { at: [-.42, 1.27, .72], back: .1, wheel: [-.42, 1.66, 1.1], ring: .11, tilt: .2 };

export function buildHelicopter() {
  const craft = new THREE.Group(), cabin = new THREE.Group(), painted = [], glass = [], dim = [];
  function add(colour, geometry, parts = painted) {
    const shape = geometry.index ? geometry.toNonIndexed() : geometry, count = shape.attributes.position.count;
    shape.deleteAttribute('uv');
    const colours = new Float32Array(count * 3);
    for (let i = 0; i < colours.length; i += 3) colour.toArray(colours, i);
    shape.setAttribute('color', new THREE.BufferAttribute(colours, 3));
    parts.push(shape);
  }
  function rod(a, b, thick, thin = thick, sides = 12) {
    const from = new THREE.Vector3(...a), way = new THREE.Vector3(...b).sub(from), length = way.length();
    return new THREE.CylinderGeometry(thin, thick, length, sides).translate(0, length / 2, 0)
      .applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), way.divideScalar(length))).translate(...a);
  }
  function pipe(points, radius) {
    const path = new THREE.CatmullRomCurve3(points.map(point => new THREE.Vector3(...point)));
    return new THREE.TubeGeometry(path, points.length * 4, radius, 6);
  }
  const egg = (x, y, z, a, b, c) => new THREE.SphereGeometry(1, 20, 12).scale(a, b, c).translate(x, y, z);
  const box = (x, y, z, a, b, c) => new THREE.BoxGeometry(a, b, c).translate(x, y, z);
  const { lerp } = THREE.MathUtils;

  // Cabin cross sections from the tail end to the tip of the glazed nose.
  const hull = [[-2.65, .38, 1.84, .37], [-2.1, .7, 1.64, .76], [-1.52, .98, 1.58, 1.01],
    [-.76, 1.02, 1.6, 1.06], [.42, 1.02, 1.59, 1.02], [1.18, .98, 1.57, .95], [1.73, .87, 1.49, .82],
    [2.2, .71, 1.34, .65], [2.59, .5, 1.22, .44], [2.87, .25, 1.18, .24], [2.95, .01, 1.18, .01]];
  function skin(z, angle, lift = 0) {
    const next = Math.max(1, hull.findIndex(([at]) => at >= z - .00001));
    const [a, w, y, h] = hull[next - 1], [b, v, top, high] = hull[next], t = (z - a) / (b - a);
    const rise = Math.sin(angle), across = Math.cos(angle);
    // The sides are straighter than an ellipse, with rounded shoulders and keel.
    return [Math.sign(across) * Math.abs(across) ** .72 * (lerp(w, v, t) + lift),
      lerp(y, top, t) + Math.sign(rise) * Math.abs(rise) ** .84 * (lerp(h, high, t) + lift), z];
  }
  function surface(sections, count, angles, lift = 0) {
    const vertices = [], faces = [];
    for (const z of sections) {
      const [from, to] = angles(z);
      for (let i = 0; i <= count; i++) vertices.push(...skin(z, lerp(from, to, i / count), lift));
    }
    for (let j = 0; j < sections.length - 1; j++) for (let i = 0; i < count; i++) {
      const a = j * (count + 1) + i, b = a + count + 1;
      faces.push(a, a + 1, b, b, a + 1, b + 1);
    }
    const shape = new THREE.BufferGeometry();
    shape.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    shape.setIndex(faces);
    shape.computeVertexNormals();
    return shape;
  }
  function range(a, b) {
    const ends = [...hull.map(([z]) => z).filter(z => z > a && z < b), b], sections = [a];
    for (const end of ends) {
      const start = sections.at(-1), steps = Math.ceil((end - start) / .12);
      for (let i = 1; i <= steps; i++) sections.push(lerp(start, end, i / steps));
    }
    return sections;
  }
  const windscreen = z => .045 + .3 * ((z - 2.05) / .82) ** 2, front = z => .03 + .14 * ((z - .65) / .52) ** 2;
  // The cabin has holes behind the windscreen and the front doors, so that the inside shows. The other windows are only dark.
  const around = () => [-Math.PI / 2, 1.5 * Math.PI];
  for (const [a, b] of [[-2.65, .19], [1.17, 1.28], [2.83, 2.95]]) add(red, surface([a, ...hull.map(([z]) => z).filter(z => z > a && z < b), b], 48, around));
  for (const [a, b, low, high, taper] of [[1.28, 2.83, .1, 1.52, windscreen], [.19, 1.17, .1, .8, front]]) {
    add(red, surface(range(a, b), 40, z => [Math.PI - low - taper(z), 2 * Math.PI + low + taper(z)]));
    add(red, surface(range(a, b), 8, z => [high - taper(z), Math.PI - high + taper(z)]));
  }
  // A wall behind the crew, the floor, two seats and the instruments under their hood.
  add(linear(0x34383b), egg(0, 1.59, .1, .97, .97, .03));
  add(linear(0x1b1e21), box(0, .92, 1, 1.2, .03, 1.7));
  add(linear(0x0b0d0f), egg(0, 1.52, 1.66, .4, .13, .2));
  add(linear(0x0b0d0f), box(0, 1.24, 1.68, .26, .5, .2));
  for (const side of [-1, 1]) {
    add(linear(0x24313c), egg(side * .42, 1.5, .44, .235, .42, .085));
    add(linear(0x24313c), egg(side * .42, 2.05, .42, .12, .11, .05));
    add(linear(0x24313c), box(side * .42, 1.17, .68, .44, .12, .46));
  }
  function pane(a, b, low, high, side, taper, open) {
    const angles = z => {
      const edge = taper(z);
      return side === 1 ? [low + edge, high - edge] : [Math.PI - high + edge, Math.PI - low - edge];
    };
    const rim = [[a, b, (from, to) => [from, from + .05]], [a, b, (from, to) => [to - .05, to]], [a, a + .035, (...ends) => ends], [b - .035, b, (...ends) => ends]];
    for (const [from, to, part] of open ? rim : [[a, b, (...ends) => ends]]) add(dark, surface(range(from, to), 12, z => part(...angles(z)), .016));
    add(open ? blue : linear(0x233b49), surface(range(a + .035, b - .035), 12, z => {
      const [from, to] = angles(z);
      return [from + .043, to - .043];
    }, .024), open ? glass : dim);
  }
  for (const side of [-1, 1]) {
    pane(1.28, 2.83, .1, 1.52, side, windscreen, true);
    pane(.19, 1.17, .1, .8, side, front, true);
    pane(-.94, .08, .1, .63, side, z => .029 + .075 * ((z + .43) / .51) ** 2);
    pane(-1.62, -1.06, .18, .59, side, z => .055 + .045 * ((z + 1.34) / .28) ** 2);
    const at = (z, a) => skin(z, side > 0 ? a : Math.PI - a, .018);
    add(dark, pipe([[.14, -.98], [.14, -.53], [.13, .08], [.14, .58]].map(([z, a]) => at(z, a)), .013));
    add(dark, pipe([[-.99, -.88], [-1.03, -.49], [-1.01, .09], [-.98, .58]].map(([z, a]) => at(z, a)), .013));
    add(dark, pipe([[.12, -.98], [-.28, -.99], [-.68, -.99], [-.99, -.88]].map(([z, a]) => at(z, a)), .013));
    add(metal, box(side * 1.035, 1.48, -.78, .038, .043, .18));

    // Reflective stripes sweep up round the taper behind the medical doors.
    const band = (offset, colour) => add(colour, surface(range(-2.45 + offset, -1.35 + offset), 8, z => {
      const low = lerp(.46, -1.05, (z + 2.45 - offset) / 1.1);
      return side === 1 ? [low, low + .30] : [Math.PI - low - .30, Math.PI - low];
    }, .023));
    band(.13, teal);
    band(.32, warm);

    // The twin exhausts sit high on the shoulders of the cabin.
    add(red, egg(side * .39, 2.6, -.86, .38, .39, 1.1));
    add(metal, rod([side * .45, 2.59, -1.53], [side * .52, 2.53, -1.96], .163, .152));
    add(dark, rod([side * .52, 2.53, -1.962], [side * .523, 2.528, -1.985], .12));
  }
  // Rear clamshell seam, two latches and a step visible from the follow camera.
  add(dark, pipe([[0, 1.04, -2.14], [0, 1.31, -2.37], [0, 1.58, -2.59], [0, 1.78, -2.667]], .018));
  for (const side of [-1, 1]) add(metal, box(side * .29, 1.44, -2.43, .13, .047, .07));
  add(dark, rod([-.62, .52, -1.83], [.62, .52, -1.83], .053));
  add(red, egg(0, 2.76, -.26, .54, .27, .81));
  add(metal, rod([0, 2.91, 0], [0, MAST, 0], .084));
  add(dark, egg(0, .66, 2.18, .18, .15, .23));
  add(warm, egg(0, .61, 2.34, .12, .085, .055));

  // The tail fan runs inside a hole in the swept fin.
  const tailY = 1.79, tailZ = -6.36, duct = .60;
  add(red, rod([0, 1.87, -2.43], [0, 1.83, -6.03], .36, .17, 18));
  const outline = new THREE.Shape();
  const fin = [[-1.05, 2.06], [-.53, 2.44], [.40, 3.59], [.96, 3.56], [.49, 2.45], [.77, 1.75],
    [.57, 1.23], [.10, .99], [-.39, 1.13], [-.75, 1.57]];
  fin.forEach(([x, y], i) => i ? outline.lineTo(x, y) : outline.moveTo(x, y));
  outline.closePath();
  const opening = new THREE.Path();
  opening.absarc(0, tailY, duct, 0, 2 * Math.PI, true);
  outline.holes.push(opening);
  add(red, new THREE.ExtrudeGeometry(outline, { depth: .23, bevelEnabled: true, bevelThickness: .035, bevelSize: .034,
    bevelSegments: 2, curveSegments: 30 }).translate(0, 0, -.115).rotateY(Math.PI / 2).translate(0, 0, tailZ));
  for (const side of [-1, 1]) {
    add(dark, new THREE.RingGeometry(.56, .63, 40).rotateY(side * Math.PI / 2).translate(side * .153, tailY, tailZ));
    const mark = (shift, colour) => {
      const patch = new THREE.BufferGeometry();
      const a = [side * .152, 2.47 + shift, tailZ - .46], b = [side * .152, 2.70 + shift, tailZ + .29 - shift],
        c = [side * .152, 2.82 + shift, tailZ + .19 - shift], d = [side * .152, 2.60 + shift, tailZ - .43];
      patch.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c, ...a, ...c, ...d], 3));
      patch.computeVertexNormals();
      add(colour, patch);
    };
    mark(0, teal);
    mark(.18, warm);
    // Horizontal tailplane with a short upright tip.
    add(red, egg(side * .64, 1.83, -5.15, .74, .055, .37));
    add(warm, egg(side * 1.32, 1.94, -5.15, .048, .21, .26));
  }
  for (const side of [-1, 1]) {
    const x = side * SKID;
    add(dark, pipe([[x, .15, SKID_REAR - .14], [x, .057, SKID_REAR], [x, .057, -.7], [x, .057, .9],
      [x, .057, SKID_FRONT], [x, .15, SKID_FRONT + .34], [x, .29, SKID_FRONT + .54]], .052));
    for (const z of [-1.18, 1.21]) {
      add(dark, rod([side * .33, .71, z], [side * .78, .46, z], .054));
      add(dark, rod([side * .78, .46, z], [x, .052, z], .054));
      add(metal, box(x, .019, z, .113, .038, .39));
    }
  }

  const body = new THREE.Mesh(mergeGeometries(painted), new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .3,
    metalness: .06, clearcoat: .8, clearcoatRoughness: .1, side: THREE.DoubleSide, shadowSide: THREE.BackSide }));
  body.castShadow = body.receiveShadow = true;
  const shade = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .18, metalness: .2, clearcoat: .6, side: THREE.DoubleSide });
  const screen = new THREE.Mesh(mergeGeometries(glass), clear);
  craft.add(body, new THREE.Mesh(mergeGeometries(dim), shade), screen, cabin);
  // Dark glass hides the inside, which costs less to draw.
  function simple(on) {
    cabin.visible = !on;
    screen.material = on ? shade : clear;
  }

  function rotor(parent, radius, chord, count, tint, offset) {
    const turning = new THREE.Group(), shapes = Array.from({ length: count }, (_, i) =>
      new THREE.BoxGeometry(radius - offset, .023, chord).translate((radius + offset) / 2, 0, 0).rotateY(2 * Math.PI * i / count));
    const blades = new THREE.Mesh(mergeGeometries(shapes), new THREE.MeshStandardMaterial({ color: tint, roughness: .57, transparent: true }));
    const disc = new THREE.Mesh(new THREE.RingGeometry(offset, radius, 56).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({
      color: tint, side: THREE.DoubleSide, transparent: true, forceSinglePass: true, depthWrite: false }));
    blades.castShadow = true;
    turning.add(blades);
    parent.add(turning, disc);
    return { turning, blades, disc };
  }
  const top = new THREE.Group(), tail = new THREE.Group();
  top.position.y = MAST;
  tail.position.set(0, tailY, tailZ);
  tail.rotation.z = Math.PI / 2;
  craft.add(top, tail);
  const main = rotor(top, ROTOR, .24, 4, dark, .26), fan = rotor(tail, .56, .062, 10, metal, .14);
  const hub = new THREE.Mesh(new THREE.SphereGeometry(1, 18, 10).scale(.29, .16, .29), new THREE.MeshStandardMaterial({ color: red }));
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(.141, .141, .34, 16), hub.material);
  hub.castShadow = true;
  main.turning.add(hub);
  fan.turning.add(cap);

  const lamps = new THREE.BufferGeometry(), colours = new THREE.Float32BufferAttribute([6,.02,.01, .01,5,.28, 2,2,2, 0,0,0], 3);
  lamps.setAttribute('position', new THREE.Float32BufferAttribute([1.03,1.47,-.95, -1.03,1.47,-.95, 0,2.03,tailZ-.73, 0,3.61,tailZ-.68], 3));
  lamps.setAttribute('color', colours);
  craft.add(new THREE.Points(lamps, new THREE.PointsMaterial({ vertexColors: true, size: .48, map: glowTexture('#ffffffff', '#ffffff00'),
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })));

  let time = 0;
  function animate(dt, spin, pitch, roll) {
    time += dt;
    main.turning.rotation.y += dt * 41 * spin;
    fan.turning.rotation.y += dt * 95 * spin;
    top.rotation.set(pitch, 0, -roll, 'YXZ');
    const blur = THREE.MathUtils.smoothstep(spin, .28, .86);
    for (const { blades, disc } of [main, fan]) {
      blades.material.opacity = 1 - .75 * blur;
      disc.material.opacity = .18 * blur;
      disc.visible = blur > 0;
    }
    colours.setXYZ(3, time % 1.2 < .13 ? 8 * spin : .22, 0, 0);
    colours.needsUpdate = true;
  }
  animate(0, 0, 0, 0);
  return { craft, cabin, seat, simple, animate };
}
