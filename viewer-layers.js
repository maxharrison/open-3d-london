// Merge the footprints into one mesh and keep the roof holes for courtyards.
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
  for (const [rings, bottom, top, base, floors, finish] of rows) {
    const paths = rings.map(ring => {
      const path = [];
      for (let i = 0; i < ring.length; i += 2) path.push(new THREE.Vector2(ring[i], ring[i+1]));
      return path;
    });
    const faces = THREE.ShapeUtils.triangulateShape(paths[0], paths.slice(1));
    const points = paths.flat();
    const seed = Math.abs(Math.sin(points[0].x * 13 + points[0].y * 3));
    colour.setHex(0x8b8982).convertSRGBToLinear().multiplyScalar(.72 + seed * .58);
    for (const [a, b, c] of faces) {
      for (const i of [a, c, b]) vertex(points[i], top, -1, -1);
    }
    colour.setHex(palette[finish] ?? 0xc9c0b2).convertSRGBToLinear().multiplyScalar(.79 + seed * .26);
    const v0 = (bottom - base) * floors / (top - base);
    for (const path of paths) {
      let u = 0;
      for (let i = 0; i < path.length; i++) {
        const a = path[i], b = path[(i + 1) % path.length];
        const next = u + a.distanceTo(b) / (finish === 'glass' ? 1.6 : 2.5);
        vertex(a, bottom, u, v0); vertex(b, bottom, next, v0); vertex(b, top, next, floors);
        vertex(a, bottom, u, v0); vertex(b, top, next, floors); vertex(a, top, u, floors);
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
function treeLayer(rows, smoothing) {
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
  function update() {
    rows.forEach(([x, z, seed, ...ground], i) => {
      const y = ground[smoothing.selectedIndex];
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
  }
  update();
  smoothing.addEventListener('change', update);
  group.add(trunk, leaves);
  return group;
}
