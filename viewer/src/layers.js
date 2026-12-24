import * as THREE from 'three';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { glassShader, skyShader } from './glass.js';
import { buildingScans, daylight, masonry, release, sky, windows } from './materials.js';
import { roofDetails, roofMaterial, roofShader } from './roofs.js';

// Add a vertex wherever a ring edge crosses a roof crease. Each piece keeps what its wall is, and how far along it starts.
function creaseRing(path, coordinate, creases) {
  return path.flatMap((a, i) => {
    const b = path[(i + 1) % path.length], ca = coordinate(a), cb = coordinate(b);
    const cuts = creases.filter(c => (c - ca) * (c - cb) < 0).map(c => (c - ca) / (cb - ca));
    return [a, ...cuts.sort((x, y) => x - y).map(t =>
      Object.assign(a.clone().lerp(b, t), { side: a.side, wall: a.wall, from: a.distanceTo(b) * t }))];
  });
}

// Split triangles along a crease so each piece lies on one roof plane.
function creaseFaces(faces, coordinate, crease) {
  return faces.flatMap(face => {
    const d = face.map(p => coordinate(p) - crease);
    const side = d.map(x => x > 1e-6 ? 1 : x < -1e-6 ? -1 : 0);
    if (!side.includes(1) || !side.includes(-1)) return [face];
    const cut = (i, j) => face[i].clone().lerp(face[j], d[i] / (d[i] - d[j]));
    const on = side.indexOf(0);
    if (on >= 0) {
      const [a, b, c] = [on, (on + 1) % 3, (on + 2) % 3].map(i => face[i]);
      const m = cut((on + 1) % 3, (on + 2) % 3);
      return [[a, b, m], [a, m, c]];
    }
    const i = [0, 1, 2].find(k => side[k] !== side[(k + 1) % 3] && side[k] !== side[(k + 2) % 3]);
    const [j, k] = [(i + 1) % 3, (i + 2) % 3];
    const ab = cut(i, j), ac = cut(i, k);
    return [[face[i], ab, ac], [ab, face[j], face[k]], [ab, face[k], ac]];
  });
}

// Fit bays across shallow bends and all the pieces of an edge split by roof creases. A front never runs on into a back.
export function wallRuns(path, bay) {
  const edges = path.map((a, i) => path[(i + 1) % path.length].clone().sub(a));
  const lengths = edges.map(edge => edge.length());
  edges.forEach(edge => edge.normalize());
  const corner = i => {
    const last = (i + path.length - 1) % path.length;
    return edges[i].dot(edges[last]) < .97 || path[i].side !== path[last].side;
  };
  const start = Math.max(0, edges.findIndex((_, i) => corner(i)));
  const runs = [];
  for (let j = 0; j < path.length; j++) {
    const i = (start + j) % path.length;
    if (!j || corner(i)) runs.push({ length: 0, indices: [] });
    const run = runs[runs.length - 1];
    run.length += lengths[i];
    run.indices.push(i);
  }
  const result = [];
  for (const run of runs) {
    const scale = Math.round(run.length / bay(path[run.indices[0]].side)) / run.length || 0;
    let offset = 0;
    for (const i of run.indices) {
      result[i] = [offset * scale, (offset + lengths[i]) * scale, scale];
      offset += lengths[i];
    }
  }
  return result;
}

// Merge the footprints into one mesh and keep the roof holes for courtyards.
// Pitched roofs rise from top - rise, along an axis chosen by the generator.
function buildingCell([styles, , plant, facades, doors, , stacks], blocks, facade, rooftop) {
  const details = roofDetails();
  const positions = [], colours = [], uv = [], indices = [];
  const levels = [], openings = [], trims = [], glazing = [], frames = [], finishes = [];
  const colour = new THREE.Color();
  const tint = hex => new THREE.Color(Math.abs(hex));
  const bytes = hex => tint(hex).toArray().map(c => Math.round(255 * c));
  let layout, pane, trim, glass, frame, surface;
  function vertex(p, y, u, v) {
    positions.push(p.x, y, p.y);
    colours.push(colour.r, colour.g, colour.b);
    uv.push(u, v);
    levels.push(...layout);
    openings.push(...pane);
    trims.push(...trim);
    glazing.push(...glass);
    frames.push(...frame);
    finishes.push(...surface);
  }
  // Where each building starts in the two index lists, so that hideRows() can skip it.
  const starts = [];
  for (const [id, block] of blocks) {
    starts.push([indices.length, details.count()]);
    const [rings, bottom, top, base, floors, style, seed, look, sides, tall, , shape, rise = 0, angle = 0, glazed, inset] = block;
    const [wall, covering, bay, ratio, fraction, high, head, , , foot, lower, band, upper, , , width, height, breast, , , , roofScan] = styles[style];
    const back = styles[facades[look]?.[0]];
    let walls = 0;
    let paths = rings.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2, walls++) {
        path.push(Object.assign(new THREE.Vector2(ring[i], ring[i+1]), { side: back && sides[walls] || 'f', wall: walls, from: 0 }));
      }
      return path;
    });
    const eaves = top - rise, outline = paths[0];
    const along = new THREE.Vector2(Math.cos(angle), Math.sin(angle));
    if (!shape) {
      // Align seams, terraces and plant with the longest wall. Join the pieces of a straight one.
      let longest = 0;
      const straight = outline.filter((p, i) => {
        const o = outline.at(i - 1), q = outline[(i + 1) % outline.length];
        return Math.abs((p.x - o.x) * (q.y - p.y) - (p.y - o.y) * (q.x - p.x)) > .02 * o.distanceTo(p) * p.distanceTo(q);
      });
      straight.forEach((p, i) => {
        const q = straight[(i + 1) % straight.length], length = p.distanceTo(q);
        if (length > longest) {
          longest = length;
          along.subVectors(q, p).normalize();
        }
      });
    }
    const across = new THREE.Vector2(-along.y, along.x);
    if (plant[id]) details.units(plant[id], along, across, top, seed);
    if (!shape && Math.abs(floors) >= 4 && band !== 1 && band !== 4 && THREE.ShapeUtils.area(outline) >= 120) {
      for (const path of paths) details.parapet(path, top, p => tint(p.side === 'f' ? wall : back[0]));
    }
    for (let i = 0; i < (stacks[id]?.length ?? 0); i += 4) {
      details.stack(stacks[id].slice(i, i + 4), eaves - .5, top + 1.2, tint((back ?? styles[style])[0]));
    }
    const us = outline.map(p => p.dot(along)), vs = outline.map(p => p.dot(across));
    const [uMin, uMax, vMin, vMax] = [Math.min(...us), Math.max(...us), Math.min(...vs), Math.max(...vs)];
    const mid = (vMin + vMax) / 2, half = (vMax - vMin) / 2;
    const centre = along.clone().multiplyScalar((uMin + uMax) / 2).addScaledVector(across, mid);
    // Gabled, round and skillion roofs are height fields with straight creases.
    let coordinate = p => p.dot(across), creases = [], field = () => 0;
    if (shape === 'skillion') {
      coordinate = p => p.dot(along);
      field = p => rise * (uMax - p.dot(along)) / (uMax - uMin);
    } else if (shape === 'gabled') {
      creases = [mid];
      field = p => rise * (1 - Math.abs(p.dot(across) - mid) / half);
    } else if (shape === 'round') {
      creases = [1, 2, 3, 4, 5, 6, 7].map(k => mid + half * Math.cos(k * Math.PI / 8));
      field = p => rise * Math.sqrt(Math.max(0, 1 - ((p.dot(across) - mid) / half) ** 2));
    }
    paths = paths.map(path => creaseRing(path, coordinate, creases));
    const lift = p => eaves + field(p);
    const finish = hex => colour.copy(tint(hex)).multiplyScalar(hex < 0 ? .87 + seed / 1000 : 1);
    // A front with a facade measures its floors from the street, so that parts line up. Others start at their own foot.
    const origin = look < 0 ? Math.max(base, bottom) : base, span = Math.max(0, (glazed ? top : eaves) - origin);
    const end = span - (band ? Math.min(upper, span * .3) : 0);
    // Rustication, shopfronts, lobbies and loading bays take the first storey.
    const ground = bottom <= base && lower > 0 && foot >= 2;
    let start = bottom > base ? 0 : Math.min(lower, end * .4);
    if (ground) start = floors === 1 ? end : Math.min(lower, end * .65);
    let pitch = (end - start) / Math.max(1, floors - Number(ground));
    if (floors < 0) {
      pitch = (end + bottom - base) / -floors;
      start = end - Math.floor(end / pitch + .0001) * pitch;
    }
    const row = Math.max(.01, ground && floors === 1 ? start : pitch);
    // A single register on a tall nave still needs room for piers between arches.
    const natural = head === 1 ? Math.min(fraction, 2 * bay / row) : fraction;
    const h = height ? Math.min(.96, height / row) : natural;
    const sill = breast >= 0 ? Math.min(1 - h, breast / row) : (1 - h) * (high ? .88 : .5);
    function setPane(scale) {
      if (look >= 0) {
        // The bay in metres, the plinth and the foot of the wall. The table holds the windows.
        const under = Math.max(0, Math.round((bottom - base) * 20));
        pane = [scale && Math.min(255, Math.round(32 / scale)), Math.min(255, Math.round(lower * 100)), under >> 8, under & 255];
        return;
      }
      const fits = scale && row >= 1.5 && width * scale < 1 && h >= .004;
      const w = ratio && fits ? Math.min(head === 1 && !width ? .44 : .94, width ? width * scale : ratio / h) : 0;
      pane = [Math.round(w * 255), Math.round(h * 255), Math.round(sill * 255), head];
    }
    // Set the colours and the layout for one side of the building.
    function dress(side, scale) {
      const front = side === 'f', [paint, , , , , , , cols, panes, foot, , band, , glassColour, frameColour, , , , stoneTrim, scan, curtain]
        = front ? styles[style] : back;
      glass = [...bytes(glassColour), 255];
      frame = [...bytes(frameColour), stoneTrim * 255];
      surface = [scan, seed, curtain, Number(bottom <= base)];
      finish(paint);
      if (paint < 0) {
        const warmth = (seed % 17 - 8) * .004;
        colour.r *= 1 + warmth;
        colour.b *= 1 - warmth;
      }
      layout = look < 0 ? [start, end, span, Math.max(.01, pitch)] : [tall, front ? end : span, span, -1 - look - (front ? 0 : facades.length)];
      trim = look < 0 ? [bottom > base ? 0 : foot, band, cols, panes] : [bottom > base ? 0 : foot, band, cols * 16 + panes, 0];
      setPane(side === 'p' ? 0 : scale);
      if (!front) pane[1] = 0;
    }
    const v0 = bottom - origin, runs = paths.map(path => wallRuns(path, side => side === 'f' ? bay : back[2]));
    paths.forEach((path, j) => {
      for (let i = 0; i < path.length; i++) {
        const a = path[i], b = path[(i + 1) % path.length], ya = lift(a), yb = lift(b);
        if (Math.max(ya, yb) <= bottom + .01) continue;
        const [u, next, scale] = runs[j][i];
        dress(a.side, scale);
        // A piece of wall can leave out the ground floor window of one bay, so cut it after each bay with a door.
        const bays = new Set();
        for (const [wall, along, across] of doors[id] ?? []) {
          if (wall !== a.wall || !scale) continue;
          const at = u + (along - a.from) * scale, half = Math.max(0, across * scale / 2 - .02);
          for (let bay = Math.floor(at - half); bay <= Math.floor(at + half); bay++) if (bay >= Math.floor(u) && bay < next) bays.add(bay);
        }
        const cuts = [...bays].sort((x, y) => x - y);
        let t0 = 0;
        for (let k = 0; k < Math.max(1, cuts.length); k++) {
          const t1 = k + 1 < cuts.length ? (cuts[k] + 1 - u) / (next - u) : 1;
          if (cuts.length) trim = [...trim.slice(0, 3), Math.min(255, cuts[k] + 1)];
          const c = t0 ? a.clone().lerp(b, t0) : a, d = t1 < 1 ? a.clone().lerp(b, t1) : b;
          const yc = ya + (yb - ya) * t0, yd = ya + (yb - ya) * t1, uc = u + (next - u) * t0, ud = u + (next - u) * t1;
          // Face walls outwards for shadow casting. Driving reads this corner order.
          const n = positions.length / 3;
          vertex(c, bottom, uc, v0); vertex(d, bottom, ud, v0); vertex(d, yd, ud, yd - origin); vertex(c, yc, uc, yc - origin);
          indices.push(n, n+2, n+1, n, n+3, n+2);
          t0 = t1;
        }
      }
    });
    // Party walls of a mansard stand upright to the top of the roof.
    const flat = shape === 'mansard' && inset.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2) path.push(new THREE.Vector2(ring[i], ring[i+1]));
      return path;
    });
    if (flat) paths.forEach((path, j) => path.forEach((a, i) => {
      if (a.side !== 'p') return;
      const k = (i + 1) % path.length, b = path[k], [u, next] = runs[j][i], n = positions.length / 3;
      dress('p', 0);
      vertex(a, eaves, u, eaves - origin); vertex(b, eaves, next, eaves - origin);
      vertex(flat[j][k], top, next, top - origin); vertex(flat[j][i], top, u, top - origin);
      indices.push(n, n+2, n+1, n, n+3, n+2);
    }));
    const axis = along.angle();
    dress('f', 1 / bay);
    if (!glazed) {
      finish(covering);
      surface = [roofScan, seed, 0, 0];
      pane = trim = [0, 0, 0, 0];
      layout = [1, 1, 1, axis];
    }
    // Glazed roofs keep the facade, with bays in -1 - u so roof UVs stay negative.
    const roofVertex = (p, y, u = 0) => glazed ? vertex(p, y, -1 - u, y - origin) : vertex(p, y, -1, -1);
    const roof = (a, b, c, ya, yb, yc, ua, ub, uc) => {
      const n = positions.length / 3;
      roofVertex(a, ya, ua); roofVertex(c, yc, uc); roofVertex(b, yb, ub);
      indices.push(n, n+1, n+2);
    };
    if (flat) {
      paths.forEach((path, j) => path.forEach((a, i) => {
        if (a.side === 'p') return;
        const k = (i + 1) % path.length;
        roof(a, path[k], flat[j][k], eaves, eaves, top, 0, 0, 0);
        roof(a, flat[j][k], flat[j][i], eaves, top, top, 0, 0, 0);
      }));
      // Slates would slide off the flat part, so it is bitumen.
      finish(0x55585a);
      surface = [2, seed, 0, 0];
      const points = flat.flat();
      for (const face of THREE.ShapeUtils.triangulateShape(flat[0], flat.slice(1))) roof(...face.map(i => points[i]), top, top, top, 0, 0, 0);
    } else if (shape === 'dome') {
      // Shrink the outline towards its centre along a quarter circle.
      const bands = glazed ? 16 : 6, ring = (p, k) => centre.clone().lerp(p, Math.cos(k * Math.PI / 2 / bands));
      const height = k => eaves + rise * Math.sin(k * Math.PI / 2 / bands);
      for (let k = 0; k < bands; k++) {
        outline.forEach((a, i) => {
          const b = outline[(i + 1) % outline.length], [u, next] = runs[0][i];
          roof(ring(a, k), ring(b, k), ring(b, k + 1), height(k), height(k), height(k + 1), u, next, next);
          if (k < bands - 1) roof(ring(a, k), ring(b, k + 1), ring(a, k + 1), height(k), height(k + 1), height(k + 1), u, next, u);
        });
      }
    } else if (shape === 'pyramidal' || shape === 'hipped') {
      // Slope each edge up to the nearer end of a ridge, a point for pyramids.
      const length = shape === 'hipped' ? Math.max(0, (uMax - uMin - vMax + vMin) / 2) : 0;
      const ends = [-length, length].map(d => centre.clone().addScaledVector(along, d));
      const end = p => ends[+(p.dot(along) > centre.dot(along))];
      outline.forEach((a, i) => {
        const b = outline[(i + 1) % outline.length], ea = end(a), eb = end(b), [u, next] = runs[0][i];
        roof(a, b, eb, eaves, eaves, top, u, next, (u + next) / 2);
        if (length && ea !== eb) roof(a, eb, ea, eaves, top, top, u, u, u);
      });
    } else {
      const points = paths.flat();
      let faces = THREE.ShapeUtils.triangulateShape(paths[0], paths.slice(1)).map(f => f.map(i => points[i]));
      for (const crease of creases) faces = creaseFaces(faces, coordinate, crease);
      // Interpolate distance only to real roof edges, never to triangulation seams.
      const next = new Map();
      for (const path of paths) path.forEach((p, i) => next.set(p, path[(i + 1) % path.length]));
      for (const face of faces) {
        if (glazed) {
          // Count bays along the level edge of each sloping face.
          const u = p => (shape === 'skillion' ? p.dot(across) - vMin : p.dot(along) - uMin) / bay;
          roof(face[0], face[1], face[2], lift(face[0]), lift(face[1]), lift(face[2]), u(face[0]), u(face[1]), u(face[2]));
          continue;
        }
        const distances = face.map(() => [1, 1, 1, axis]);
        for (let i = 0; i < 3; i++) {
          const j = (i + 1) % 3, k = (i + 2) % 3;
          const a = face[i], b = face[j], c = face[k];
          if (next.get(a) !== b) continue;
          distances[i][k] = distances[j][k] = 0;
          distances[k][k] = Math.abs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) / a.distanceTo(b);
        }
        const n = positions.length / 3;
        indices.push(n, n+1, n+2);
        for (const i of [0, 2, 1]) {
          layout = distances[i];
          vertex(face[i], lift(face[i]), -1, -1);
        }
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setIndex(indices);
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setAttribute('levels', new THREE.Float32BufferAttribute(levels, 4));
  geometry.setAttribute('opening', new THREE.Uint8BufferAttribute(openings, 4));
  geometry.setAttribute('trim', new THREE.Uint8BufferAttribute(trims, 4));
  geometry.setAttribute('glazing', new THREE.Uint8BufferAttribute(glazing, 4, true));
  geometry.setAttribute('frameTint', new THREE.Uint8BufferAttribute(frames, 4, true));
  geometry.setAttribute('finish', new THREE.Uint8BufferAttribute(finishes, 4));
  geometry.computeVertexNormals();
  for (const [name, attribute] of Object.entries(geometry.attributes)) {
    if (name !== 'position') attribute.onUpload(release);
  }
  const buildings = new THREE.Mesh(geometry, facade);
  starts.push([indices.length, details.count()]);
  buildings.userData.rows = Uint32Array.from(blocks, ([id]) => id);
  buildings.userData.starts = starts;
  // Chimneys stop a plane.
  buildings.userData.stacks = details.stacks;
  buildings.add(details.mesh(rooftop));
  return buildings;
}

// Draw a cell without some of its buildings. Their walls still stop the car.
export function hideRows(cell, hidden) {
  const { rows, starts } = cell.userData;
  [cell, cell.children[0]].forEach((mesh, k) => {
    const material = [mesh.material].flat()[0];
    mesh.geometry.clearGroups();
    let from = 0;
    rows.forEach((id, i) => {
      if (!hidden.has(id)) return;
      if (starts[i][k] > from) mesh.geometry.addGroup(from, starts[i][k] - from, 0);
      from = starts[i+1][k];
    });
    if (from) mesh.geometry.addGroup(from, starts.at(-1)[k] - from, 0);
    mesh.material = from ? [material] : material;
  });
}

// One row of numbers per facade for the wall shader. First comes the ground floor's kind, wall scan and colour, then
// where the second to ninth runs of equal floors start, then two pixels per run. Heights are shares of the front's.
export function facadeTable(fronts, styles) {
  // The backs follow in the same order, with smaller, square windows in the same places and a plain ground floor.
  const facades = [...fronts, ...fronts.map(([style, floors]) => {
    const [, , bay, across, high] = styles[style];
    return [style, floors.map(([share, width, height, sill]) =>
      [share, width > bay ? .6 * bay : width * across, height * high, sill + height * (1 - high) / 2, 0]), 0];
  })];
  const runs = facades.map(([, floors]) => {
    const list = [];
    let at = 0;
    floors.forEach(([share, ...window], level) => {
      // The ground floor keeps its own run.
      const last = list.length > 1 && list.at(-1).floor;
      if (!last || [share, ...window].some((value, i) => value !== last[i])) list.push({ at, level, floor: [share, ...window] });
      at += share;
    });
    return list;
  });
  const width = 4 + 2 * Math.max(1, ...runs.map(list => list.length)), data = new Float32Array(4 * width * Math.max(1, facades.length));
  const colour = new THREE.Color();
  facades.forEach(([, , ground], i) => {
    const [kind, paint, scan] = ground || [0, -1, 0], row = 4 * width * i;
    data.set([kind, scan, Number(paint >= 0), 0, ...colour.set(Math.max(0, paint)).toArray(), 0], row);
    data.set([1, 2, 3, 4, 5, 6, 7, 8].map(k => runs[i][k]?.at ?? 2), row + 8);
    runs[i].forEach(({ at, level, floor: [share, across, tall, sill, head] }, k) => {
      data.set([at, share, across, tall, sill, head, level, 0], row + 16 + 8 * k);
    });
  });
  const table = new THREE.DataTexture(data, width, data.length / width / 4, THREE.RGBAFormat, THREE.FloatType);
  table.needsUpdate = true;
  return table;
}

function facadeMaterial(facades) {
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true, side: THREE.DoubleSide, shadowSide: THREE.BackSide, roughness: .82
  });
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, buildingScans, windows, sky, { facades: { value: facades } });
    const varyings = `
      varying vec3 facade, eye;
      varying vec4 bands, pane, detail, surface;
      varying vec3 glass;
      varying vec4 frame;
    `;
    shader.vertexShader = varyings + `
      attribute vec4 levels, opening, trim, finish;
      attribute vec3 glazing;
      attribute vec4 frameTint;
    ` + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      // Project onto the wall tangent in metres, independently of the fitted bay count.
      vec3 along = vec3(-normal.z, 0.0, normal.x);
      vec3 view = cameraPosition - position;
      facade = vec3(uv, dot(position, along));
      eye = vec3(dot(view, along), view.y, dot(view, normal));
      if (uv.x < 0.0 && finish.z > .5) facade.x = -1.0 - uv.x;
      if (facade.x < 0.0) {
        // Project world metres onto the roof plane, with tile courses along the ridge.
        vec3 u = length(along) > .01 ? normalize(along) : vec3(cos(levels.w), 0.0, sin(levels.w));
        eye.xy = vec2(dot(position, u), dot(position, cross(normal, u)));
      }
      surface = finish;
      bands = levels;
      pane = vec4(opening.xyz / 255.0, opening.w);
      detail = trim;
      glass = glazing;
      frame = frameTint;
    `);
    shader.fragmentShader = varyings + `
      uniform sampler2D brick, stone, concrete, render;
      uniform sampler2D ballast, felt, terrace, sedum, slate, clay;

      uniform highp sampler2D facades;
      // The wall scan here, for the light in the shade.
      float shaded = 0.0;
      uniform float lit, lamp;
      ${skyShader}
      ${glassShader}

      float paneHash(vec2 id) {
        vec3 q = fract(id.xyx * vec3(.1031, .1030, .0973));
        q += dot(q, q.yzx + 33.33);
        return fract((q.x + q.y) * q.z);
      }

      ${masonry}

      // The rise of a head follows the window's width, so that tall windows keep their shape.
      vec2 openingEdge(vec2 p, float head, vec2 span) {
        vec2 d = abs(p);
        float rise = min(.5, span.x / span.y);
        if (head > 3.5) d.y = max(d.y, p.y + min(.5, .8 * rise) * (d.x + 2.0 * p.x * p.x));
        else if (head > 2.5) d.y = max(d.y, p.y + .6 * rise * p.x * p.x);
        else if (head > 1.5) d.y = length(p);
        else if (head > .5) d.y = max(d.y, length(vec2(p.x, max(0.0, p.y - .5 + .5 * rise) / rise)));
        return .5 - d;
      }
    ` + shader.fragmentShader.replace('#include <lights_fragment_maps>', daylight + `
      // Blue skylight turns pale paint grey in the shade. Warm it, as the street opposite would.
      if (shaded > 3.5) iblIrradiance *= vec3(1.18, 1.05, .93);
      else if (shaded > .5 && shaded < 1.5) {
        // Brick goes almost black. Give it more light from the street, but none where the sun already reaches.
        vec3 sunlit = reflectedLight.directDiffuse / max(material.diffuseContribution, vec3(.001));
        iblIrradiance *= mix(vec3(1.95, 1.9, 1.85), vec3(1), smoothstep(0.0, .25, max(sunlit.r, sunlit.g)));
      }
    `).replace('#include <normal_fragment_maps>', `
      #include <normal_fragment_maps>
      // eye.x also runs along the wall, but stays small near the camera. facade.z is too large to be exact.
      vec3 pixel = max(fwidth(vec3(facade.xy, eye.x)), vec3(.0001));
      float y = facade.y;
      if (facade.x < 0.0) {
        ${roofShader}
      } else {
        float base = detail.x, top = detail.y, seed = surface.y / 255.0;
        bool ground = y < bands.x, curtain = surface.z > .5;
        // The floor at this height: its number, where it starts, how tall it is, and its window.
        float level = 0.0, from = ground ? 0.0 : bands.x, pitch = ground ? bands.x : bands.w;
        vec2 size = pane.xy;
        float sill = pane.z, head = pane.w, scan = surface.x;
        vec2 divisions = detail.zw;
        if (bands.w < 0.0) {
          int row = int(-bands.w - .5);
          vec4 street = texelFetch(facades, ivec2(0, row), 0);
          float share = clamp(y / bands.x, 0.0, .9999);
          // Count the runs that start below here. A loop over them takes half as long again to draw a street.
          int i = int(dot(step(texelFetch(facades, ivec2(2, row), 0), vec4(share)) + step(texelFetch(facades, ivec2(3, row), 0), vec4(share)), vec4(1)));
          vec4 run = texelFetch(facades, ivec2(4 + 2 * i, row), 0), more = texelFetch(facades, ivec2(5 + 2 * i, row), 0);
          float above = floor((share - run.x) / run.y + .0001);
          level = more.z + above;
          pitch = run.y * bands.x;
          from = (run.x + above * run.y) * bands.x;
          // A low wing squeezes the ground floor under its own roof.
          if (level < .5) pitch = min(pitch, bands.y);
          float bay = pane.x * 7.96875, foot = (pane.z * 65280.0 + pane.w) * .05;
          // Leave out a window that the wall's own foot or top would cut.
          bool complete = from + pitch * more.x > foot && from + pitch * (more.x + run.w) < bands.y;
          size = complete && bay > 0.0 ? vec2(run.z < bay * .97 ? run.z / bay : 1.02, run.w) : vec2(0);
          sill = more.x;
          head = more.y;
          divisions = vec2(floor(detail.z / 16.0 + .01), mod(detail.z + .01, 16.0));
          // The door hides this window.
          if (level < .5 && abs(floor(facade.x) + 1.0 - detail.w) < .5) size.x = 0.0;
          ground = i == 0 && street.x > 1.5;
          base = street.x;
          if (ground && street.z > 0.0) {
            diffuseColor.rgb = texelFetch(facades, ivec2(1, row), 0).rgb;
            scan = street.y;
          }
        }
        bool trimStone = frame.a > .5 && (ground || y >= bands.y);
        if (trimStone) scan = 2.0;
        shaded = scan;
        float footprint = max(pixel.z, pixel.y);
        float nearWall = 1.0 - smoothstep(.12, .65, footprint);
        vec3 finish = vec3(1, 0, 0);
        if (scan > .5 && nearWall > 0.0) {
          // Fit whole courses into a storey. The brick scan has 30 courses, the ashlar five.
          vec2 metres = vec2(facade.z + seed * 13.0, y - from);
          if (scan < 2.5) {
            float course = scan < 1.5 ? .075 : .6;
            float storey = max(course, pitch);
            metres.y *= floor(storey / course + .5) * course / storey;
          }
          if (scan < 1.5) finish = masonry(brick, metres / 2.25, .529, 3.6);
          else if (scan < 2.5) finish = masonry(stone, metres / 3.0, .559, 4.7);
          else if (scan < 3.5) finish = masonry(concrete, metres / 2.0, .434, 3.8);
          else finish = masonry(render, metres, .494, .3) * vec3(1, .15, .15);
          finish = mix(vec3(1, 0, 0), finish, nearWall);
          // Broad stains keep one wall from looking the same all over.
          finish.x *= 1.0 + (scan < 3.5 ? 1.3 : .35) * nearWall * (texture2D(render, vec2(facade.z + seed * 71.0, y) / 8.7).r - .494);
        }
        if (trimStone) diffuseColor.rgb = vec3(.67,.60,.5);
        diffuseColor.rgb *= finish.x;
        roughnessFactor += (seed - .5) * .12;
        // Painted plaster stays smooth and clean.
        float grime = scan > 3.5 ? .4 : 1.0;
        float dirt = .32 * surface.w * (1.0 - smoothstep(0.0, 2.3, y));
        float streak = nearWall * paneHash(vec2(floor(facade.z * 7.0), surface.y));
        if (top > .5 && y < bands.y) dirt += (.08 + .14 * streak) * (1.0 - smoothstep(0.0, .85, bands.y - y));
        diffuseColor.rgb *= 1.0 - dirt * grime;
        if (y >= bands.y && y < bands.z) {
          // Parapet, cornice, fascia or cap.
          float t = (y - bands.y) / (bands.z - bands.y);
          float shade = top < 1.5 ? .88 : top < 2.5 ? (t < .3 ? .66 : 1.22) : top < 3.5 ? .65 : 1.14;
          // A brick front has a stone cornice, near and far.
          if (bands.w < 0.0 && top > 1.5 && top < 2.5 && scan < 1.5 && scan > .5) diffuseColor.rgb = vec3(.69, .64, .55);
          diffuseColor.rgb *= shade;
        } else if (y < bands.y) {
          if (ground) {
            if (base < 1.5) diffuseColor.rgb *= base < .5 ? .92 : .73;
            else if (base < 2.5) diffuseColor.rgb *= mix(1.0, .86 + .22 * smoothstep(.04, .12, fract(y / .55)), nearWall);
            else diffuseColor.rgb *= base < 3.5 ? .73 : base < 4.5 ? .58 : .45;
          } else if (bands.w < 0.0 && y < pane.y * 2.55) diffuseColor.rgb *= base < .5 ? .92 : .73;
          if (size.x > 0.0 && (!ground || (base > 1.5 && y >= 0.0))) {
            vec2 cell = vec2(facade.x, level + (y - from) / pitch);
            vec2 fw = pixel.xy / vec2(1.0, pitch);
            if (ground && bands.w > 0.0) {
              if (base < 2.5) size.y = .72;
              else size = base < 3.5 ? vec2(.9,.79) : base < 4.5 ? vec2(.8,.87) : vec2(.72,.35);
              sill = base > 4.5 ? .54 : (1.0 - size.y) * .5;
            }
            float fade = 1.0 - smoothstep(.16, .5, max(fw.x, fw.y));
            float close = 1.0 - smoothstep(.035, .18, footprint);
            vec2 span = size * vec2(pixel.z / pixel.x, pitch);
            vec2 p = (fract(cell) - vec2(.5, sill + size.y * .5)) / size;
            vec2 edge = openingEdge(p, head, span) * span;
            vec2 aa = .5 * pixel.zy;
            vec2 mask = smoothstep(-aa, aa, edge);
            float coverage = mix(size.x * size.y, mask.x * mask.y, fade);
            if (curtain) {
              // Dark insulated spandrels cover the floor slabs behind the glass.
              float slab = 1.0 - smoothstep(.16 - fw.y, .16 + fw.y, fract(cell.y));
              coverage *= 1.0 - mix(.12, slab, fade);
              diffuseColor.rgb = mix(diffuseColor.rgb, glass * .38, .9);
              roughnessFactor = .42;
            } else if (head < 1.5 || head > 2.5) {
              float below = -(p.y + .5) * span.y;
              float ledge = smoothstep(-.09 - aa.x, -.09 + aa.x, edge.x) * close;
              float drip = step(0.0, below) * (1.0 - smoothstep(.0, .55, below));
              diffuseColor.rgb *= 1.0 - ledge * drip * grime * (.1 + .24 * streak);
              float lip = smoothstep(-aa.y, aa.y, below) - smoothstep(.095 - aa.y, .095 + aa.y, below);
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.57,.53,.45) * finish.x, ledge * lip);
            }

            // The rear opening slides behind the jambs as the camera moves.
            vec2 slope = clamp(eye.xy / max(abs(eye.z), .01), -2.5, 2.5);
            vec2 back = p - slope * (curtain ? .025 : .15) * close / span;
            vec2 inset = openingEdge(back, head, span) * span;
            vec2 reveal = smoothstep(-aa, aa, inset);
            vec2 grid = (back + .5) * divisions;
            vec2 bars = abs(fract(grid + .5) - .5) * span / divisions;
            vec2 clear = smoothstep(.018 - aa, .018 + aa, bars) * smoothstep(.055 - aa, .055 + aa, inset);
            float glazing = mix(1.0, clear.x * clear.y, close);
            vec2 id = floor(cell) * divisions + floor(grid) + vec2(surface.y, ground ? -12.0 : 0.0);
            float rand = paneHash(id);
            // Lamps and blinds belong to a whole window, whatever its glazing bars.
            vec2 whole = floor(cell) + vec2(surface.y, ground ? -12.0 : 0.0);
            float lamps = paneHash(whole + 5.0), blind = paneHash(whole + 23.0);
            float shade = smoothstep(.0, .16, min(inset.x, (.5 - back.y) * span.y));
            float blindEdge = (back.y + .5 - lamps * .8) * span.y;
            float blinds = smoothstep(.82, .86, blind) * smoothstep(-aa.y, aa.y, blindEdge);
            float slats = 1.0 + .21 * sin(blindEdge * 120.0) * (1.0 - smoothstep(.015, .03, pixel.y));
            // Far away, spread the light of the lamps over every pane.
            float glow = mix(lit * (curtain ? .25 : .5), step(1.0 - lit * (curtain ? .6 : 1.0), lamps) * (.35 + .65 * paneHash(whole + 7.0)), fade);
            float paneMask = coverage * glazing * mix(1.0, reveal.x * reveal.y, close);

            if (paneMask > .004) {
              // Each pane sits at a slightly different angle, so reflections break from one to the next.
              vec3 sight = normalize(eye);
              vec3 ray = vec3(-sight.xy, max(sight.z, .02));
              ray.xy += (vec2(rand, paneHash(id + 41.0)) - .5) * (curtain ? .035 : .06) * fade;
              ray = normalize(ray);
              vec3 outward = inverseTransformDirection(vNormal, viewMatrix);
              // A block that stands on another starts its own heights at 0, so work from sea level there.
              float street = surface.w > .5 ? y : cameraPosition.y - eye.y - 13.0;
              vec3 mirrored = reflection(ray, normalize(vec3(-outward.z, 0, outward.x) * ray.x + vec3(0, ray.y, 0) + outward * ray.z),
                outward, vec2(facade.z, street), surface.y, footprint);
              float shine = curtain ? .28 : .13;
              shine += (1.0 - shine) * pow(1.0 - min(1.0, abs(sight.z)), 5.0);
              // Offices share a room behind three bays. Other windows have one each.
              float bays = curtain ? 3.0 : 1.0, metres = pixel.z / pixel.x;
              vec2 house = vec2(floor(facade.x / bays), floor(cell.y));
              float use = paneHash(house + surface.y);
              vec3 inside = vec3(.05);
              if (fade > 0.0) inside = mix(inside, room(vec2(mod(facade.x, bays) * metres, fract(cell.y) * pitch), slope,
                vec3(bays * metres, pitch, 3.5 + 4.0 * use), use, step(.5, use)), fade);
              // Up close, a lit window shows the shapes in its room.
              glow *= mix(1.0, clamp(dot(inside, vec3(4.0)), .3, 1.5), close);
              vec3 stain = glass / max(max(glass.r, glass.g), max(glass.b, .01));
              inside *= mix(vec3(1), stain, curtain ? .85 : .25) * (1.0 - blinds * fade);
              mirrored *= mix(vec3(1), stain, curtain ? .45 : .1);
              totalEmissiveRadiance += paneMask * (mix(inside, mirrored, shine) + vec3(.23,.135,.06) * lamp * glow);
            }
            vec3 window = mix(frame.rgb, vec3(.38,.35,.29) * slats * .7 * blinds * fade, glazing) * mix(1.0, .48 + .52 * shade, close);
            vec3 jamb = diffuseColor.rgb * (back.y < -.5 ? 1.18 : .32);
            diffuseColor.rgb = mix(diffuseColor.rgb, mix(jamb, window, mix(1.0, reveal.x * reveal.y, close)), coverage);
            roughnessFactor = mix(roughnessFactor, .09 + .065 * rand * fade, paneMask);
            metalnessFactor = 0.0;
            finish.yz *= 1.0 - coverage;
          }
        }
        vec3 up = viewMatrix[1].xyz;
        normal = normalize(normal + .55 * (cross(vNormal, up) * finish.y + up * finish.z) * faceDirection);
      }
    `);
  };
  return material;
}

// One mesh per 512 m cell, so that buildings out of view are skipped.
export function buildingLayer(tiles) {
  const [styles, rows, , facades, doors] = tiles;
  const size = 512;
  // A door on a corner has no distance along its wall. Stand it just beside the corner.
  for (const door of Object.values(doors).flat()) door[1] ||= door[2] / 2 + .3;
  const cells = new Map();
  for (const [id, block] of rows.entries()) {
    const [x, z] = block[0][0];
    const key = `${Math.floor(x / size)},${Math.floor(z / size)}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push([id, block]);
  }
  const group = new THREE.Group(), facade = facadeMaterial(facadeTable(facades, styles)), rooftop = roofMaterial();
  for (const blocks of cells.values()) group.add(buildingCell(tiles, blocks, facade, rooftop));
  return group;
}

// An irregular crown. The displaced position is a smooth normal for the corners that faces repeat.
function crownGeometry(detail) {
  const crown = new THREE.IcosahedronGeometry(1, detail);
  const p = crown.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const r = 1 + .13 * Math.sin(x * 15 + y * 8 + z * 13);
    p.setXYZ(i, x * r, y * r, z * r);
  }
  crown.setAttribute('normal', p.clone());
  crown.normalizeNormals();
  crown.deleteAttribute('uv');
  return mergeVertices(crown);
}

// A trunk and overlapping crowns, in 400 m cells so that trees out of view are skipped and distant ones are simple.
export function treeLayer(rows) {
  const size = 400;
  const group = new THREE.Group();
  const stem = new THREE.CylinderGeometry(.65, 1, 1, 7);
  const bark = new THREE.MeshStandardMaterial({ color: new THREE.Color(0x65503b) });
  const near = crownGeometry(2), far = crownGeometry(1), blob = crownGeometry(0);
  const foliage = new THREE.MeshStandardMaterial({ roughness: 1 });
  foliage.onBeforeCompile = shader => {
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 leafPosition;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        leafPosition = (modelMatrix * instanceMatrix * vec4(transformed, 1.0)).xyz;`);
    // Clumps of light and dark leaves, fading out before they are smaller than a pixel.
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 leafPosition;
        float leafHash(vec3 p) {
          p = fract(p * .1031);
          p += dot(p, p.zyx + 31.32);
          return fract((p.x + p.y) * p.z);
        }
        float leafNoise(vec3 p) {
          vec3 i = floor(p), f = smoothstep(0.0, 1.0, fract(p));
          vec4 a = vec4(leafHash(i), leafHash(i + vec3(0, 1, 0)), leafHash(i + vec3(0, 0, 1)), leafHash(i + vec3(0, 1, 1)));
          vec4 b = vec4(leafHash(i + vec3(1, 0, 0)), leafHash(i + vec3(1, 1, 0)), leafHash(i + vec3(1, 0, 1)), leafHash(i + 1.0));
          vec4 x = mix(a, b, f.x);
          vec2 y = mix(x.xz, x.yw, f.y);
          return mix(y.x, y.y, f.z);
        }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float leafPixel = length(fwidth(leafPosition));
        float leaf = (leafNoise(leafPosition * 1.7) - .5) * (1.0 - smoothstep(.2, .6, leafPixel))
          + (leafNoise(leafPosition * 6.0) - .5) * (1.0 - smoothstep(.05, .17, leafPixel));
        diffuseColor.rgb *= 1.0 + 1.1 * leaf;`);
  };
  const transform = new THREE.Object3D(), colour = new THREE.Color();
  function place(mesh, index, x, y, z, radius, height, angle) {
    transform.position.set(x, y, z);
    transform.rotation.y = angle;
    transform.scale.set(radius, height, radius);
    transform.updateMatrix();
    mesh.setMatrixAt(index, transform.matrix);
  }
  const cells = new Map();
  for (const row of rows) {
    const key = `${Math.floor(row[0] / size)},${Math.floor(row[1] / size)}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(row);
  }
  for (const [key, trees] of cells) {
    const [cx, cz] = key.split(',').map(i => (+i + .5) * size);
    const trunk = new THREE.InstancedMesh(stem, bark, trees.length);
    const leaves = new THREE.InstancedMesh(near, foliage, trees.length * 5);
    const whole = new THREE.InstancedMesh(blob, foliage, trees.length);
    // LiDAR height and crown radius where measured. The five crowns span 1.16 radii.
    trees.forEach(([east, south, seed, y, measured, spread], i) => {
      const x = east - cx, z = south - cz;
      const h = measured ?? 5.5 + 8 * Math.abs(Math.sin(seed * .017));
      const radius = spread ? spread / 1.16 : h * (.23 + .11 * Math.abs(Math.cos(seed)));
      place(trunk, i, x, y + h * .23 - .35, z, h * .019, h * .54 + .7, seed);
      place(whole, i, x, y + h * .66, z, radius * 1.08, h * .34, seed);
      whole.setColorAt(i, colour.setHSL(.235 + .045 * Math.sin(seed), .38, .128 + .043 * Math.cos(seed*.53)));
      for (let j = 0; j < 5; j++) {
        const angle = seed + j * Math.PI / 2;
        const spread = j ? radius * .52 : 0;
        place(leaves, i*5+j, x + Math.cos(angle)*spread, y + h * (j ? .59 + .07*Math.sin(angle) : .75),
          z + Math.sin(angle)*spread, radius * (j ? .64 : .8), h * .25, angle);
        colour.setHSL(.235 + .045 * Math.sin(seed), .38, .104 + .043 * Math.cos(seed*.53) + (j ? .015 : .058));
        leaves.setColorAt(i*5+j, colour);
      }
    });
    const simple = new THREE.InstancedMesh(far, foliage, leaves.count);
    simple.instanceMatrix = leaves.instanceMatrix;
    simple.instanceColor = leaves.instanceColor;
    const stems = new THREE.InstancedMesh(stem, bark, trees.length);
    stems.instanceMatrix = trunk.instanceMatrix;
    leaves.add(trunk);
    simple.add(stems);
    const levels = new THREE.LOD();
    // Distances are from the middle of the cell, so the detailed crowns reach at least 270 m from the camera.
    // From afar, one crown stands for the whole tree.
    levels.addLevel(leaves, 0).addLevel(simple, 550).addLevel(whole, 1500);
    const cell = new THREE.Group();
    cell.position.set(cx, 0, cz);
    cell.add(levels);
    group.add(cell);
  }
  return group;
}
