import * as THREE from 'three';
import { modelMaterial } from './models.js';
import { lay, place } from './rails.js';
import { read } from './read.js';
import { tube } from './stocks.js';
import { CAR, LEAF, PITCH, SIDE, boreShape, carGlass, carShape, glassMaterial, leafGlass, leafShape, noseShape, tunnelShape } from './train-shape.js';
import { EVERY, LAST, OPEN, courseOf, trainAt } from './timetable.js';
import { setupTrainSound } from './train-sound.js';

// Trains that people can ride: those between underground stations, and those in the open, which surface.js draws. The track file has a row for each track, in the direction of travel. The page makes the
// tunnel, except in its gaps, where a station has its own.
const CHUNK = 60, STEP = 2;
// Seconds until the first train stands at a platform, for whoever comes there alone, and from the pips until the doors close.
const FIRST = 25, WARN = 1.2;
// How near a train has to be to show.
const NEAR = 400;
// At an open door the floor must reach across the gap on bends and past the platform screens and the walker's radius.
const APRON = 2.15, BODY = .2;
// How near a seat has to be to sit down on it. In the aisle, one always is.
const REACH = 1.3;
const doorsOf = (row, car) => row.stock.doors(row, car);
// A room knows a track by its number. Those in the open come after these, so a page without them sees no train there.
const OPEN_ROWS = 128;
// The points of a track in the open that share a box, see nearest().
export const PART = 32;
const { clamp } = THREE.MathUtils;

export function setupTrains({ scene, prepare, west, north, redraw, camera, lines, muted }) {
  const sound = setupTrainSound();
  const material = modelMaterial(2), pane = glassMaterial(), group = new THREE.Group(), matrix = new THREE.Matrix4(), spot = new THREE.Vector3(), turned = new THREE.Quaternion(),
    up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  // Where the page goes on with the tunnel of a station.
  const mouths = [];
  let opened;
  // The tunnels of the tracks in the open, and the time that their trains follow.
  const bores = [], clock = () => shared ? shared() : Date.now() / 1000;
  let rows = [], loaded, building = false, shapes, solids = [], still = true, rider;
  // Alone, the time goes on while somebody walks below ground. shared gives that of a room, where it is the same for all. A trip
  // that has begun ends with the clock that it began with.
  let time, shared, sharing = false, stepped = 0, waiting;
  scene.add(group);

  function load() {
    return loaded ??= read('tiles/lines.js', 'lines').then(list => {
      rows = [...list.map(([line, , flat, gaps, stops], id) => {
        const points = [], along = [0];
        for (let k = 0; k < flat.length; k += 3) {
          points.push(new THREE.Vector3(flat[k] - west, flat[k + 1], flat[k + 2] - north));
          if (k) along.push(along.at(-1) + points.at(-1).distanceTo(points.at(-2)));
        }
        const cars = line === 'Waterloo & City' ? 4 : tube.cars, half = ((cars - 1) * PITCH + CAR) / 2;
        const row = { id, stock: tube, every: EVERY, cars, half, points, along, length: along.at(-1), stops: stops.map(([name, at, doors]) => ({ name, at, doors })), chunks: [], trains: new Map() };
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
      }), ...rows.filter(({ open }) => open)];
      opened();
      shapes = { car: carShape(false), leaf: leafShape(), front: noseShape(true), back: noseShape(false), carGlass: carGlass(), leafGlass: leafGlass() };
      redraw();
    }).catch(error => {
      console.error(error);
      setTimeout(() => { loaded = undefined; }, 20000);
    });
  }
  // The place on a track that is nearest to a point: metres along it, metres beside it, and the height of the rails.
  function nearest({ points, along, area, parts }, x, z) {
    let best = { beside: Infinity };
    const off = box => x < box[0] || z < box[1] || x > box[2] || z > box[3];
    if (area && off(area)) return best;
    for (let i = 1; i < points.length; i++) {
      // A long track has a box for every few points too.
      if (parts && i % PART === 1 && off(parts[(i - 1) / PART])) {
        i += PART - 1;
        continue;
      }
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
    const mesh = new THREE.Mesh(chunk.walls ? boreShape(frames, chunk.walls, chunk.box) : tunnelShape(frames, row.stops[0].doors || 1, [!chunk.from, chunk.to === row.length],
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
    if (row.open) {
      const train = { row, number, body: { position: new THREE.Vector3() } };
      row.trains.set(number, train);
      return train;
    }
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
    if (parts) {
      body.removeFromParent();
      for (const part of Object.values(parts)) part.dispose();
    }
    row.trains.delete(number);
  }
  const all = () => rows.flatMap(({ trains }) => [...trains.values()]);
  // The middle of a car of a train that is so far along a track.
  const carOf = (row, s, i) => row.stock.at(row, s, i);
  // Put the cars on the track. Each one stands on two points of it, where its wheels are.
  function pose(train) {
    const { row, parts, body, s } = train, origin = body.position.copy(place(row, s));
    train.cars = Array.from({ length: row.cars }, (_, i) => Object.assign(carOf(row, s, i), { floor: row.stock.floor }));
    if (!parts) return;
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
  function outside({ middle, yaw, tilt, floor }, { x, y, z }) {
    const sin = Math.sin(yaw), cos = Math.cos(yaw);
    return new THREE.Vector3(middle.x + x * cos + z * sin, middle.y + floor + y + z * Math.sin(tilt), middle.z - x * sin + z * cos);
  }
  function inside({ middle, yaw, tilt, floor }, { x, y, z }) {
    const u = x - middle.x, v = z - middle.z, sin = Math.sin(yaw), cos = Math.cos(yaw), along = u * sin + v * cos;
    return { x: u * cos - v * sin, y: y - middle.y - floor - along * Math.sin(tilt), z: along };
  }
  // The open door of a car that a point stands in or right in front of. wide is how much of its width counts.
  function doorway(train, car, { x, z }, wide = BODY) {
    if (train.row.stock.sealed || train.doors < .8 || !opens(train, Math.sign(x)) || Math.abs(x) > APRON) return;
    return doorsOf(train.row, car).find(door => Math.abs(z - door.z) < door.half - wide);
  }
  // The place on the platform beside a car that stands at a stop, in front of the door nearest to z.
  function platform(row, stop, car = 2, z = 0) {
    const side = opens({ row, stop }, 1) ? 1 : -1;
    return outside(Object.assign(carOf(row, row.stops[stop].at, car), { floor: row.stock.floor }), { x: 2.3 * side, y: 0, z: doorsOf(row, car).toSorted((a, b) => Math.abs(a.z - z) - Math.abs(b.z - z))[0].z });
  }
  // The seconds since a train with the number 0 would have left.
  const timeOf = row => row.open ? clock() - row.start : time;
  // At the end of its way, a train in the open goes back with the people in it. Its last car is the first one then, and what was
  // left is right. late is how long ago that was.
  function goOn(rider, late) {
    const { row } = rider.train, { next } = row;
    if (!next || late > next.course.total || row.finish !== row.stops.at(-1)?.at || next.begin !== next.stops[0]?.at) return false;
    const number = Math.round((timeOf(next) - late) / next.every), old = rider.train;
    Object.assign(rider, { train: next.trains.get(number) ?? start(next, number), car: row.cars - 1 - rider.car, x: -rider.x, z: -rider.z, turned: !rider.turned });
    if (row.trains.has(old.number)) end(old);
    return true;
  }
  // Show the trains near a person, each where it is by now. Return whether anything moved.
  function run(person, dt = 0) {
    let moved = false;
    for (const row of rows) if (row.course && (row.open || shapes)) {
      const t = timeOf(row);
      if (t === undefined) continue;
      const now = Math.floor(t / row.every), numbers = new Set(Array.from({ length: Math.ceil(row.course.total / row.every) + 1 }, (_, i) => now - i));
      if (rider?.train.row === row) numbers.add(rider.train.number);
      for (const number of numbers) {
        let train = row.trains.get(number), at = trainAt(row.course, t - number * row.every);
        const mine = rider && rider.train === train;
        // Whoever was away for longer than the trip gets out at the last stop.
        if (!at && mine && row.open) {
          if (goOn(rider, t - number * row.every - row.course.total)) return run(person, dt);
        }
        if (!at && mine) at = trainAt(row.course, row.course.arrivals.at(-1) + (row.open ? 1e-3 : OPEN + LAST));
        if (at && !mine) {
          const away = place(row, at.s, spot).distanceTo(person);
          // Avoid revealing a train mid-trip beside a lone walker. Some tracks start inside the platform itself.
          if (away > NEAR + (train ? 20 : 0) || !train && !row.open && !sharing && away < 150 && t - number * row.every > dt) at = undefined;
        }
        if (!at) {
          if (train) end(train);
          continue;
        }
        const before = train ??= start(row, number);
        // surface.js asks for the pictures of its trains.
        if (!row.open || mine) moved ||= before.s !== at.s || before.doors !== at.doors;
        if (before.s !== at.s || before.doors !== at.doors) still = false;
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
  const numberOf = (row, number, now = timeOf(row)) => {
    const next = Math.floor(now / row.every) + 1;
    return next - ((next - number) % 256 + 256) % 256;
  };
  const rowOf = id => rows.find(row => row.id === id);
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
      for (const row of [...rows, ...bores]) for (const chunk of row.chunks) {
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
      const inside = (row, wide, high) => {
        const { s, beside, y: rail } = nearest(row, x, z);
        return beside < wide && y > rail - 1 && y < rail + high && s;
      };
      return rows.some(row => !row.open && inside(row, 2, 3.6) !== false) || bores.some(row => {
        const s = inside(row, 2.4, 4.6);
        return s !== false && row.chunks.some(({ from, to }) => s >= from && s <= to);
      }) ? 20 : 0;
    },
    // The outlines of the cars near a point. The list stays the same while they stand.
    walls(point) {
      const near = all().filter(({ body, row }) => body.position.distanceTo(point) < row.half + 100);
      if (still && solids.trains?.length === near.length && solids.trains.every((train, i) => train === near[i])) return solids;
      solids = near.flatMap(train => train.cars.flatMap(({ middle, yaw }, car) => {
        const sin = Math.sin(yaw), cos = Math.cos(yaw), at = (x, z) => [middle.x + x * cos + z * sin, middle.z - x * sin + z * cos], { skin, long } = train.row.stock, lines = [[-skin, -long / 2, skin, -long / 2], [-skin, long / 2, skin, long / 2]];
        // The sides have gaps at the open doors.
        for (const x of [-1, 1]) {
          let from = -long / 2;
          if (!train.row.stock.sealed && train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(train.row, car).toSorted((a, b) => a.z - b.z)) {
            lines.push([x * skin, from, x * skin, z - half]);
            from = z + half;
          }
          lines.push([x * skin, from, x * skin, long / 2]);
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
      if (!sharing && !rider && !waiting && shapes && !all().some(({ row }) => !row.open)) {
        let best = 100;
        for (const row of rows) if (row.course && !row.open) row.stops.forEach(({ at }, i) => {
          const stop = place(row, at, spot), away = Math.hypot(stop.x - person.x, stop.z - person.z);
          if (away >= best || Math.abs(person.y - stop.y - tube.floor) >= 1.6) return;
          best = away;
          waiting = person.clone();
          time = Math.max(0, row.course.arrivals[i] - FIRST);
        });
      }
      stepped = performance.now();
      const moved = run(person, dt);
      // The loudest train is the one to hear. A near one that stands is quieter than one that comes in.
      const loud = ({ train, distance }) => (1 + train.speed) / (1 + distance / 14);
      const [near] = all().map(train => ({ train, distance: rider ? rider.train === train ? 0 : Infinity :
        Math.max(0, Math.min(...train.cars.map(({ middle }) => middle.distanceTo(camera.position))) - train.row.stock.body / 2) })).sort((a, b) => loud(b) - loud(a));
      if (!near || near.distance > 400 || quiet || muted() || document.hidden) sound.hush();
      else {
        sound.play({ travelled: near.train.s, speed: near.train.speed, push: near.train.push, distance: near.distance });
        if (near.train.said) sound.doors(near.train.said);
      }
      return moved;
    },
    // Use the clock of a room, which gives the time in seconds.
    share(clock) { shared = clock; },
    // A train in the open goes on in the menu, also for who is alone.
    get sharing() { return sharing || Boolean(rider?.train.row.open); },
    clock,
    // The tracks in the open and their tunnels, as surface.js reads them.
    add(tracks, tunnels) {
      tracks.forEach((row, i) => Object.assign(row, { id: OPEN_ROWS + i, open: true, chunks: [], trains: new Map() }));
      rows.push(...tracks);
      for (const row of tunnels) {
        for (const chunk of row.chunks) chunk.middle = place(row, (chunk.from + chunk.to) / 2);
        bores.push(row);
      }
      redraw();
    },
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
        if (Math.abs(x) < 3.2 && Math.abs(y) < 1 && Math.abs(z) < train.row.stock.long / 2) return train.row.stock.sealed ? 'Nobody can ride this train yet' : train.stop === stops.length - 1 ? 'This train ends here' : 'To ' + (train.row.to ?? stops.at(-1).name);
      }
      // On a platform, say when the next one comes.
      const tracks = rows.map(row => ({ ...nearest(row, person.x, person.z), row })).filter(({ beside, y, row }) => beside < 7 && Math.abs(person.y - y - row.stock.floor) < 1).sort((a, b) => a.beside - b.beside);
      if (!(tracks[0]?.beside < 3.5)) return '';
      const [{ row, s: along }, ...others] = tracks;
      if (row.open) {
        // Several lines can share a track. Tell of the train that comes first.
        const [next] = tracks.filter(({ beside, row }) => row.open && beside < tracks[0].beside + .5).flatMap(({ row, s }) => {
          const { stops, course, every } = row, stop = stops.findIndex(({ at }) => Math.abs(at - s) < row.half + 10);
          if (stop < 0 || stop === stops.length - 1) return [];
          return { to: row.to, sealed: row.stock.sealed, wait: every - ((timeOf(row) - course.arrivals[stop]) % every + every) % every };
        }).sort((a, b) => a.wait - b.wait);
        return next ? `${next.sealed ? 'Train to' : 'To'} ${next.to} in ${Math.ceil(next.wait)} s` + (next.sealed ? ' · only to look at' : '') : 'Trains end here';
      }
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
    goOn,
    get car() {
      if (!rider) return;
      const { train, car, x, y, z, turned } = rider, { row, row: { stops }, stop, speed, standing, stood, shut } = train, { yaw } = train.cars[car], last = stop === stops.length - 1;
      // turned is whether the train has gone back with the person, so that the front of the car is its back now.
      return { x, y, z, yaw, speed, car, turned: Boolean(turned), row: row.id, number: train.number, at: spot => outside(train.cars[car], spot),
        sign: !standing ? 'Next: ' + (stops[stop]?.name ?? 'the end of the line') : last ? shut === Infinity ? stops[stop].name + ' · the train goes back from here' : stops[stop].name + ' · this train ends here' : stood > shut - WARN ? 'Stand clear of the doors' : stops[stop].name,
        // The place on the platform at the end of the line, for whoever is still in the train when it goes.
        out: stop === stops.length || last && standing && stood >= shut ? platform(row, stops.length - 1, car, z) : undefined };
    },
    // Get in beside somebody who is in a car, if that train is here.
    enter({ row: id, number, car, x, y, z }, person) {
      sharing = Boolean(shared);
      const row = rowOf(id);
      if (!sharing || !row?.course || !shapes && !row.open) return;
      time = shared();
      rider = undefined;
      const full = numberOf(row, number);
      if (car >= row.cars || !trainAt(row.course, timeOf(row) - full * row.every)) return;
      const train = row.trains.get(full) ?? start(row, full);
      // Step aside along the car. walk() moves the person out of what is solid.
      rider = { train, car, x, y, z: z + (z > 0 ? -.6 : .6) };
      run(person);
      return true;
    },
    // Where somebody is who said this about themselves, by the time of this picture. This needs no train that shows.
    spot({ row: id, number, car, x, y, z, facing }) {
      const row = rowOf(id);
      if (!shared || !row?.course) return;
      const now = row.open ? timeOf(row) : sharing && performance.now() - stepped < 100 ? time : shared(), at = trainAt(row.course, now - numberOf(row, number, now) * row.every);
      if (!at || car >= row.cars) return;
      const middle = Object.assign(carOf(row, at.s, car), { floor: row.stock.floor });
      return { point: outside(middle, { x, y, z }), yaw: middle.yaw + facing };
    },
    load,
    // Move the person in the car, round all that is solid there. Return whether the person has stepped out onto the platform.
    walk(dx, dz, y) {
      const { train, car } = rider, steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / .1)), { stock } = train.row, [back, ahead] = stock.ends(car), boxes = [...stock.solid(car), [-2, 2, ahead, ahead + 1], [-2, 2, back - 1, back]];
      for (const x of [-1, 1]) {
        const wall = (from, to) => boxes.push(x > 0 ? [stock.wall, stock.skin, from, to] : [-stock.skin, -stock.wall, from, to]);
        let from = back;
        if (train.doors >= .8 && opens(train, x)) for (const { z, half } of doorsOf(train.row, car).toSorted((a, b) => a.z - b.z)) {
          wall(from, z - half);
          from = z + half;
        }
        wall(from, ahead);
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
      // Where two bodies of a car lean on each other, one walks on into the next one.
      const next = stock.joined(car, rider.z);
      if (next !== undefined) {
        const there = inside(train.cars[next], outside(train.cars[car], rider));
        Object.assign(rider, { car: next, x: there.x, z: there.z });
        return false;
      }
      // A closing door or a sideways step off the sill must leave the person on the platform, clear of the gap.
      const { x, z } = rider;
      if (Math.abs(x) > APRON) return true;
      const closing = train.doors < .8 && Math.abs(x) > (stock.wall + stock.skin) / 2;
      const beside = Math.abs(x) > 1.6 && !doorsOf(train.row, car).some(door => Math.abs(z - door.z) < door.half - BODY);
      if (closing || beside) rider.x = Math.sign(x) * (APRON + .05);
      return closing || beside;
    },
    // How far a person has to duck under the top of a door, from 0 to 1. The roof leaves no room for a higher one.
    get low() { return !rider.train.row.stock.ducks ? 0 : THREE.MathUtils.smoothstep(Math.abs(rider.x), .85, 1.1) * (1 - THREE.MathUtils.smoothstep(Math.abs(rider.x), 1.45, 1.7)); },
    // A seat within reach, as the place of the eyes of who sits there, and the way that it looks, as an angle from the front of the car.
    seat() {
      const { x, z, car, train } = rider, near = train.row.stock.seats(car).map(([x0, x1, z0, z1, ahead]) => ({ x: (x0 + x1) / 2, z: clamp(z, z0 + Math.min(.35, (z1 - z0) / 2), z1 - Math.min(.35, (z1 - z0) / 2)), facing: ahead ? (1 - ahead) * Math.PI / 2 : -Math.sign(x0 + x1) * Math.PI / 2 }))
        .map(seat => ({ ...seat, away: Math.hypot(seat.x - x, seat.z - z) })).sort((a, b) => a.away - b.away)[0];
      return near.away < REACH ? { x: near.x, y: 1.2, z: near.z, facing: near.facing } : undefined;
    },
    // How much of the way from the head to the camera is free. Whoever stands outside in the door has the platform behind.
    room(from, to) {
      const { stock } = rider.train.row, wall = stock.room, [back, ahead] = stock.ends(rider.car);
      if (Math.abs(from.x) > wall) return 1;
      const share = (start, stop, limit) => Math.abs(stop) > limit ? Math.max(0, (Math.sign(stop) * limit - start) / (stop - start)) : 1;
      const free = Math.min(share(from.x, to.x, wall), share(from.z, to.z, to.z > 0 ? ahead - .15 : -back - .15));
      // The ceiling comes down towards the walls.
      const roof = stock.roof(from.x + free * (to.x - from.x));
      return to.y > roof && to.y > from.y ? Math.min(free, Math.max(0, (roof - from.y) / (to.y - from.y))) : free;
    },
    leave() { rider = undefined; },
    onTrack: person => rows.some(row => onTrack(row, person) !== undefined),
    mouths,
    // Call this once the track file is there.
    opened(then) { opened = then; }
  };
}
