import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { linear } from './materials.js';

// Body dimensions are half width and half length. Axles run from rear to front. IDs stay fixed for rooms. A seat has the hips of
// the driver, how far the back leans, and the middle, radius and tilt of the steering wheel.
export const vehicles = [
  {
    id: 2, model: smallCar, colour: 0x02130d, body: [.7, 1.525], height: 1.35, nose: 1.48, edge: .66,
    axles: [-1.02, 1.02], track: .61, radius: .25, tyre: .16, inertia: .94,
    distance: 6.4, eye: 2.8, aim: .9, ahead: 2.4,
    name: 'Small car', speed: 32, acceleration: 14, brake: 21, reverse: 9, grip: 13, corner: 2, lean: .002,
    gears: [7, 13, 21, 31], idle: 980, revs: 5500, tone: 425,
    seat: { at: [-.29, .32, .03], back: .2, wheel: [-.292, .862, .296], ring: .156, tilt: .44 }
  },
  {
    id: 1, model: bus, colour: 0xb50305, body: [1.25, 5.5], height: 4.4, nose: 5.4, edge: 1.2,
    axles: [-2.95, 2.95], track: 1.09, radius: .5, tyre: .3, inertia: 10.6,
    distance: 16, eye: 7.8, aim: 2.7, ahead: 5,
    name: 'London bus', speed: 22, acceleration: 4, brake: 10, reverse: 5, grip: 7, corner: .65, lean: .008,
    gears: [5, 9, 14, 21], idle: 630, revs: 2350, tone: 160,
    seat: { at: [-.68, 1.05, 4.38], back: .08, wheel: [-.68, 1.42, 4.8], ring: .22, tilt: 1 }
  },
  {
    id: 3, model: tourer, colour: 0x939da2, body: [.85, 2.3], height: 1.35, nose: 2.24, edge: .8,
    axles: [-1.32, 1.17], track: .73, radius: .335, tyre: .21, inertia: 2,
    distance: 8, eye: 3, aim: 1, ahead: 3.2,
    name: 'Grand tourer', speed: 52, acceleration: 16, brake: 23, reverse: 11, grip: 10, corner: 1.9, lean: .001,
    gears: [10, 18, 27, 39, 51], idle: 750, revs: 4100, tone: 245,
    seat: { at: [-.34, .36, -.36], back: .3, wheel: [-.34, .87, -.03], ring: .17, tilt: .4 }
  }
];

const lining = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .82 }), black = linear(0x050606);

export function glowTexture(inner, outer) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 64;
  const context = canvas.getContext('2d');
  const gradient = context.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradient.addColorStop(0, inner);
  gradient.addColorStop(1, outer);
  context.fillStyle = gradient;
  context.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(canvas);
}

const signFaces = new Map();
export function vehicleSign(text, width, height, ink, backing, lit = false) {
  const key = [text, width, height, ink, backing, lit].join();
  if (!signFaces.has(key)) {
    const canvas = document.createElement('canvas');
    canvas.height = 64;
    canvas.width = Math.ceil(64 * width / height);
    const context = canvas.getContext('2d');
    context.fillStyle = backing;
    context.fillRect(0, 0, canvas.width, canvas.height);
    context.fillStyle = ink;
    context.font = 'bold 42px monospace';
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.fillText(text, canvas.width / 2, 34, canvas.width - 16);
    const map = new THREE.CanvasTexture(canvas);
    map.colorSpace = THREE.SRGBColorSpace;
    const material = lit ? new THREE.MeshBasicMaterial({ map, toneMapped: false }) : new THREE.MeshStandardMaterial({ map, roughness: .62 });
    signFaces.set(key, [new THREE.PlaneGeometry(width, height), material]);
  }
  return new THREE.Mesh(...signFaces.get(key));
}

// Bake the positions of fixed parts into one mesh per material. Parts with a colour instead of a material belong to the inside,
// and all of them make one mesh.
function merge(group, cabin) {
  const parts = new Map();
  for (const mesh of group.children) {
    mesh.updateMatrix();
    const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry;
    g.deleteAttribute('uv');
    g.applyMatrix4(mesh.matrix);
    const look = mesh.material.isColor ? lining : mesh.material;
    if (look === lining) g.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: g.attributes.position.count }, () => mesh.material.toArray()).flat(), 3));
    if (!parts.has(look)) parts.set(look, []);
    parts.get(look).push(g);
  }
  group.clear();
  for (const [material, pieces] of parts) {
    const mesh = new THREE.Mesh(mergeGeometries(pieces), material);
    mesh.castShadow = !material.transparent && material !== lining;
    mesh.receiveShadow = material === lining;
    (material === lining ? cabin : group).add(mesh);
  }
}

export function buildVehicle(spec) {
  const car = new THREE.Group(), body = new THREE.Group(), cabin = new THREE.Group(), signs = [];
  const paint = new THREE.MeshPhysicalMaterial({ color: linear(spec.colour), metalness: spec.model === tourer ? .45 : .1,
    roughness: .4, clearcoat: .3, clearcoatRoughness: .15 });
  const trim = new THREE.MeshStandardMaterial({ color: linear(0x15171b), metalness: .3, roughness: .45 });
  const dark = new THREE.MeshPhysicalMaterial({ color: linear(0x101a23), metalness: .12, roughness: .17, clearcoat: .55 });
  const glass = dark.clone();
  glass.setValues({ transparent: true, opacity: .44, envMapIntensity: 1.35, depthWrite: false, side: THREE.DoubleSide, forceSinglePass: true });
  const rubber = new THREE.MeshStandardMaterial({ color: linear(0x101113), roughness: .94 });
  const rim = new THREE.MeshStandardMaterial({ color: linear(0xc9ced3), metalness: .85, roughness: .25 });
  const tail = new THREE.MeshBasicMaterial({ color: linear(0xc72825) });
  const lamp = new THREE.MeshBasicMaterial({ color: linear(0xeaf6ff) });
  const amber = new THREE.MeshBasicMaterial({ color: linear(0xff7005) });
  function part(geometry, material, x, y, z, parent = body) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  }
  function box(material, w, h, l, x, y, z, parent) {
    return part(new THREE.BoxGeometry(w, h, l), material, x, y, z, parent);
  }
  function disc(material, r, depth, x, y, z, sides = 20) {
    return part(new THREE.CylinderGeometry(r, r, depth, sides), material, x, y, z).rotateX(Math.PI / 2);
  }
  function panel(material, w, h, r, x, y, z, border = 0) {
    function round(edge, a, b, r) {
      edge.moveTo(-a + r, -b);
      edge.lineTo(a - r, -b);
      edge.quadraticCurveTo(a, -b, a, -b + r);
      edge.lineTo(a, b - r);
      edge.quadraticCurveTo(a, b, a - r, b);
      edge.lineTo(-a + r, b);
      edge.quadraticCurveTo(-a, b, -a, b - r);
      edge.lineTo(-a, -b + r);
      edge.quadraticCurveTo(-a, -b, -a + r, -b);
      return edge;
    }
    const edge = round(new THREE.Shape(), w / 2, h / 2, r);
    if (border) edge.holes.push(round(new THREE.Path(), w / 2 - border, h / 2 - border, r - border));
    const mesh = part(new THREE.ShapeGeometry(edge, 4), material, x, y, z);
    if (z < 0) mesh.rotateY(Math.PI);
    return mesh;
  }
  function sign(text, w, h, y, z, ink, backing, lit) {
    const mesh = vehicleSign(text, w, h, ink, backing, lit);
    mesh.position.set(0, y, z);
    if (z < 0) mesh.rotateY(Math.PI);
    signs.push(mesh);
  }
  function plate(text, y, z) {
    sign(text, .51, .108, y, z, '#151516', z < 0 ? '#e7bb32' : '#e8e8e0');
  }
  // Join horizontal rings to make the body and its rounded corners.
  function shell(material, sections, offset = 0, segments = 5, smooth = false) {
    const vertices = [], faces = [], count = 4 * (segments + 1);
    for (const [y, w, rear, front, radius] of sections) {
      const n = vertices.length / 3;
      for (let k = 0; k < 4; k++) {
        const x = (k === 0 || k === 3 ? -1 : 1) * (w - radius);
        const z = k < 2 ? rear + radius : front - radius;
        for (let j = 0; j <= segments; j++) {
          const angle = (k + j / segments - 2) * Math.PI / 2;
          vertices.push(x + radius * Math.cos(angle), y, z + radius * Math.sin(angle));
        }
      }
      if (n) for (let i = 0; i < count; i++) {
        const a = n + i, b = n + (i + 1) % count;
        faces.push(a - count, a, b, a - count, b, b - count);
      }
    }
    const top = vertices.length / 3 - count;
    for (let i = 1; i < count - 1; i++) faces.push(top, top + i + 1, top + i);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3));
    geometry.setIndex(faces);
    const panels = smooth ? geometry : geometry.toNonIndexed();
    panels.computeVertexNormals();
    return part(panels, material, offset, 0, 0);
  }

  spec.model({ part, paint, trim, glass, rim, lamp, tail, amber, box, disc, shell, panel, sign, plate });
  const { radius, tyre, track, axles } = spec;
  // Recess the wheels in dark arches with a rolled lip over each tyre.
  for (const axle of axles) for (const side of [-1, 1]) {
    const x = side * (track + tyre / 2 - .004);
    part(new THREE.CircleGeometry(radius * 1.09, 24, -.4, Math.PI + .8), trim, x, radius, axle).rotation.y = side * Math.PI / 2;
    part(new THREE.TorusGeometry(radius * 1.1, radius * .044, 6, 20, Math.PI), paint, x, radius, axle).rotation.y = side * Math.PI / 2;
  }
  // The steering wheel, in front of the seat.
  const { wheel: [x, y, z], ring, tilt } = spec.seat;
  part(new THREE.TorusGeometry(ring, .014, 6, 28), black, x, y, z).rotateX(tilt);
  box(black, 1.85 * ring, .026, .03, x, y, z);
  merge(body, cabin);
  body.add(...signs, cabin);
  car.add(body);

  // All four wheels share the same tyre, rim and spokes. Only their transforms change.
  const wheel = new THREE.Group();
  function cylinder(material, r, width, sides) {
    part(new THREE.CylinderGeometry(r, r, width, sides), material, 0, 0, 0, wheel).rotation.z = Math.PI / 2;
  }
  const profile = [[0, -.5], [.88, -.5], [.96, -.46], [1, -.31], [1, .31], [.96, .46], [.88, .5], [0, .5]];
  part(new THREE.LatheGeometry(profile.map(([r, x]) => new THREE.Vector2(r * radius, x * tyre)), 24), rubber, 0, 0, 0, wheel).rotation.z = Math.PI / 2;
  if (spec.model === smallCar) {
    rubber.color.copy(linear(0x070809));
    cylinder(trim, .16, tyre + .006, 24);
    cylinder(rim, .144, tyre + .014, 24);
    for (const side of [-1, 1]) {
      const x = side * (tyre / 2 + .009);
      part(new THREE.TorusGeometry(.15, .008, 6, 28), rim, x, 0, 0, wheel).rotateY(Math.PI / 2);
      part(new THREE.SphereGeometry(.086, 16, 8), rim, x, 0, 0, wheel).scale.x = .24;
      for (let i = 0; i < 10; i++) {
        const angle = i * Math.PI / 5;
        part(new THREE.CircleGeometry(.018, 10), trim, x, .114 * Math.cos(angle), .114 * Math.sin(angle), wheel)
          .rotateY(side * Math.PI / 2);
      }
    }
  } else {
    cylinder(rim, .67 * radius, tyre + .008, 24);
    cylinder(trim, .57 * radius, tyre + .012, 24);
    const spokes = spec.model === tourer ? 16 : 5;
    for (let k = 0; k < spokes; k++) {
      box(rim, tyre + .016, radius * .045, radius * 1.16, 0, 0, 0, wheel).rotation.x = k * Math.PI / spokes;
    }
    cylinder(rim, radius * (spec.model === tourer ? .21 : .42), tyre + .023, 16);
    for (const side of [-1, 1]) {
      const x = side * (tyre / 2 + .006);
      part(new THREE.TorusGeometry(.68 * radius, .03 * radius, 6, 32), rim, x, 0, 0, wheel).rotateY(Math.PI / 2);
      if (spec.model === tourer) for (let i = 0; i < 3; i++) box(rim, .02, .05 * radius, .5 * radius, x + .012 * side, 0, 0, wheel).rotation.x = i * Math.PI / 3;
      else for (let i = 0; i < 10; i++) {
        const angle = i * Math.PI / 5;
        part(new THREE.CylinderGeometry(.016, .016, .03, 6), trim, x + .008 * side, .33 * radius * Math.cos(angle), .33 * radius * Math.sin(angle), wheel).rotateZ(Math.PI / 2);
      }
    }
  }
  merge(wheel);
  const wheels = wheel.children.map(({ geometry, material }) => {
    const mesh = new THREE.InstancedMesh(geometry, material, 4);
    mesh.castShadow = true;
    car.add(mesh);
    return mesh;
  });
  const hub = new THREE.Object3D();
  let front = 0, rear = 0;
  function spin(angle, travel, locked) {
    front += travel / radius;
    if (!locked) rear += travel / radius;
    let i = 0;
    for (const axle of axles) for (const side of [-1, 1]) {
      hub.position.set(track * side, radius, axle);
      hub.rotation.set(axle > 0 ? front : rear, axle > 0 ? angle : 0, 0, 'YXZ');
      hub.updateMatrix();
      for (const mesh of wheels) mesh.setMatrixAt(i, hub.matrix);
      i++;
    }
    for (const mesh of wheels) mesh.instanceMatrix.needsUpdate = true;
  }
  spin(0, 0);
  // Dark glass hides the inside, which costs less to draw.
  const pane = body.children.find(({ material }) => material === glass);
  function simple(on) {
    cabin.visible = !on;
    pane.material = on ? dark : glass;
    pane.castShadow = on;
  }
  return { car, body, cabin, tail, spin, simple };
}

function bus({ paint, trim, glass, rim, lamp, tail, amber, part, box, disc, shell, panel, sign, plate }) {
  const moquette = linear(0x10203f), grey = linear(0x6d7274), floor = linear(0x24272b), yellow = linear(0xc79a12);
  paint.setValues({ metalness: .2, roughness: .28, clearcoat: .8, clearcoatRoughness: .1 });
  const band = (material, low, high, w, end) =>
    shell(material, [[low,w,-end,end,.37], [high,w,-end,end,.37]], 0, 8, true);
  band(trim, .23, .34, 1.2, 5.47);
  band(paint, .34, 1.11, 1.225, 5.45);
  band(trim, 1.11, 1.135, 1.212, 5.437);
  band(glass, 1.135, 2.18, 1.203, 5.428);
  band(paint, 2.18, 2.98, 1.225, 5.45);
  band(trim, 2.98, 3.005, 1.212, 5.437);
  band(glass, 3.005, 4.06, 1.203, 5.428);
  shell(paint, [[4.04,1.222,-5.447,5.447,.37], [4.06,1.225,-5.45,5.45,.37], [4.16,1.215,-5.44,5.44,.4],
    [4.28,1.15,-5.37,5.37,.44], [4.36,1.04,-5.26,5.26,.46], [4.4,.86,-5.08,5.08,.48]], 0, 8, true);

  // Ceilings, the wall of the engine, the stairs, the cab and rows of seats with handrails.
  box(grey, 2.36, .02, 10.7, 0, 2.175, 0);
  box(grey, 2.36, .02, 10.7, 0, 4.035, 0);
  box(grey, 2.3, 1.05, .04, 0, 1.655, -5.25);
  box(floor, 2.38, .015, 10.6, 0, 1.14, 0);
  box(floor, 2.38, .015, 10.6, 0, 3.01, 0);
  box(grey, .72, 1.02, 1.5, -.79, 1.65, 2.75);
  box(grey, .9, .72, .04, -.72, 1.5, 4.02);
  box(grey, .72, .5, .04, -.79, 3.26, 3.5);
  box(black, 2.1, .1, .42, 0, 1.19, 5.1);
  box(black, .5, .12, .16, -.68, 1.27, 5);
  const bench = (x, y, z) => {
    shell(moquette, [[y,.43,z-.09,z+.03,.04], [y+.42,.41,z-.15,z-.06,.04], [y+.47,.38,z-.15,z-.08,.03]], x, 2, true);
    box(yellow, .66, .018, .018, x, y + .5, z - .115);
  };
  for (const s of [-1, 1]) {
    for (let i = 0; i < 11; i++) if (s > 0 || i < 9) bench(.7 * s, 3.01, -4.7 + i * .86);
    for (let i = 0; i < 8; i++) if (s < 0 ? i < 7 : i < 5) bench(.7 * s, 1.14, -4.6 + i * .86);
    for (const z of [-2.6, -.75, .75, 1.9]) part(new THREE.CylinderGeometry(.016, .016, 1.03, 6), yellow, .27 * s, 1.655, z);
  }

  for (const side of [-1, 1]) {
    box(trim, .78, .017, .74, 0, 4.394, side * 2.88);
    box(rim, .71, .014, .67, 0, 4.397, side * 2.88);
    for (const [y, h] of [[1.655, 1.05], [3.53, 1.06]]) {
      for (let i = -4; i <= 4; i++) box(trim, .022, h, .075, side * 1.2, y, i * 1.245);
      box(trim, .018, .024, 9.96, side * 1.203, y + .26, 0);
      for (const end of [-1, 1]) box(trim, .05, h, .07, side * 1.14, y, end * 5.31).rotation.y = end * side * .8;
    }
    // Panel joints and hatches along the sides, and a pale line over the wheels.
    for (let i = -4; i <= 4; i++) for (const [y, h] of [[.73, .7], [2.58, .74]]) box(trim, .004, h, .008, side * 1.2255, y, i * 1.245);
    box(trim, .006, .008, 9.96, side * 1.2255, .6, 0);
    for (const y of [1.085, 2.215, 2.945]) box(trim, .01, .016, 10.1, side * 1.224, y, 0);
    for (const end of [-1, 1]) box(rim, .012, .05, .16, side * 1.226, .86, end * 4.2);
    // Mirrors on bent arms.
    shell(trim, [[1.74,.055,5.35,5.46,.035], [1.78,.085,5.33,5.48,.05], [2.06,.085,5.33,5.48,.05], [2.1,.055,5.35,5.46,.035]], side * 1.36, 4, true);
    panel(rim, .14, .29, .035, side * 1.36, 1.92, 5.325).rotateY(Math.PI);
    box(trim, .3, .03, .035, side * 1.2, 2.13, 5.38);
    // Clustered lamps behind a dark lens, each with a bright ring.
    shell(trim, [[.55,.2,5.36,5.462,.05], [.6,.215,5.35,5.474,.06], [.77,.215,5.35,5.474,.06], [.82,.2,5.36,5.462,.05]], side * .8, 4, true);
    for (const [x, r] of [[.9, .078], [.71, .064]]) {
      disc(rim, r, .03, side * x, .685, 5.47, 24);
      disc(lamp, r * .8, .03, side * x, .685, 5.474, 24);
      part(new THREE.TorusGeometry(r * .84, .006, 5, 24), rim, side * x, .685, 5.49);
    }
    box(amber, .3, .026, .02, side * .8, .79, 5.474);
    disc(lamp, .045, .03, side * .86, .42, 5.452);
    panel(trim, .23, .73, .092, side * .89, .745, -5.454);
    for (const y of [.51, .67, .83, .99]) {
      disc(rim, .071, .018, side * .89, y, -5.459);
      disc(y > .92 ? amber : y < .6 ? lamp : tail, .055, .015, side * .89, y, -5.466);
      part(new THREE.TorusGeometry(.06, .005, 5, 20), rim, side * .89, y, -5.472);
    }
    for (const z of [-4.8, -1.8, 1.8, 4.8]) box(amber, .02, .04, .12, side * 1.23, .43, z);
    // Long wipers that rest on the windscreen.
    box(trim, .76, .018, .018, side * .46, 1.235, 5.455).rotation.z = side * .05;
    box(trim, .02, .09, .02, side * .8, 1.2, 5.455);
  }
  // The folding leaves sit inside a dark frame with a centre seam and separate kick panels.
  for (const z of [0, 4.23]) {
    box(trim, .03, .82, 1.3, 1.222, .74, z);
    for (const side of [-1, 1]) {
      box(trim, .034, 1.92, .03, 1.228, 1.29, z + side * .64);
      box(trim, .03, 1.03, .03, 1.226, 1.66, z + side * .022);
      const leaf = z + side * .306;
      box(glass, .012, .36, .5, 1.244, .97, leaf);
      box(paint, .016, .36, .567, 1.245, .57, leaf);
      box(rim, .02, .46, .021, 1.254, 1.33, z + side * .13);
    }
    box(trim, .034, .04, 1.3, 1.228, 2.24, z);
    box(rim, .044, .037, 1.31, 1.226, .344, z);
  }
  // Painted frames and a dark seal round the big windows.
  for (const [end, y, w, h] of [[1, 1.664, 2.16, 1.01], [1, 3.52, 2.1, 1.02], [-1, 3.52, 2.08, .99]]) {
    panel(paint, w + .09, h + .06, .24, 0, y, end * 5.451, .050);
    panel(trim, w + .028, h + .028, .228, 0, y, end * 5.449, .032);
  }
  panel(paint, 2.08, 1.03, .21, 0, 1.656, -5.446);
  box(trim, 1.06, .25, .03, 0, .72, 5.452);
  for (let i = 0; i < 5; i++) box(rim, 1, .012, .022, 0, .63 + i * .045, 5.475);
  box(trim, 1.9, .006, .006, 0, 1.06, 5.452);
  panel(trim, 1.86, 1.31, .10, 0, 1.28, -5.451);
  panel(paint, 1.821, 1.267, .088, 0, 1.28, -5.453);
  panel(trim, 1.36, .39, .05, 0, 1.11, -5.455);
  for (let i = 0; i < 5; i++) box(paint, 1.31, .026, .023, 0, .97 + i * .071, -5.456);
  box(rim, .2, .03, .03, 0, 1.45, -5.465);
  box(tail, .53, .032, .02, 0, 4.12, -5.448);
  panel(trim, 1.88, .42, .07, 0, 2.555, 5.453);
  panel(trim, .55, .41, .055, 0, 2.555, -5.452);
  sign('15  TOWER HILL', 1.78, .33, 2.555, 5.455, '#f5a631', '#161515', true);
  sign('15', .44, .32, 2.555, -5.454, '#f5a631', '#161515', true);
  plate('', .428, 5.458);
  plate('', .472, -5.457);
}

function smallCar({ paint, trim, glass, rim, lamp, tail, amber, part, box, disc, shell, panel, plate }) {
  const roof = new THREE.MeshStandardMaterial({ color: linear(0xbab49e), roughness: .32 });
  const seats = linear(0x32190e);
  paint.setValues({ metalness: .36, roughness: .26, clearcoat: .85, clearcoatRoughness: .12 });
  trim.color.copy(linear(0x050606));
  rim.color.copy(linear(0x898d8c));

  // Narrow sills, a rolled shoulder and a separate bonnet above the grille.
  shell(paint, [[.165,.598,-1.37,1.36,.13], [.22,.651,-1.445,1.43,.16],
    [.31,.674,-1.459,1.458,.16], [.64,.674,-1.459,1.458,.16],
    [.72,.664,-1.429,1.392,.16], [.775,.635,-1.397,.709,.14]], 0, 6, true);
  shell(paint, [[.63,.455,.66,1.46,.075], [.72,.47,.657,1.406,.08],
    [.767,.5,.63,1.21,.08], [.798,.53,.62,.744,.06]], 0, 5, true);
  shell(trim, [[.766,.641,-1.366,.71,.14], [.795,.632,-1.354,.7,.14]]);
  shell(glass, [[.79,.627,-1.35,.696,.14], [1.247,.574,-1.166,.453,.14]]);
  shell(roof, [[1.244,.605,-1.199,.49,.16], [1.268,.604,-1.198,.49,.16],
    [1.317,.555,-1.152,.442,.19], [1.347,.456,-1.051,.35,.21], [1.35,.36,-.96,.26,.19]], 0, 6, true);

  // Rubber window seals, painted pillars and the rain gutter.
  const rake = -Math.atan(.184 / .457);
  panel(paint, 1.02, .507, .112, 0, 1.018, -1.264, .057).rotateX(rake);
  panel(trim, .923, .415, .07, 0, 1.018, -1.268, .018).rotateX(rake);
  panel(trim, .924, .524, .077, 0, 1.018, .582, .023).rotateX(-Math.atan(.243 / .457));
  for (const s of [-1, 1]) {
    shell(paint, [[.786,.081,-1.35,-1.106,.076], [1.244,.059,-1.173,-.947,.058]], .521 * s, 6, true);
    for (const [z, width, lean] of [[-1.085,.128,.38], [-.354,.057,0], [.437,.087,-.49]]) {
      box(paint, .064, .515, width, .579 * s, 1.017, z).rotation.set(lean, 0, .116 * s);
    }
    box(trim, .027, .46, .034, .609 * s, 1.015, -.35).rotation.z = .116 * s;
    box(trim, .022, .454, .022, .605 * s, 1.015, .279).rotation.z = .116 * s;
    box(rim, .024, .017, 1.407, .602 * s, 1.248, -.343);
    box(rim, .019, .013, 1.69, .64 * s, .774, -.315);
    box(trim, .011, .431, .006, .674 * s, .489, -.358);
    box(trim, .011, .431, .006, .674 * s, .489, .573);
    box(trim, .015, .006, .934, .671 * s, .273, .107);
    box(rim, .024, .022, 1.487, .658 * s, .215, 0);
    box(trim, .027, .04, .153, .672 * s, .675, -.236);
    box(rim, .034, .022, .135, .69 * s, .681, -.236);
    box(trim, .15, .022, .033, .697 * s, .825, .421).rotation.z = .44 * s;
    shell(paint, [[.837,.046,.377,.444,.027], [.87,.078,.371,.458,.035],
      [.927,.073,.374,.452,.029], [.943,.048,.38,.433,.02]], .78 * s, 4, true);
    panel(rim, .124, .077, .026, .78 * s, .891, .369).rotateY(Math.PI);

    // Seat backs, head restraints and wipers.
    shell(seats, [[.786,.244,-.339,-.181,.05], [.945,.214,-.374,-.253,.05],
      [.985,.18,-.37,-.277,.045]], .282 * s, 4, true);
    box(black, .12, .077, .023, .282 * s, 1, -.323);
    shell(seats, [[1.01,.115,-.392,-.275,.05], [1.108,.121,-.397,-.28,.053],
      [1.138,.088,-.38,-.296,.04]], .282 * s, 4, true);
    box(trim, .352, .014, .018, .205 * s, .837, .678).rotation.z = .062;

    // Recessed headlamps, separate lenses and a thin chrome bezel.
    disc(rim, .115, .078, .52 * s, .588, 1.433);
    disc(trim, .104, .022, .52 * s, .588, 1.472);
    disc(lamp, .092, .015, .52 * s, .588, 1.483);
    part(new THREE.TorusGeometry(.094, .005, 5, 24), rim, .52 * s, .588, 1.492);
    for (let i = -2; i <= 2; i++) box(rim, .001, .17 - i*i*.013, .004, .52 * s + .029*i, .588, 1.491);
    disc(rim, .039, .03, .515 * s, .407, 1.46);
    disc(amber, .031, .019, .515 * s, .407, 1.478);
    const x = .545 * s;
    box(trim, .132, .259, .042, x, .513, -1.453);
    panel(rim, .127, .25, .037, x, .513, -1.477);
    panel(tail, .105, .126, .02, x, .509, -1.48);
    panel(amber, .105, .052, .017, x, .603, -1.48);
    panel(lamp, .105, .039, .013, x, .42, -1.48);
    for (const y of [.55, .465]) box(trim, .103, .003, .004, x, y, -1.482);
    shell(rim, [[.248,.636,1.399,1.514,.049], [.269,.658,1.39,1.522,.062],
      [.301,.653,1.39,1.521,.062], [.314,.637,1.395,1.512,.05]], 0, 5, true).rotateY(s > 0 ? 0 : Math.PI);
    box(trim, 1.193, .017, .023, 0, .275, 1.512 * s);
    for (const x of [-.432, .432]) box(rim, .043, .107, .093, x, .278, 1.475 * s);
  }
  shell(seats, [[.784,.533,-1.123,-.925,.087], [.894,.496,-1.148,-.997,.073],
    [.924,.456,-1.13,-1.032,.045]], 0, 6, true);
  box(black, .972, .024, .195, 0, .85, -1.221);
  for (let i = 0; i < 6; i++) {
    const y = .9 + i * .046;
    box(trim, .831, .002, .003, 0, y, -1.346 + (y - .79) * .402);
  }
  box(black, 1.086, .079, .215, 0, .817, .514);
  box(black, .174, .055, .031, 0, 1.181, .393);
  box(black, .018, .083, .023, 0, 1.218, .393);
  panel(rim, .783, .269, .061, 0, .501, 1.466);
  panel(trim, .749, .239, .049, 0, .501, 1.469);
  for (let i = 0; i < 8; i++) box(rim, .717, .007, .014, 0, .404 + i * .028, 1.478);
  panel(trim, .892, .373, .068, 0, .523, -1.467);
  panel(paint, .873, .354, .062, 0, .523, -1.471);
  box(rim, .167, .026, .038, 0, .648, -1.486);
  box(trim, .535, .135, .023, 0, .504, -1.482);
  for (const s of [-1, 1]) {
    disc(trim, .008, .008, .205 * s, .505, -1.499);
    disc(rim, .011, .018, .375 * s, .363, -1.48);
  }
  plate('', .504, -1.496);
  plate('', .26, 1.525);
  disc(rim, .029, .193, .4, .169, -1.417);
  disc(trim, .023, .01, .4, .169, -1.514);
}

function tourer({ paint, trim, glass, rim, lamp, tail, amber, part, box, disc, shell, panel, plate }) {
  const leather = linear(0x5b2d16), carpet = linear(0x17120f);
  paint.setValues({ metalness: .5, roughness: .24, clearcoat: .9, clearcoatRoughness: .08 });
  trim.color.copy(linear(0x070808));
  rim.color.copy(linear(0xa9adac));
  // Low waist, long bonnet, raised wings and a roof that sweeps into the boot.
  shell(paint, [[.16,.68,-2.07,2.04,.3], [.25,.784,-2.16,2.15,.3], [.38,.82,-2.215,2.214,.3],
    [.52,.828,-2.22,2.22,.31], [.67,.817,-2.2,2.17,.31], [.73,.8,-2.17,2.09,.31],
    [.78,.769,-2.11,1.9,.3], [.82,.71,-1.92,.86,.25]], 0, 7, true);
  shell(trim, [[.81,.735,-1.822,.757,.29], [.828,.727,-1.812,.744,.286]], 0, 7, true);
  shell(glass, [[.822,.722,-1.79,.72,.286], [1.067,.657,-1.435,.373,.27], [1.272,.565,-1.06,.03,.205]], 0, 7);
  shell(paint, [[1.258,.578,-1.1,.055,.225], [1.272,.58,-1.102,.057,.225], [1.31,.526,-1.025,-.014,.22],
    [1.338,.44,-.95,-.08,.21], [1.35,.34,-.86,-.16,.2]], 0, 7, true);
  shell(paint, [[.777,.19,.79,1.89,.115], [.83,.17,.84,1.72,.11], [.853,.12,.9,1.56,.09]], 0, 6, true);
  box(trim, .25, .03, .045, 0, .835, 1.64).rotation.x = -.23;

  // Two seats with head restraints, a tunnel, a dashboard with a wooden face and the shelf behind.
  box(carpet, 1.3, .012, 2.3, 0, .832, -.53);
  box(linear(0x8b8478), 1.02, .012, 1, 0, 1.262, -.52);
  box(black, 1.24, .075, .2, 0, .86, .3);
  box(linear(0x2f1408), 1.2, .05, .012, 0, .862, .195);
  for (const s of [-1, 1]) {
    shell(leather, [[.83,.25,-.66,-.49,.06], [.99,.235,-.72,-.56,.06], [1.06,.17,-.73,-.6,.05]], .34 * s, 4, true);
    shell(leather, [[1.07,.12,-.745,-.64,.045], [1.15,.125,-.755,-.65,.048], [1.18,.09,-.745,-.665,.035]], .34 * s, 4, true);
    for (const x of [-.11, 0, .11]) box(black, .004, .15, .004, .34 * s + x, .915, -.522).rotation.x = -.41;
    disc(rim, .03, .012, -.34 + .09 * s, .875, .188, 14);
  }
  box(black, .19, .05, .03, 0, 1.2, .1);
  shell(leather, [[.83,.52,-1.4,-1.1,.08], [.9,.5,-1.4,-1.16,.08]], 0, 4, true);

  for (const s of [-1, 1]) {
    shell(paint, [[.3,.1,.62,2.1,.08], [.42,.165,.6,2.175,.15], [.52,.177,.6,2.185,.163], [.66,.177,.64,2.181,.161],
      [.76,.157,.69,2.145,.14], [.815,.118,.77,2.06,.11], [.843,.07,.89,1.94,.065]], s * .646, 7, true);
    shell(paint, [[.4,.1,-2.215,-.72,.09], [.53,.139,-2.237,-.66,.124], [.68,.138,-2.222,-.74,.124],
      [.79,.126,-2.18,-.9,.115], [.84,.09,-2.1,-1.04,.082], [.858,.05,-2.02,-1.16,.045]], s * .679, 7, true);
    // Sloping windscreen posts, broad rear pillars, seals and rain gutters.
    box(paint, .036, .876, .05, s * .597, 1.04, .307).rotation.set(-.96, 0, s * .37);
    box(trim, .03, .84, .016, s * .572, 1.04, .302).rotation.set(-.96, 0, s * .37);
    box(rim, .022, .49, .036, s * .656, 1.044, -.713).rotation.z = s * .33;
    box(paint, .106, .857, .171, s * .562, 1.04, -1.277).rotation.set(.977, 0, s * .37);
    box(rim, .018, .016, 1.12, s * .583, 1.262, -.53);
    box(rim, .022, .018, 1.96, s * .728, .828, -.52);
    box(rim, .027, .021, 1.88, s * .79, .257, -.074);
    // The edges of the door, its handle and lock, and the side of the bonnet.
    for (const z of [.285, -.735]) box(trim, .006, .47, .007, s * .8255, .55, z);
    box(trim, .006, .007, 1.02, s * .815, .315, -.225);
    shell(rim, [[.688,.01,-.72,-.57,.008], [.7,.016,-.73,-.56,.012], [.712,.01,-.72,-.57,.008]], s * .832, 3, true);
    box(trim, .004, .006, 1.02, s * .452, .806, 1.34).rotation.x = .055;
    // A vent with three bright slats.
    box(trim, .023, .112, .3, s * .824, .59, .47);
    for (const y of [.56, .59, .62]) box(rim, .03, .009, .3, s * .828, y, .47);
    // A round mirror on a stalk.
    box(rim, .09, .014, .022, s * .77, .85, .42).rotation.z = s * .5;
    shell(rim, [[.845,.03,.39,.44,.02], [.87,.062,.375,.455,.034], [.91,.062,.375,.455,.034], [.935,.03,.39,.44,.02]], s * .84, 5, true);
    panel(trim, .1, .062, .028, s * .84, .89, .373).rotateY(Math.PI);
    // Deep headlamps with a lens, and the small lamps below.
    disc(rim, .146, .112, s * .646, .663, 2.143, 28).rotation.x += .1;
    disc(trim, .13, .06, s * .646, .664, 2.172, 28).rotation.x += .1;
    disc(lamp, .112, .03, s * .646, .665, 2.196, 28).rotation.x += .1;
    part(new THREE.TorusGeometry(.126, .012, 7, 32), rim, s * .646, .667, 2.208).rotation.x = -.1;
    for (let i = -2; i <= 2; i++) box(rim, .0012, .2 - i * i * .014, .004, s * .646 + .036 * i, .667, 2.213).rotation.x = -.1;
    for (const [look, x, y, r] of [[amber, .63, .46, .038], [lamp, .43, .3, .058]]) {
      disc(rim, r + .011, .05, s * x, y, 2.2);
      disc(look, r, .05, s * x, y, 2.208);
    }
    for (const y of [.487, .608, .729]) {
      disc(rim, .061, .065, s * .68, y, -2.219);
      disc(y === .729 ? amber : tail, .049, .047, s * .68, y, -2.245);
      part(new THREE.TorusGeometry(.053, .006, 5, 22), rim, s * .68, y, -2.267);
    }
    for (const x of [.47, .58]) {
      disc(rim, .036, .26, s * x, .193, -2.153);
      disc(trim, .028, .015, s * x, .193, -2.281);
    }
    // Rounded bumpers with an upright on each side.
    shell(rim, [[.338,.71,2.14,2.25,.05], [.352,.735,2.13,2.268,.065], [.388,.735,2.13,2.268,.065], [.402,.71,2.14,2.25,.05]], 0, 6, true).rotateY(s > 0 ? 0 : Math.PI);
    for (const end of [-1, 1]) shell(rim, [[.29,.018,2.2,2.28,.012], [.32,.026,2.19,2.296,.02], [.42,.026,2.19,2.296,.02], [.45,.018,2.2,2.28,.012]], end * .5, 4, true).rotateY(s > 0 ? 0 : Math.PI);
  }
  // Wipers, the edges of the bonnet and the boot, and a wide grille with a fine mesh.
  for (const x of [-.25, .2]) {
    box(trim, .012, .42, .012, x, .99, .487).rotation.set(-.98, 0, .5);
    disc(rim, .016, .02, x - .1, .846, .71, 10);
  }
  box(trim, .9, .005, .006, 0, .812, .9);
  box(trim, 1.14, .007, .005, 0, .735, -2.172);
  for (const s of [-1, 1]) box(trim, .006, .26, .005, s * .5, .62, -2.213);
  shell(rim, [[.408,.368,2.13,2.24,.043], [.43,.41,2.13,2.252,.05], [.57,.49,2.13,2.252,.05], [.63,.46,2.13,2.24,.046], [.655,.411,2.13,2.225,.044]], 0, 6, true);
  shell(trim, [[.426,.37,2.2,2.258,.022], [.565,.463,2.2,2.258,.028], [.634,.415,2.2,2.247,.023]], 0, 6, true);
  for (let i = 0; i < 7; i++) box(rim, [.72,.76,.8,.84,.88,.9,.85][i], .006, .012, 0, .45 + .027 * i, 2.258);
  for (let i = -6; i <= 6; i++) box(rim, .005, .17, .01, i * .064, .532, 2.257);
  box(trim, .553, .153, .03, 0, .553, -2.218);
  box(rim, .2, .022, .03, 0, .66, -2.226);
  plate('', .554, -2.236);
  plate('', .3, 2.262);
}
