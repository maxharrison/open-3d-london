import * as THREE from 'three';
import { modelMaterial } from './models.js';
import { read } from './read.js';
import { CAR, CARS, DIVIDERS, DOORS, FLOOR, LEAF, PITCH, POLES, SEATS, SIDE, SINGLES, carGlass, carShape, glassMaterial, leafGlass, leafShape, noseShape, tunnelShape } from './train-shape.js';
import { setupTrainSound } from './train-sound.js';

// Trains between underground stations. The track file has a row for each track, in the direction of travel. The page makes the
// tunnel, except in its gaps, where a station has its own.
const FAST = 16, PUSH = 1, HALF = ((CARS - 1) * PITCH + CAR) / 2, CHUNK = 60, STEP = 2, WHEELS = 5.562;
// Seconds: until the first train comes, between two trains, with open doors, for the doors to slide, and until the train puts out
// who is still in it at the end of the line.
const FIRST = 3, NEXT = 20, OPEN = 15, SLIDE = 1.2, LAST = 12;
// Where a wall begins inside, and the outside of the doors. In front of a door, the car goes on to APRON, on the platform.
const WALL = 1.13, SKIN = 1.32, APRON = 1.8, END = CAR / 2 - .1, BODY = .2;
// The doors on each side of a car, with half their width. The driver's cab takes the place of the outermost one.
const doorsOf = car => [...DOORS.map(z => ({ z, half: LEAF })), ...SINGLES.filter(z => !(car === 0 && z > 0) && !(car === CARS - 1 && z < 0)).map(z => ({ z, half: LEAF / 2 }))];
const FURNITURE = [...SEATS, ...DIVIDERS, ...POLES].map(([x0, x1, , , z0, z1]) => [x0, x1, z0, z1]);
const { clamp } = THREE.MathUtils;

export function setupTrains({ scene, prepare, west, north, redraw, camera, lines, muted }) {
  const sound = setupTrainSound();
  const material = modelMaterial(2), pane = glassMaterial(), group = new THREE.Group(), matrix = new THREE.Matrix4(), spot = new THREE.Vector3(), turned = new THREE.Quaternion(),
    up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  // Where the page goes on with the tunnel of a station.
  const mouths = [];
  let opened;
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
        const row = { points, along, length: along.at(-1), stops: stops.map(([name, at, doors]) => ({ name, at, doors })), wait: FIRST + 9 * (i % 2), chunks: [],
          // A train needs somewhere to go. A loop at one station and a line with one stop have none.
          runs: new Set(stops.map(([name]) => name)).size > 1 };
        // Cut the tunnel into short pieces. Only those near the camera exist.
        let from = 0;
        for (const [low, high] of [...gaps, [row.length, row.length]]) {
          const count = Math.ceil((low - from) / CHUNK);
          for (let i = 0; i < count; i++) row.chunks.push({ from: from + (low - from) * i / count, to: from + (low - from) * (i + 1) / count });
          for (const [at, on] of [[low, low > 0], [high, high < row.length]]) if (on) mouths.push(place(row, at));
          from = high;
        }
        for (const chunk of row.chunks) chunk.middle = place(row, (chunk.from + chunk.to) / 2);
        return row;
      });
      opened();
      shapes = { car: carShape(false), leaf: leafShape(), front: noseShape(true), back: noseShape(false), carGlass: carGlass(), leafGlass: leafGlass() };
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
    const count = Math.max(1, Math.round((chunk.to - chunk.from) / STEP)), frames = [];
    for (let i = 0; i <= count; i++) {
      const s = chunk.from + (chunk.to - chunk.from) * i / count, { yaw } = lay(row, clamp(s, .5, row.length - .5), .5), x = Math.sin(yaw), z = Math.cos(yaw);
      // The ends of a car swing out in a curve more than its middle swings in, so the tunnel is a little wider outside.
      const [before, after] = [-6, 6].map(way => lay(row, clamp(s + way, 1, row.length - 1), 1).yaw), shift = -5.7 / 12 * Math.atan2(Math.sin(after - before), Math.cos(after - before));
      frames.push({ shift, point: place(row, s).sub(chunk.middle), left: { x: z, z: -x }, ahead: { x, z }, lamp: i % 8 === 4 });
    }
    const mesh = new THREE.Mesh(tunnelShape(frames, row.stops[0].doors || 1, [!chunk.from, chunk.to === row.length]), material);
    mesh.position.copy(chunk.middle);
    mesh.updateMatrixWorld();
    await prepare(mesh);
    chunk.mesh = mesh;
    group.add(mesh);
    building = false;
    redraw();
  }

  function start(row, stop) {
    const mesh = (shape, count, look = material) => Object.assign(new THREE.InstancedMesh(shape, look, count), { frustumCulled: false }), body = new THREE.Group();
    const parts = { car: mesh(shapes.car, CARS), leaf: mesh(shapes.leaf, 12 * CARS), front: mesh(shapes.front, 1), back: mesh(shapes.back, 1) };
    // The glass moves with what holds it.
    for (const [name, of] of [['carGlass', 'car'], ['leafGlass', 'leaf']]) Object.assign(parts, { [name]: Object.assign(mesh(shapes[name], parts[of].count, pane), { instanceMatrix: parts[of].instanceMatrix }) });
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
    train.cars = Array.from({ length: CARS }, (_, i) => lay(row, s + ((CARS - 1) / 2 - i) * PITCH, WHEELS));
    train.cars.forEach(({ middle, yaw, tilt }, i) => {
      turned.setFromEuler(new THREE.Euler(-tilt, yaw, 0, 'YXZ'));
      const car = new THREE.Matrix4().compose(spot.copy(middle).sub(origin), turned, one);
      parts.car.setMatrixAt(i, car);
      if (!i) parts.front.setMatrixAt(0, car);
      if (i === CARS - 1) parts.back.setMatrixAt(0, matrix.makeRotationY(Math.PI).premultiply(car));
      // Double doors part, and single ones slide towards the middle of the car.
      let n = 12 * i;
      const doors = doorsOf(i), set = (x, z) => parts.leaf.setMatrixAt(n++, matrix.makeTranslation(x * SIDE, 0, z).premultiply(car));
      for (const x of [-1, 1]) {
        const open = opens(train, x) ? train.doors * LEAF : 0;
        for (const { z, half } of doors) {
          if (half === LEAF) for (const way of [-1, 1]) set(x, z + way * (LEAF / 2 + open));
          else set(x, z - Math.sign(z) * open);
        }
      }
      while (n < 12 * (i + 1)) parts.leaf.setMatrixAt(n++, matrix.makeScale(0, 0, 0));
    });
    for (const part of Object.values(parts)) part.instanceMatrix.needsUpdate = true;
  }
  // Whether the doors on one side, 1 for the left, open at this stop.
  const opens = ({ row, stop }, x) => row.stops[stop] && row.stops[stop].doors !== x;
  // A point in a car, in the coordinates of the map, and the other way round. y counts from the floor.
  function outside({ middle, yaw, tilt }, { x, y, z }) {
    const sin = Math.sin(yaw), cos = Math.cos(yaw);
    return new THREE.Vector3(middle.x + x * cos + z * sin, middle.y + FLOOR + y + z * Math.sin(tilt), middle.z - x * sin + z * cos);
  }
  function inside({ middle, yaw, tilt }, { x, y, z }) {
    const u = x - middle.x, v = z - middle.z, sin = Math.sin(yaw), cos = Math.cos(yaw), along = u * sin + v * cos;
    return { x: u * cos - v * sin, y: y - middle.y - FLOOR - along * Math.sin(tilt), z: along };
  }
  // The open door of a car that a point stands in or right in front of. wide is how much of its width counts.
  function doorway(train, car, { x, z }, wide = BODY) {
    if (train.doors < .8 || !opens(train, Math.sign(x)) || Math.abs(x) > APRON) return;
    return doorsOf(car).find(door => Math.abs(z - door.z) < door.half - wide);
  }
  // Whoever stands in a door holds all of them.
  function held(train, walker) {
    if (rider?.train === train) return Math.abs(rider.x) > WALL - .1;
    return walker && train.cars.some((car, i) => {
      const spot = inside(car, walker);
      return Math.abs(spot.y) < 1 && Math.abs(spot.x) < 1.6 && doorway(train, i, spot);
    });
  }

  // Move a train for a moment. Return whether anything moved.
  function run(train, dt, walker) {
    const { row } = train, stop = row.stops[train.stop], last = train.stop === row.stops.length - 1, aboard = rider?.train === train;
    if (train.standing) {
      const before = train.doors, blocked = held(train, walker);
      train.stood += dt;
      const shut = train.stood > OPEN && !(last && aboard);
      train.held = shut && blocked;
      train.doors = clamp(train.doors + (shut && !blocked ? -dt : train.stood > .8 ? dt : 0) / SLIDE, 0, 1);
      if (!(last && aboard) && train.stood > OPEN - 1.2 && train.stood - dt <= OPEN - 1.2) sound.doors('warn');
      else if (train.doors !== before && (!before || before === 1)) sound.doors('move');
      if (shut && !train.doors && !onTrack(row, walker)) {
        train.standing = false;
        train.stop++;
      }
      return train.doors !== before;
    }
    // Brake for the next stop, and for a person on the track.
    let goal = stop ? stop.at : Infinity;
    const person = onTrack(row, walker);
    if (person > train.s) goal = Math.min(goal, Math.max(train.s, person - HALF - 4));
    const left = Math.max(0, goal - train.s), before = train.speed;
    train.speed = Math.min(train.speed + PUSH * dt, FAST, Math.sqrt(2 * PUSH * left));
    train.push = clamp((train.speed - before) / (dt || 1), -1, 1);
    if (left < .02 && goal === stop?.at) {
      Object.assign(train, { s: goal, speed: 0, standing: true, stood: 0 });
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
      solids = near.flatMap(train => train.cars.flatMap(({ middle, yaw }, car) => {
        const sin = Math.sin(yaw), cos = Math.cos(yaw), at = (x, z) => [middle.x + x * cos + z * sin, middle.z - x * sin + z * cos], lines = [[-SKIN, -PITCH / 2, SKIN, -PITCH / 2], [-SKIN, PITCH / 2, SKIN, PITCH / 2]];
        // The sides have gaps at the open doors.
        for (const x of [-1, 1]) {
          let from = -PITCH / 2;
          if (train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(car).toSorted((a, b) => a.z - b.z)) {
            lines.push([x * SKIN, from, x * SKIN, z - half]);
            from = z + half;
          }
          lines.push([x * SKIN, from, x * SKIN, PITCH / 2]);
        }
        return lines.map(([a, b, c, d]) => [...at(a, b), ...at(c, d), middle.y + .3, middle.y + 3]);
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
          // Nobody sees it any more. Whoever waits gets another one, instead of the one that is far down the line.
          const train = row.train;
          if (train && !rider && (here < 0 ? train.body.position.distanceTo(person) > 400 : Math.abs(train.s - row.stops[here].at) > (train.stop > here ? 260 : 400))) end(row);
        } else if (here >= 0 && row.runs && shapes && (row.wait -= dt) < 0 && onTrack(row, person) === undefined) start(row, here);
        if (row.train) pose(row.train);
      }
      if (moved) still = false;
      // The loudest train is the one to hear. A near one that stands is quieter than one that comes in.
      const loud = ({ train, distance }) => (1 + train.speed) / (1 + distance / 14);
      const [near] = rows.filter(({ train }) => train).map(({ train }) => ({ train, distance: rider ? rider.train === train ? 0 : Infinity :
        Math.max(0, Math.min(...train.cars.map(({ middle }) => middle.distanceTo(camera.position))) - CAR / 2) })).sort((a, b) => loud(b) - loud(a));
      if (!near || near.distance > 400 || muted()) sound.hush();
      else sound.play({ travelled: near.train.s, speed: near.train.speed, push: near.train.standing ? 0 : near.train.push ?? 0, distance: near.distance });
      return moved;
    },
    hush: sound.hush,
    // What to tell a person beside an open door.
    sign(person) {
      for (const { train, stops } of rows) if (train?.doors > .5) for (const car of train.cars) {
        const { x, y, z } = inside(car, person);
        if (Math.abs(x) < 3.2 && Math.abs(y) < 1 && Math.abs(z) < PITCH / 2) return train.stop === stops.length - 1 ? 'This train ends here' : 'To ' + stops.at(-1).name;
      }
      // On a platform without trains, say so.
      const row = rows.map(row => ({ ...nearest(row, person.x, person.z), row })).filter(({ beside, y }) => beside < 3.5 && Math.abs(person.y - y - FLOOR) < 1).sort((a, b) => a.beside - b.beside)[0]?.row;
      return row && !row.runs ? 'No trains here yet' : '';
    },
    // Whoever walks into an open door belongs to the car from then on. Its floor carries the person along.
    board(person) {
      for (const { train } of rows) if (train?.standing) for (let car = 0; car < CARS; car++) {
        const spot = inside(train.cars[car], person);
        if (Math.abs(spot.y) < .6 && doorway(train, car, spot)) return rider = { train, car, ...spot, y: Math.max(0, spot.y) };
      }
    },
    // The car that the person is in, with the place there. A person can move the place with walk().
    get car() {
      if (!rider) return;
      const { train, car, x, y, z } = rider, { row: { stops }, stop, speed, standing } = train, { yaw } = train.cars[car], last = stop === stops.length - 1;
      return { x, y, z, yaw, speed, at: spot => outside(train.cars[car], spot),
        sign: train.held ? 'Stand clear of the doors' : standing ? stops[stop].name + (last ? ' · this train ends here' : '') : 'Next: ' + stops[stop].name,
        // The place beside the nearest door on the platform, once the train has waited long enough at the end of the line.
        out: standing && last && train.stood > OPEN + LAST && [-1, 1].filter(side => opens(train, side)).map(side =>
          outside(train.cars[car], { x: 2.3 * side, y: 0, z: doorsOf(car).toSorted((a, b) => Math.abs(a.z - z) - Math.abs(b.z - z))[0].z }))[0] };
    },
    // Move the person in the car, round all that is solid there. Return whether the person has stepped out onto the platform.
    walk(dx, dz, y) {
      const { train, car } = rider, steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .1)), boxes = [...FURNITURE, [-2, 2, END, END + 1], [-2, 2, -END - 1, -END]];
      for (const x of [-1, 1]) {
        const wall = (from, to) => boxes.push(x > 0 ? [WALL, SKIN, from, to] : [-SKIN, -WALL, from, to]);
        let from = -END;
        if (train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(car).toSorted((a, b) => a.z - b.z)) {
          wall(from, z - half);
          from = z + half;
        }
        wall(from, END);
      }
      rider.y = y;
      for (let i = 0; i < steps; i++) {
        rider.x += dx / steps;
        rider.z += dz / steps;
        for (let pass = 0; pass < 4; pass++) for (const [x0, x1, z0, z1] of boxes) {
          const u = rider.x - clamp(rider.x, x0, x1), v = rider.z - clamp(rider.z, z0, z1), away = Math.hypot(u, v);
          if (away >= BODY) continue;
          if (away) {
            rider.x += u * (BODY / away - 1);
            rider.z += v * (BODY / away - 1);
          } else if (x1 - x0 < .5) rider.x = rider.x > 0 ? x0 - BODY : x1 + BODY;
          else rider.z = rider.z > 0 ? z0 - BODY : z1 + BODY;
        }
      }
      const { x, z } = rider, beside = Math.abs(x) > 1.6 && !doorsOf(car).some(door => Math.abs(z - door.z) < door.half - BODY);
      return Math.abs(x) > APRON || beside;
    },
    // How far a person has to duck under the top of a door, from 0 to 1. The roof leaves no room for a higher one.
    get low() { return THREE.MathUtils.smoothstep(Math.abs(rider.x), .85, 1.1) * (1 - THREE.MathUtils.smoothstep(Math.abs(rider.x), 1.45, 1.7)); },
    // A seat within reach, as the place of the eyes of who sits there.
    seat() {
      const { x, z } = rider, near = SEATS.filter(([x0, x1]) => x1 - x0 > .2).map(([x0, x1, , , z0, z1]) => ({ x: (x0 + x1) / 2, z: clamp(z, z0 + .25, z1 - .25) }))
        .map(seat => ({ ...seat, away: Math.hypot(seat.x - x, seat.z - z) })).sort((a, b) => a.away - b.away)[0];
      return near.away < 1.1 ? { x: near.x, y: 1.2, z: near.z } : undefined;
    },
    // How much of the way from the head to the camera is free. Whoever stands outside in the door has the platform behind.
    room(from, to) {
      const wall = 1, end = END - .15;
      if (Math.abs(from.x) > wall) return 1;
      const share = (start, stop, limit) => Math.abs(stop) > limit ? Math.max(0, (Math.sign(stop) * limit - start) / (stop - start)) : 1;
      const free = Math.min(share(from.x, to.x, wall), share(from.z, to.z, end));
      // The ceiling comes down towards the walls.
      const roof = 1.86 - .22 * Math.abs(from.x + free * (to.x - from.x));
      return to.y > roof && to.y > from.y ? Math.min(free, Math.max(0, (roof - from.y) / (to.y - from.y))) : free;
    },
    leave() { rider = undefined; },
    onTrack: person => rows.some(row => onTrack(row, person) !== undefined),
    mouths,
    // Call this once the track file is there.
    opened(then) { opened = then; }
  };
}
