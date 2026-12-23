import * as THREE from 'three';
import { linear } from './materials.js';

const { clamp, lerp, damp } = THREE.MathUtils;
const WHEELS = 1.15;

// A small propeller plane, 9 m from tip to tip.
function buildPlane() {
  const plane = new THREE.Group();
  const paint = colour => new THREE.MeshStandardMaterial({ color: linear(colour), roughness: .45, metalness: .05, flatShading: true, side: THREE.DoubleSide });
  const cream = paint(0xc9bfa6), red = paint(0xa01810), dark = paint(0x101316);
  const glass = new THREE.MeshStandardMaterial({ color: linear(0x0a1a26), roughness: .08, metalness: .3, flatShading: true });
  function part(geometry, material, x, y, z, parent = plane) {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    parent.add(mesh);
    return mesh;
  }
  // Join octagonal sections from tail to nose: position, half width, bottom and top.
  function hull(material, sections) {
    const points = sections.flatMap(([z, w, low, high]) => Array.from({ length: 8 }, (_, i) => {
      const a = (i + .5) * Math.PI / 4;
      return [Math.cos(a) * w * 1.08, (low + high) / 2 + Math.sin(a) * (high - low) * .54, z];
    }).flat());
    const faces = [];
    for (let s = 0; s + 1 < sections.length; s++) for (let i = 0; i < 8; i++) {
      const a = s * 8 + i, b = s * 8 + (i + 1) % 8;
      faces.push(a, b, b + 8, a, b + 8, a + 8);
    }
    for (const end of [0, sections.length - 1]) for (let i = 1; i < 7; i++) faces.push(end * 8, end * 8 + i, end * 8 + i + 1);
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute(points, 3));
    geometry.setIndex(faces);
    const flat = geometry.toNonIndexed();
    flat.computeVertexNormals();
    material.side = THREE.DoubleSide;
    return part(flat, material, 0, 0, 0);
  }
  hull(cream, [[-3.3, .1, .02, .3], [-1.8, .3, -.22, .38], [-.4, .5, -.5, .5], [1.1, .5, -.5, .45], [1.95, .42, -.42, .34]]);
  hull(red, [[1.95, .43, -.43, .35], [2.3, .36, -.34, .28], [2.42, .2, -.2, .16]]);
  hull(glass, [[-1.2, .16, .36, .5], [-.7, .36, .4, .88], [.2, .38, .4, .95], [.95, .3, .38, .5]]);
  // Wings taper and rise towards the tips.
  function wing(material, span, root, tip, z, y, sweep, rise, thick) {
    for (const side of [-1, 1]) {
      const geometry = new THREE.BoxGeometry(span, thick, 1, 1, 1, 1);
      const p = geometry.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const out = p.getX(i) / span + .5;
        p.setXYZ(i, side * out * span, p.getY(i) * lerp(1, .5, out) + out * rise, p.getZ(i) * lerp(root, tip, out) + out * sweep);
      }
      geometry.computeVertexNormals();
      part(geometry, material, 0, y, z);
    }
  }
  wing(red, 4.5, 1.5, .95, .35, -.32, -.15, .42, .17);
  wing(red, 1.45, .8, .5, -3, .22, -.14, .04, .08);
  const fin = part(new THREE.BoxGeometry(.08, 1.1, .85), red, 0, .72, -3.05);
  fin.geometry.attributes.position.array.forEach((y, i, p) => { if (i % 3 === 1 && y > 0) p[i+1] = p[i+1] * .55 - .22; });
  for (const [x, z] of [[-.95, .55], [.95, .55]]) {
    part(new THREE.CylinderGeometry(.045, .045, .55, 8), dark, x, -.6, z);
    part(new THREE.CylinderGeometry(.27, .27, .16, 16), dark, x, -.88, z).rotation.z = Math.PI / 2;
  }
  part(new THREE.CylinderGeometry(.12, .12, .08, 12), dark, 0, -.62, -3.05).rotation.z = Math.PI / 2;
  part(new THREE.CylinderGeometry(.03, .03, .7, 6), dark, 0, -.3, -3.05);
  const propeller = new THREE.Group();
  propeller.position.z = 2.5;
  plane.add(propeller);
  part(new THREE.ConeGeometry(.17, .36, 12), dark, 0, 0, .1, propeller).rotation.x = Math.PI / 2;
  for (const turn of [0, Math.PI / 2]) part(new THREE.BoxGeometry(1.9, .13, .03), dark, 0, 0, .02, propeller).rotation.z = turn;
  // A faint disc stands in for the blades at speed.
  const blur = part(new THREE.CircleGeometry(.95, 32), new THREE.MeshBasicMaterial({ color: linear(0x30363c), transparent: true, opacity: .22,
    side: THREE.DoubleSide, depthWrite: false }), 0, 0, .06, propeller);
  blur.castShadow = false;
  return { plane, propeller };
}

// Fly it. The model forgives: it levels itself, bounces off buildings and never spins.
export function setupPlane({ world, camera, width, height }) {
  const { plane, propeller } = buildPlane();
  plane.rotation.order = 'YXZ';
  const pos = plane.position, eye = new THREE.Vector3(), aim = new THREE.Vector3(), nose = new THREE.Vector3();
  let yaw, pitch, roll, speed, landed, above, view, tilt, shake, skimming;

  function begin(x, y, z, heading) {
    pos.set(x, y, z);
    yaw = view = heading;
    pitch = roll = shake = tilt = 0;
    speed = 45;
    landed = skimming = false;
    above = 100;
    place(1);
    camera.position.copy(eye);
  }
  function fly(dt, input) {
    // Point the nose and wings where the stick asks, and drift level when it asks for nothing.
    roll = damp(roll, input.turn * 1.05, 3.2, dt);
    let wanted = input.climb * (input.climb > 0 ? .65 : .8);
    // Too slow to stay up: the nose drops until there is speed again.
    if (speed < 24) wanted = Math.min(wanted, lerp(-.5, .1, clamp((speed - 17) / 7, 0, 1)));
    pitch = damp(pitch, wanted, 2, dt);
    // Turn back towards the city from beyond its edge.
    const out = Math.max(-pos.x, pos.x - width, -pos.z, pos.z - height);
    if (out > 250) {
      const home = Math.atan2(width / 2 - pos.x, height / 2 - pos.z) - yaw;
      roll = damp(roll, clamp(Math.atan2(Math.sin(home), Math.cos(home)) * 2, -.9, .9), 6, dt);
    }
    yaw += 1.6 * 9.8 * Math.tan(roll) / Math.max(speed, 20) * dt;
    const cruise = input.fast ? 90 : input.slow ? 26 : 50;
    speed += (cruise - speed) * (1 - Math.exp(-.5 * dt)) - 9.8 * Math.sin(pitch) * .7 * dt;
    speed = clamp(speed, 12, 120);
  }
  function taxi(dt, input) {
    roll = damp(roll, 0, 8, dt);
    pitch = damp(pitch, 0, 6, dt);
    yaw += input.turn * 1.1 * Math.min(1, speed / 6) * dt;
    speed += (input.fast || input.climb < 0 ? 11 : input.slow ? -16 : -3) * dt;
    speed = clamp(speed, 0, 60);
    // Pull up to leave the ground, or simply go fast enough.
    if (speed > 38 || (speed > 24 && input.climb > .3)) {
      landed = false;
      pitch = .16;
      pos.y += .3;
    }
  }
  function touch(floor, sink) {
    const steep = sink > 9 || Math.abs(roll) > .7;
    if (floor.wet) {
      // Skim over water, losing speed, and start again in the air if the plane stops there.
      skimming = true;
      pitch = Math.max(pitch, 0);
      return;
    }
    if (steep) {
      pitch = .22;
      roll *= .3;
      speed *= .75;
      shake = 1;
      pos.y += .2;
    } else {
      landed = true;
      shake = Math.min(.6, sink / 9);
    }
  }
  function step(dt, input) {
    world.prepare(pos, above < 80);
    skimming = false;
    (landed ? taxi : fly)(dt, input);
    nose.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch));
    const steps = Math.max(1, Math.ceil(speed * dt / .5));
    let hit = 0;
    for (let i = 0; i < steps; i++) {
      const from = pos.clone(), before = pos.y;
      pos.addScaledVector(nose, speed * dt / steps);
      const { x, z, hits, free } = world.pushOut(pos.x, pos.z, yaw, landed ? 2.6 : 4, 3, pos.y - .5, pos.y + .7);
      if (hits.length) {
        // Bounce away from the wall and lose speed.
        const { nx, nz } = hits[0], into = nose.x * nx + nose.z * nz;
        if (into < 0) {
          nose.x -= 1.5 * into * nx;
          nose.z -= 1.5 * into * nz;
          yaw = Math.atan2(nose.x, nose.z);
          hit = Math.max(hit, -into * speed / 40);
          speed *= 1 + .45 * into;
          roll *= .4;
        }
        if (free) {
          pos.x = x;
          pos.z = z;
        } else {
          pos.copy(from);
          yaw += 2.6;
          nose.set(Math.sin(yaw), 0, Math.cos(yaw));
        }
      }
      // Scrape along the underside of a bridge, with room for the camera's line of sight.
      const roof = world.ceiling(pos.x, pos.z, before);
      if (roof < pos.y + 1.8) {
        pos.y = roof - 1.8;
        pitch = Math.min(pitch, 0);
        nose.y = Math.min(nose.y, 0);
      }
      const floor = world.floor(pos.x, pos.z, before + .5 - (landed ? 0 : WHEELS));
      above = pos.y - WHEELS - (floor?.height ?? 5);
      if (landed) {
        if (!floor || above > .9) landed = false;
        else pos.y = floor.height + WHEELS;
      } else if (above < 0) {
        pos.y -= above;
        above = 0;
        touch(floor ?? { wet: true }, -nose.y * speed);
        nose.y = Math.max(0, nose.y);
      }
    }
    if (skimming) speed *= Math.exp(-1.1 * dt);
    pos.y = Math.min(pos.y, 1200);
    shake = Math.max(shake * Math.exp(-6 * dt), Math.min(1, hit));
    propeller.rotation.z += (6 + speed * .6) * dt * 3;
    place(dt, input);
    return { hit, drowned: skimming && speed < 13 };
  }
  // Put the plane and the camera behind it. The camera leans into turns a little.
  function place(dt, input) {
    plane.rotation.set(-pitch, yaw, -roll);
    view += Math.atan2(Math.sin(yaw - view), Math.cos(yaw - view)) * (1 - Math.exp(-3.5 * dt));
    tilt = damp(tilt, pitch, 3, dt);
    const angle = view + (input?.look ?? 0), rise = tilt * .6 - (input?.lift ?? 0), far = 12 + speed * .05;
    eye.set(pos.x - Math.sin(angle) * Math.cos(rise) * far, pos.y + 3.2 - Math.sin(rise) * far, pos.z - Math.cos(angle) * Math.cos(rise) * far);
    aim.copy(pos).y += 1;
    camera.position.lerp(eye, 1 - Math.exp(-12 * dt));
    if (shake > .01) camera.position.add(eye.randomDirection().multiplyScalar(shake * .35));
    camera.position.copy(world.sweep(aim, camera.position, .7));
    const ground = world.floor(camera.position.x, camera.position.z, pos.y + 1)?.height;
    if (ground !== undefined) camera.position.y = Math.max(camera.position.y, ground + .8);
    camera.up.set(0, 1, 0);
    camera.lookAt(aim.set(pos.x + Math.sin(angle) * 14, pos.y + 1.4 + Math.sin(rise) * 14, pos.z + Math.cos(angle) * 14));
    camera.rotateZ(roll * .3);
    camera.fov += (52 + Math.min(16, speed * .16) - camera.fov) * (1 - Math.exp(-3 * dt));
  }
  return { plane, begin, step, get pos() { return pos; }, get yaw() { return yaw; }, get above() { return above; },
    get speed() { return speed; }, get landed() { return landed; } };
}
