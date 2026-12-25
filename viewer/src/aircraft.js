import * as THREE from 'three';
import { linear } from './materials.js';
import { glowTexture } from './vehicles.js';

// Metres from the centre of lift. Positive x is port, positive z is forward.
// Wing sections give distance out, height, leading edge and trailing edge.
export const aircraft = [
  {
    name: 'Trainer', mass: 1050, area: 16.2, cruise: 52, max: 75, thrust: 3300, drag: .031, induced: .048, bank: 1.12, roll: 1.75, bite: 1, pitch: .32,
    nose: 2.75, tail: 5.55, width: .64, top: 1.65, wheels: 1.28, track: 1.18, axle: -.37, front: 1.87, fixed: true,
    wing: [[0,.72,1,-.68], [2.95,.76,1,-.68], [5.28,.86,.85,-.28], [5.46,.88,.77,-.23], [5.5,.9,.61,-.12]],
    stabilizer: [[0,.27,-3.6,-5], [1.7,.29,-4,-5.14], [1.82,.3,-4.14,-5.09]],
    fin: [[.2,-3.14,-5.29], [.55,-3.96,-5.33], [1.56,-4.64,-5.5], [1.65,-4.78,-5.46]]
  },
  {
    name: 'Fighter', mass: 2900, area: 22.5, cruise: 86, max: 132, thrust: 13600, drag: .021, induced: .057, bank: 2.1, roll: 4.6, bite: 1.4, pitch: .55,
    nose: 3.5, tail: 5.75, width: .54, top: 1.58, wheels: 1.62, track: 1.04, axle: .59, front: -4.88, tailwheel: true,
    wing: [[0,-.38,1.4,-1.69], [1,-.36,1.41,-1.45], [2,-.27,1.38,-1.29], [3.14,-.16,1.28,-1.04],
      [4.15,-.06,1.08,-.74], [5,.02,.82,-.43], [5.45,.07,.58,-.17], [5.6,.08,.41,.01], [5.63,.08,.26,.16]],
    stabilizer: [[0,.23,-3.91,-5.57], [1,.23,-4.22,-5.44], [1.53,.23,-4.63,-5.24], [1.72,.23,-4.92,-5.04]],
    fin: [[.16,-4,-5.72], [.85,-4.54,-5.64], [1.32,-4.81,-5.46], [1.53,-4.99,-5.28], [1.58,-5.12,-5.2]]
  },
  {
    name: 'Business jet', mass: 4800, area: 24.4, cruise: 105, max: 148, thrust: 19000, drag: .024, induced: .044, bank: .93, roll: 1.15, bite: 1.15, pitch: .255,
    nose: 5.98, tail: 7.12, width: .93, top: 2.9, wheels: 1.64, track: 1.96, axle: -.72, front: 4.25,
    wing: [[0,-.53,1.36,-1.94], [3.45,-.32,.16,-2], [6.97,-.02,-1.22,-2.2], [7.13,.08,-1.36,-2.22],
      [7.23,.25,-1.61,-2.26], [7.33,.96,-2.16,-2.49]],
    stabilizer: [[0,2.59,-4.51,-6.6], [2.59,2.7,-5.93,-7.03], [2.76,2.72,-6.15,-7.05]],
    fin: [[.36,-2.8,-6.16], [1,-3.72,-6.32], [2.61,-4.81,-6.7], [2.87,-5.12,-6.62]]
  }
];

// The far side casts the shadow, or a thin wing would shade itself.
const paint = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .39, metalness: .18, side: THREE.DoubleSide,
  shadowSide: THREE.BackSide });
const glass = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .08, metalness: .36, side: THREE.DoubleSide });
const glow = glowTexture('#ffffffff', '#ffffff00');
const { lerp } = THREE.MathUtils;

export function buildAircraft(spec) {
  const plane = new THREE.Group(), bones = [], hinges = [];
  const { fixed, tailwheel, wing, stabilizer, fin, wheels, track, axle, front } = spec;
  const jet = !fixed && !tailwheel;
  const white = linear(0xecead9), red = linear(0xc31108), navy = linear(0x04102a), green = linear(0x313c24),
    silver = linear(0x9da6ac), black = linear(0x080a0c), gold = linear(0xe9a424), blue = linear(0x061726);
  const main = tailwheel ? green : white, trim = fixed ? red : tailwheel ? silver : navy;
  function joint(x, y, z, parent = plane) {
    const bone = new THREE.Bone();
    bone.position.set(x, y, z);
    parent.add(bone);
    bones.push(bone);
    return bone;
  }
  const body = joint(0, 0, 0);
  // The skin moves rigid parts about their own pivots in a single draw.
  function batch() {
    return { points: [], colours: [], indices: [], joints: [], weights: [] };
  }
  const skin = batch(), windows = batch(), blades = batch();
  function shell(rows, colour, bone = body, into = skin) {
    const { points, colours, indices, joints, weights } = into;
    const n = rows[0].length, start = points.length / 3, first = indices.length;
    for (const row of rows) {
      const base = points.length / 3;
      row.forEach((point, i) => {
        points.push(...point);
        colours.push(...(typeof colour === 'function' ? colour(i) : colour).toArray());
        joints.push(bones.indexOf(bone), 0, 0, 0);
        weights.push(1, 0, 0, 0);
        if (base === start) return;
        const a = base + i, b = base + (i + 1) % n;
        indices.push(a - n, b - n, b, a - n, b, a);
      });
    }
    const end = points.length / 3 - n;
    for (let i = 1; i < n - 1; i++) indices.push(start, start + i + 1, start + i, end, end + i, end + i + 1);
    // Mirrored parts come out inside out. Shadows need every face to point outwards.
    const [a, b, c] = [0, 1, 2].map(() => new THREE.Vector3());
    let volume = 0;
    for (let i = first; i < indices.length; i += 3) {
      [a, b, c].forEach((p, j) => p.fromArray(points, 3 * indices[i+j]));
      volume += a.dot(b.cross(c));
    }
    if (volume < 0) for (let i = first; i < indices.length; i += 3) [indices[i], indices[i+1]] = [indices[i+1], indices[i]];
  }
  function ring(n, point) {
    return Array.from({ length: n }, (_, i) => point(Math.cos(i * 2 * Math.PI / n), Math.sin(i * 2 * Math.PI / n)));
  }
  // Join oval sections from tail to nose. A flatter crown gives the trainer its square cabin.
  function hull(colour, rows, x = 0, n = 24, into = skin, power = 1) {
    const curve = u => Math.sign(u) * Math.abs(u) ** power;
    shell(rows.map(([z, w, y, h]) => ring(n, (u, v) => [x + w * curve(u), y + h * curve(v), z])), colour, body, into);
  }
  function rod(colour, a, b, radius, bone = body, n = 8) {
    const axis = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), axis);
    shell([a, b].map(p => ring(n, (u, v) => new THREE.Vector3(radius * u, radius * v, 0).applyQuaternion(q).add(new THREE.Vector3(...p)).toArray())), colour, bone);
  }
  if (fixed) {
    hull(i => [12,0].includes(i) ? red : [13,23].includes(i) ? navy : white,
      [[-5.22,.06,.21,.13], [-4.6,.14,.17,.2], [-2,.39,.04,.4], [-1,.57,0,.53], [.65,.6,-.06,.51],
        [1.3,.54,-.09,.4], [2.13,.49,-.07,.38], [2.31,.42,-.06,.32]], 0, 24, skin, .72);
    hull(blue, [[-1.82,.4,.27,.07], [-1,.57,.36,.33], [.66,.59,.36,.35], [1.33,.49,.25,.06]], 0, 24, windows, .5);
    hull(white, [[-1.09,.48,.64,.04], [-.79,.57,.69,.08], [.6,.57,.69,.08], [.83,.48,.64,.04]]);
    for (const s of [-1,1]) {
      rod(main, [s*.54,.16,1.27], [s*.51,.71,.62], .043);
      rod(main, [s*.607,.12,-.22], [s*.56,.7,-.22], .042);
      rod(main, [s*.56,.13,-1.13], [s*.49,.68,-.92], .058);
      rod(silver, [s*.61,.02,-.12], [s*.61,.02,.04], .018);
      rod(main, [s*.48,-.42,.42], [s*3.21,.77,.49], .045);
      hull(black, [[2.27,.16,.03,.082], [2.32,.15,.03,.076]], .256*s, 12);
    }
    rod(white, [0,.3,1.34], [0,.71,.68], .026);
  } else if (tailwheel) {
    hull(i => i > 13 && i < 23 ? silver : green,
      [[-5.48,.045,.23,.1], [-4.9,.15,.22,.27], [-3.7,.24,.19,.39], [-1.66,.41,.09,.58], [-.6,.48,.03,.64],
        [.38,.51,0,.66], [1.23,.5,0,.64], [2.43,.43,.01,.55], [2.91,.34,.02,.39], [3,.31,.04,.33]]);
    hull(blue, [[-2.01,.16,.57,.06], [-1.41,.35,.64,.27], [-1.02,.39,.66,.37], [-.45,.38,.66,.38],
      [-.14,.34,.66,.33], [.19,.25,.61,.08]], 0, 24, windows);
    for (const [z,w,h] of [[-1.4,.36,.28],[-.42,.396,.39],[-.15,.357,.344]]) {
      hull(green, [[z-.025,w,.66,h], [z+.025,w,.66,h]], 0, 20);
    }
    rod(green, [0,.66,.2], [0,1,-.15], .021);
    rod(black, [0,.6,-2.13], [0,1.2,-2.27], .018);
    for (const s of [-1,1]) {
      for (let i = 0; i < 6; i++) {
        const z = 1.4 + i * .21, x = .47 - i*.014;
        rod(black, [s*x,.19,z], [s*(x+.105),.19,z-.116], .062);
      }
      hull(green, [[-.95,.25,-.39,.12], [-.66,.4,-.47,.23], [.32,.39,-.46,.22]], s*1.48, 12, skin, .55);
      hull(black, [[.32,.32,-.49,.145], [.33,.32,-.49,.145]], s*1.48, 12, skin, .55);
    }
  } else {
    hull(i => i === 14 || i === 22 ? gold : i > 14 && i < 22 ? navy : white,
      [[-6.39,.055,.61,.09], [-5.77,.23,.49,.24], [-4.27,.51,.3,.54], [-2.41,.8,.13,.82],
        [-1.28,.88,.08,.93], [3.12,.88,.08,.93], [3.68,.82,.04,.85], [4.3,.7,-.025,.61],
        [4.92,.54,-.11,.425], [5.58,.32,-.16,.25], [5.88,.14,-.17,.115], [5.98,.02,-.17,.018]]);
    hull(blue, [[3.14,.82,.36,.37], [3.47,.84,.39,.535], [3.72,.84,.39,.52], [4.32,.68,.295,.342], [4.5,.54,.255,.218]], 0, 32, windows, .69);
    rod(white, [0,.46,4.52], [0,.64,4.32], .032);
    rod(white, [0,.64,4.32], [0,.917,3.71], .032);
    for (const s of [-1,1]) {
      rod(white, [s*.683,.23,4.32], [s*.764,.54,3.98], .033);
      rod(white, [s*.764,.54,3.98], [s*.766,.67,3.79], .033);
      rod(white, [s*.766,.67,3.79], [s*.58,.833,3.62], .033);
      for (let i = 0; i < 6; i++) {
        const z = 2.69 - i*.72;
        for (const [r, c, into] of [[.183,silver,skin],[.158,blue,windows]]) {
          shell([.81, c === silver ? .89 : .903].map(x => ring(20, (u,v) => [s*(x - .055*u), .29 + r*1.28*u, z + r*v])), c, body, into);
        }
      }
      rod(main, [s*.44,.25,-2.97], [s*1.31,.49,-3.29], .19);
      const x = s*1.35;
      hull(main, [[-4.55,.29,.51,.29], [-3.89,.46,.51,.46], [-2.82,.51,.51,.51], [-2.29,.46,.51,.46]], x, 20);
      hull(silver, [[-2.32,.467,.51,.467], [-2.23,.442,.51,.442], [-2.2,.39,.51,.39]], x, 20);
      hull(black, [[-2.21,.376,.51,.376], [-2.19,.376,.51,.376]], x, 20);
      hull(silver, [[-4.72,.24,.51,.24], [-4.42,.327,.51,.327]], x, 16);
      hull(black, [[-4.73,.21,.51,.21], [-4.7,.21,.51,.21]], x, 16);
      rod(silver, [x,.51,-2.17], [x,.51,-2.08], .072);
    }
  }
  // Split each aerofoil at the hinge. Follow the sweep and dihedral as the surface turns.
  function foil(rows, s, control, thickness, colour, moving = false) {
    const vertical = control === 'rudder';
    if (vertical) rows = rows.map(row => [0, ...row]);
    function point([x,y,lead,trail], chord, h) {
      const z = lerp(lead, trail, chord), offset = (lead - trail) * thickness * h;
      return vertical ? [offset, y, z] : [s*x, y + offset, z];
    }
    const hinge = row => new THREE.Vector3(...point(row, .73, 0));
    let bone = body;
    if (moving && control !== 'tip') {
      const from = hinge(rows[0]), axis = hinge(rows.at(-1)).sub(from).normalize();
      bone = joint(...from.toArray());
      hinges.push({ bone, axis, control, sign: control === 'roll' || vertical ? 1 : s });
    }
    const profile = moving ? [[.736,.28],[.99,.023],[1,0],[.99,-.023],[.736,-.19]]
      : [[0,0],[.035,.33],[.16,.55],[.32,.6],[.55,.46],[.73,.28],[.73,-.19],[.4,-.35],[.17,-.36],[.036,-.23]];
    shell(rows.map(row => profile.map(([d,h]) => point(row,d,h))), colour, bone);
  }
  for (const s of [-1,1]) {
    const split = tailwheel ? 3 : 1, tip = jet ? 2 : wing.length - 2;
    foil(wing.slice(0,tip+1), s, 'roll', .115, tailwheel ? i => i < 6 ? green : silver : main);
    foil(wing.slice(tip), s, 'roll', .115, trim);
    foil(wing.slice(tip), s, 'tip', .115, trim, true);
    foil(wing.slice(0,split+1), s, 'flaps', .115, main, true);
    foil(wing.slice(split,tip+1), s, 'roll', .115, main, true);
    foil(stabilizer, s, 'pitch', .092, main);
    foil(stabilizer, s, 'pitch', .092, tailwheel ? green : trim, true);
  }
  foil(fin, 0, 'rudder', .105, tailwheel ? green : trim);
  foil(fin, 0, 'rudder', .105, main, true);

  const legs = [];
  for (const s of [-1,0,1]) {
    const tail = !s && tailwheel, z = s ? axle : front, x = s * track;
    const y = tail ? -.62 : -wheels, r = tail ? .14 : (s ? .266 : .207) * (fixed ? .84 : 1.1);
    const mount = [fixed ? x*.33 : x, tail ? .12 : jet ? -.58 : -.37, z];
    const leg = joint(...mount), hub = joint(x-mount[0], y+r-mount[1], 0, leg);
    legs.push({ s, leg, hub, r, tail });
    rod(silver, mount, [x,y+r,z], .047, leg);
    if (!tail) {
      const offset = s ? -.14 : .16;
      rod(main, [mount[0],mount[1],z+offset], [x,y+1.48*r,z], .056, leg);
      rod(silver, [x-.128,y+r,z], [x+.128,y+r,z], .039, leg);
    }
    // Rolled tyre shoulders, recessed hubs and spokes.
    shell([[-.37,.79],[-.28,.97],[0,1],[.28,.97],[.37,.79]].map(([u,v]) =>
      ring(16, (a,b) => [x+u*r, y+r+a*v*r, z+b*v*r])), black, hub);
    rod(silver, [x-.38*r,y+r,z], [x+.38*r,y+r,z], r*.55, hub, 16);
    for (const side of [-1,1]) {
      const dx = x+side*.39*r;
      rod(navy, [dx,y+.6*r,z], [dx,y+1.4*r,z], r*.07, hub, 5);
    }
    if (fixed) {
      hull(white, [[z-.45,.02,y+r,.04], [z-.16,.12,y+r,.16], [z+.08,.13,y+1.22*r,.152], [z+.25,.05,y+1.19*r,.055]], x, 12);
    }
  }
  function mesh(data, material) {
    const g = new THREE.BufferGeometry();
    g.setIndex(data.indices);
    g.setAttribute('position', new THREE.Float32BufferAttribute(data.points, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(data.colours, 3));
    g.computeVertexNormals();
    const part = data === skin ? new THREE.SkinnedMesh(g, material) : new THREE.Mesh(g, material);
    if (data === skin) {
      g.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(data.joints, 4));
      g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(data.weights, 4));
      plane.updateMatrixWorld();
      part.bind(new THREE.Skeleton(bones));
    }
    plane.add(part);
    part.castShadow = part.receiveShadow = true;
    return part;
  }
  let prop, blur;
  if (!jet) {
    const z = fixed ? 2.4 : 3.04, r = fixed ? .96 : 1.51;
    hull(fixed ? red : silver, [[z-.1,r*.2,.04,r*.2], [z+.03,r*.207,.04,r*.207],
      [z+r*.19,r*.15,.04,r*.15], [z+r*.29,r*.07,.04,r*.07], [z+r*.31,.013,.04,.013]]);
    const count = fixed ? 2 : 3;
    for (let i = 0; i < count; i++) {
      const a = i*2*Math.PI/count;
      const section = (h,w) => ring(8, (u,v) => [r*(w*u*Math.cos(a)-h*Math.sin(a)),r*(h*Math.cos(a)+w*u*Math.sin(a)),r*(.012*v+.023*u)]);
      shell([section(.13,.03),section(.41,.078),section(.74,.065),section(.93,.042)], black, body, blades);
      shell([section(.93,.042),section(.99,.029),section(1,.012)], gold, body, blades);
    }
    prop = mesh(blades, new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, side: THREE.DoubleSide,
      forceSinglePass: true, depthWrite: false }));
    prop.castShadow = false;
    prop.position.set(0,.04,z);
    blur = new THREE.Mesh(new THREE.CircleGeometry(r,48), new THREE.MeshBasicMaterial({ color: linear(0x252831),
      transparent: true, side: THREE.DoubleSide, forceSinglePass: true, depthWrite: false }));
    blur.position.copy(prop.position);
    plane.add(blur);
  }
  mesh(skin, paint);
  mesh(windows, glass);
  const [span, rise, lead] = wing.at(-1);
  const lamps = new THREE.BufferGeometry();
  lamps.setAttribute('position', new THREE.Float32BufferAttribute([span,rise,lead, -span,rise,lead, 0,fin.at(-1)[0]+.06,fin.at(-1)[2],
    0,fin[0][0],fin[0][2], 1,wing[0][1],wing[0][2]+.03, -1,wing[0][1],wing[0][2]+.03], 3));
  const colours = new THREE.Float32BufferAttribute(new Float32Array(18),3);
  lamps.setAttribute('color',colours);
  colours.setXYZ(0,6,.02,.01);
  colours.setXYZ(1,.01,5,.28);
  colours.setXYZ(3,2,2,2);
  plane.add(new THREE.Points(lamps, new THREE.PointsMaterial({ vertexColors: true, size: .59, map: glow, transparent: true,
    blending: THREE.AdditiveBlending, depthWrite: false })));

  let time = 0;
  function animate(dt, controls, gear, travel, power) {
    time += dt;
    for (const { bone, axis, sign, control } of hinges) bone.quaternion.setFromAxisAngle(axis, sign * controls[control]);
    for (const { leg, hub, s, r, tail } of legs) {
      if (s) leg.rotation.z = (tailwheel ? s : -s) * (1-gear) * 1.67;
      else {
        leg.rotation.y = (tail ? -1 : 1) * controls.steer;
        if (jet) leg.rotation.x = (1-gear)*1.92;
      }
      if (!tail && !fixed) leg.scale.setScalar(THREE.MathUtils.smoothstep(gear, 0, .23));
      hub.rotation.x += travel/r;
    }
    if (prop) {
      if (power) prop.rotation.z += dt * (23 + 118*power);
      prop.material.opacity = .21 + .79*(1-power)**5;
      blur.material.opacity = .34*power;
    }
    colours.setXYZ(2, time % 1.2 < .13 ? 9 : .25, 0, 0);
    for (const i of [4,5]) colours.setXYZ(i, 6*gear, 6*gear, 5*gear);
    colours.needsUpdate = true;
  }
  return { plane, animate };
}
