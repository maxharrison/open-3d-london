import * as THREE from 'three';
import { glassShader, lampShader, skyShader } from './glass.js';
import { buildingScans, daylight, lamplight, masonry, release, sky, tubes, windows } from './materials.js';
import { bytesOf, read, within } from './read.js';

// Materials with these names use the map's own wall scans.
const SCANS = { brick: 1, stone: 2, stucco: 4 };

// Read the one kind of GLB that overrides/docs/MODELS.md allows: plain triangles with flat colours.
// Merge its materials into one mesh, with the colour and finish on each vertex. What moves comes after what stands still, then
// water, and clear glass last. Each of them is a mesh of its own over the same vertices. So the solid shape has all of them, with
// the wheel as the file has it.
function modelMesh(buffer, street, cellar, clear, pool) {
  const view = new DataView(buffer);
  const length = view.getUint32(12, true);
  const gltf = JSON.parse(new TextDecoder().decode(new Uint8Array(buffer, 20, length)));
  const types = { 5121: Uint8Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array };
  function read(id) {
    const { bufferView, byteOffset = 0, componentType, count, type } = gltf.accessors[id];
    const start = 28 + length + (gltf.bufferViews[bufferView].byteOffset ?? 0) + byteOffset;
    const Type = types[componentType], size = type === 'VEC3' ? 3 : 1;
    return new Type(buffer.slice(start, start + count * size * Type.BYTES_PER_ELEMENT));
  }
  const positions = [], normals = [], colours = [], finishes = [], caps = [];
  // A name can begin with what the part does: turn-white turns with the wheel, and ride-white rides on it and stays upright.
  const nameOf = part => gltf.materials[part.material].name, turn = gltf.asset.extras?.turn;
  const roleOf = part => nameOf(part).match(turn ? /^(turn|ride)-|^(water|clear)$/ : /^(water|clear)$/)?.[0] ?? '';
  const roles = ['', 'turn-', 'ride-', 'water', 'clear'], pieces = [];
  for (const primitive of gltf.meshes.flatMap(mesh => mesh.primitives).sort((a, b) => roles.indexOf(roleOf(a)) - roles.indexOf(roleOf(b)))) {
    const { attributes, indices, material: id } = primitive, role = roleOf(primitive), start = colours.length / 4;
    const { pbrMetallicRoughness: look } = gltf.materials[id], name = nameOf(primitive).replace(/^(turn|ride)-/, '');
    let part = new THREE.BufferGeometry();
    part.setAttribute('position', new THREE.BufferAttribute(read(attributes.POSITION), 3));
    if (attributes.NORMAL !== undefined) part.setAttribute('normal', new THREE.BufferAttribute(read(attributes.NORMAL), 3));
    part.setIndex(new THREE.BufferAttribute(read(indices), 1));
    part = part.toNonIndexed();
    // Faces without normals are flat.
    if (!part.attributes.normal) part.computeVertexNormals();
    positions.push(part.attributes.position.array);
    normals.push(part.attributes.normal.array);
    const [r, g, b] = look.baseColorFactor.map(c => Math.round(c * 65535));
    // The glass of a rider has no rooms behind it, so no lamps light up there.
    const finish = [look.roughnessFactor * 255, look.metallicFactor * 255, name === 'lamp' ? 60 : name !== 'glass' ? 0 : role === 'ride-' ? 160 : 255, SCANS[name] ?? 0];
    for (let i = 0; i < part.attributes.position.count; i++) {
      colours.push(r, g, b, 65535);
      finishes.push(...finish);
    }
    if (name === 'cap') caps.push([start, colours.length / 4 - start]);
    // Riders keep their parts, because each part has all of them in turn. All else of one kind is one piece.
    const count = colours.length / 4 - start, last = pieces.at(-1);
    if (last?.role === role && role !== 'ride-') last.count += count;
    else pieces.push({ role, start, count });
  }
  const join = arrays => {
    const joined = new Float32Array(arrays.reduce((sum, array) => sum + array.length, 0));
    let start = 0;
    for (const array of arrays) {
      joined.set(array, start);
      start += array.length;
    }
    return joined;
  };
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(join(positions), 3));
  geometry.setAttribute('normal', new THREE.BufferAttribute(join(normals), 3).onUpload(release));
  geometry.setAttribute('color', new THREE.Uint16BufferAttribute(colours, 4, true).onUpload(release));
  geometry.setAttribute('finish', new THREE.Uint8BufferAttribute(finishes, 4, true).onUpload(release));
  const material = gltf.asset.extras?.underground ? cellar : street, mesh = new THREE.Mesh(geometry, material);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.userData.kind = 'model';
  geometry.setDrawRange(0, pieces[0].role ? 0 : pieces[0].count);
  for (const { role, start, count } of pieces) {
    if (!role) continue;
    const shape = new THREE.BufferGeometry(), riders = role === 'ride-' && turn.riders;
    Object.assign(shape.attributes, geometry.attributes);
    shape.setDrawRange(start, riders ? count / riders : count);
    const finish = role === 'clear' ? clear : role === 'water' ? pool : material;
    const part = riders ? new THREE.InstancedMesh(shape, finish, riders) : new THREE.Mesh(shape, finish);
    part.castShadow = role.endsWith('-');
    part.receiveShadow = role !== 'clear';
    part.userData = { kind: 'model', role };
    mesh.add(part);
  }
  if (turn) mesh.userData.turn = { ...turn, point: new THREE.Vector3(...turn.point), axis: new THREE.Vector3(...turn.axis),
    // The middle of the first rider, from the axis.
    arm: middleOf(geometry.attributes.position, pieces.find(({ role }) => role === 'ride-'), turn) };
  mesh.userData.caps = caps;
  mesh.userData.wet = pieces.some(({ role }) => role === 'water');
  // The street is at height 0 of a model that goes below ground.
  if (gltf.asset.extras?.underground) mesh.userData.below = new THREE.Box3().setFromBufferAttribute(geometry.attributes.position);
  return mesh;
}
function middleOf({ array }, piece, { riders, point }) {
  const box = new THREE.Box3(), p = new THREE.Vector3();
  if (piece) for (let i = piece.start; i < piece.start + piece.count / riders; i++) box.expandByPoint(p.fromArray(array, 3 * i));
  return piece && box.getCenter(new THREE.Vector3()).sub(p.set(...point));
}
// A station ends its tunnels with a wall of the material cap. Take it away where the page goes on with the tunnel, by making a
// point of each of its triangles.
function openMouths(mesh, mouths) {
  const { position } = mesh.geometry.attributes, middle = new THREE.Vector3(), corner = new THREE.Vector3();
  let changed = false;
  for (const [start, count] of mesh.userData.caps) for (let i = start; i < start + count; i += 3) {
    middle.set(0, 0, 0);
    for (let k = 0; k < 3; k++) middle.addScaledVector(corner.fromBufferAttribute(position, i + k), 1 / 3);
    middle.applyMatrix4(mesh.matrixWorld);
    if (!mouths.some(mouth => middle.distanceTo(mouth) < 4)) continue;
    for (const k of [1, 2]) position.copyAt(i + k, position, i);
    changed = true;
  }
  if (changed) position.needsUpdate = true;
}
// Turn a wheel by the clock, so that everybody sees it at the same angle.
const place = new THREE.Vector3(), matrix = new THREE.Matrix4();
function turnWheel(mesh) {
  const { point, axis, seconds, riders, arm } = mesh.userData.turn, angle = 2 * Math.PI * (Date.now() / 1000 % seconds) / seconds;
  for (const part of mesh.children) {
    if (part.userData.role === 'turn-') {
      part.quaternion.setFromAxisAngle(axis, angle);
      part.position.copy(point).sub(place.copy(point).applyQuaternion(part.quaternion));
    } else if (part.userData.role === 'ride-') {
      // All riders are copies of the first one. They move along the circle without turning.
      for (let i = 0; i < riders; i++) part.setMatrixAt(i, matrix.makeTranslation(place.copy(arm).applyAxisAngle(axis, angle + 2 * Math.PI * i / riders).sub(arm)));
      part.instanceMatrix.needsUpdate = true;
    }
  }
}

// All models share this, and those that go below ground another one. Glass and walls look like those in the building shader.
// With 2, all of it lies below the ground, and with 3, each copy says so for itself in dark. Positions count in steps of so many metres.
// The houses of packs have roofs of their own, and windows that lamps.js has told apart.
export function modelMaterial(below = 0, step = 1, houses = false) {
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, shadowSide: THREE.BackSide });
  material.defines.STEP = step.toFixed(4);
  if (below) material.defines.BELOW = below;
  if (houses) material.defines.HOUSES = 1;
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, buildingScans, sky, windows, tubes);
    const varyings = 'varying float deep;\nvarying vec4 modelFinish;\nvarying vec2 wall;\nvarying vec3 look;\n';
    shader.vertexShader = 'attribute vec4 finish;\n' + (below === 3 ? 'attribute float dark;\n' : '') + varyings + shader.vertexShader.replace('#include <begin_vertex>', `
      #include <begin_vertex>
      modelFinish = finish;
      #ifdef BELOW
        #if BELOW == 3
          deep = dark;
        #else
          deep = BELOW == 2 ? 1.0 : 1.0 - smoothstep(-1.5, -.1, position.y);
        #endif
      #endif
      // Metres along and up a wall, or across a flat top.
      vec2 along = normalize(vec2(-normal.z, normal.x) + vec2(.00001, 0));
      vec4 spot = vec4(position, 1.0);
      #ifdef USE_INSTANCING
        spot = instanceMatrix * spot;
      #endif
      vec3 view = cameraPosition - (modelMatrix * spot).xyz;
      look = vec3(dot(view.xz, along), view.y, dot(view, normal));
      wall = abs(normal.y) < .7 ? vec2(dot(position.xz, along), position.y) * STEP : position.xz * STEP;
      #ifdef HOUSES
        // On a pitched roof the slates lie along its ridge, and on a flat one the felt lies along the house.
        if (finish.w * 255.0 > 4.5 && finish.z < .5) {
          float turn = (finish.w * 255.0 - 5.0) / 250.0 * 1.5708;
          wall = STEP * (normal.y < .97 ? vec2(dot(position.xz, along), dot(position, cross(normal, vec3(along.x, 0, along.y))))
            : vec2(dot(position.xz, vec2(cos(turn), sin(turn))), dot(position.xz, vec2(-sin(turn), cos(turn)))));
        }
      #endif
    `);
    shader.fragmentShader = varyings + `
      uniform sampler2D brick, stone, render, felt, slate;
      uniform float lit, lamp, tube;
      ${masonry}
      ${skyShader}
      ${lampShader}
      ${glassShader}
    ` + shader.fragmentShader
      .replace('#include <lights_fragment_maps>', daylight)
      .replace('#include <aomap_fragment>', below ? lamplight : '#include <aomap_fragment>')
      .replace('#include <normal_fragment_maps>', `
        #include <normal_fragment_maps>
        float scan = modelFinish.z > .5 ? 0.0 : modelFinish.w * 255.0;
        float nearWall = 1.0 - smoothstep(.12, .65, max(fwidth(wall.x), fwidth(wall.y)));
        #ifdef HOUSES
        if (scan > 4.5) {
          // Felt with its laps on a flat roof, and slates on any other.
          bool level = dot(normalize(vNormal), viewMatrix[1].xyz) > .97;
          float footprint = max(fwidth(wall.x), fwidth(wall.y)), fade = 1.0 - smoothstep(.14, 1.15, footprint);
          if (fade > 0.0) {
            float grain = level ? (texture2D(felt, wall / 20.0).g - .215) * 5.0 : (texture2D(slate, wall / 3.0).g - .517) * 2.7;
            float seam = abs(fract(wall.x / 1.1 + .5) - .5);
            if (level) grain -= .33 * (1.0 - smoothstep(.01, .045 + footprint, seam)) * (1.0 - smoothstep(.03, .32, footprint));
            diffuseColor.rgb *= mix(1.0, clamp(1.0 + grain + 1.7 * (texture2D(render, wall / 27.0).g - .494), .42, 1.55), fade);
          }
          if (level) diffuseColor.rgb *= .66;
        } else
        #endif
        if (scan > .5 && nearWall > 0.0) {
          vec3 grain = scan < 1.5 ? masonry(brick, wall / 2.25, .529, 3.6)
            : scan < 2.5 ? masonry(stone, wall / 3.0, .559, 4.7) : masonry(render, wall, .494, 1.4);
          diffuseColor.rgb *= mix(1.0, grain.x, nearWall);
          vec3 up = viewMatrix[1].xyz;
          normal = normalize(normal + .55 * nearWall * (cross(vNormal, up) * grain.y + up * grain.z) * faceDirection);
        }
      `)
      .replace('#include <metalnessmap_fragment>', `
        #include <metalnessmap_fragment>
        bool pane = modelFinish.z > .5;
        // A lamp shines by itself.
        if (modelFinish.z > .1 && !pane) totalEmissiveRadiance += diffuseColor.rgb * tube * 1.6;
        #ifdef HOUSES
        // A shop is lit from its ceiling, all day, and one sees it when it is dark outside.
        else if (modelFinish.z > .03 && !pane) {
          vec3 facing = inverseTransformDirection(vNormal, viewMatrix);
          totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, .8, .54) * lit * lamp * (.74 + .26 * facing.y + .07 * facing.x);
        }
        #endif
        roughnessFactor = pane ? .09 : modelFinish.x;
        metalnessFactor = pane ? 0.0 : modelFinish.y;
        if (pane) {
          vec3 sight = normalize(look), outward = inverseTransformDirection(vNormal, viewMatrix);
          vec3 ray = normalize(vec3(-sight.xy, max(sight.z, .02)));
          vec3 mirrored = reflection(ray, normalize(vec3(-outward.z, 0, outward.x) * ray.x + vec3(0, ray.y, 0) + outward * ray.z),
            outward, wall, 3.0, max(fwidth(wall.x), fwidth(wall.y)));
          float shine = .13 + .87 * pow(1.0 - min(1.0, abs(sight.z)), 5.0);
          totalEmissiveRadiance += mix(diffuseColor.rgb * .22, mirrored, shine);
          // Rooms with bays of 1.5 m behind upright glass, but none behind a roof.
          if (abs(outward.y) < .35 && modelFinish.z > .9) {
            float fade = 1.0 - smoothstep(.3, 1.2, max(fwidth(wall.x), fwidth(wall.y) * .5));
            vec2 bay = wall / vec2(1.5, 3.6);
            #ifdef HOUSES
            float window = floor(modelFinish.w * 255.0 + .5);
            if (window > .5) totalEmissiveRadiance += HOME * lamp * step(1.0 - lit, fract(window * .618)) * (.35 + .65 * fract(window * .377));
            else
            #endif
            // The lamps hang under the ceiling.
            totalEmissiveRadiance += OFFICE * lamp * mix(.32 * lit, officeLamps(floor(bay), 3.0, .5 * lit) * (.4 + .8 * fract(bay.y)), fade);
          }
          diffuseColor.rgb *= .05;
        }
      `);
  };
  return material;
}

// Glass to look through, in balustrades. It mirrors more at a slant. It keeps the larger alpha, or water behind it
// would lose the mark that water.js finds it by.
export function clearMaterial() {
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true, roughness: .08, transparent: true, depthWrite: false, blending: THREE.CustomBlending,
    blendEquation: THREE.AddEquation, blendEquationAlpha: THREE.MaxEquation
  });
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>', `
      diffuseColor.a = .2 + .6 * pow(1.0 - abs(dot(normal, normalize(vViewPosition))), 4.0);
      #include <opaque_fragment>
    `);
  };
  return material;
}

// Swap generated buildings for hand-made models near the camera, and back again far away.
// A bridge or a model that stands on its own has no building to swap with. The simple model of any of them shows from afar, and
// is always its solid shape.
export function setupModels({ scene, prepare, west, north, landmarks, hide, redraw, pool, tunnels }) {
  const group = new THREE.Group(), material = modelMaterial(), cellar = modelMaterial(1), clear = clearMaterial(), solids = [];
  let models = [], pending = 0, soon;
  scene.add(group);
  landmarks.then(rows => {
    models = rows.map(([name, file, x, y, z, turn, radius, , simple, replaced, walls]) =>
      ({ name, file, position: new THREE.Vector3(x - west, y, z - north), turn: -THREE.MathUtils.degToRad(turn), radius, simple,
        rows: Object.entries(replaced),
        // Driving reads these as walls.
        walls: walls.map(([a, b, c, d, low, high]) => [a - west, b - north, c - west, d - north, low, high]) }));
    redraw();
  });
  function show(model, mesh) {
    model.mesh = mesh;
    if (mesh) group.add(mesh);
    if (model.far) {
      if (mesh) group.remove(model.far);
      else group.add(model.far);
    }
    if (!model.rows.length) return;
    const hidden = new Map();
    // A simple model stands for the building as well.
    for (const { mesh, far, rows } of models) if (mesh || far) for (const [cell, ids] of rows) hidden.set(cell, new Set([...hidden.get(cell) ?? [], ...ids]));
    hide(hidden);
  }
  async function build(model, suffix, priority) {
    const stream = new Blob([bytesOf(await read(`tiles/${model.file}${suffix}.js`, 'model', priority))]).stream().pipeThrough(new DecompressionStream('gzip'));
    const mesh = modelMesh(await new Response(stream).arrayBuffer(), material, cellar, clear, pool);
    mesh.userData.model = model.name;
    mesh.position.copy(model.position);
    mesh.rotation.y = model.turn;
    if (mesh.userData.turn) turnWheel(mesh);
    mesh.updateMatrixWorld();
    // A little wider, for a camera behind somebody who stands at a wall.
    mesh.userData.below?.applyMatrix4(mesh.matrixWorld).expandByScalar(2);
    openMouths(mesh, tunnels.mouths);
    await prepare(mesh);
    return mesh;
  }
  async function load(model, full, priority) {
    model.loading = true;
    pending++;
    try {
      const mesh = await within(build(model, full ? '' : '_far', priority));
      if (full) show(model, mesh);
      else {
        model.far = mesh;
        solids.push(mesh);
        show(model, model.mesh);
      }
    } catch (error) {
      // The generated building or the simple bridge stays in place. Try again later.
      console.error(error);
      model.failed = true;
      setTimeout(() => {
        model.failed = false;
        redraw();
      }, 20000);
    }
    model.loading = false;
    pending--;
    redraw();
  }
  // How many metres a point lies below the street in a model that goes below ground, or in a tunnel between two.
  function depth({ x, y, z }) {
    const inside = models.find(({ position, far }) => far?.userData.below && y < position.y && far.userData.below.containsPoint(place.set(x, Math.min(y, far.userData.below.max.y - .1), z)));
    return inside ? inside.position.y - y : tunnels.depth({ x, y, z });
  }
  tunnels.opened(() => {
    for (const { mesh, far } of models) for (const shape of [mesh, far]) if (shape) openMouths(shape, tunnels.mouths);
  });
  return {
    depth,
    // Whether a model in view has water.
    wet: frustum => models.some(({ mesh, far }) => [mesh, far].some(shape => shape?.parent && shape.userData.wet && frustum.intersectsObject(shape))),
    solids,
    near: point => models.filter(({ walls, position, radius }) => walls.length && Math.hypot(position.x - point.x, position.z - point.z) < radius + 150),
    // Whether the solid shapes round a point are there.
    ready: point => models.every(({ position, radius, simple, far, failed }) => !simple || far || failed
      || Math.hypot(position.x - point.x, position.z - point.z) > radius + 100),
    // The simple models come at once, because the far view has gaps in their places. The full ones farther away wait until the
    // first view is complete.
    update(eye, complete, frustum) {
      const wanted = [], deep = depth(eye);
      for (const model of models) {
        const box = model.far?.userData.below, shown = model.mesh ?? model.far;
        let distance = model.position.distanceTo(eye), reach = 250 + 4 * model.radius;
        if (box) {
          // What lies wholly below the street shows only to those who are far down. It loads when they are on the stairs.
          const hidden = box.max.y < model.position.y;
          [distance, reach] = [box.distanceToPoint(eye), 100];
          shown.visible = !hidden || deep > 5;
          if (hidden && !model.mesh && deep < 1) distance = Infinity;
        }
        if (shown?.userData.turn) {
          turnWheel(shown);
          // A wheel moves on while all else rests. From farther away it takes longer to cross a pixel.
          if (model.mesh && frustum.intersectsObject(shown)) soon ??= setTimeout(() => {
            soon = undefined;
            redraw();
          }, Math.max(80, 3 * (distance - model.radius)));
        }
        if (model.mesh && distance > reach * 1.2) {
          model.mesh.removeFromParent();
          model.mesh.traverse(part => {
            part.geometry.dispose();
            part.dispose?.();
          });
          show(model);
        } else if (!model.loading && !model.failed) {
          // The simple shape of a bridge is also what people walk on, so it comes first. With 2, it belongs to a model below
          // ground, and only those near by load.
          if (model.simple && !model.far) {
            if (model.simple < 2 || distance < 1500) wanted.push([distance - 1e5, model, false]);
          }
          else if (!model.mesh && distance < reach && (complete || distance < 400 + model.radius)) wanted.push([distance, model, true]);
        }
      }
      wanted.sort((a, b) => a[0] - b[0]);
      // A start waits for the simple models around it.
      for (const [rank, model, full] of wanted.slice(0, Math.max(0, 3 - pending))) load(model, full, rank < 400 - 1e5 ? 'high' : 'auto');
    }
  };
}
