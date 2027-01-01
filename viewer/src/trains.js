import * as THREE from 'three';
import { modelMaterial } from './models.js';
import { read } from './read.js';
import { CAR, CARS, DIVIDERS, DOORS, FLOOR, LEAF, PITCH, POLES, SEATS, SIDE, SINGLES, carGlass, carShape, glassMaterial, leafGlass, leafShape, noseShape, tunnelShape } from './train-shape.js';
import { EVERY, LAST, OPEN, courseOf, trainAt } from './timetable.js';
import { setupTrainSound } from './train-sound.js';

// Trains between underground stations. The track file has a row for each track, in the direction of travel. The page makes the
// tunnel, except in its gaps, where a station has its own.
const CHUNK = 60, STEP = 2, WHEELS = 5.562;
// Seconds until the first train stands at a platform, for whoever comes there alone, and from the pips until the doors close.
const FIRST = 25, WARN = 1.2;
// How near a train has to be to show.
const NEAR = 400;
// At an open door the floor must reach across the gap on bends and past the platform screens and the walker's radius.
const WALL = 1.13, SKIN = 1.32, APRON = 2.15, END = CAR / 2 - .1, BODY = .2;
// The doors on each side of a car, with half their width. The driver's cab takes the place of the outermost one.
const doorsOf = (row, car) => [...DOORS.map(z => ({ z, half: LEAF })), ...SINGLES.filter(z => !(car === 0 && z > 0) && !(car === row.cars - 1 && z < 0)).map(z => ({ z, half: LEAF / 2 }))];
const FURNITURE = [...SEATS, ...DIVIDERS, ...POLES].map(([x0, x1, , , z0, z1]) => [x0, x1, z0, z1]);
const { clamp } = THREE.MathUtils;

export function setupTrains({ scene, prepare, west, north, redraw, camera, lines, muted }) {
  const sound = setupTrainSound();
  const material = modelMaterial(2), pane = glassMaterial(), group = new THREE.Group(), matrix = new THREE.Matrix4(), spot = new THREE.Vector3(), turned = new THREE.Quaternion(),
    up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  // Where the page goes on with the tunnel of a station.
  const mouths = [];
  let opened;
  let rows = [], loaded, building = false, shapes, solids = [], still = true, rider;
  // Alone, the time goes on while somebody walks below ground. shared gives that of a room, where it is the same for all. A trip
  // that has begun ends with the clock that it began with.
  let time, shared, sharing = false, stepped = 0, waiting;
  scene.add(group);

  function load() {
    return loaded ??= read('tiles/lines.js', 'lines').then(list => {
      rows = list.map(([line, , flat, gaps, stops]) => {
        const points = [], along = [0];
        for (let k = 0; k < flat.length; k += 3) {
          points.push(new THREE.Vector3(flat[k] - west, flat[k + 1], flat[k + 2] - north));
          if (k) along.push(along.at(-1) + points.at(-1).distanceTo(points.at(-2)));
        }
        const cars = line === 'Waterloo & City' ? 4 : CARS, half = ((cars - 1) * PITCH + CAR) / 2;
        const row = { cars, half, points, along, length: along.at(-1), stops: stops.map(([name, at, doors]) => ({ name, at, doors })), chunks: [], trains: new Map() };
        // A train needs somewhere to go. A loop at one station and a line with one stop have none.
        if (new Set(stops.map(([name]) => name)).size > 1) row.course = courseOf(row.stops, row.length, half);
        // Cut the tunnel into short pieces. Only those near the camera exist.
        let from = 0;
        for (const [low, high] of [...gaps, [row.length, row.length]]) {
          const count = Math.ceil((low - from) / CHUNK);
          for (let i = 0; i < count; i++) row.chunks.push({ from: from + (low - from) * i / count, to: from + (low - from) * (i + 1) / count, ends: [from, low] });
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
      setTimeout(() => { loaded = undefined; }, 20000);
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

  // How far a track turns within 12 m.
  function bend(row, s) {
    const [before, after] = [-6, 6].map(way => lay(row, clamp(s + way, 1, row.length - 1), 1).yaw);
    return Math.atan2(Math.sin(after - before), Math.cos(after - before));
  }
  async function dig(row, chunk) {
    building = true;
    const count = Math.max(1, Math.round((chunk.to - chunk.from) / STEP)), frames = [];
    for (let i = 0; i <= count; i++) {
      const s = chunk.from + (chunk.to - chunk.from) * i / count, { yaw } = lay(row, clamp(s, .5, row.length - .5), .5), x = Math.sin(yaw), z = Math.cos(yaw);
      // The ends of a car swing out in a curve more than its middle swings in, so the tunnel is a little wider outside.
      // In a tight one that is not enough, and it is wider on both sides. Where a station goes on with it, both have to fit.
      const ease = clamp(Math.min(s - chunk.ends[0], chunk.ends[1] - s) / 2, 0, 1), shift = -5.7 / 12 * bend(row, s) * ease;
      const tight = Math.max(...[-9, -6, -3, 0, 3, 6, 9].map(way => Math.abs(bend(row, s + way)))), wide = clamp(6 * (tight - .08), 0, .45) * ease;
      frames.push({ shift, wide: 1 + wide / 1.91, point: place(row, s).sub(chunk.middle), left: { x: z, z: -x }, ahead: { x, z }, lamp: i % 8 === 4 });
    }
    const mesh = new THREE.Mesh(tunnelShape(frames, row.stops[0].doors || 1, [!chunk.from, chunk.to === row.length],
      [chunk.from && chunk.from === chunk.ends[0], chunk.to < row.length && chunk.to === chunk.ends[1]]), material);
    mesh.position.copy(chunk.middle);
    mesh.updateMatrixWorld();
    await prepare(mesh);
    chunk.mesh = mesh;
    group.add(mesh);
    building = false;
    redraw();
  }

  function start(row, number) {
    const mesh = (shape, count, look = material) => Object.assign(new THREE.InstancedMesh(shape, look, count), { frustumCulled: false }), body = new THREE.Group();
    const parts = { car: mesh(shapes.car, row.cars), leaf: mesh(shapes.leaf, 12 * row.cars), front: mesh(shapes.front, 1), back: mesh(shapes.back, 1) };
    // The glass moves with what holds it.
    for (const [name, of] of [['carGlass', 'car'], ['leafGlass', 'leaf']]) Object.assign(parts, { [name]: Object.assign(mesh(shapes[name], parts[of].count, pane), { instanceMatrix: parts[of].instanceMatrix }) });
    body.add(...Object.values(parts));
    const train = { row, number, parts, body };
    row.trains.set(number, train);
    prepare(body).then(() => {
      if (row.trains.get(number) === train) group.add(body);
      redraw();
    });
    return train;
  }
  function end({ row, number, body, parts }) {
    body.removeFromParent();
    for (const part of Object.values(parts)) part.dispose();
    row.trains.delete(number);
  }
  const all = () => rows.flatMap(({ trains }) => [...trains.values()]);
  // The middle of a car of a train that is so far along a track.
  const carOf = (row, s, i) => lay(row, s + ((row.cars - 1) / 2 - i) * PITCH, WHEELS);
  // Put the cars on the track. Each one stands on two points of it, where its wheels are.
  function pose(train) {
    const { row, parts, body, s } = train, origin = body.position.copy(place(row, s));
    train.cars = Array.from({ length: row.cars }, (_, i) => carOf(row, s, i));
    train.cars.forEach(({ middle, yaw, tilt }, i) => {
      turned.setFromEuler(new THREE.Euler(-tilt, yaw, 0, 'YXZ'));
      const car = new THREE.Matrix4().compose(spot.copy(middle).sub(origin), turned, one);
      parts.car.setMatrixAt(i, car);
      if (!i) parts.front.setMatrixAt(0, car);
      if (i === row.cars - 1) parts.back.setMatrixAt(0, matrix.makeRotationY(Math.PI).premultiply(car));
      // Double doors part, and single ones slide towards the middle of the car.
      let n = 12 * i;
      const doors = doorsOf(row, i), set = (x, z) => parts.leaf.setMatrixAt(n++, matrix.makeTranslation(x * SIDE, 0, z).premultiply(car));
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
    return doorsOf(train.row, car).find(door => Math.abs(z - door.z) < door.half - wide);
  }
  // The place on the platform beside a car that stands at a stop, in front of the door nearest to z.
  function platform(row, stop, car = 2, z = 0) {
    const side = opens({ row, stop }, 1) ? 1 : -1;
    return outside(carOf(row, row.stops[stop].at, car), { x: 2.3 * side, y: 0, z: doorsOf(row, car).toSorted((a, b) => Math.abs(a.z - z) - Math.abs(b.z - z))[0].z });
  }
  // Show the trains near a person, each where it is by now. Return whether anything moved.
  function run(person, dt = 0) {
    let moved = false;
    for (const row of rows) if (row.course) {
      const now = Math.floor(time / EVERY), numbers = new Set(Array.from({ length: Math.ceil(row.course.total / EVERY) + 1 }, (_, i) => now - i));
      if (rider?.train.row === row) numbers.add(rider.train.number);
      for (const number of numbers) {
        let train = row.trains.get(number), at = trainAt(row.course, time - number * EVERY);
        const mine = rider && rider.train === train;
        // Whoever was away for longer than the trip gets out at the last stop.
        if (!at && mine) at = trainAt(row.course, row.course.arrivals.at(-1) + OPEN + LAST);
        if (at && !mine) {
          const away = place(row, at.s, spot).distanceTo(person);
          // Avoid revealing a train mid-trip beside a lone walker. Some tracks start inside the platform itself.
          if (away > NEAR + (train ? 20 : 0) || !train && !sharing && away < 150 && time - number * EVERY > dt) at = undefined;
        }
        if (!at) {
          if (train) end(train);
          continue;
        }
        const before = train ??= start(row, number);
        moved ||= before.s !== at.s || before.doors !== at.doors;
        // What the doors do since the last picture, for the sound.
        const past = mark => before.stop === at.stop && before.standing && before.stood < mark && at.stood >= mark;
        train.said = at.standing && (past(at.shut - WARN) ? 'warn' : past(.8) || past(at.shut) ? 'move' : undefined);
        Object.assign(train, at);
        pose(train);
      }
      // After a jump of the clock, the old numbers mean nothing.
      for (const train of row.trains.values()) if (!numbers.has(train.number)) end(train);
    }
    return moved;
  }
  // The room sends only the last digits of the number of a train.
  const numberOf = (number, now = time) => {
    const next = Math.floor(now / EVERY) + 1;
    return next - ((next - number) % 256 + 256) % 256;
  };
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
      if (lines && deep > 1) load();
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
      const near = all().filter(({ body, row }) => body.position.distanceTo(point) < row.half + 100);
      if (still && solids.trains?.length === near.length && solids.trains.every((train, i) => train === near[i])) return solids;
      solids = near.flatMap(train => train.cars.flatMap(({ middle, yaw }, car) => {
        const sin = Math.sin(yaw), cos = Math.cos(yaw), at = (x, z) => [middle.x + x * cos + z * sin, middle.z - x * sin + z * cos], lines = [[-SKIN, -PITCH / 2, SKIN, -PITCH / 2], [-SKIN, PITCH / 2, SKIN, PITCH / 2]];
        // The sides have gaps at the open doors.
        for (const x of [-1, 1]) {
          let from = -PITCH / 2;
          if (train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(train.row, car).toSorted((a, b) => a.z - b.z)) {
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
    // Run the trains for a moment, for a person on foot or in one. quiet is true in the menu.
    step(dt, person, quiet) {
      if (!rider) sharing = Boolean(shared);
      if (sharing) time = shared();
      else if (time !== undefined) time += dt;
      // Set the clock once for the nearest platform. It must keep going even while no train is in range.
      if (waiting && waiting.distanceTo(person) > 100) waiting = undefined;
      if (!sharing && !rider && !waiting && shapes && !all().length) {
        let best = 100;
        for (const row of rows) if (row.course) row.stops.forEach(({ at }, i) => {
          const stop = place(row, at, spot), away = Math.hypot(stop.x - person.x, stop.z - person.z);
          if (away >= best || Math.abs(person.y - stop.y - FLOOR) >= 1.6) return;
          best = away;
          waiting = person.clone();
          time = Math.max(0, row.course.arrivals[i] - FIRST);
        });
      }
      stepped = performance.now();
      if (time === undefined || !shapes) return false;
      const moved = run(person, dt);
      if (moved) still = false;
      // The loudest train is the one to hear. A near one that stands is quieter than one that comes in.
      const loud = ({ train, distance }) => (1 + train.speed) / (1 + distance / 14);
      const [near] = all().map(train => ({ train, distance: rider ? rider.train === train ? 0 : Infinity :
        Math.max(0, Math.min(...train.cars.map(({ middle }) => middle.distanceTo(camera.position))) - CAR / 2) })).sort((a, b) => loud(b) - loud(a));
      if (!near || near.distance > 400 || quiet || muted() || document.hidden) sound.hush();
      else {
        sound.play({ travelled: near.train.s, speed: near.train.speed, push: near.train.push, distance: near.distance });
        if (near.train.said) sound.doors(near.train.said);
      }
      return moved;
    },
    // Use the clock of a room, which gives the time in seconds.
    share(clock) { shared = clock; },
    get sharing() { return sharing; },
    // Trains do not stop for a person on the track. The place on the nearest platform for whoever is about to be hit.
    escape(person) {
      for (const { row, s, speed } of all()) {
        const on = speed ? onTrack(row, person) : undefined;
        if (on > s - row.half - 1 && on < s + row.half + 4 + 2 * speed) {
          const away = ({ at }) => Math.abs(at - on);
          return platform(row, row.stops.reduce((best, stop, i) => away(stop) < away(row.stops[best]) ? i : best, 0));
        }
      }
    },
    hush: sound.hush,
    // What to tell a person beside an open door.
    sign(person) {
      for (const train of all()) if (train.doors > .5) for (const car of train.cars) {
        const { x, y, z } = inside(car, person);
        const { stops } = train.row;
        if (Math.abs(x) < 3.2 && Math.abs(y) < 1 && Math.abs(z) < PITCH / 2) return train.stop === stops.length - 1 ? 'This train ends here' : 'To ' + stops.at(-1).name;
      }
      // On a platform, say when the next one comes.
      const tracks = rows.map(row => ({ ...nearest(row, person.x, person.z), row })).filter(({ beside, y }) => beside < 7 && Math.abs(person.y - y - FLOOR) < 1).sort((a, b) => a.beside - b.beside);
      if (!(tracks[0]?.beside < 3.5)) return '';
      const [{ row, s: along }, ...others] = tracks;
      if (!row.course) return 'No trains here yet';
      const { stops, course } = row, stop = stops.findIndex(({ at }) => Math.abs(at - along) < row.half + 10);
      if (stop < 0 || time === undefined) return '';
      if (stop === stops.length - 1) {
        // Between two tracks, a train that goes on can stand behind the person.
        const onward = others.find(({ row: { course, stops, half }, s }) => course && Math.abs(stops.at(-1).at - s) > half + 10);
        return 'Trains end here' + (onward ? ` · ${onward.row.stops.at(-1).name}: other side` : '');
      }
      let number = Math.floor((time - course.arrivals[stop]) / EVERY) + 1;
      // The countdown has moved on to the next train while this one's doors are still opening.
      const here = row.trains.get(number - 1);
      if (here?.standing && here.stop === stop && here.stood < here.shut) return 'To ' + stops.at(-1).name;
      // One that was too near to appear does not come.
      const at = trainAt(course, time - number * EVERY);
      if (at && !row.trains.has(number) && place(row, at.s, spot).distanceTo(person) < NEAR) number++;
      return `To ${stops.at(-1).name} in ${Math.ceil(course.arrivals[stop] + number * EVERY - time)} s`;
    },
    // Whoever walks into an open door belongs to the car from then on. Its floor carries the person along.
    board(person) {
      for (const train of all()) if (train.standing) for (let car = 0; car < train.cars.length; car++) {
        const spot = inside(train.cars[car], person);
        if (Math.abs(spot.y) < .6 && doorway(train, car, spot)) return rider = { train, car, ...spot, y: Math.max(0, spot.y) };
      }
    },
    // The car that the person is in, with the place there. A person can move the place with walk().
    // For the tests.
    get rows() { return rows; },
    get rider() { return rider; },
    get car() {
      if (!rider) return;
      const { train, car, x, y, z } = rider, { row, row: { stops }, stop, speed, standing, stood, shut } = train, { yaw } = train.cars[car], last = stop === stops.length - 1;
      return { x, y, z, yaw, speed, car, row: rows.indexOf(row), number: train.number, at: spot => outside(train.cars[car], spot),
        sign: !standing ? 'Next: ' + stops[stop]?.name : last ? stops[stop].name + ' · this train ends here' : stood > shut - WARN ? 'Stand clear of the doors' : stops[stop].name,
        // The place on the platform at the end of the line, for whoever is still in the train when it goes.
        out: stop === stops.length || last && standing && stood >= shut ? platform(row, stops.length - 1, car, z) : undefined };
    },
    // Get in beside somebody who is in a car, if that train is here.
    enter({ row, number, car, x, y, z }, person) {
      sharing = Boolean(shared);
      if (!sharing || !shapes) return;
      time = shared();
      rider = undefined;
      const { course } = rows[row] ?? {}, full = course && numberOf(number);
      if (!course || car >= rows[row].cars || !trainAt(course, time - full * EVERY)) return;
      const train = rows[row].trains.get(full) ?? start(rows[row], full);
      // Step aside along the car. walk() moves the person out of what is solid.
      rider = { train, car, x, y, z: z + (z > 0 ? -.6 : .6) };
      run(person);
      return true;
    },
    // Where somebody is who said this about themselves, by the time of this picture. This needs no train that shows.
    spot({ row, number, car, x, y, z, facing }) {
      if (!shared) return;
      const { course } = rows[row] ?? {}, now = sharing && performance.now() - stepped < 100 ? time : shared(), at = course && trainAt(course, now - numberOf(number, now) * EVERY);
      if (!at || car >= rows[row].cars) return;
      const middle = carOf(rows[row], at.s, car);
      return { point: outside(middle, { x, y, z }), yaw: middle.yaw + facing };
    },
    load,
    // Move the person in the car, round all that is solid there. Return whether the person has stepped out onto the platform.
    walk(dx, dz, y) {
      const { train, car } = rider, steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .1)), boxes = [...FURNITURE, [-2, 2, END, END + 1], [-2, 2, -END - 1, -END]];
      for (const x of [-1, 1]) {
        const wall = (from, to) => boxes.push(x > 0 ? [WALL, SKIN, from, to] : [-SKIN, -WALL, from, to]);
        let from = -END;
        if (train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(train.row, car).toSorted((a, b) => a.z - b.z)) {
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
      // A closing door or a sideways step off the sill must leave the person on the platform, clear of the gap.
      const { x, z } = rider;
      if (Math.abs(x) > APRON) return true;
      const closing = train.doors < .8 && Math.abs(x) > (WALL + SKIN) / 2;
      const beside = Math.abs(x) > 1.6 && !doorsOf(train.row, car).some(door => Math.abs(z - door.z) < door.half - BODY);
      if (closing || beside) rider.x = Math.sign(x) * (APRON + .05);
      return closing || beside;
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
