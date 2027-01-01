import * as THREE from 'three';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { detail } from './detail.js';
import { glassShader, lampShader, skyShader } from './glass.js';
import { buildingScans, daylight, masonry, release, sky, windows } from './materials.js';
import { roofMaterial, roofShader } from './roofs.js';

const rooftop = roofMaterial();
// Give a shape the box and the ball round it.
export function bound(geometry, bounds) {
  geometry.boundingBox = new THREE.Box3(new THREE.Vector3(...bounds.slice(0, 3)), new THREE.Vector3(...bounds.slice(3)));
  geometry.boundingSphere = geometry.boundingBox.isEmpty() ? new THREE.Sphere() : geometry.boundingBox.getBoundingSphere(new THREE.Sphere());
}
export function geometryOf({ attributes, index, bounds }, keep = ['position']) {
  const geometry = new THREE.BufferGeometry();
  bound(geometry, bounds);
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  for (const [name, { array, itemSize, normalized }] of Object.entries(attributes)) {
    const attribute = new THREE.BufferAttribute(array, itemSize, normalized);
    if (!keep.includes(name)) attribute.onUpload(release);
    geometry.setAttribute(name, attribute);
  }
  return geometry;
}

// One mesh for each quarter of a cell, so that buildings out of view are skipped.
export function buildingPart({ walls, details, rows, starts, solid }, facade) {
  const mesh = new THREE.Mesh(geometryOf(walls), facade);
  mesh.add(new THREE.Mesh(geometryOf(details), rooftop));
  for (const part of [mesh, mesh.children[0]]) {
    part.castShadow = part.receiveShadow = true;
    part.userData.kind = 'buildings';
  }
  Object.assign(mesh.userData, { rows, starts, index: solid });
  return mesh;
}

// Draw a part of a cell without some of its buildings. Their walls still stop the car. The others move together in the list of
// corners, so that the part stays one draw call however many are left out.
export function hideRows(part, hidden) {
  const { rows, starts } = part.userData;
  [part, part.children[0]].forEach((mesh, k) => {
    const { index } = mesh.geometry, { array } = index;
    if (!mesh.userData.all && !rows.some(id => hidden.has(id))) return;
    const all = mesh.userData.all ??= array.slice();
    let at = 0;
    rows.forEach((id, i) => {
      if (hidden.has(id)) return;
      array.set(all.subarray(starts[i][k], starts[i+1][k]), at);
      at += starts[i+1][k] - starts[i][k];
    });
    index.needsUpdate = true;
    mesh.geometry.setDrawRange(0, at);
  });
}

export function facadeMaterial(table) {
  const facades = new THREE.DataTexture(table.data, table.width, table.height, THREE.RGBAFormat, THREE.FloatType);
  facades.needsUpdate = true;
  const material = new THREE.MeshStandardMaterial({
    vertexColors: true, side: THREE.DoubleSide, shadowSide: THREE.BackSide, roughness: .82
  });
  if (detail.simple) material.defines.SIMPLE = 1;
  material.userData.table = facades;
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
      vec3 view = cameraPosition - (modelMatrix * vec4(position, 1.0)).xyz;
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
      ${lampShader}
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
        // How far along the wall in bays, and the same step as pixel.x.
        float along = facade.x, wide = pixel.x;
        // The style of a tall building, what of it stands out here, in which colour, and the shadow it throws.
        float style = 0.0, slab = 0.0, dim = 1.0;
        vec3 paint = vec3(0);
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
          if (street.a > .5 && level > .5 && y < bands.y && bay > 0.0) {
            style = mod(street.a, 8.0);
            float every = mod(floor(street.a / 8.0), 16.0), share = floor(street.a / 128.0) * .01, packed = texelFetch(facades, ivec2(1, row), 0).a;
            paint = vec3(floor(packed / 65536.0), mod(floor(packed / 256.0), 256.0), mod(packed, 256.0)) / 255.0;
            // Bays of about 3 m, however wide those of the building are.
            float bays = bay < 3.0 ? 1.0 / floor(3.0 / bay + .5) : floor(bay / 3.0 + .5);
            along *= bays;
            wide *= bays;
            vec2 spot = vec2(along, level + (y - from) / pitch), soft = vec2(wide, pixel.y / pitch);
            float up = fract(spot.y), sharp = 1.0 - smoothstep(.2, .6, max(soft.x, soft.y));
            if (style < 2.5) {
              // A balcony: its front at the foot of the floor, and its shadow at the head of the one below.
              float column = style < 1.5 ? 1.0 : 1.0 - step(.5, mod(floor(along), max(every, 1.0)));
              slab = column * mix(.3, 1.0 - smoothstep(.3 - soft.y, .3 + soft.y, up), sharp);
              dim = 1.0 - .55 * column * mix(.3, smoothstep(.62, 1.0, up), sharp);
              size = mix(vec2(.5), vec2(.94, .66), column);
              sill = mix(.28, .31, column);
            } else if (style < 3.5) {
              size = vec2(.68, .72);
              sill = .14;
            } else if (style < 4.5) {
              // Glass and solid panels, which change places from floor to floor. A thin edge of wall shows between floors.
              float solid = step(paneHash(vec2(floor(along), every * floor(spot.y)) + surface.y), share);
              size = vec2(1.02, .92);
              sill = .08;
              slab = solid * mix(.92, smoothstep(.08 - soft.y, .08 + soft.y, up), sharp);
            } else {
              curtain = true;
              size = vec2(1.02);
              sill = 0.0;
              if (style < 5.5) {
                // Fins stand out, so from the side they hide the glass between them.
                float fin = .16 + clamp(abs(eye.x / max(abs(eye.z), .01)) * .35, 0.0, .5), at = abs(fract(along * 2.0) - .5) * 2.0, w = 2.0 * soft.x;
                slab = mix(fin, 1.0 - smoothstep(fin - w, fin + w, at), 1.0 - smoothstep(.2, .6, w));
              } else slab = .5 * mix(.05, max(1.0 - smoothstep(.03, .03 + 2.0 * soft.y, up), 1.0 - smoothstep(.025, .025 + 2.0 * soft.x, fract(along * 2.0))), sharp);
            }
            divisions = vec2(1);
            head = 0.0;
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
          #ifndef SIMPLE
          // Broad stains keep one wall from looking the same all over.
          finish.x *= 1.0 + (scan < 3.5 ? 1.3 : .35) * nearWall * (texture2D(render, vec2(facade.z + seed * 71.0, y) / 8.7).r - .494);
          #endif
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
            vec2 cell = vec2(along, level + (y - from) / pitch);
            vec2 fw = vec2(wide, pixel.y / pitch);
            if (ground && bands.w > 0.0) {
              if (base < 2.5) size.y = .72;
              else size = base < 3.5 ? vec2(.9,.79) : base < 4.5 ? vec2(.8,.87) : vec2(.72,.35);
              sill = base > 4.5 ? .54 : (1.0 - size.y) * .5;
            }
            float fade = 1.0 - smoothstep(.16, .5, max(fw.x, fw.y));
            float close = 1.0 - smoothstep(.035, .18, footprint);
            vec2 span = size * vec2(pixel.z / wide, pitch);
            vec2 p = (fract(cell) - vec2(.5, sill + size.y * .5)) / size;
            vec2 edge = openingEdge(p, head, span) * span;
            vec2 aa = .5 * pixel.zy;
            vec2 mask = smoothstep(-aa, aa, edge);
            float coverage = mix(size.x * size.y, mask.x * mask.y, fade);
            if (style > .5) {
              coverage *= 1.0 - slab;
              diffuseColor.rgb = mix(style > 4.5 ? glass * .38 : diffuseColor.rgb, paint, slab) * dim;
              if (style > 4.5) roughnessFactor = .42;
            } else if (curtain) {
              // Dark insulated spandrels cover the floor slabs behind the glass.
              float edge = 1.0 - smoothstep(.16 - fw.y, .16 + fw.y, fract(cell.y));
              coverage *= 1.0 - mix(.12, edge, fade);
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
            // Smooth glass keeps its colour over the whole tower, so there the blinds are faint.
            if (style > 4.5) blinds *= .2;
            float slats = 1.0 + .21 * sin(blindEdge * 120.0) * (1.0 - smoothstep(.015, .03, pixel.y));
            // Far away, spread the light of the lamps over every pane.
            float glow = curtain ? mix(.48 * lit, officeLamps(floor(cell), surface.y, .6 * lit), fade)
              : mix(.5 * lit, step(1.0 - lit, lamps) * (.35 + .65 * paneHash(whole + 7.0)), fade);
            float paneMask = coverage * glazing * mix(1.0, reveal.x * reveal.y, close);

            if (paneMask > .004) {
              // Each pane sits at a slightly different angle, so reflections break from one to the next.
              vec3 sight = normalize(eye);
              vec3 ray = vec3(-sight.xy, max(sight.z, .02));
              ray.xy += (vec2(rand, paneHash(id + 41.0)) - .5) * (curtain ? .035 : .06) * fade;
              ray = normalize(ray);
              vec3 outward = inverseTransformDirection(vNormal, viewMatrix);
              vec3 world = normalize(vec3(-outward.z, 0, outward.x) * ray.x + vec3(0, ray.y, 0) + outward * ray.z);
              #ifdef SIMPLE
              vec3 mirrored = air(world), inside = vec3(.05);
              #else
              // A block that stands on another starts its own heights at 0, so work from sea level there.
              float street = surface.w > .5 ? y : cameraPosition.y - eye.y - 13.0;
              vec3 mirrored = reflection(ray, world, outward, vec2(facade.z, street), surface.y, footprint);
              // Offices share a room behind three bays. Other windows have one each.
              float bays = curtain ? 3.0 : 1.0, metres = pixel.z / wide;
              vec2 house = vec2(floor(along / bays), floor(cell.y));
              float use = paneHash(house + surface.y);
              vec3 inside = vec3(.05);
              if (fade > 0.0) inside = mix(inside, room(vec2(mod(along, bays) * metres, fract(cell.y) * pitch), slope,
                vec3(bays * metres, pitch, 3.5 + 4.0 * use), use, step(.5, use)), fade);
              // Up close, a lit window shows the shapes in its room.
              glow *= mix(1.0, clamp(dot(inside, vec3(4.0)), .3, 1.5), close);
              #endif
              float shine = curtain && style < .5 ? .28 : .13;
              shine += (1.0 - shine) * pow(1.0 - min(1.0, abs(sight.z)), 5.0);
              vec3 stain = glass / max(max(glass.r, glass.g), max(glass.b, .01));
              inside *= mix(vec3(1), stain, curtain ? .85 : .25) * (1.0 - blinds * fade);
              if (style > .5) inside *= .4;
              mirrored *= mix(vec3(1), stain, curtain ? .45 : .1);
              totalEmissiveRadiance += paneMask * (mix(inside, mirrored, shine) + (curtain ? OFFICE : HOME) * lamp * glow);
            }
            vec3 window = mix(frame.rgb, vec3(.38,.35,.29) * slats * .7 * blinds * fade, glazing) * mix(1.0, .48 + .52 * shade, close);
            // The glass of a tower has its own colour from afar, light or dark, and not only that of the sky.
            if (style > .5) window += glass * glazing * (1.0 - blinds);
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

// An irregular crown. The displaced position is a smooth normal for the corners that faces repeat.
function crownGeometry(detail, crown = new THREE.IcosahedronGeometry(1, detail)) {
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
// A crown for the eye, and a simpler one behind it in the same lists for its shadow.
function crown(detail) {
  const shapes = [crownGeometry(detail), crownGeometry(Math.max(0, detail - 1))], [seen, shade] = shapes.map(shape => shape.index.count);
  const geometry = mergeGeometries(shapes);
  geometry.userData = { seen: [0, seen], shade: [seen, shade] };
  geometry.setDrawRange(0, seen);
  return geometry;
}

const stem = new THREE.CylinderGeometry(.65, 1, 1, 7), near = crown(2), far = crown(1), blob = crown(0);
const bark = new THREE.MeshStandardMaterial({ color: new THREE.Color(0x5f5a4e) });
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
      float leaf = 0.0;
      if (leafPixel < .6) leaf += (leafNoise(leafPosition * 1.7) - .5) * (1.0 - smoothstep(.2, .6, leafPixel));
      if (leafPixel < .17) leaf += (leafNoise(leafPosition * 6.0) - .5) * (1.0 - smoothstep(.05, .17, leafPixel));
      diffuseColor.rgb *= 1.0 + 1.1 * leaf;`);
};

// Many copies of a tree part, from matrices and colours that worker.js or far.js worked out.
function copies(shape, material, { matrices, colours }) {
  const mesh = new THREE.InstancedMesh(shape, material, 0);
  mesh.instanceMatrix = new THREE.InstancedBufferAttribute(matrices, 16);
  if (colours) mesh.instanceColor = new THREE.InstancedBufferAttribute(colours, 3);
  mesh.count = matrices.length / 16;
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.userData.kind = 'trees';
  if (shape.userData.shade) {
    mesh.onBeforeShadow = () => shape.setDrawRange(...shape.userData.shade);
    mesh.onAfterShadow = () => shape.setDrawRange(...shape.userData.seen);
  }
  return mesh;
}

// A trunk and overlapping crowns for a part of a cell, with simple ones for trees out of view range.
export function treePart({ x, z, trunk, leaves, whole }) {
  const close = copies(near, foliage, leaves), simple = copies(far, foliage, leaves);
  simple.instanceMatrix = close.instanceMatrix;
  simple.instanceColor = close.instanceColor;
  const stems = copies(stem, bark, trunk);
  close.add(stems);
  const again = copies(stem, bark, trunk);
  again.instanceMatrix = stems.instanceMatrix;
  simple.add(again);
  const levels = new THREE.LOD();
  // Distances are from the middle of the part, so the detailed crowns reach at least 160 m from the camera.
  // From afar, one crown stands for the whole tree.
  const single = copies(far, foliage, whole), last = copies(blob, foliage, whole);
  last.instanceMatrix = single.instanceMatrix;
  last.instanceColor = single.instanceColor;
  levels.addLevel(close, 0).addLevel(simple, 300).addLevel(single, 560).addLevel(last, 850);
  levels.position.set(x, 0, z);
  return levels;
}
export const crowns = whole => copies(blob, foliage, whole);
// Far away a tree is a few pixels, so eight faces will do. They reach further out, to cover as much.
export const crownShapes = { blob, speck: crownGeometry(0, new THREE.OctahedronGeometry(1.17)) };

