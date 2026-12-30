import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { linear } from './materials.js';

// Body dimensions are half width and half length. Axles run from rear to front. IDs stay fixed for rooms.
export const vehicles = [
  {
    id: 2, model: smallCar, colour: 0x496638, body: [.7, 1.525], height: 1.35, nose: 1.48, edge: .66,
    axles: [-1.02, 1.02], track: .61, radius: .25, tyre: .16, inertia: .94,
    distance: 6.4, eye: 2.8, aim: .9, ahead: 2.4,
    name: 'Small car', speed: 32, acceleration: 14, brake: 21, reverse: 9, grip: 13, corner: 2, lean: .002,
    gears: [7, 13, 21, 31], idle: 980, revs: 5500, tone: 425
  },
  {
    id: 1, model: bus, colour: 0xb50305, body: [1.25, 5.5], height: 4.4, nose: 5.4, edge: 1.2,
    axles: [-2.95, 2.95], track: 1.09, radius: .5, tyre: .3, inertia: 10.6,
    distance: 16, eye: 7.8, aim: 2.7, ahead: 5,
    name: 'London bus', speed: 22, acceleration: 4, brake: 10, reverse: 5, grip: 7, corner: .65, lean: .008,
    gears: [5, 9, 14, 21], idle: 630, revs: 2350, tone: 160
  },
  {
    id: 3, model: tourer, colour: 0x939da2, body: [.85, 2.3], height: 1.35, nose: 2.24, edge: .8,
    axles: [-1.32, 1.17], track: .73, radius: .335, tyre: .21, inertia: 2,
    distance: 8, eye: 3, aim: 1, ahead: 3.2,
    name: 'Grand tourer', speed: 52, acceleration: 16, brake: 23, reverse: 11, grip: 10, corner: 1.9, lean: .001,
    gears: [10, 18, 27, 39, 51], idle: 750, revs: 4100, tone: 245
  }
];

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

// Bake the positions of fixed parts into one mesh per material.
function merge(group) {
  const parts = new Map();
  for (const mesh of group.children) {
    mesh.updateMatrix();
    const g = mesh.geometry.index ? mesh.geometry.toNonIndexed() : mesh.geometry;
    g.deleteAttribute('uv');
    g.applyMatrix4(mesh.matrix);
    if (!parts.has(mesh.material)) parts.set(mesh.material, []);
    parts.get(mesh.material).push(g);
  }
  group.clear();
  for (const [material, pieces] of parts) {
    const mesh = new THREE.Mesh(mergeGeometries(pieces), material);
    mesh.castShadow = true;
    group.add(mesh);
  }
}

export function buildVehicle(spec) {
  const car = new THREE.Group(), body = new THREE.Group(), signs = [];
  const paint = new THREE.MeshPhysicalMaterial({ color: linear(spec.colour), metalness: spec.model === tourer ? .45 : .1,
    roughness: .4, clearcoat: .3, clearcoatRoughness: .15 });
  const trim = new THREE.MeshStandardMaterial({ color: linear(0x15171b), metalness: .3, roughness: .45 });
  const glass = new THREE.MeshPhysicalMaterial({ color: linear(0x101a23), metalness: .12, roughness: .17, clearcoat: .55 });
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

  spec.model({ paint, trim, glass, rim, lamp, tail, amber, box, disc, shell, panel, sign, plate });
  const { radius, tyre, track, axles } = spec;
  // Recess the wheels in dark arches with a rolled lip over each tyre.
  for (const axle of axles) for (const side of [-1, 1]) {
    const x = side * (track + tyre / 2 - .004);
    part(new THREE.CircleGeometry(radius * 1.09, 24, -.4, Math.PI + .8), trim, x, radius, axle).rotation.y = side * Math.PI / 2;
    part(new THREE.TorusGeometry(radius * 1.1, radius * .044, 6, 20, Math.PI), paint, x, radius, axle).rotation.y = side * Math.PI / 2;
  }
  merge(body);
  body.add(...signs);
  car.add(body);

  // All four wheels share the same tyre, rim and spokes. Only their transforms change.
  const wheel = new THREE.Group();
  function cylinder(material, r, width, sides) {
    part(new THREE.CylinderGeometry(r, r, width, sides), material, 0, 0, 0, wheel).rotation.z = Math.PI / 2;
  }
  const profile = [[0, -.5], [.88, -.5], [.96, -.46], [1, -.31], [1, .31], [.96, .46], [.88, .5], [0, .5]];
  part(new THREE.LatheGeometry(profile.map(([r, x]) => new THREE.Vector2(r * radius, x * tyre)), 24), rubber, 0, 0, 0, wheel).rotation.z = Math.PI / 2;
  cylinder(rim, .67 * radius, tyre + .008, 24);
  cylinder(trim, .57 * radius, tyre + .012, 24);
  const spokes = spec.model === tourer ? 16 : 5;
  for (let k = 0; k < spokes; k++) {
    box(rim, tyre + .016, radius * .045, radius * 1.16, 0, 0, 0, wheel).rotation.x = k * Math.PI / spokes;
  }
  cylinder(rim, radius * (spec.model === tourer ? .21 : .42), tyre + .023, 16);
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
  return { car, body, tail, spin };
}

function bus({ paint, trim, glass, rim, lamp, tail, amber, box, disc, shell, panel, sign, plate }) {
  const band = (material, low, high, w, end) =>
    shell(material, [[low,w,-end,end,.37], [high,w,-end,end,.37]]);
  band(trim, .23, .34, 1.2, 5.47);
  band(paint, .34, 1.13, 1.225, 5.45);
  band(trim, 1.13, 2.18, 1.205, 5.425);
  band(paint, 2.18, 2.98, 1.225, 5.45);
  band(trim, 2.98, 4.06, 1.205, 5.425);
  shell(paint, [[4.06,1.225,-5.45,5.45,.37], [4.16,1.215,-5.44,5.44,.4],
    [4.28,1.15,-5.37,5.37,.44], [4.36,1.04,-5.26,5.26,.46], [4.4,.86,-5.08,5.08,.48]], 0, 8, true);
  for (const side of [-1, 1]) {
    box(trim, .78, .017, .74, 0, 4.394, side * 2.88);
    box(rim, .71, .014, .67, 0, 4.397, side * 2.88);
    for (const y of [1.655, 3.52]) {
      for (let i = -4; i < 4; i++) box(glass, .012, .97, 1.18, side * 1.21, y, (i + .5) * 1.245);
      box(trim, .014, .025, 9.96, side * 1.212, y + .26, 0);
    }
    box(trim, .09, .29, .145, side * 1.25, 1.91, 5.19);
    box(trim, .25, .032, .043, side * 1.14, 2.055, 5.19);
    box(trim, .38, .19, .07, side * .77, .68, 5.43);
    disc(lamp, .074, .05, side * .83, .68, 5.47);
    disc(lamp, .052, .05, side * .68, .68, 5.47);
    disc(amber, .043, .04, side * .9, .86, 5.45);
    panel(trim, .23, .73, .092, side * .89, .745, -5.454);
    for (const y of [.51, .67, .83, .99]) {
      disc(rim, .071, .018, side * .89, y, -5.459);
      disc(y > .92 ? amber : y < .6 ? lamp : tail, .055, .015, side * .89, y, -5.466);
    }
    for (const z of [-4.8, -1.8, 1.8, 4.8]) box(amber, .02, .04, .12, side * 1.23, .43, z);
  }
  // The folding leaves sit inside a dark frame with a centre seam and separate kick panels.
  for (const z of [0, 4.23]) {
    box(trim, .03, 1.92, 1.3, 1.228, 1.29, z);
    for (const side of [-1, 1]) {
      const leaf = z + side * .306;
      box(glass, .012, 1.43, .54, 1.244, 1.47, leaf);
      box(paint, .016, .36, .567, 1.245, .57, leaf);
      box(amber, .01, .46, .021, 1.254, 1.33, z + side * .13);
    }
    box(rim, .044, .037, 1.31, 1.226, .344, z);
  }
  // The dark seal sits a little ahead of the glass.
  for (const [end, y, w, h] of [[1, 1.664, 2.16, 1.01], [1, 3.52, 2.1, 1.02], [-1, 3.52, 2.08, .99]]) {
    panel(paint, w + .09, h + .06, .24, 0, y, end * 5.451, .050);
    panel(trim, w + .028, h + .028, .228, 0, y, end * 5.449, .019);
    panel(glass, w, h, .216, 0, y, end * 5.446);
  }
  box(trim, .035, .7, .018, -.36, 1.62, 5.449).rotation.z = -.08;
  box(trim, .48, .021, .018, .29, 1.23, 5.449).rotation.z = .13;
  panel(paint, 2.08, 1.03, .21, 0, 1.656, -5.446);
  box(trim, .96, .24, .045, 0, .76, 5.45);
  for (let i = 0; i < 4; i++) box(rim, .9, .015, .022, 0, .67 + i * .06, 5.475);
  panel(trim, 1.86, 1.31, .10, 0, 1.28, -5.451);
  panel(paint, 1.821, 1.267, .088, 0, 1.28, -5.453);
  panel(trim, 1.36, .39, .05, 0, 1.11, -5.455);
  for (let i = 0; i < 5; i++) box(paint, 1.31, .026, .023, 0, .97 + i * .071, -5.456);
  box(tail, .53, .032, .02, 0, 4.12, -5.448);
  panel(trim, 1.88, .42, .07, 0, 2.555, 5.453);
  panel(trim, .55, .41, .055, 0, 2.555, -5.452);
  sign('15  TOWER HILL', 1.78, .33, 2.555, 5.455, '#f5a631', '#161515', true);
  sign('15', .44, .32, 2.555, -5.454, '#f5a631', '#161515', true);
  plate('LX 18 HIL', .428, 5.458);
  plate('LX 18 HIL', .472, -5.457);
}

function smallCar({ paint, trim, glass, rim, lamp, tail, amber, box, disc, shell, panel, plate }) {
  const black = new THREE.MeshStandardMaterial({ color: linear(0x060707), roughness: .93 });
  shell(paint, [[.16,.62,-1.4,1.4,.12], [.26,.675,-1.47,1.47,.15],
    [.61,.68,-1.47,1.47,.15], [.74,.665,-1.43,1.38,.17], [.8,.635,-1.39,.68,.14]]);
  shell(black, [[.65,.407,.61,1.473,.065], [.755,.465,.61,1.39,.08], [.811,.52,.59,.73,.05]]);
  shell(glass, [[.79,.64,-1.345,.69,.16], [1.25,.58,-1.145,.46,.15]]);
  const rake = -Math.atan(.2 / .46);
  panel(paint, 1.01, .5, .1, 0, 1.02, -1.255, .055).rotateX(rake);
  panel(trim, .914, .404, .052, 0, 1.02, -1.25, .021).rotateX(rake);
  shell(paint, [[1.245,.607,-1.17,.49,.16], [1.29,.59,-1.14,.46,.18], [1.34,.49,-1.055,.36,.21], [1.35,.4,-.97,.28,.19]]);
  for (const s of [-1, 1]) {
    // Upright pillars, exposed hinges, door handles and chrome rain gutters.
    for (const [z, width, tilt] of [[-.99,.16,.4], [-.38,.063,0], [.45,.067,-.45]]) {
      box(paint, .06, .53, width, .593 * s, 1.02, z).rotation.set(tilt, 0, .13 * s);
    }
    box(rim, .045, .025, 1.47, .595 * s, 1.253, -.34);
    box(rim, .035, .024, 1.54, .638 * s, .793, -.29);
    box(rim, .035, .035, .14, .68 * s, .707, -.25);
    box(rim, .026, .026, 1.5, .666 * s, .215, 0);
    for (const y of [.33, .65]) box(rim, .02, .045, .06, .682 * s, y, .54);
    box(rim, .125, .085, .067, .707 * s, .874, .47);
    disc(rim, .125, .09, .52 * s, .576, 1.443);
    disc(trim, .108, .047, .52 * s, .576, 1.468);
    disc(lamp, .092, .03, .52 * s, .576, 1.483);
    disc(amber, .041, .052, .52 * s, .398, 1.468);
    box(rim, .125, .275, .07, .558 * s, .547, -1.459);
    box(tail, .103, .145, .04, .558 * s, .525, -1.486);
    box(amber, .103, .061, .04, .558 * s, .635, -1.486);
    box(rim, 1.32, .069, .105, 0, .297, 1.472 * s);
    box(rim, .054, .144, .086, .421 * s, .3, 1.48);
  }
  box(rim, .81, .296, .065, 0, .498, 1.464);
  box(black, .75, .246, .028, 0, .498, 1.49);
  for (let i = 0; i < 7; i++) box(rim, .75, .012, .02, 0, .396 + i * .034, 1.51);
  box(paint, .85, .345, .076, 0, .546, -1.454);
  box(rim, .148, .032, .047, 0, .685, -1.495);
  plate('M 761 KX', .53, -1.515);
  disc(rim, .035, .22, .4, .17, -1.41);
}

function tourer({ paint, trim, glass, rim, lamp, tail, amber, box, disc, shell, plate }) {
  // Low waist, long bonnet, raised wings and a roof that sweeps into the boot.
  shell(paint, [[.16,.68,-2.07,2.04,.3], [.25,.784,-2.16,2.15,.3], [.38,.82,-2.215,2.214,.3],
    [.52,.828,-2.22,2.22,.31], [.67,.817,-2.2,2.17,.31], [.73,.8,-2.17,2.09,.31],
    [.78,.769,-2.11,1.9,.3], [.82,.71,-1.92,.86,.25]]);
  shell(glass, [[.806,.726,-1.81,.737,.286], [1.067,.657,-1.435,.373,.27], [1.272,.565,-1.06,.03,.205]]);
  shell(paint, [[1.263,.578,-1.1,.055,.225], [1.31,.526,-1.025,-.014,.22], [1.35,.38,-.895,-.128,.206]]);
  shell(paint, [[.777,.19,.79,1.89,.115], [.853,.146,.88,1.58,.092]]);
  box(trim, .25, .047, .045, 0, .819, 1.616).rotation.x = -.23;
  for (const s of [-1, 1]) {
    shell(paint, [[.52,.177,.6,2.185,.163], [.703,.177,.65,2.179,.161],
      [.804,.138,.71,2.115,.125], [.843,.078,.87,1.965,.077]], s * .646);
    shell(paint, [[.53,.139,-2.237,-.66,.124], [.782,.131,-2.189,-.89,.12],
      [.858,.07,-2.066,-1.11,.067]], s * .679);
    // Sloping windscreen posts, broad rear pillars and side vents.
    box(rim, .038, .876, .054, s * .597, 1.04, .307).rotation.set(-.96, 0, s * .37);
    box(rim, .038, .49, .044, s * .656, 1.044, -.713).rotation.z = s * .33;
    box(paint, .106, .857, .171, s * .562, 1.04, -1.277).rotation.set(.977, 0, s * .37);
    box(rim, .026, .023, 1.96, s * .725, .815, -.52);
    box(rim, .027, .021, 1.88, s * .79, .257, -.074);
    box(rim, .043, .03, .15, s * .813, .699, -.65);
    box(trim, .023, .112, .442, s * .824, .59, .565);
    box(rim, .028, .023, .47, s * .831, .607, .565);
    box(rim, .12, .073, .081, s * .816, .855, .56);
    disc(rim, .146, .112, s * .646, .663, 2.143).rotation.x += .24;
    disc(trim, .128, .06, s * .646, .666, 2.171).rotation.x += .24;
    disc(lamp, .106, .035, s * .646, .667, 2.196).rotation.x += .24;
    disc(amber, .047, .047, s * .63, .442, 2.204);
    disc(lamp, .062, .047, s * .396, .323, 2.238);
    for (const y of [.487, .608, .729]) {
      disc(rim, .061, .065, s * .68, y, -2.219);
      disc(y === .729 ? amber : tail, .049, .047, s * .68, y, -2.245);
    }
    disc(rim, .043, .26, s * .533, .193, -2.153);
    disc(trim, .032, .015, s * .533, .193, -2.282);
    box(rim, 1.48, .065, .12, 0, .371, s * 2.217);
    for (const end of [-1, 1]) box(rim, .053, .148, .104, s * .521, .365, end * 2.244);
  }
  shell(rim, [[.408,.368,2.15,2.26,.043], [.57,.486,2.15,2.265,.05], [.655,.411,2.15,2.25,.044]]);
  shell(trim, [[.426,.352,2.21,2.266,.022], [.565,.463,2.21,2.27,.028], [.634,.399,2.21,2.26,.023]]);
  for (let i = 0; i < 5; i++) box(rim, [.72,.78,.84,.89,.827][i], .009, .016, 0, .452 + .038 * i, 2.27);
  box(trim, .553, .153, .03, 0, .553, -2.218);
  plate('K 241 LM', .554, -2.252);
}
