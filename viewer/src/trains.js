import * as THREE from 'three';
import { modelMaterial } from './models.js';
import { read } from './read.js';
import { CAR, CARS, DOORS, FLOOR, LEAF, PITCH, SIDE, carShape, leafShape, noseShape, tunnelShape } from './train-shape.js';

// Trains between underground stations. The track file has a row for each track, in the direction of travel. The page makes the
// tunnel, except in its gaps, where a station has its own.
const FAST = 16, PUSH = 1, HALF = ((CARS - 1) * PITCH + CAR) / 2, CHUNK = 60, STEP = 2;
// Seconds: until the first train comes, between two trains, with open doors, and for the doors to slide.
const FIRST = 3, NEXT = 20, OPEN = 15, SLIDE = 1.2;
// The seat lies across the aisle from the door, a little to its side.
const SEAT = { x: .92, y: FLOOR + 1.2, z: 1.7 };
const { clamp } = THREE.MathUtils;

export function setupTrains({ scene, prepare, west, north, redraw, lines }) {
  const material = modelMaterial(2), group = new THREE.Group(), matrix = new THREE.Matrix4(), spot = new THREE.Vector3(), turned = new THREE.Quaternion(),
    up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  let rows = [], asked = false, building = false, shapes, solids = [], still = true, rider;
  scene.add(group);

  function load() {
    asked = true;
    read('tiles/lines.js', 'lines').then(list => {
      rows = list.map(([, , flat, gaps, stops], i) => {
        const points = [], along = [0];
        for (let k = 0; k < flat.length; k += 3) {
          points.push(new THREE.Vector3(flat[k] - west, flat[k + 1], flat[k + 2] - north));
          if (k) along.push(along.at(-1) + points.at(-1).distanceTo(points.at(-2)));
        }
        // The trains on both sides of a platform do not come at the same time.
        const row = { points, along, length: along.at(-1), stops: stops.map(([name, at, doors]) => ({ name, at, doors })), wait: FIRST + 9 * (i % 2), chunks: [] };
        // Cut the tunnel into short pieces. Only those near the camera exist.
        let from = 0;
        for (const [low, high] of [...gaps, [row.length, row.length]]) {
          const count = Math.ceil((low - from) / CHUNK);
          for (let i = 0; i < count; i++) row.chunks.push({ from: from + (low - from) * i / count, to: from + (low - from) * (i + 1) / count });
          from = high;
        }
        for (const chunk of row.chunks) chunk.middle = place(row, (chunk.from + chunk.to) / 2);
        return row;
      });
      shapes = { car: carShape(), leaf: leafShape(), front: noseShape(true), back: noseShape(false) };
      redraw();
    }).catch(error => {
      console.error(error);
      setTimeout(() => { asked = false; }, 20000);
    });
  }
  // The point so many metres along a track.
  function place({ points, along }, s, to = new THREE.Vector3()) {
    let low = 0, high = along.length - 1;
    while (high - low > 1) {
      const middle = (low + high) >> 1;
      if (along[middle] <= s) low = middle;
      else high = middle;
    }
    return to.lerpVectors(points[low], points[high], (s - along[low]) / (along[high] - along[low]));
  }
  // What runs on two points of a track lies between them and looks ahead.
  function lay(row, s, reach) {
    const back = place(row, s - reach), front = place(row, s + reach), middle = back.clone().lerp(front, .5);
    return { middle, yaw: Math.atan2(front.x - back.x, front.z - back.z), tilt: Math.atan2(front.y - back.y, Math.hypot(front.x - back.x, front.z - back.z)) };
  }
  // The place on a track that is nearest to a point: metres along it, metres beside it, and the height of the rails.
  function nearest({ points, along }, x, z) {
    let best = { beside: Infinity };
    for (let i = 1; i < points.length; i++) {
      const a = points[i - 1], b = points[i], dx = b.x - a.x, dz = b.z - a.z, t = clamp(((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz), 0, 1);
      const beside = Math.hypot(a.x + t * dx - x, a.z + t * dz - z);
      if (beside < best.beside) best = { beside, s: along[i - 1] + t * (along[i] - along[i - 1]), y: a.y + t * (b.y - a.y) };
    }
    return best;
  }

  async function dig(row, chunk) {
    building = true;
    const count = Math.round((chunk.to - chunk.from) / STEP), frames = [];
    for (let i = 0; i <= count; i++) {
      const s = chunk.from + (chunk.to - chunk.from) * i / count, { yaw } = lay(row, clamp(s, .5, row.length - .5), .5), x = Math.sin(yaw), z = Math.cos(yaw);
      frames.push({ point: place(row, s).sub(chunk.middle), left: { x: z, z: -x }, ahead: { x, z }, lamp: i % 8 === 4 });
    }
    const mesh = new THREE.Mesh(tunnelShape(frames, row.stops[0].doors || 1), material);
    mesh.position.copy(chunk.middle);
    mesh.updateMatrixWorld();
    await prepare(mesh);
    chunk.mesh = mesh;
    group.add(mesh);
    building = false;
    redraw();
  }

  function start(row, stop) {
    const mesh = (shape, count) => Object.assign(new THREE.InstancedMesh(shape, material, count), { frustumCulled: false }), body = new THREE.Group();
    const parts = { car: mesh(shapes.car, CARS), leaf: mesh(shapes.leaf, 8 * CARS), front: mesh(shapes.front, 1), back: mesh(shapes.back, 1) };
    body.add(...Object.values(parts));
    // It comes out of the dark, already braking.
    const s = Math.max(HALF + 1, row.stops[stop].at - 230);
    row.train = { row, parts, body, s, speed: Math.min(FAST, Math.sqrt(2 * PUSH * (row.stops[stop].at - s))), stop, doors: 0, stood: 0 };
    pose(row.train);
    prepare(body).then(() => {
      group.add(body);
      redraw();
    });
  }
  function end(row) {
    row.train.body.removeFromParent();
    for (const part of Object.values(row.train.parts)) part.dispose();
    row.train = undefined;
    row.wait = NEXT;
  }
  // Put the cars on the track. Each one stands on two points of it, where its wheels are.
  function pose(train) {
    const { row, parts, body, s } = train, origin = body.position.copy(place(row, s));
    train.cars = Array.from({ length: CARS }, (_, i) => lay(row, s + ((CARS - 1) / 2 - i) * PITCH, 6));
    const side = -row.stops[train.stop]?.doors;
    train.cars.forEach(({ middle, yaw, tilt }, i) => {
      turned.setFromEuler(new THREE.Euler(-tilt, yaw, 0, 'YXZ'));
      const car = new THREE.Matrix4().compose(spot.copy(middle).sub(origin), turned, one);
      parts.car.setMatrixAt(i, car);
      if (!i) parts.front.setMatrixAt(0, car);
      if (i === CARS - 1) parts.back.setMatrixAt(0, matrix.makeRotationY(Math.PI).premultiply(car));
      let n = 8 * i;
      for (const x of [-1, 1]) for (const door of DOORS) for (const half of [-1, 1]) {
        const open = !side || x === side ? train.doors * LEAF * .97 : 0;
        parts.leaf.setMatrixAt(n++, matrix.makeTranslation(x * SIDE, 0, door + half * (LEAF / 2 + open)).premultiply(car));
      }
    });
    for (const part of Object.values(parts)) part.instanceMatrix.needsUpdate = true;
  }
  // A point in a car, in the coordinates of the map.
  function inside(train, { car, x, y, z }) {
    const { middle, yaw } = train.cars[car], sin = Math.sin(yaw), cos = Math.cos(yaw);
    return new THREE.Vector3(middle.x + x * cos + z * sin, middle.y + y, middle.z - x * sin + z * cos);
  }
  const sides = train => ({ 1: [-1], '-1': [1], 0: [-1, 1] })[train.row.stops[train.stop].doors];

  // Move a train for a moment. Return whether anything moved.
  function run(train, dt, walker) {
    const { row } = train, stop = row.stops[train.stop], last = train.stop === row.stops.length - 1, aboard = rider?.train === train;
    if (train.standing) {
      const before = train.doors;
      train.stood += dt;
      // At the end of the line the train waits until everybody is out.
      const shut = train.stood > (aboard && rider.since ? Math.max(4, OPEN / 2) : OPEN) && !(last && aboard);
      train.doors = clamp(train.doors + (shut ? -dt : train.stood > .8 ? dt : 0) / SLIDE, 0, 1);
      if (shut && !train.doors && !onTrack(row, walker)) {
        train.standing = false;
        train.stop++;
        if (aboard) rider.since = false;
      }
      return train.doors !== before;
    }
    // Brake for the next stop, and for a person on the track.
    let goal = stop ? stop.at : Infinity;
    const person = onTrack(row, walker);
    if (person > train.s) goal = Math.min(goal, Math.max(train.s, person - HALF - 4));
    const left = Math.max(0, goal - train.s);
    train.speed = Math.min(train.speed + PUSH * dt, FAST, Math.sqrt(2 * PUSH * left));
    if (left < .02 && goal === stop?.at) {
      Object.assign(train, { s: goal, speed: 0, standing: true, stood: 0 });
      // The doors belong to the side of this stop.
    } else train.s += Math.min(left, train.speed * dt);
    if (train.s > row.length - HALF - 1) end(row);
    return true;
  }
  // How far along a track a person stands on it.
  function onTrack(row, walker) {
    if (!walker) return;
    const { s, y, beside } = nearest(row, walker.x, walker.z);
    return beside < 1.9 && walker.y < y + .5 && walker.y > y - 1 ? s : undefined;
  }

  return {
    // Load the track file and build the tunnels near the camera, once somebody is below ground.
    update(eye, deep) {
      group.visible = deep > 3;
      if (lines && deep > 1 && !asked) load();
      let close, best = 350;
      for (const row of rows) for (const chunk of row.chunks) {
        const away = chunk.middle.distanceTo(eye);
        if (chunk.mesh && (away > 500 || !deep)) {
          chunk.mesh.removeFromParent();
          chunk.mesh.geometry.dispose();
          chunk.mesh = undefined;
        } else if (!chunk.mesh && deep > 1 && away < best) [close, best] = [[row, chunk], away];
      }
      if (close && !building) dig(...close);
    },
    depth({ x, y, z }) {
      return rows.some(row => {
        const { beside, y: rail } = nearest(row, x, z);
        return beside < 2 && y > rail - 1 && y < rail + 3.6;
      }) ? 20 : 0;
    },
    // The outlines of the cars near a point. The list stays the same while they stand.
    walls(point) {
      const near = rows.filter(({ train }) => train && train.body.position.distanceTo(point) < HALF + 100).map(({ train }) => train);
      if (still && solids.trains?.length === near.length && solids.trains.every((train, i) => train === near[i])) return solids;
      solids = near.flatMap(({ cars }) => cars.flatMap(({ middle, yaw }) => {
        const sin = Math.sin(yaw), cos = Math.cos(yaw), corners = [[-1.3, -PITCH / 2], [1.3, -PITCH / 2], [1.3, PITCH / 2], [-1.3, PITCH / 2]].map(([x, z]) => [middle.x + x * cos + z * sin, middle.z - x * sin + z * cos]);
        return corners.map((corner, i) => [...corner, ...corners[(i + 1) % 4], middle.y + .3, middle.y + 3]);
      }));
      solids.trains = near;
      still = true;
      return solids;
    },
    // Run the trains for a moment, for a person on foot or in one. They come while somebody stands on a platform.
    step(dt, person) {
      let moved = false;
      for (const row of rows) {
        const here = person && !rider ? row.stops.findIndex(({ at }) => {
          const stop = place(row, at, spot);
          return Math.hypot(stop.x - person.x, stop.z - person.z) < 100 && Math.abs(person.y - stop.y - FLOOR) < 1.6;
        }) : -1;
        if (row.train) {
          moved = run(row.train, dt, rider ? undefined : person) || moved;
          // Nobody sees it any more.
          if (row.train && here < 0 && rider?.train !== row.train && row.train.body.position.distanceTo(rider ? row.train.body.position : person) > 400) end(row);
        } else if (here >= 0 && shapes && (row.wait -= dt) < 0 && onTrack(row, person) === undefined) start(row, here);
        if (row.train) pose(row.train);
      }
      if (moved) still = false;
      return moved;
    },
    // The open door beside a person, if there is one, with where the train goes.
    door(person) {
      for (const { train, stops } of rows) if (train?.doors > .9 && train.stop < stops.length - 1) for (let car = 0; car < CARS; car++) {
        for (const x of sides(train)) for (const z of DOORS) {
          const { x: u, y, z: v } = inside(train, { car, x: 1.3 * x, y: FLOOR, z });
          if (Math.hypot(u - person.x, v - person.z) < 1.8 && Math.abs(person.y - y) < 1) return { train, car, x, z, to: stops.at(-1).name };
        }
      }
    },
    board({ train, car, x, z }) {
      rider = { train, since: true, car, door: z, seat: { car, x: -x * SEAT.x, y: SEAT.y, z: z - Math.sign(z) * SEAT.z } };
      train.stood = Math.max(train.stood, OPEN / 2 - 4);
      // Look at the door, across the aisle.
      return { yaw: train.cars[car].yaw + x * Math.PI / 2, seat: inside(train, rider.seat) };
    },
    // Where the person sits, and what there is to say.
    get ride() {
      const { train, seat } = rider, { row: { stops }, stop, speed, standing } = train, last = stop === stops.length - 1;
      return { eye: inside(train, seat), yaw: train.cars[seat.car].yaw, speed, open: standing && train.doors > .9 && !rider.since,
        sign: standing ? stops[stop].name + (last ? ', end of the line' : '') : 'Next: ' + stops[stop].name };
    },
    // Step out of the door. Whoever got in can still get out until the doors close.
    alight() {
      const { train, seat: { car }, door } = rider;
      if (!train.standing || train.doors < .5) return;
      const x = sides(train)[0], { x: u, y, z } = inside(train, { car, x: 2.1 * x, y: FLOOR, z: door });
      rider = undefined;
      return { x: u, y, z, heading: train.cars[car].yaw + x * Math.PI / 2 };
    },
    leave() { rider = undefined; }
  };
}
