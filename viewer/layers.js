// Add a vertex wherever a ring edge crosses a roof crease.
function creaseRing(path, coordinate, creases) {
  return path.flatMap((a, i) => {
    const b = path[(i + 1) % path.length], ca = coordinate(a), cb = coordinate(b);
    const cuts = creases.filter(c => (c - ca) * (c - cb) < 0).map(c => (c - ca) / (cb - ca));
    return [a, ...cuts.sort((x, y) => x - y).map(t => a.clone().lerp(b, t))];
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

// Fit bays across shallow bends and all the pieces of an edge split by roof creases.
function wallRuns(path) {
  const edges = path.map((a, i) => path[(i + 1) % path.length].clone().sub(a));
  const lengths = edges.map(edge => edge.length());
  edges.forEach(edge => edge.normalize());
  const corner = i => edges[i].dot(edges[(i + path.length - 1) % path.length]) < .97;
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
    let offset = 0;
    for (const i of run.indices) {
      result[i] = [offset, offset + lengths[i], run.length];
      offset += lengths[i];
    }
  }
  return result;
}

// Merge the footprints into one mesh and keep the roof holes for courtyards.
// Pitched roofs rise from top - rise, along an axis chosen by the generator.
function buildingLayer([styles, rows]) {
  const positions = [], colours = [], uv = [];
  const levels = [], openings = [], trims = [], glazing = [], frames = [];
  const colour = new THREE.Color();
  const tint = hex => new THREE.Color(Math.abs(hex)).convertSRGBToLinear();
  const bytes = hex => tint(hex).toArray().map(c => Math.round(255 * c));
  let layout, pane, trim, glass, frame;
  function vertex(p, y, u, v) {
    positions.push(p.x, y, p.y);
    colours.push(colour.r, colour.g, colour.b);
    uv.push(u, v);
    levels.push(...layout);
    openings.push(...pane);
    trims.push(...trim);
    glazing.push(...glass);
    frames.push(...frame);
  }
  for (const [rings, bottom, top, base, floors, style, seed, shape, rise = 0, angle = 0] of rows) {
    const [wall, covering, bay, ratio, fraction, high, head, cols, panes, foot, lower, band, upper,
      glassColour, frameColour, width, height, breast, stoneTrim] = styles[style];
    let paths = rings.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2) path.push(new THREE.Vector2(ring[i], ring[i+1]));
      return path;
    });
    const eaves = top - rise, outline = paths[0];
    const along = new THREE.Vector2(Math.cos(angle), Math.sin(angle));
    const across = new THREE.Vector2(-along.y, along.x);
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
    finish(covering);
    layout = pane = trim = [0, 0, 0, 0];
    glass = bytes(glassColour);
    frame = [...bytes(frameColour), stoneTrim * 255];
    const roof = (a, b, c, ya, yb, yc) => {
      vertex(a, ya, -1, -1); vertex(c, yc, -1, -1); vertex(b, yb, -1, -1);
    };
    if (shape === 'dome') {
      // Shrink the outline towards its centre along a quarter circle.
      const bands = 6, ring = (p, k) => centre.clone().lerp(p, Math.cos(k * Math.PI / 2 / bands));
      const height = k => eaves + rise * Math.sin(k * Math.PI / 2 / bands);
      for (let k = 0; k < bands; k++) {
        outline.forEach((a, i) => {
          const b = outline[(i + 1) % outline.length];
          roof(ring(a, k), ring(b, k), ring(b, k + 1), height(k), height(k), height(k + 1));
          if (k < bands - 1) roof(ring(a, k), ring(b, k + 1), ring(a, k + 1), height(k), height(k + 1), height(k + 1));
        });
      }
    } else if (shape === 'pyramidal' || shape === 'hipped') {
      // Slope each edge up to the nearer end of a ridge, a point for pyramids.
      const length = shape === 'hipped' ? Math.max(0, (uMax - uMin - vMax + vMin) / 2) : 0;
      const ends = [-length, length].map(d => centre.clone().addScaledVector(along, d));
      const end = p => ends[+(p.dot(along) > centre.dot(along))];
      outline.forEach((a, i) => {
        const b = outline[(i + 1) % outline.length], ea = end(a), eb = end(b);
        roof(a, b, eb, eaves, eaves, top);
        if (length && ea !== eb) roof(a, eb, ea, eaves, top, top);
      });
    } else {
      const points = paths.flat();
      let faces = THREE.ShapeUtils.triangulateShape(paths[0], paths.slice(1)).map(f => f.map(i => points[i]));
      for (const crease of creases) faces = creaseFaces(faces, coordinate, crease);
      for (const [a, b, c] of faces) roof(a, b, c, lift(a), lift(b), lift(c));
    }
    finish(wall);
    const origin = Math.max(base, bottom), span = Math.max(0, eaves - origin);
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
    layout = [start, end, span, Math.max(.01, pitch)];
    trim = [bottom > base ? 0 : foot, band, cols, panes];
    const row = Math.max(.01, ground && floors === 1 ? start : pitch);
    // A single register on a tall nave still needs room for piers between arches.
    const natural = head === 1 ? Math.min(fraction, 2 * bay / row) : fraction;
    const h = height ? Math.min(.96, height / row) : natural;
    const sill = breast >= 0 ? Math.min(1 - h, breast / row) : (1 - h) * (high ? .88 : .5);
    const v0 = bottom - origin;
    for (const path of paths) {
      const runs = wallRuns(path);
      for (let i = 0; i < path.length; i++) {
        const a = path[i], b = path[(i + 1) % path.length], ya = lift(a), yb = lift(b);
        const [from, to, length] = runs[i], bays = Math.round(length / bay);
        const scale = bays ? bays / length : 0, u = from * scale, next = to * scale;
        const fits = bays && row >= 1.5 && width * scale < 1 && h >= .004;
        const w = ratio && fits ? Math.min(head === 1 && !width ? .44 : .94, width ? width * scale : ratio / h) : 0;
        pane = [Math.round(w * 255), Math.round(h * 255), Math.round(sill * 255), head];
        const va = ya - origin, vb = yb - origin;
        if (Math.max(ya, yb) > bottom + .01) {
          vertex(a, bottom, u, v0); vertex(b, bottom, next, v0); vertex(b, yb, next, vb);
          vertex(a, bottom, u, v0); vertex(b, yb, next, vb); vertex(a, ya, u, va);
        }
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.setAttribute('levels', new THREE.Float32BufferAttribute(levels, 4));
  geometry.setAttribute('opening', new THREE.Uint8BufferAttribute(openings, 4));
  geometry.setAttribute('trim', new THREE.Uint8BufferAttribute(trims, 4));
  geometry.setAttribute('glazing', new THREE.Uint8BufferAttribute(glazing, 3, true));
  geometry.setAttribute('frameTint', new THREE.Uint8BufferAttribute(frames, 4, true));
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true, side: THREE.DoubleSide, shadowSide: THREE.BackSide, roughness: .82
  });
  material.onBeforeCompile = shader => {
    const varyings = `
      varying vec2 facade;
      varying vec4 bands, pane, detail;
      varying vec3 glass;
      varying vec4 frame;
    `;
    shader.vertexShader = varyings + `
      attribute vec4 levels, opening, trim;
      attribute vec3 glazing;
      attribute vec4 frameTint;
    ` + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      facade = uv;
      bands = levels;
      pane = vec4(opening.xyz / 255.0, opening.w);
      detail = trim;
      glass = glazing;
      frame = frameTint;
    `);
    shader.fragmentShader = varyings + shader.fragmentShader.replace('#include <color_fragment>', `
      #include <color_fragment>
      vec2 pixel = max(fwidth(facade), vec2(.0001));
      float y = facade.y;
      if (facade.x >= 0.0 && y >= 0.0 && y < bands.z) {
        float base = detail.x, top = detail.y;
        bool ground = y < bands.x;
        if (frame.a > .5 && (ground || y >= bands.y)) diffuseColor.rgb = vec3(.67,.60,.5);
        if (y >= bands.y) {
          // Parapet, cornice, fascia or cap.
          float t = (y - bands.y) / (bands.z - bands.y);
          float shade = top < 1.5 ? .88 : top < 2.5 ? (t < .3 ? .66 : 1.22) : top < 3.5 ? .65 : 1.14;
          diffuseColor.rgb *= shade;
        } else {
          if (ground) {
            if (base < 1.5) diffuseColor.rgb *= base < .5 ? .92 : .73;
            else if (base < 2.5) diffuseColor.rgb *= .86 + .22 * smoothstep(.04, .12, fract(y / .55));
            else diffuseColor.rgb *= base < 3.5 ? .73 : base < 4.5 ? .58 : .45;
          }
          if (pane.x > 0.0 && (!ground || base > 1.5)) {
            float pitch = ground ? bands.x : bands.w;
            vec2 cell = vec2(facade.x, (y - (ground ? 0.0 : bands.x)) / pitch);
            vec2 fw = pixel / vec2(1.0, pitch);
            vec2 size = pane.xy;
            float sill = pane.z;
            if (ground) {
              if (base < 2.5) size.y = .72;
              else size = base < 3.5 ? vec2(.9,.79) : base < 4.5 ? vec2(.8,.87) : vec2(.72,.35);
              sill = base > 4.5 ? .54 : (1.0 - size.y) * .5;
            }
            vec2 p = (fract(cell) - vec2(.5, sill + size.y * .5)) / size;
            vec2 d = abs(p);
            vec2 aa = fw / size;
            if (pane.w > 1.5) d.y = length(p);
            else if (pane.w > .5) d.y = max(d.y, length(vec2(p.x, max(0.0, p.y - .25) * 2.0)));
            vec2 mask = 1.0 - smoothstep(.5 - .5 * aa, .5 + .5 * aa, d);
            float fade = 1.0 - smoothstep(.16, .5, max(fw.x, fw.y));
            float coverage = mix(size.x * size.y, mask.x * mask.y, fade);
            vec2 bars = abs(fract((p + .5) * detail.zw + .5) - .5);
            vec2 inner = smoothstep(vec2(.025), .045 + aa * detail.zw, bars);
            float light = fract(sin(dot(floor(cell), vec2(35.1,82.7))) * 941.5);
            vec3 tint = glass * mix(1.0, .75 + light * .5, fade);
            float mullion = (1.0 - inner.x * inner.y) * (1.0 - smoothstep(.04, .1, max(fw.x, fw.y)));
            diffuseColor.rgb = mix(diffuseColor.rgb, mix(tint, frame.rgb, mullion), coverage);
          }
        }
      }
    `);
  };
  return new THREE.Mesh(geometry, material);
}

// A trunk and overlapping, irregular crowns share two draw calls citywide.
function treeLayer(rows) {
  const group = new THREE.Group();
  const trunk = new THREE.InstancedMesh(new THREE.CylinderGeometry(.65, 1, 1, 7),
    new THREE.MeshStandardMaterial({ color: new THREE.Color(0x65503b).convertSRGBToLinear() }), rows.length);
  const crown = new THREE.IcosahedronGeometry(1, 1);
  const p = crown.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const r = 1 + .13 * Math.sin(x * 15 + y * 8 + z * 13);
    p.setXYZ(i, x * r, y * r, z * r);
  }
  crown.computeVertexNormals();
  const leaves = new THREE.InstancedMesh(crown, new THREE.MeshStandardMaterial({ flatShading: true }), rows.length * 5);
  const transform = new THREE.Object3D(), colour = new THREE.Color();
  function place(mesh, index, x, y, z, radius, height, angle) {
    transform.position.set(x, y, z);
    transform.rotation.y = angle;
    transform.scale.set(radius, height, radius);
    transform.updateMatrix();
    mesh.setMatrixAt(index, transform.matrix);
  }
  rows.forEach(([x, z, seed, y], i) => {
    const h = 5.5 + 8 * Math.abs(Math.sin(seed * .017));
    const radius = h * (.23 + .11 * Math.abs(Math.cos(seed)));
    place(trunk, i, x, y + h * .23 - .35, z, h * .019, h * .54 + .7, seed);
    for (let j = 0; j < 5; j++) {
      const angle = seed + j * Math.PI / 2;
      const spread = j ? radius * .52 : 0;
      place(leaves, i*5+j, x + Math.cos(angle)*spread, y + h * (j ? .59 + .07*Math.sin(angle) : .75),
        z + Math.sin(angle)*spread, radius * (j ? .64 : .8), h * .25, angle);
      colour.setHSL(.235 + .045 * Math.sin(seed), .38, .104 + .043 * Math.cos(seed*.53) + (j ? .015 : .058));
      leaves.setColorAt(i*5+j, colour);
    }
  });
  trunk.instanceMatrix.needsUpdate = leaves.instanceMatrix.needsUpdate = true;
  group.add(trunk, leaves);
  return group;
}
