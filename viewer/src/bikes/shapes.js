import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { linear } from '../materials.js';

// What the two bikes are made of. Metres, forward is +z and left is +x. The origin is on the ground, halfway between the axles.
// The parts that move are groups with these names, each with its origin on its own axis:
//   steer       turn it about its own y axis, with rotation.y. It holds the fork, the bar and frontWheel.
//   frontWheel  rolls forward with a growing rotation.x, like rearWheel and crank
//   crank       holds pedalLeft and pedalRight. Turn them back by the same angle to keep them level.
//   stand       the kickstand, folded up. rotation.x = userData.standDown puts it on the ground. Not every bike has one.
// userData also has where the rider touches the bike: saddle in the space of the bike, gripLeft and gripRight in that of
// steer, and the top of each pedal at the origin of its group.

export const DEGREE = Math.PI / 180;
const finishes = {
  paint: new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: .4, clearcoat: .3, clearcoatRoughness: .15 }),
  metal: new THREE.MeshStandardMaterial({ vertexColors: true, metalness: .8, roughness: .3 }),
  matt: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }),
  lamp: new THREE.MeshBasicMaterial({ vertexColors: true })
};
export const BLACK = 0x060708, GREY = 0x1c1f22, SILVER = 0xb4b9bd, WHITE = 0xc4c8c6, RED = 0xc72018, LIGHT = 0xf2f6ff;
export const both = make => [1, -1].forEach(make);

// Rings of points joined to a skin, with flat ends.
export function skin(rings, closed = false) {
  const sides = rings[0].length, index = [], join = closed ? rings.length : rings.length - 1;
  for (let k = 0; k < join; k++) for (let i = 0; i < sides; i++) {
    const a = k * sides + i, b = k * sides + (i + 1) % sides, n = (k + 1) % rings.length * sides - k * sides;
    index.push(a, b, b + n, a, b + n, a + n);
  }
  const geometry = new THREE.BufferGeometry().setFromPoints(rings.flat());
  geometry.setIndex(index);
  geometry.computeVertexNormals();
  if (closed) return geometry;
  const ends = [];
  for (let i = 1; i < sides - 1; i++) {
    const [first, last] = [rings[0], rings.at(-1)];
    ends.push(first[0], first[i + 1], first[i], last[0], last[i], last[i + 1]);
  }
  const caps = new THREE.BufferGeometry().setFromPoints(ends);
  caps.computeVertexNormals();
  return mergeGeometries([geometry.toNonIndexed(), caps]);
}
const point = ([x, y, z]) => new THREE.Vector3(x, y, z);

// The place on a rounded outline. square goes from 2, an oval, towards a box.
const round = (v, square) => Math.sign(v) * Math.abs(v) ** (2 / square);

// A tube along a curve. size is a radius or [half width, half height], or one of these for each point.
export function tube(points, size, sides = 8, steps = points.length > 2 ? 4 * (points.length - 1) : 1, square = 2) {
  const curve = points.length > 2 ? new THREE.CatmullRomCurve3(points.map(point), false, 'centripetal') : new THREE.LineCurve3(...points.map(point));
  const sizes = (Array.isArray(size) && size.length === points.length && points.length > 2 ? size : points.map(() => size)).map(s => [s].flat());
  return skin(Array.from({ length: steps + 1 }, (_, k) => {
    const t = k / steps, at = curve.getPoint(t), along = curve.getTangent(t);
    const side = new THREE.Vector3(1, 0, 0);
    if (Math.abs(along.x) > .8) side.set(0, 0, 1);
    side.addScaledVector(along, -side.dot(along)).normalize();
    const up = along.clone().cross(side), i = Math.min(points.length - 2, Math.floor(t * (points.length - 1))), f = t * (points.length - 1) - i;
    const [w, h] = [0, 1].map(n => THREE.MathUtils.lerp(sizes[i][n] ?? sizes[i][0], sizes[i + 1][n] ?? sizes[i + 1][0], f));
    return Array.from({ length: sides }, (_, j) => {
      const a = (j + .5) * 2 * Math.PI / sides;
      return at.clone().addScaledVector(side, w * round(Math.cos(a), square)).addScaledVector(up, h * round(Math.sin(a), square));
    });
  }));
}

// A soft block from rings [z, y, half width, half height].
export function loft(rings, square = 3, sides = 12) {
  return skin(rings.map(([z, y, w, h]) => Array.from({ length: sides }, (_, j) => {
    const a = (j + .5) * 2 * Math.PI / sides;
    return new THREE.Vector3(w * round(Math.cos(a), square), y + h * round(Math.sin(a), square), z);
  })));
}

// A flat body from its outline of [z, y], seen from the side, with soft edges.
export function slab(points, half, edge, steps = 28) {
  const outline = new THREE.CatmullRomCurve3(points.map(([z, y]) => new THREE.Vector3(0, y, z)), true, 'centripetal').getSpacedPoints(steps).slice(1).map(p => [p.z, p.y]);
  const middle = [0, 1].map(k => outline.reduce((sum, p) => sum + p[k], 0) / outline.length);
  return skin([[-half, 1], [edge - half, 0], [half - edge, 0], [half, 1]].map(([x, inset]) => outline.map(p => {
    const away = [p[0] - middle[0], p[1] - middle[1]], k = 1 - inset * edge / Math.hypot(...away);
    return new THREE.Vector3(x, middle[1] + away[1] * k, middle[0] + away[0] * k);
  })));
}

// An open tub from rings [y, half width, back, front], from the floor up. The front edge stands a little higher.
export function tub(rings, wall, sides = 20) {
  const loop = ([y, w, back, front], inside) => Array.from({ length: sides }, (_, j) => {
    const a = -(j + .5) * 2 * Math.PI / sides, c = round(Math.cos(a), 3.4), s = round(Math.sin(a), 3.4);
    return new THREE.Vector3((w - inside) * c, y + .1 * (y - rings[0][0]) * s, (back + front) / 2 + ((front - back) / 2 - inside) * s);
  });
  return skin([...rings.map(ring => loop(ring, 0)), ...rings.slice().reverse().map(ring => loop(ring, wall))]);
}

// Something round about an axle: a profile of [x, radius], closed into a ring unless solid.
export function turned(profile, at, sides, solid = true) {
  const rings = Array.from({ length: sides }, (_, k) => {
    const a = -k * 2 * Math.PI / sides;
    return profile.map(([x, r]) => new THREE.Vector3(at[0] + x, at[1] + r * Math.cos(a), at[2] + r * Math.sin(a)));
  });
  if (!solid) return skin(rings, true);
  // Turn the profile the other way, so that its ends close the shape.
  return skin(profile.map((_, i) => rings.map(ring => ring[i])));
}

// A mudguard over a wheel, from one angle to another. Angles go from forward over the top, in degrees.
export function guard([, y, z], radius, width, from, to, steps) {
  const section = [[-1, -.02], [-.75, .004], [0, .014], [.75, .004], [1, -.02], [.7, -.002], [0, .008], [-.7, -.002]];
  return skin(Array.from({ length: steps + 1 }, (_, k) => {
    const a = (from + (to - from) * k / steps) * DEGREE;
    return section.map(([x, r]) => new THREE.Vector3(x * width, y + (radius + r) * Math.sin(a), z + (radius + r) * Math.cos(a)));
  }));
}
export const box = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z);

// A group that moves as one. Its shapes are given in the space of the whole bike.
export function piece(name, origin = [0, 0, 0], tilt = 0) {
  const group = new THREE.Group(), parts = {};
  group.name = name;
  const home = new THREE.Matrix4().makeRotationX(tilt).setPosition(...origin), back = home.clone().invert();
  return {
    group, home,
    add(finish, colour, ...shapes) {
      const tint = linear(colour);
      for (const shape of shapes) {
        const flat = shape.index ? shape.toNonIndexed() : shape, count = flat.attributes.position.count;
        flat.deleteAttribute('uv');
        flat.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: count }, () => tint.toArray()).flat(), 3));
        (parts[finish] ??= []).push(flat.applyMatrix4(back));
      }
    },
    local: at => point(at).applyMatrix4(back),
    // Put it into another piece, or into the bike itself.
    into(parent) {
      for (const [finish, shapes] of Object.entries(parts)) {
        const mesh = new THREE.Mesh(mergeGeometries(shapes), finishes[finish]);
        mesh.castShadow = finish !== 'lamp';
        mesh.receiveShadow = true;
        group.add(mesh);
      }
      const place = parent.home ? parent.home.clone().invert().multiply(home) : home;
      place.decompose(group.position, group.quaternion, group.scale);
      (parent.group ?? parent).add(group);
      return group;
    }
  };
}

export function wheel(name, at, { radius, tyre, spokes, hub, flange, colour = SILVER, rims = GREY, wires = SILVER }) {
  const part = piece(name, at), round = 36, rim = radius - 2 * tyre;
  part.add('matt', BLACK, turned(Array.from({ length: 8 }, (_, j) => {
    const a = j * Math.PI / 4;
    return [tyre * Math.cos(a), radius - tyre + tyre * Math.sin(a)];
  }), at, round, false));
  part.add('metal', rims, turned([[-.6 * tyre, rim + .006], [.6 * tyre, rim + .006], [.5 * tyre, rim - .014], [-.5 * tyre, rim - .014]], at, round, false));
  part.add('metal', colour, turned([[-hub, .012], [-hub * .8, flange], [hub * .8, flange], [hub, .012]], at, 14));
  for (let k = 0; k < spokes; k++) {
    // Neighbours lean to opposite sides of the hub, forward and back in turn.
    const a = k * 2 * Math.PI / spokes, b = a + (k % 4 < 2 ? 1 : -1) * .5, x = (k % 2 ? 1 : -1) * hub * .75;
    part.add('metal', wires, tube([[x, at[1] + flange * Math.cos(b), at[2] + flange * Math.sin(b)],
      [0, at[1] + rim * Math.cos(a), at[2] + rim * Math.sin(a)]], .0012, 3));
  }
  return part;
}

export function pedals(crank, axle, length, wide, colour) {
  const [, y, z] = axle;
  both(side => {
    // The left pedal starts at the bottom and the right one at the top.
    const end = y - side * length, x = side * (wide + .055), name = side > 0 ? 'pedalLeft' : 'pedalRight';
    crank.add('metal', colour, tube([[side * wide * .8, y, z], [side * wide, end, z]], [.008, .014], 6));
    const pedal = piece(name, [x, end + .01, z]);
    pedal.add('matt', BLACK, box(.085, .02, .022, x, end, z - .036), box(.085, .02, .022, x, end, z + .036),
      box(.014, .018, .06, x - .036, end, z), box(.014, .018, .06, x + .036, end, z), box(.03, .016, .06, x, end, z));
    pedal.into(crank);
  });
}

export function finish(bike, steer, facts) {
  const { saddle, grip, front, rear, wheel, ...rest } = facts;
  bike.userData = { ...rest, saddle: point(saddle), wheelRadius: wheel.radius, wheelbase: front[2] - rear[2],
    gripLeft: steer.local(grip), gripRight: steer.local([-grip[0], grip[1], grip[2]]) };
  return bike;
}
