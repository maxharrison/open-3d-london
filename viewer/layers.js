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

// Merge the footprints into one mesh and keep the roof holes for courtyards.
// Pitched roofs rise from top - rise, along an axis chosen by the generator.
function buildingLayer(rows) {
  const positions = [], colours = [], uv = [];
  const palette = { brick: 0xab7560, brown: 0xac866c, stone: 0xd2c6af, glass: 0x8196a2,
    white: 0xe0ddd1, grey: 0xa7a7a3, concrete: 0xbcb9b0, sandstone: 0xd3b898 };
  const colour = new THREE.Color();
  function vertex(p, y, u, v) {
    positions.push(p.x, y, p.y);
    colours.push(colour.r, colour.g, colour.b);
    uv.push(u, v);
  }
  for (const [rings, bottom, top, base, floors, finish, shape, rise = 0, angle = 0] of rows) {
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
    const seed = Math.abs(Math.sin(outline[0].x * 13 + outline[0].y * 3));
    colour.setHex(0x8b8982).convertSRGBToLinear().multiplyScalar(.72 + seed * .58);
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
    colour.setHex(palette[finish] ?? 0xc9c0b2).convertSRGBToLinear().multiplyScalar(.79 + seed * .26);
    const storey = floors / Math.max(eaves - base, .1), v0 = (bottom - base) * storey;
    for (const path of paths) {
      let u = 0;
      for (let i = 0; i < path.length; i++) {
        const a = path[i], b = path[(i + 1) % path.length], ya = lift(a), yb = lift(b);
        const next = u + a.distanceTo(b) / (finish === 'glass' ? 1.6 : 2.5);
        const va = (ya - base) * storey, vb = (yb - base) * storey;
        if (Math.max(ya, yb) > bottom + .01) {
          vertex(a, bottom, u, v0); vertex(b, bottom, next, v0); vertex(b, yb, next, vb);
          vertex(a, bottom, u, v0); vertex(b, yb, next, vb); vertex(a, ya, u, va);
        }
        u = next;
      }
    }
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
  geometry.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geometry.computeVertexNormals();
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true, side: THREE.DoubleSide, shadowSide: THREE.BackSide, roughness: .82
  });
  material.onBeforeCompile = shader => {
    shader.vertexShader = 'varying vec2 facade;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\n facade = uv;');
    shader.fragmentShader = 'varying vec2 facade;\n' + shader.fragmentShader.replace(
      '#include <color_fragment>', `
        #include <color_fragment>
        vec2 fw = fwidth(facade);
        if (facade.x >= 0.0) {
          vec2 d = abs(fract(facade) - .5);
          vec2 pane = 1.0 - smoothstep(vec2(.29,.31) - fw*.5, vec2(.29,.31) + fw*.5 + .001, d);
          float light = fract(sin(dot(floor(facade), vec2(35.1,82.7))) * 941.5);
          float detail = 1.0 - smoothstep(.18, .7, max(fw.x, fw.y));
          float windowMask = mix(.27, pane.x * pane.y * step(0.0, facade.y), detail);
          diffuseColor.rgb *= 1.0 - .18 * detail * smoothstep(.44, .49, d.y);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.058,.09,.115) * (.7 + light*.8), windowMask);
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
