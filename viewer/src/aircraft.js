import * as THREE from 'three';
import { linear } from './materials.js';
import { glowTexture } from './vehicles.js';

// Metres from the centre of lift. Positive x is port, positive z is forward.
// Wing sections give distance out, height, leading edge and trailing edge. IDs stay fixed for rooms across viewer versions.
// The seat is that of driver.js.
export const aircraft = [
  {
    name: 'Trainer', id: 0, mass: 1050, area: 16.2, cruise: 52, max: 75, thrust: 3300, drag: .031, induced: .048, bank: 1.12, roll: 1.75, bite: 1, pitch: .32,
    nose: 2.75, tail: 5.55, width: .64, top: 1.65, wheels: 1.28, track: 1.18, axle: -.37, front: 1.87, fixed: true,
    wing: [[0,.72,1,-.68], [2.95,.76,1,-.68], [5.28,.86,.85,-.28], [5.46,.88,.77,-.23], [5.5,.9,.61,-.12]],
    stabilizer: [[0,.27,-3.6,-5], [1.7,.29,-4,-5.14], [1.82,.3,-4.14,-5.09]],
    fin: [[.2,-3.14,-5.29], [.55,-3.96,-5.33], [1.56,-4.64,-5.5], [1.65,-4.78,-5.46]],
    seat: { at: [.26,-.29,-.1], back: .1, wheel: [.26,.26,.36], ring: .12, tilt: .2 }
  },
  {
    name: 'Business jet', id: 2, mass: 4800, area: 24.4, cruise: 105, max: 148, thrust: 19000, drag: .024, induced: .044, bank: .93, roll: 1.15, bite: 1.15, pitch: .255,
    nose: 5.98, tail: 7.12, width: .93, top: 2.9, wheels: 1.64, track: 1.96, axle: -.72, front: 4.25,
    wing: [[0,-.53,1.36,-1.94], [3.45,-.32,.16,-2], [6.97,-.02,-1.22,-2.2], [7.13,.08,-1.36,-2.22],
      [7.23,.25,-1.61,-2.26], [7.33,.96,-2.16,-2.49]],
    stabilizer: [[0,2.59,-4.51,-6.6], [2.59,2.7,-5.93,-7.03], [2.76,2.72,-6.15,-7.05]],
    fin: [[.36,-2.8,-6.16], [1,-3.72,-6.32], [2.61,-4.81,-6.7], [2.87,-5.12,-6.62]],
    seat: { at: [.34,-.2,3.52], back: .1, wheel: [.34,.33,3.9], ring: .13, tilt: .3 }
  }
];

// The far side casts the shadow, or a thin wing would shade itself.
const paint = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .3, metalness: .12, clearcoat: .8,
  clearcoatRoughness: .1, side: THREE.DoubleSide, shadowSide: THREE.BackSide });
const dark = new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .17, metalness: .12, clearcoat: .55, side: THREE.DoubleSide });
export const clear = dark.clone();
clear.setValues({ transparent: true, opacity: .4, envMapIntensity: 1.35, depthWrite: false, forceSinglePass: true });
const rubber = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .94 });
const glow = glowTexture('#ffffffff', '#ffffff00');
const { lerp } = THREE.MathUtils;

export function buildAircraft(spec) {
  const plane = new THREE.Group(), cabin = new THREE.Group(), bones = [], hinges = [];
  const { fixed, wing, stabilizer, fin, wheels, track, axle, front } = spec;
  const jet = !fixed;
  const main = linear(0xe3e3da), red = linear(0x9a2825), navy = linear(0x122237),
    silver = linear(0x8f9a9f), black = linear(0x101113), gold = linear(0xb68b42), blue = linear(0x101a23);
  const trim = fixed ? red : navy;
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
  const skin = batch(), windows = batch(), blades = batch(), tyres = batch();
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
  // Join oval sections from tail to nose. A flatter crown gives the trainer its square cabin. A fifth number cuts a section off
  // at that height, to open a cockpit.
  function hull(colour, rows, x = 0, n = 24, into = skin, power = 1) {
    const curve = u => Math.sign(u) * Math.abs(u) ** power;
    shell(rows.map(([z, w, y, h, top = Infinity]) => ring(n, (u, v) => [x + w * curve(u), Math.min(top, y + h * curve(v)), z])), colour, body, into);
  }
  // A thin line along the side of a hull, through points [z, y].
  function seam(rows, s, points, power = 1) {
    const at = points.flatMap(([z, y], i) => {
      const next = points[i + 1], n = next ? Math.ceil(Math.hypot(next[0] - z, next[1] - y) / .12) : 1;
      return Array.from({ length: n }, (_, k) => next ? [lerp(z, next[0], k / n), lerp(y, next[1], k / n)] : [z, y]);
    }).map(([z, y]) => {
      const i = Math.max(1, rows.findIndex(row => row[0] >= z)), t = (z - rows[i-1][0]) / (rows[i][0] - rows[i-1][0]);
      const [, w, middle, h] = rows[i-1].map((v, k) => lerp(v, rows[i][k], t));
      return [s * w * Math.sqrt(Math.max(0, 1 - Math.min(1, Math.abs(y - middle) / h) ** (2 / power))) ** power, y, z];
    });
    for (let i = 1; i < at.length; i++) rod(black, at[i-1], at[i], .0055, body, 4);
  }
  function rod(colour, a, b, radius, bone = body, n = 8) {
    const axis = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).normalize();
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), axis);
    shell([a, b].map(p => ring(n, (u, v) => new THREE.Vector3(radius * u, radius * v, 0).applyQuaternion(q).add(new THREE.Vector3(...p)).toArray())), colour, bone);
  }
  if (fixed) {
    const sides = [[-5.22,.06,.21,.13], [-4.6,.14,.17,.2], [-2,.39,.04,.4], [-1,.57,0,.53], [.65,.6,-.06,.51],
      [1.3,.54,-.09,.4], [2.13,.49,-.07,.38], [2.31,.42,-.06,.32]];
    const livery = i => [12,0].includes(i) ? red : [13,23].includes(i) ? navy : main, sill = .22;
    // Two sections close together at a cut keep the shading of the sides even.
    hull(livery, [...sides.slice(0, 4), [-.999,.57,0,.53]], 0, 24, skin, .72);
    hull(livery, [[-1,.57,0,.53,sill], [-.999,.57,0,.53,sill], [.65,.6,-.06,.51,sill], [1.22,.547,-.086,.413,sill], [1.24,.546,-.088,.41], [1.25,.545,-.088,.409], ...sides.slice(5)], 0, 24, skin, .72);
    // The dark floor of the cabin at the height of the sills, the wall behind, two seats and the hood over the instruments.
    hull(black, [[-.99,.52,.2,.03], [.65,.55,.2,.03], [1.2,.48,.2,.03]], 0, 20, skin, .5);
    hull(linear(0x6c6a66), [[-1.01,.5,.3,.3], [-.99,.5,.3,.3]], 0, 20, skin, .6);
    hull(black, [[.58,.5,.24,.1], [.64,.52,.24,.13], [1.2,.44,.22,.05]], 0, 20, skin, .6);
    for (const s of [-1,1]) {
      hull(linear(0x54321f), [[-.42,.17,.32,.18], [-.39,.19,.33,.21], [-.31,.19,.33,.21], [-.28,.17,.32,.18]], .26*s, 14, skin, .5);
      // The door, the cowling and its two fasteners.
      seam(sides, s, [[-.24,.2], [-.24,-.36], [.5,-.4], [.62,-.3], [.62,.2]], .72);
      seam(sides, s, [[1.24,.24], [1.24,-.42]], .72);
      seam(sides, s, [[1.24,-.2], [2.2,-.2]], .72);
      seam(sides, s, [[-2,.38], [-2,-.3]], .72);
      rod(silver, [s*.56,-.4,1.5], [s*.56,-.4,1.53], .016);
    }
    rod(silver, [-.24,-.42,1.7], [-.26,-.62,1.42], .035);
    rod(black, [-.26,-.62,1.419], [-.2605,-.624,1.41], .028);
    rod(silver, [2.9,.74,.9], [2.9,.6,.94], .012);
    rod(silver, [2.9,.6,.93], [2.9,.6,1.2], .012);
    rod(black, [0,.45,-2.3], [0,.72,-2.5], .01);
    hull(blue, [[-1.82,.4,.27,.07], [-1,.57,.36,.33], [.66,.59,.36,.35], [1.33,.49,.25,.06]], 0, 24, windows, .5);
    hull(main, [[-1.09,.48,.64,.04], [-.79,.57,.69,.08], [.6,.57,.69,.08], [.83,.48,.64,.04]]);
    for (const s of [-1,1]) {
      rod(main, [s*.54,.16,1.27], [s*.51,.71,.62], .043);
      rod(main, [s*.607,.12,-.22], [s*.56,.7,-.22], .042);
      rod(main, [s*.56,.13,-1.13], [s*.49,.68,-.92], .058);
      rod(silver, [s*.61,.02,-.12], [s*.61,.02,.04], .018);
      rod(main, [s*.48,-.42,.42], [s*3.21,.77,.49], .045);
      hull(black, [[2.27,.16,.03,.082], [2.32,.15,.03,.076]], .256*s, 12);
    }
    rod(main, [0,.3,1.34], [0,.71,.68], .026);
  } else {
    const rear = [[-6.39,.055,.61,.09], [-5.77,.23,.49,.24], [-4.27,.51,.3,.54], [-2.41,.8,.13,.82], [-1.28,.88,.08,.93], [3.18,.874,.076,.923], [3.181,.874,.076,.923]];
    const livery = i => i === 14 || i === 22 ? gold : i > 14 && i < 22 ? navy : main, sill = .2;
    hull(livery, rear);
    hull(livery, [[3.18,.874,.076,.923,sill], [3.181,.874,.076,.923,sill], [3.68,.82,.04,.85,sill], [4.25,.71,-.02,.63,sill], [4.44,.668,-.045,.57,sill],
      [4.46,.66,-.048,.56], [4.47,.657,-.05,.557], [4.92,.54,-.11,.425], [5.58,.32,-.16,.25], [5.88,.14,-.17,.115], [5.98,.02,-.17,.018]]);
    // The cockpit: a dark floor at the sills, the wall behind, two seats and the hood over the instruments.
    hull(black, [[3.19,.8,.18,.04], [3.7,.76,.18,.04], [4.3,.62,.18,.035]], 0, 20, skin, .5);
    hull(linear(0x6c6a66), [[3.185,.76,.08,.8], [3.21,.76,.08,.8]]);
    hull(black, [[3.98,.6,.21,.12], [4.06,.6,.22,.16], [4.4,.5,.2,.06]], 0, 20, skin, .6);
    for (const s of [-1,1]) {
      hull(linear(0x3a2a20), [[3.26,.19,.36,.24], [3.29,.21,.37,.27], [3.37,.21,.37,.27], [3.4,.19,.36,.24]], .34*s, 14, skin, .5);
      hull(linear(0x3a2a20), [[3.27,.1,.73,.07], [3.36,.11,.73,.08]], .34*s, 12, skin, .6);
      // Joints of the skin, the door on the left and the hatch at the back.
      for (const z of [2.98, 1.2, -1.28, -2.41]) seam(rear, s, [[z,.78], [z,-.72]]);
      if (s > 0) seam(rear, s, [[2.8,.8], [2.8,-.45], [2.16,-.45], [2.16,.8]]);
      else seam(rear, s, [[-.5,.55], [-.5,-.02], [-.02,-.02], [-.02,.55], [-.5,.55]]);
      rod(silver, [s*.5,-.3,4.85], [s*.53,-.33,5.02], .016);
    }
    // The roof over the cockpit, a strip that follows the top of the windows.
    shell([[3.15,.875,.08,.926], [3.3,.832,.376,.455], [3.47,.843,.39,.538], [3.64,.843,.39,.53]].map(([z,w,y,h], k) => [...Array.from({ length: 13 }, (_, i) => [i, .012]), ...Array.from({ length: 13 }, (_, i) => [12 - i, -.012])]
      .map(([i, out]) => { const from = k ? 1.13 : 1.02, a = lerp(from, Math.PI - from, i / 12), p = k ? .69 : 1, c = Math.cos(a), t = Math.sin(a); return [(w + out) * Math.sign(c) * Math.abs(c) ** p, y + (h + out) * t ** p, z]; })), main);
    hull(blue, [[3.14,.82,.36,.37], [3.47,.84,.39,.535], [3.72,.84,.39,.52], [4.32,.68,.295,.342], [4.5,.54,.255,.218]], 0, 32, windows, .69);
    rod(main, [0,.46,4.52], [0,.64,4.32], .032);
    rod(main, [0,.64,4.32], [0,.917,3.71], .032);
    for (const s of [-1,1]) {
      rod(main, [s*.683,.23,4.32], [s*.764,.54,3.98], .033);
      rod(main, [s*.764,.54,3.98], [s*.766,.67,3.79], .033);
      rod(main, [s*.766,.67,3.79], [s*.58,.833,3.62], .033);
      for (let i = 0; i < 6; i++) {
        const z = 2.69 - i*.72;
        for (const [r, c, into] of [[.183,silver,skin],[.158,blue,skin]]) {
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
  const [span, rise, lead] = wing.at(-1);
  for (const s of [-1,1]) {
    const tip = jet ? 2 : wing.length - 2;
    const section = t => wing[1].map((v, i) => lerp(v, wing[2][i], t));
    const inner = section(.74), outer = section(.84);
    foil([wing[0], wing[1], inner], s, 'roll', .115, main);
    foil([inner, outer], s, 'roll', .115, fixed ? navy : gold);
    foil([outer, ...wing.slice(2,tip+1)], s, 'roll', .115, main);
    foil(wing.slice(tip), s, 'roll', .115, trim);
    foil(wing.slice(tip), s, 'tip', .115, trim, true);
    foil(wing.slice(0,2), s, 'flaps', .115, main, true);
    foil(wing.slice(1,tip+1), s, 'roll', .115, main, true);
    foil(stabilizer, s, 'pitch', .092, main);
    foil(stabilizer, s, 'pitch', .092, trim, true);
    rod(linear(s > 0 ? 0xa92124 : 0x215e42), [s * (span - .05), rise, lead - .07], [s * span, rise, lead - .036], .048);
  }
  foil(fin, 0, 'rudder', .105, trim);
  foil(fin, 0, 'rudder', .105, main, true);

  const legs = [];
  for (const s of [-1,0,1]) {
    const z = s ? axle : front, x = s * track;
    const y = -wheels, r = (s ? .266 : .207) * (fixed ? .84 : 1.1);
    const mount = [fixed ? x*.33 : x, jet ? -.58 : -.37, z];
    const leg = joint(...mount), hub = joint(x-mount[0], y+r-mount[1], 0, leg);
    legs.push({ s, leg, hub, r });
    rod(silver, mount, [x,y+r,z], .047, leg);
    const offset = s ? -.14 : .16;
    rod(main, [mount[0],mount[1],z+offset], [x,y+1.48*r,z], .056, leg);
    rod(silver, [x-.128,y+r,z], [x+.128,y+r,z], .039, leg);
    // Rolled tyre shoulders, recessed hubs and spokes.
    shell([[-.37,.79],[-.28,.97],[0,1],[.28,.97],[.37,.79]].map(([u,v]) =>
      ring(16, (a,b) => [x+u*r, y+r+a*v*r, z+b*v*r])), black, hub, tyres);
    rod(silver, [x-.38*r,y+r,z], [x+.38*r,y+r,z], r*.55, hub, 16);
    for (const side of [-1,1]) {
      const dx = x+side*.39*r;
      rod(navy, [dx,y+.6*r,z], [dx,y+1.4*r,z], r*.07, hub, 5);
    }
    if (fixed) {
      hull(main, [[z-.45,.02,y+r,.04], [z-.16,.12,y+r,.16], [z+.08,.13,y+1.22*r,.152], [z+.25,.05,y+1.19*r,.055]], x, 12);
    }
  }
  function mesh(data, material, skinned = false) {
    const g = new THREE.BufferGeometry();
    g.setIndex(data.indices);
    g.setAttribute('position', new THREE.Float32BufferAttribute(data.points, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(data.colours, 3));
    g.computeVertexNormals();
    const part = skinned ? new THREE.SkinnedMesh(g, material) : new THREE.Mesh(g, material);
    if (skinned) {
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
    const z = 2.4, r = .96;
    hull(red, [[z-.1,r*.2,.04,r*.2], [z+.03,r*.207,.04,r*.207],
      [z+r*.19,r*.15,.04,r*.15], [z+r*.29,r*.07,.04,r*.07], [z+r*.31,.013,.04,.013]]);
    for (const a of [0, Math.PI]) {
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
  mesh(skin, paint, true);
  mesh(tyres, rubber, true);
  const pane = mesh(windows, clear);
  plane.add(cabin);
  // Dark glass hides the inside, which costs less to draw.
  function simple(on) {
    cabin.visible = !on;
    pane.material = on ? dark : clear;
    pane.castShadow = on;
  }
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
    for (const { leg, hub, s, r } of legs) {
      if (s) leg.rotation.z = -s * (1-gear) * 1.67;
      else {
        leg.rotation.y = controls.steer;
        if (jet) leg.rotation.x = (1-gear)*1.92;
      }
      if (!fixed) leg.scale.setScalar(THREE.MathUtils.smoothstep(gear, 0, .23));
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
  return { plane, cabin, seat: spec.seat, simple, animate };
}
