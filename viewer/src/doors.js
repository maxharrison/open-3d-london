import * as THREE from 'three';
import { daylight, release, windows } from './materials.js';

// Doors and shopfronts are built in squares of this size near the camera, and dropped behind it.
const SIZE = 96, NEAR = 260, FAR = 320;
const STONE = 0xcfc6b4, GLASS = 0x2a3a42, BRASS = 0xb9975a, STEP = .17;

// Boxes and faces that stand on a wall. Points are metres along the wall, up, and out from it.
function builder() {
  const positions = [], colours = [], glass = [], indices = [], walls = [], colour = new THREE.Color();
  let origin, along, out, base;
  const place = ([s, y, o]) => [origin.x + along.x * s + out.x * o, base + y, origin.y + along.y * s + out.y * o];
  function face(points, shade = 1, pane = 0) {
    const n = positions.length / 3;
    for (const p of points) {
      positions.push(...place(p));
      colours.push(colour.r * shade, colour.g * shade, colour.b * shade);
      glass.push(pane);
    }
    for (let i = 2; i < points.length; i++) indices.push(n, n + i, n + i - 1);
  }
  const front = (s0, s1, y0, y1, o, shade, pane) => face([[s0, y0, o], [s1, y0, o], [s1, y1, o], [s0, y1, o]], shade, pane);
  // Leave out the face against the wall, and the one below unless it can be seen.
  function box(s0, s1, y0, y1, o0, o1, below = false) {
    front(s0, s1, y0, y1, o1);
    face([[s0, y0, o0], [s0, y0, o1], [s0, y1, o1], [s0, y1, o0]]);
    face([[s1, y0, o1], [s1, y0, o0], [s1, y1, o0], [s1, y1, o1]]);
    face([[s0, y1, o1], [s1, y1, o1], [s1, y1, o0], [s0, y1, o0]]);
    if (below) face([[s0, y0, o0], [s1, y0, o0], [s1, y0, o1], [s0, y0, o1]]);
  }
  // Half a ring from one side of an arch to the other, or a filled one.
  function arch(middle, foot, inner, outer, o, shade, pane) {
    const at = (r, k) => [middle + r * Math.cos(k * Math.PI / 10), foot + r * Math.sin(k * Math.PI / 10), o];
    if (!inner) return face([...Array(11).keys()].map(k => at(outer, k)), shade, pane);
    for (let k = 0; k < 10; k++) face([at(inner, k), at(outer, k), at(outer, k + 1), at(inner, k + 1)], shade, pane);
  }
  function column(s, o, radius, height) {
    const at = (k, y) => [s + radius * Math.sin(k * Math.PI / 4), y, o + radius * Math.cos(k * Math.PI / 4)];
    for (let k = 0; k < 8; k++) face([at(k, 0), at(k + 1, 0), at(k + 1, height), at(k, height)]);
    box(s - radius * 1.4, s + radius * 1.4, 0, .14, o - radius * 1.4, o + radius * 1.4);
    box(s - radius * 1.4, s + radius * 1.4, height - .14, height, o - radius * 1.4, o + radius * 1.4);
    const corners = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => place([s + a * radius, 0, o + b * radius]));
    corners.forEach(([x, y, z], i) => {
      const [u, , w] = corners[(i + 1) % 4];
      walls.push([x, z, u, w, y - 1, y + height]);
    });
  }
  return {
    face, front, box, arch, column,
    on(start, end, y) {
      origin = start;
      along = end.clone().sub(start).normalize();
      out = new THREE.Vector2(along.y, -along.x);
      base = y;
    },
    paint: hex => colour.set(Math.abs(hex)),
    mesh(material) {
      const geometry = new THREE.BufferGeometry();
      geometry.setIndex(indices);
      geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
      geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
      geometry.setAttribute('pane', new THREE.Float32BufferAttribute(glass, 1));
      geometry.computeVertexNormals();
      for (const name of ['color', 'pane', 'normal']) geometry.attributes[name].onUpload(release);
      const mesh = new THREE.Mesh(geometry, material);
      mesh.userData.walls = walls;
      return mesh;
    }
  };
}

// A garage door in five long panels, with a frame round it.
function garage({ front, box, paint }, left, right, height, colour, frame) {
  paint(frame);
  // Reach below the ground, which can slope.
  box(left - .08, left, -.4, height, 0, .06);
  box(right, right + .08, -.4, height, 0, .06);
  box(left - .08, right + .08, height, height + .1, 0, .06, true);
  paint(colour);
  front(left, right, -.4, height, .02, .5);
  for (let i = 0; i < 5; i++) front(left, right, i * height / 5 + .015, (i + 1) * height / 5 - .015, .03);
}

// Types are single, double, arched and garage. A shop or a lobby has glass in its doors.
function door(build, [, along, width, height, type, paint, steps, porch], style, glazed) {
  const { face, front, box, arch, column } = build, [wall, , , , , , , , , , , , , , frame] = style;
  const left = along - width / 2, right = along + width / 2;
  if (type === 3) return garage(build, left, right, height, paint, frame);
  const foot = steps * STEP, head = foot + height;
  const trim = Math.abs(style[19] === 4 ? wall : STONE);
  const spring = type === 2 ? head - width / 2 : head, porched = porch === 2 ? Math.min(.95, .6 + .1 * steps) : 0;
  build.paint(STONE);
  // Steps stay within a metre of the wall. Under a porch the top one reaches the columns.
  for (let i = 0, tread = porched ? .28 : Math.min(.3, .9 / steps); i < steps; i++) {
    const side = (porched ? .45 : .2) + .05 * i;
    box(left - side, right + side, -1, foot - i * STEP, 0, porched + (i + 1) * tread);
  }
  build.paint(frame);
  const rim = .09, proud = .07, low = steps ? foot : -.4;
  box(left - rim, left, low, spring, 0, proud);
  box(right, right + rim, low, spring, 0, proud);
  if (type === 2) {
    arch(along, spring, width / 2, width / 2 + rim, proud);
    box(left, right, spring - .05, spring + .03, 0, .05, true);
    build.paint(GLASS);
    arch(along, spring, 0, width / 2, .02, 1, 1);
  } else {
    box(left - rim, right + rim, head + .38, head + .47, 0, proud, true);
    box(left, right, head, head + .06, 0, .05, true);
    box(left - rim, left, head, head + .38, 0, proud);
    box(right, right + rim, head, head + .38, 0, proud);
    build.paint(GLASS);
    front(left, right, head + .06, head + .38, .02, 1, 1);
  }
  const top = type === 2 ? spring - .05 : head, leaves = type === 1 ? 2 : 1, leaf = width / leaves;
  for (let i = 0; i < leaves; i++) {
    const s = left + i * leaf;
    build.paint(paint);
    front(s + .008, s + leaf - .008, low, top, .02);
    if (glazed) {
      build.paint(GLASS);
      front(s + .1, s + leaf - .1, foot + .25, top - .1, .03, 1, 1);
      continue;
    }
    // Two tall panels above two short ones, or one of each on a narrow leaf.
    const across = leaf > .8 ? 2 : 1, wide = (leaf - .12 * (across + 1)) / across;
    for (let k = 0; k < across; k++) for (const [low, high] of [[.2, .85], [1, top - foot - .16]]) {
      const edge = s + .12 + k * (wide + .12);
      front(edge, edge + wide, foot + low, foot + high, .026, .4);
      front(edge + .03, edge + wide - .03, foot + low + .03, foot + high - .03, .032, 1.3);
    }
    // A house door has a brass letter box.
    build.paint(BRASS);
    if (leaves === 1) front(s + leaf / 2 - .13, s + leaf / 2 + .13, foot + .895, foot + .955, .032);
  }
  build.paint(trim);
  if (porch === 1) {
    box(left - .28, right + .28, head + .55, head + .67, 0, .6, true);
    for (const s of [left - .2, right + .1]) box(s, s + .1, head + .25, head + .55, 0, .4, true);
  } else if (porch === 2) {
    const up = head + .5;
    for (const s of [left - .22, right + .22]) {
      column(s, porched - .16, .14, up);
    }
    box(left - .45, right + .45, up, up + .35, 0, porched + .02, true);
    box(left - .52, right + .52, up + .35, up + .45, 0, porched + .09, true);
  }
}

// A sign board across the top of the ground floor, an awning under it, and the low wall under the windows.
// gaps are the stretches of wall that doors take.
function shopfront({ face, box, paint }, length, height, [, sign, awning], frame, stall, gaps) {
  const under = height - .68;
  if (sign >= 0) {
    paint(sign);
    box(0, length, under, height - .08, 0, .12, true);
    paint(frame);
    box(-.06, length + .06, height - .08, height, 0, .2, true);
  }
  if (awning >= 0 && under > 2.6) {
    paint(awning);
    const s0 = .12, s1 = length - .12, out = 1, low = Math.max(2.3, under - .5), hem = low - .18;
    face([[s0, low, out], [s1, low, out], [s1, under, .02], [s0, under, .02]]);
    face([[s0, under, .02], [s1, under, .02], [s1, low, out], [s0, low, out]].map(([s, y, o]) => [s, y - .02, o]), .6);
    face([[s0, hem, out], [s1, hem, out], [s1, low, out], [s0, low, out]], .9);
    face([[s1, hem, out], [s0, hem, out], [s0, low, out], [s1, low, out]].map(([s, y, o]) => [s, y, o - .01]), .6);
    for (const [s, turn] of [[s0, 0], [s1, 1]]) {
      // The cheeks show from both sides.
      const cheek = [[s, low, .02], [s, low, out], [s, under, .02]];
      face(cheek, turn ? .6 : .8);
      face([...cheek].reverse(), turn ? .8 : .6);
    }
  }
  if (stall > 0) {
    paint(frame);
    let from = 0;
    for (const [a, b] of [...gaps.sort((x, y) => x[0] - y[0]), [length, length]]) {
      if (a - from > .1) box(from, a, -.6, stall, 0, .06);
      from = Math.max(from, b);
    }
  }
}

export function setupDoors([styles, rows, , facades, doors], redraw) {
  const group = new THREE.Group(), squares = new Map(), hidden = new Set();
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, polygonOffset: true,
    polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, windows);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float pane;\nvarying float glazed;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nglazed = pane;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float glazed;\nuniform float lit, lamp;')
      .replace('#include <lights_fragment_maps>', daylight + '\niblIrradiance *= vec3(1.18, 1.05, .93);')
      .replace('#include <emissivemap_fragment>', `
        #include <emissivemap_fragment>
        if (glazed > .5) {
          roughnessFactor = .12;
          totalEmissiveRadiance += vec3(.23, .135, .06) * lamp * lit;
        }
      `);
  };
  rows.forEach((row, id) => {
    if (!doors[id] && !row[10]) return;
    const [x, z] = row[0][0], key = Math.floor(x / SIZE) + ',' + Math.floor(z / SIZE);
    if (!squares.has(key)) squares.set(key, { x: (Math.floor(x / SIZE) + .5) * SIZE, z: (Math.floor(z / SIZE) + .5) * SIZE, rows: [] });
    squares.get(key).rows.push(id);
  });
  function build(square) {
    const parts = builder();
    for (const id of square.rows) {
      if (hidden.has(id)) continue;
      const [rings, bottom, top, base, , style, , look, sides, tall, paint, , rise = 0] = rows[id];
      const [, floors, ground] = facades[look], [kind, colour, , , stall] = ground || [];
      // Where each wall starts and ends, with all rings joined.
      const walls = rings.flatMap(ring => {
        const points = [];
        for (let i = 0; i < ring.length; i += 2) points.push(new THREE.Vector2(ring[i], ring[i+1]));
        return points.map((point, i) => [point, points[(i + 1) % points.length]]);
      });
      const list = doors[id] ?? [], eaves = top - rise - base, [, , , , , , , , , , , band, upper] = styles[style];
      // The shader fits the ground floor below the parapet of a low wing too.
      const height = Math.min(floors[0][0] * tall, eaves - (band ? Math.min(upper, eaves * .3) : 0));
      for (const item of list) {
        parts.on(...walls[item[0]], base + item[8]);
        door(parts, item, styles[style], kind === 3 || kind === 4);
      }
      if (paint && bottom <= base && height > 2.4) walls.forEach(([a, b], wall) => {
        const length = a.distanceTo(b);
        if (length < 1.5 || (sides[wall] ?? 'f') !== 'f') return;
        parts.on(a, b, base);
        const gaps = list.filter(item => item[0] === wall).map(([, along, width]) => [along - width / 2 - .1, along + width / 2 + .1]);
        shopfront(parts, length, height, paint, colour, stall, gaps);
      });
    }
    const mesh = square.mesh = parts.mesh(material);
    mesh.userData.kind = 'buildings';
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  function drop(square) {
    square.mesh.removeFromParent();
    square.mesh.geometry.dispose();
    square.mesh = null;
  }
  return {
    group,
    update(eye) {
      let built = 0;
      for (const square of squares.values()) {
        const distance = Math.hypot(square.x - eye.x, square.z - eye.z, eye.y - 20);
        if (square.mesh && distance > FAR) drop(square);
        else if (!square.mesh && distance < NEAR) {
          // Build two a frame, so that a fast plane does not wait for them.
          if (built++ < 2) build(square);
          else return redraw();
        }
        if (square.mesh) square.mesh.castShadow = distance < 140;
      }
    },
    hide(ids) {
      hidden.clear();
      for (const id of ids) hidden.add(id);
      for (const square of squares.values()) if (square.mesh) drop(square);
    }
  };
}
