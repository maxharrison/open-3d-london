import * as THREE from 'three';
import { lamplight, tubes } from './materials.js';
import { linear } from './materials.js';

const THIGH = .43, SHIN = .42, ANKLE = .08, TOE = .15, HIP = .1, ARM = .31, HAND = .36, BALL = .13;
const { lerp, clamp, smoothstep } = THREE.MathUtils;

// A jointed figure 1.8 m tall that walks and runs. Each foot stays put on the ground while it
// carries weight, and the legs bend to reach it.
export function createPerson() {
  const person = new THREE.Group();
  const bones = [], positions = [], colours = [], indices = [], joints = [], weights = [];
  const coat = linear(0x081a29), trim = linear(0x06101b), trousers = linear(0x10141c), shoe = linear(0x08090b),
    sole = linear(0x847868), skin = linear(0x88422a), hair = linear(0x0c0604), bag = linear(0x681906), leather = linear(0x28130b);

  function joint(parent, x, y) {
    const bone = new THREE.Bone();
    bone.position.set(x, y, 0);
    parent.add(bone);
    bones.push(bone);
    return bone;
  }

  // Join oval sections from top to bottom. Dimensions are in cm from the joint in the rest pose.
  // Blend across a bend so the cloth on either side shares the same ring of vertices.
  function shape(bone, colour, rows, bend = bone, sides = 16) {
    const centre = bone.getWorldPosition(new THREE.Vector3());
    const start = positions.length / 3, first = bones.indexOf(bone), second = bones.indexOf(bend);
    for (const [y, width, depth, z = 0, x = 0, weight = 0, shade = 1, slope = 0] of rows) {
      const base = positions.length / 3;
      for (let i = 0; i < sides; i++) {
        const angle = i * 2 * Math.PI / sides, u = Math.sin(angle), v = Math.cos(angle);
        positions.push(centre.x + (x + width * u) / 100, centre.y + (y + slope * v) / 100, centre.z + (z + depth * v) / 100);
        colours.push(colour.r * shade, colour.g * shade, colour.b * shade);
        joints.push(first, second, 0, 0);
        weights.push(1 - weight, weight, 0, 0);
        if (base === start) continue;
        const a = base + i, b = base + (i + 1) % sides;
        indices.push(a - sides, a, b, a - sides, b, b - sides);
      }
    }
    const end = positions.length / 3 - sides;
    for (let i = 1; i < sides - 1; i++) indices.push(start, start + i, start + i + 1, end, end + i + 1, end + i);
  }

  const pelvis = joint(person, 0, .91), spine = joint(pelvis, 0, .06), head = joint(spine, 0, .56);
  // Padded jacket, ribbed hem and a turned-up collar.
  shape(pelvis, trousers, [[7, 16, 10], [0, 18, 12, -1], [-6, 16, 10, -1], [-9, 10, 6]]);
  shape(spine, coat, [
    [55, 9, 9], [52, 17, 11], [49, 22, 12], [44, 23, 13], [35, 21, 14, 1],
    [24, 18.5, 12.5, 1], [13, 18, 12, 0, 0, .25], [10, 19, 13, 0, 0, .4, .95, 1],
    [8, 18, 12, 0, 0, .5, .65, 1], [6, 19, 13, 0, 0, .6], [-3, 21, 15, 0, 0, 1],
    [-5, 20.5, 14.5, 0, 0, 1, .55], [-8, 20.5, 14.5, 0, 0, 1, .7, 1.5]
  ], pelvis, 24);
  shape(spine, trim, [[58, 11, 11], [57, 12, 12], [51, 14, 13], [48, 13, 12]]);
  shape(spine, bag, [[61, 8, 9, 1], [60, 10, 10, 1], [58, 10, 11, 1, 0, 0, .65, -1], [55, 10, 11, 1]]);
  shape(spine, trim, [[53, 1, 1, 12], [35, 1, 1, 15], [23, 1, 1, 13.5], [12, 1, 1, 12, 0, .3], [-6, 1, 1, 14.5, 0, 1]], pelvis, 8);

  // Canvas rucksack with a flap, front pocket and leather straps.
  shape(spine, bag, [[49, 8, 4, -15], [46, 13, 7, -17], [40, 15, 8, -18],
    [15, 15, 8, -18], [10, 14, 7, -18], [8, 11, 5, -17, 0, 0, .55]]);
  shape(spine, bag, [[49, 9, 5, -16], [46, 14, 8, -17], [41, 15.5, 9, -18], [35, 15.5, 9, -18], [34, 15, 9, -18, 0, 0, .45]]);
  shape(spine, bag, [[27, 9, 3, -24], [26, 11, 4, -24], [25, 11, 4, -24, 0, 0, .4],
    [23, 11, 4, -24], [15, 11, 4, -24], [13, 9, 3, -24, 0, 0, .65]]);
  shape(spine, leather, [[13, 15, 8, -18], [10, 14.5, 7.5, -18], [8, 12, 6, -17]]);

  // The chin projects beyond the neck. Slope the hairline down to the nape.
  shape(head, skin, [[12, 5, 6], [-4, 6, 6]]);
  shape(head, skin, [[24, 5, 6, 2], [21, 8, 9, 2], [16, 8, 9, 2], [13, 7.8, 9, 2],
    [10, 7.6, 8.6, 2.5], [6, 6.5, 7, 3.5], [3.5, 4, 4, 6], [3, 2, 2, 7, 0, 0, .7]], head, 24);
  shape(head, skin, [[15, .7, .8, 10], [10.5, 1.35, 1.6, 11], [9.8, 1.2, 1, 10.5, 0, 0, .6]], head, 10);
  shape(head, leather, [[7.4, 2.4, .5, 10.3], [7, 2, .5, 10.3]], head, 10);
  shape(head, hair, [[27, 3, 4, 2, -2], [26, 6, 8, 2, -1], [23, 8.7, 10, 1.5],
    [19, 9, 10.5, 1, 0, 0, 1.4, 3], [14, 8.5, 10.3, 1, 0, 0, .85, 6], [12, 8.1, 9.4, 1, 0, 0, .6, 7]], head, 24);

  for (const side of [-1, 1]) {
    shape(head, skin, [[15, 1, 1, 1, side * 8], [13, 1.3, 1.8, 1, side * 8], [10, .7, 1, 1, side * 8]], head, 10);
    shape(head, hair, [[14, 1.2, .6, 10.1, side * 3.2], [13.2, 1, .6, 10.1, side * 3.2]], head, 10);
    shape(head, hair, [[15.8, 2.2, .7, 10, side * 3.4], [15.1, 2.1, .7, 10, side * 3.4]], head, 10);
    shape(spine, leather, [[54, 1.8, 4, 0, side * 13], [52, 2.4, 8, 0, side * 13], [49, 2.6, 10.5, 0, side * 13],
      [44, 2.5, 1.5, 11, side * 12], [36, 2.5, 1.5, 12.5, side * 12], [25, 2, 1, 10, side * 13], [14, 2, 2, 1, side * 17]]);
    shape(spine, leather, [[51, 2, 2, -8, side * 13], [46, 2.5, 3, -14, side * 11]], spine, 10);
    shape(spine, leather, [[48, 1.6, 1, -20, side * 8], [46, 1.6, 1, -24, side * 8], [41, 1.6, 1, -25.5, side * 8],
      [34, 1.6, 1, -25.5, side * 8], [29, 1.4, 1, -25, side * 8]], spine, 8);
    shape(spine, sole, [[34, 2, 1, -26, side * 8], [32, 2, 1, -26, side * 8]], spine, 8);
  }

  const arms = [-1, 1].map(side => {
    const shoulder = joint(spine, .211 * side, .45), elbow = joint(shoulder, 0, -.31);
    shape(shoulder, coat, [
      [6, 2, 3], [4, 5.5, 7], [0, 7, 8.5], [-7, 7, 8], [-20, 6, 6.5], [-25, 6.4, 7, 0, 0, .1, 1, -1],
      [-28, 5.9, 6.4, 0, 0, .25, .65, -1], [-31, 6.3, 7, 0, 0, .5], [-34, 6, 6.6, 0, 0, .8, .8, 1],
      [-37, 6.1, 6.5, 0, 0, 1], [-51, 5.3, 5.5, 0, 0, 1], [-54, 5.5, 5.5, 0, 0, 1, .85, -1],
      [-56, 4.5, 4.5, 0, 0, 1, .45], [-59, 4.3, 4.3, 0, 0, 1, .6]
    ], elbow);
    shape(elbow, shoe, [[-26, 3, 3], [-31, 3, 4.5], [-36, 3.4, 4.6], [-40, 2.6, 3.7, 0, -side], [-41, 1, 2, 0, -side]]);
    shape(elbow, shoe, [[-30, 1, 2, 2], [-34, 2, 2, 4, -side], [-37, 1, 1, 4, -2 * side]], elbow, 10);
    return { shoulder, elbow, side };
  });
  const legs = [-1, 1].map((side, i) => {
    const hip = joint(pelvis, HIP * side, 0);
    hip.rotation.order = 'YXZ';
    const knee = joint(hip, 0, -THIGH), foot = joint(knee, 0, -SHIN);
    shape(hip, trousers, [
      [3, 6.5, 8], [-5, 8.5, 9.5], [-16, 9, 10], [-31, 7, 8], [-37, 7, 8, 0, 0, .1, .9, 1],
      [-40, 6.6, 7.5, 0, 0, .25, .65, 1], [-43, 7, 8, 0, 0, .5], [-47, 6.6, 7, 0, 0, .85, .8, -1],
      [-51, 6.8, 7.5, -1, 0, 1], [-58, 6.8, 7.5, -1.2, 0, 1], [-73, 5.4, 6, 0, 0, 1],
      [-77, 6, 6.5, 0, 0, 1, 1, 1.3], [-79, 5.5, 6, 0, 0, 1, .6, 1], [-82, 6, 6.5, 0, 0, 1], [-85, 5.8, 6, 0, 0, 1, .7]
    ], knee);
    // Curve the sole up ahead of the point the foot rolls over.
    shape(foot, shoe, [[5, 5, 6], [0, 5.7, 8, .5], [-2, 6, 11.5, 3.5], [-3.5, 6.2, 12.6, 4.4], [-6, 6.2, 12.5, 4, 0, 0, 1, 1.5]]);
    shape(foot, sole, [[-5.6, 6.3, 12.8, 4, 0, 0, 1, 1.2], [-7, 6.4, 12.3, 3.7, 0, 0, 1, .9],
      [-8, 6.2, 11.5, 3.5, 0, 0, .6], [-8, 5, 10, 3.5, 0, 0, .4]]);
    return { hip, knee, foot, side, offset: i / 2 };
  });

  const geometry = new THREE.BufferGeometry();
  geometry.setIndex(indices);
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
  geometry.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(joints, 4));
  geometry.setAttribute('skinWeight', new THREE.Float32BufferAttribute(weights, 4));
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }), deep = { value: 0 };
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, tubes, { deep });
    shader.fragmentShader = 'uniform float deep, tube;\n' + shader.fragmentShader.replace('#include <aomap_fragment>', lamplight);
  };
  const mesh = new THREE.SkinnedMesh(geometry, material);
  mesh.bind(new THREE.Skeleton(bones));
  mesh.castShadow = mesh.receiveShadow = true;
  person.add(mesh);

  let phase = 0, air = 0, busy = 0;
  // Where an ankle goes, ahead of the hip and above the ground, and how far the heel is raised.
  function step(t, stance, contact, speed) {
    const front = contact * .4, run = smoothstep(speed, 2, 5);
    if (t < stance) {
      // The sole moves back with the ground. Late on, the heel lifts and the foot rolls over the toe.
      const k = t / stance, tilt = smoothstep(k, .55, 1) * lerp(.75, 1.05, run);
      const toe = front + TOE - contact * k;
      return [toe - TOE * Math.cos(tilt) + ANKLE * Math.sin(tilt), TOE * Math.sin(tilt) + ANKLE * Math.cos(tilt), tilt];
    }
    // Swing forward from where the toe left the ground.
    const [x, y, tilt] = step(stance * .9999, stance, contact, speed);
    const k = (t - stance) / (1 - stance), ease = k * k * (3 - 2 * k);
    const rise = Math.sin(Math.PI * Math.min(1, k * 1.15) ** .8);
    return [lerp(x, front, ease), lerp(y, ANKLE, ease) + rise * lerp(.05, .32, run) * (1 - .4 * k), lerp(tilt, 0, ease) - .5 * k * k * (1 - k) + rise * .55 * run];
  }
  // Pose the figure for a frame. moved is the distance covered since the last one, and groundAt
  // gives the height of the ground, relative to the feet, at a point ahead of and beside the hips.
  function animate(dt, speed, moved, flying, groundAt) {
    const stride = speed < 1.7 ? .8 + .35 * speed : 1.395 + .606 * (speed - 1.7);
    const stance = speed < 1.7 ? .6 : lerp(.6, .25, clamp((speed - 1.7) / 4.3, 0, 1));
    const run = smoothstep(speed, 2, 5);
    phase = (phase + moved / stride) % 1;
    busy += (clamp(speed / .5, 0, 1) - busy) * (1 - Math.exp(-12 * dt));
    air += (Number(flying) - air) * (1 - Math.exp(-10 * dt));
    const bounce = Math.cos(4 * Math.PI * (phase - stance / 2));
    const grounds = legs.map(leg => flying ? 0 : clamp(groundAt(0, HIP * leg.side), -.3, .3));
    const height = lerp(.922, lerp(.858, .841, run), busy) + busy * bounce * lerp(.012, -.045, run) + Math.min(0, ...grounds) * .8;
    pelvis.position.y = height;
    // The arm reaches back as the foot on the same side lands.
    const swing = Math.sin(2 * Math.PI * (stance / 2 - phase)) * busy;
    pelvis.rotation.y = .11 * swing;
    spine.rotation.set(busy * lerp(.04, .2, run) + air * .12, -2 * pelvis.rotation.y, .025 * (1 - busy));
    head.rotation.set(-spine.rotation.x * .7, pelvis.rotation.y, -spine.rotation.z);
    for (const leg of legs) {
      const t = (phase + leg.offset) % 1;
      let [ahead, up, tilt] = step(t, stance, stride * stance, speed);
      ahead = lerp(lerp(.02, ahead, busy), leg.side * .16, air);
      up = lerp(lerp(ANKLE, up, busy), .26 + .06 * leg.side, air);
      tilt = lerp(tilt * busy, .5, air);
      if (!flying) up += clamp(groundAt(ahead, HIP * leg.side), -.3, .3);
      // The hips twist, which carries this leg's joint forward or back.
      ahead += HIP * leg.side * Math.sin(pelvis.rotation.y);
      const drop = height - up, reach = Math.min(Math.hypot(ahead, drop), THIGH + SHIN - .001);
      const thigh = Math.atan2(ahead, drop) + Math.acos(clamp((THIGH ** 2 + reach ** 2 - SHIN ** 2) / (2 * THIGH * reach), -1, 1));
      const bend = Math.PI - Math.acos(clamp((THIGH ** 2 + SHIN ** 2 - reach ** 2) / (2 * THIGH * SHIN), -1, 1));
      leg.hip.rotation.set(-thigh, -pelvis.rotation.y, 0);
      leg.knee.rotation.x = bend;
      leg.foot.rotation.x = tilt + thigh - bend;
    }
    for (const arm of arms) {
      const back = -arm.side * swing;
      arm.shoulder.rotation.set(back * lerp(.38, .85, run) + .12 + run * .19 - air * .5, 0, arm.side * (.105 + air * .7));
      arm.elbow.rotation.x = -lerp(.28 + arm.side * .06, 1.35, run * busy) - Math.max(0, -back) * .25 - air * .4;
    }
  }

  const X = new THREE.Vector3(1, 0, 0), aim = new THREE.Vector3(), hinge = new THREE.Vector3(), front = new THREE.Vector3();
  const basis = new THREE.Matrix4(), trunk = new THREE.Matrix4(), back = new THREE.Matrix4(), turned = new THREE.Quaternion(), wanted = new THREE.Quaternion();
  // Bend two bones so that the end of the second one reaches a target. The joint between them points along toward, and fold
  // is 1 for a knee and -1 for an elbow. frame is the place of the bone that they hang from.
  function reach(upper, lower, frame, target, a, b, toward, fold) {
    aim.copy(target).applyMatrix4(back.copy(frame).invert()).sub(upper.position);
    const far = clamp(aim.length(), .1, a + b - .001);
    aim.normalize().negate();
    front.copy(toward).multiplyScalar(fold);
    hinge.crossVectors(aim, front).normalize();
    upper.quaternion.setFromRotationMatrix(basis.makeBasis(hinge, aim, front.crossVectors(hinge, aim)))
      .multiply(turned.setFromAxisAngle(X, -fold * Math.acos(clamp((a * a + far * far - b * b) / (2 * a * far), -1, 1))));
    lower.rotation.x = fold * (Math.PI - Math.acos(clamp((a * a + b * b - far * far) / (2 * a * b), -1, 1)));
  }
  // Sit on a bike. All places are in the space of the person, first the right side and then the left one: the hips, the
  // palms, and for each foot the ball and how far the heel is raised. bar is how far the bar turns.
  const knee = new THREE.Vector3(), elbow = new THREE.Vector3(), ankle = new THREE.Vector3(), shoulder = new THREE.Vector3();
  function ride(hips, palms, feet, bar) {
    pelvis.position.copy(hips);
    const pose = lean => {
      pelvis.rotation.set(lean * .4, 0, 0);
      spine.rotation.set(lean * .6, bar * .3, 0);
      pelvis.updateMatrix();
      spine.updateMatrix();
      trunk.multiplyMatrices(pelvis.matrix, spine.matrix);
      return Math.max(...arms.map((arm, i) => shoulder.copy(arm.shoulder.position).applyMatrix4(trunk).distanceTo(palms[i])));
    };
    // Lean forward until both hands reach the bar with bent elbows.
    let low = .06, high = .9;
    for (let i = 0; i < 12; i++) {
      const lean = (low + high) / 2;
      if (pose(lean) > .575) low = lean;
      else high = lean;
    }
    pose(high);
    head.rotation.set(-high * .85, bar * .25, 0);
    arms.forEach((arm, i) => reach(arm.shoulder, arm.elbow, trunk, palms[i], ARM, HAND, elbow.set(arm.side * .55, -1, -.35), -1));
    legs.forEach((leg, i) => {
      const { ball, tilt } = feet[i];
      ankle.copy(ball);
      ankle.y += ANKLE * Math.cos(tilt) + BALL * Math.sin(tilt);
      ankle.z += ANKLE * Math.sin(tilt) - BALL * Math.cos(tilt);
      reach(leg.hip, leg.knee, pelvis.matrix, ankle, THIGH, SHIN, knee.set(leg.side * .12, 0, 1), 1);
      wanted.copy(pelvis.quaternion).multiply(leg.hip.quaternion).multiply(leg.knee.quaternion).invert();
      leg.foot.quaternion.copy(wanted.multiply(turned.setFromAxisAngle(X, tilt)));
    });
  }
  animate(1, 0, 0, false, () => 0);
  return { person, animate, ride, deep };
}
