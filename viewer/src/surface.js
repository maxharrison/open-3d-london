import * as THREE from 'three';
import { detail } from './detail.js';
import { modelMaterial } from './models.js';
import { lay, place } from './rails.js';
import { read } from './read.js';
import { BODY, BOGIE, CARS, GAP, bodyShape } from './surface-shape.js';
import { courseOf, trainAt } from './timetable.js';

// Trains in the open, as a trial with one line. tiles/surface.js has a row for each track, like lines.js, with the seconds between
// two trains at the end. A train is a row of bodies, which the page puts on the track one by one.
const FINE = 220, FAR = 6000, MOST = 120;
// A car has its wheels at its joint and BOGIE metres to both sides.
const CAR = 2 * BODY + GAP, HALF = CARS * CAR / 2;

export function setupSurface({ scene, prepare, west, north, redraw, clock }) {
  const material = modelMaterial(), matrix = new THREE.Matrix4(), turned = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), ball = new THREE.Sphere(new THREE.Vector3(), BODY);
  const euler = new THREE.Euler(0, 0, 0, 'YXZ'), spot = new THREE.Vector3();
  const meshes = [false, true].map(plain => {
    const mesh = new THREE.InstancedMesh(bodyShape(plain), material, MOST);
    Object.assign(mesh, { frustumCulled: false, castShadow: !plain, receiveShadow: true, count: 1 });
    mesh.raycast = () => {};
    return mesh;
  });
  let rows = [], soon;
  Promise.all([read('tiles/surface.js', 'surface'), ...meshes.map(prepare)]).then(([list]) => {
    rows = list.map(([, , flat, , stops, every]) => {
      const points = [], along = [0];
      for (let k = 0; k < flat.length; k += 3) {
        points.push(new THREE.Vector3(flat[k] - west, flat[k + 1], flat[k + 2] - north));
        if (k) along.push(along.at(-1) + points.at(-1).distanceTo(points.at(-2)));
      }
      const length = along.at(-1), calls = stops.map(([name, at]) => ({ name, at }));
      return { points, along, length, every, course: courseOf(calls, length, HALF) };
    });
    for (const mesh of meshes) mesh.count = 0;
    scene.add(...meshes);
    redraw();
  }).catch(console.error);

  return {
    // Put the trains in view where they are by now. They go on while all else rests, so ask for the next picture.
    update(eye, frustum) {
      const time = clock(), counts = [0, 0];
      let wait = Infinity;
      for (const row of rows) for (let number = Math.ceil((time - row.course.total) / row.every); number * row.every <= time; number++) {
        const at = trainAt(row.course, time - number * row.every);
        if (!at || place(row, at.s, spot).distanceTo(eye) > Math.min(FAR, 3 * detail.far) + HALF) continue;
        for (let i = 0; i < 2 * CARS; i++) {
          // The joint of the car, and the wheels at the end of this body.
          const ahead = i % 2 ? -1 : 1, joint = at.s + ((CARS - 1) / 2 - (i >> 1)) * CAR, { middle, yaw, tilt } = lay(row, joint + ahead * BOGIE / 2, BOGIE / 2);
          ball.center.copy(middle).y += 2;
          const away = middle.distanceTo(eye);
          if (!frustum.intersectsSphere(ball)) continue;
          const plain = Number(away > FINE), n = counts[plain];
          if (n === MOST) continue;
          counts[plain]++;
          turned.setFromEuler(euler.set(-ahead * tilt, yaw + (ahead < 0 ? Math.PI : 0), 0));
          place(row, joint, spot);
          meshes[plain].setMatrixAt(n, matrix.compose(spot, turned, one));
          // From farther away it takes a train longer to cross a pixel. One that stands needs no new picture.
          wait = Math.min(wait, at.speed ? away / 20 : 250);
        }
      }
      meshes.forEach((mesh, i) => {
        mesh.count = counts[i];
        mesh.visible = counts[i] > 0;
        mesh.instanceMatrix.needsUpdate = true;
      });
      if (wait < 20) redraw();
      else if (wait < Infinity) soon ??= setTimeout(() => {
        soon = undefined;
        redraw();
      }, wait);
    },
    // For the tests.
    get rows() { return rows; }
  };
}
