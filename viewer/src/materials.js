import * as THREE from 'three';
import mall from './mall.json';
import { bytesOf, read } from './read.js';
import { LAKE, RIVER } from './water.js';

export const buildingScans = {};
// The share of windows with a lamp on, and how bright the lamps are.
export const windows = { lit: { value: 0 }, lamp: { value: 1 } };
// The light below ground, the same at any time of day.
export const tubes = { tube: { value: 1 } };
// The sky that windows reflect and the background shows. sunshine is what a white wall facing the sun gives back.
const vector = () => ({ value: new THREE.Vector3() });
export const sky = { sunward: vector(), zenith: vector(), horizon: vector(), glow: vector(), afterglow: vector(), sunshine: vector(), cloud: { value: 0 } };

// Colours tuned before three r152 colour management, kept as linear values.
export function linear(hex) {
  return new THREE.Color().setHex(hex, THREE.LinearSRGBColorSpace);
}

// Clicks and driving only read positions and indices, so empty the other arrays once they are on the GPU.
// Pass this to onUpload. A closure there would keep its whole scope in memory.
export function release() {
  this.array = new this.array.constructor();
}

// Balance the blue sky fill separately from the HDR reflections in glass.
export const daylight = `
  #include <lights_fragment_maps>
  #ifdef USE_ENVMAP
    float sky = dot(geometryNormal, viewMatrix[1].xyz);
    // The scan stands on a brown quay, so take that colour out of the light on undersides.
    iblIrradiance *= sky > 0.0 ? mix(vec3(1.06, .90, .72), vec3(.58, .5, .42), sky) : mix(vec3(1.06, .90, .72), vec3(1.1, 1.25, 1.35), -sky);
    radiance *= 1.0 - .55 * material.roughness;
  #endif
`;

// Below ground there is no sun and no sky, only lamps under the ceiling. deep goes from 0 in the street to 1 a few steps
// down. Put this after all light is added up.
export const lamplight = `
  #include <aomap_fragment>
  if (deep > 0.0) {
    vec3 facing = inverseTransformDirection(normal, viewMatrix);
    float reach = .74 + .26 * facing.y + .07 * facing.x;
    reflectedLight.directDiffuse *= 1.0 - deep;
    reflectedLight.directSpecular *= 1.0 - deep;
    reflectedLight.indirectSpecular *= 1.0 - .85 * deep;
    reflectedLight.indirectDiffuse = mix(reflectedLight.indirectDiffuse, vec3(1.0, .95, .86) * tube * reach * material.diffuseColor, deep);
  }
`;

// Map the ground scans by world position, so the tiles need no texture coordinates.
function worldUv(shader) {
  shader.vertexShader = shader.vertexShader.replace('#include <uv_vertex>', `
    vec2 worldUv = (modelMatrix * vec4(position, 1.0)).xz * vec2(1, -1);
    #define uv worldUv
    #include <uv_vertex>
  `);
}

// Return a wall scan's brightness relative to its mean, and the two slopes of its surface.
export const masonry = `
  vec3 masonry(sampler2D scan, vec2 uv, float mean, float contrast) {
    vec3 grain = texture2D(scan, uv).rgb;
    return vec3(clamp(1.0 + (grain.r - mean) * contrast, .4, 1.6), grain.gb * 2.0 - 1.0);
  }
`;

export function createSurfaces(renderer, [easting, northing], redraw) {
  // The pictures come in two sizes, the small ones first. pictures holds a way to fill each texture with those of a size.
  const pictures = [], filled = new Set();
  let across = 512;
  // Walls need more samples than the ground does to stay sharp at a slant.
  function repeat(keys, samples = 16, combine = ([picture]) => picture) {
    const texture = new THREE.Texture();
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.anisotropy = Math.min(samples, renderer.capabilities.getMaxAnisotropy());
    // The GPU has its own copy.
    texture.onUpdate = () => texture.image.close();
    pictures.push(async size => {
      const image = await combine(await Promise.all(keys.map(async key =>
        createImageBitmap(new Blob([bytesOf(await read(`textures/${size}/${key}.js`, 'picture'))]),
          { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))));
      texture.dispose();
      texture.image = image;
      texture.needsUpdate = true;
      redraw();
    });
    return texture;
  }
  // Pack a wall scan's brightness and the two slopes of its surface into one texture. A shader can read only 16.
  function pack(sources) {
    const [{ width, height }] = sources, context = new OffscreenCanvas(width, height).getContext('2d', { willReadFrequently: true });
    const [value, slope] = sources.map(source => {
      context.drawImage(source, 0, 0);
      source.close();
      return context.getImageData(0, 0, width, height);
    });
    for (let i = 0; i < value.data.length; i += 4) {
      value.data[i] = (value.data[i] + value.data[i+1] + value.data[i+2]) / 3;
      value.data[i+1] = slope.data[i];
      value.data[i+2] = slope.data[i+1];
    }
    return createImageBitmap(value, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
  }
  // The building shader reads relative brightness, so leave these scans unconverted. Plaster borrows the concrete relief.
  for (const [name, paint, relief] of [
    ['brick', 'brick_wall_09', 'brick_wall_09'], ['stone', 'sandstone_blocks_08', 'sandstone_blocks_08'],
    ['concrete', 'concrete_wall_004', 'concrete_wall_004'], ['render', 'grey_plaster_02', 'concrete_wall_004']
  ]) buildingScans[name] = { value: repeat([paint + '_diff', relief + '_nor_gl'], 16, pack) };
  for (const [name, source] of Object.entries({
    ballast: 'gravel_stones', felt: 'bitumen', slate: 'roof_slates_02', clay: 'clay_roof_tiles_02'
  })) {
    buildingScans[name] = { value: repeat([source + '_diff']) };
  }
  // Use the same world coordinates across tile boundaries, at each scan's scale.
  function scan(name, metres) {
    function channel(key) {
      const texture = repeat([name + '_' + key], 8);
      texture.repeat.setScalar(1 / metres);
      return texture;
    }
    const map = channel('diff');
    map.colorSpace = THREE.SRGBColorSpace;
    const arm = channel('arm');
    return { map, normalMap: channel('nor_gl'), roughnessMap: arm, aoMap: arm };
  }
  const soil = scan('brown_mud_dry', 2.6);
  const slabs = scan('concrete_pavement_02', 1.8);
  const asphalt = scan('clean_asphalt', 2.1);
  const turf = scan('grass_ground', 3.4);
  buildingScans.terrace = { value: slabs.map };
  buildingScans.sedum = { value: turf.map };
  const gravel = scan('gravel_ground_01', 2.5);
  const stone = scan('square_cobblestone', 1.55);
  // The direction and lanes of the streets, a picture of 192 x 192 m for each detailed tile. Layer 0 stays empty.
  const guideLayers = 63, guide = new THREE.DataArrayTexture(new Uint8Array(4 * 192 ** 2 * (guideLayers + 1)), 192, 192, guideLayers + 1);
  guide.minFilter = guide.magFilter = THREE.NearestFilter;
  guide.needsUpdate = true;
  function setGuide(layer, pixels) {
    guide.image.data.set(pixels, layer * pixels.length);
    guide.addLayerUpdate(layer);
    guide.needsUpdate = true;
  }

  const outline = mall.outline.map(([east, north]) => [east - easting, northing - north]), xs = outline.map(([x]) => x), zs = outline.map(([, z]) => z);
  const [west, east, north, south] = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
  // What the ground shaders share. LAWN, BEDS, PAVING and ROAD say what to draw, tone is its tint, and SCAN reads its scan.
  const groundTools = `
    uniform sampler2D dirt;
    vec2 scanUv;

    float randomCell(vec2 p) {
      vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973));
      q += dot(q, q.yzx + 33.33);
      return fract((q.x + q.y) * q.z);
    }
    float variation(vec2 p) {
      vec2 cell = floor(p), f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      return mix(mix(randomCell(cell), randomCell(cell + vec2(1,0)), f.x),
                 mix(randomCell(cell + vec2(0,1)), randomCell(cell + 1.0), f.x), f.y);
    }
    // Whether a point lies on the red asphalt of The Mall and round the Victoria Memorial.
    const vec2 MALL[${outline.length}] = vec2[](${outline.map(([x, z]) => `vec2(${x.toFixed(1)}, ${z.toFixed(1)})`)});
    bool onMall(vec2 p) {
      if (any(lessThan(p, vec2(${west.toFixed(1)}, ${north.toFixed(1)}))) || any(greaterThan(p, vec2(${east.toFixed(1)}, ${south.toFixed(1)})))) return false;
      bool inside = false;
      vec2 b = MALL[${outline.length - 1}];
      for (int i = 0; i < ${outline.length}; i++) {
        vec2 a = MALL[i];
        if ((a.y > p.y) != (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) inside = !inside;
        b = a;
      }
      return inside;
    }
  `, groundPlace = `
    float footprint = max(length(dFdx(p)), length(dFdy(p)));
    float detail = 1.0 - smoothstep(.04, .38, footprint);
    float broad = variation(p / 56.0) - .5;
    float fine = (variation(p / 5.7) - .5) * (1.0 - smoothstep(.6, 3.0, footprint));
    float damp = 0.0;
    float angle = street.r * 3.14159265 / 255.0;
    vec2 slab = vec2(0);
    if (LAWN || BEDS) {
      // Warp the scan gradually so repeated stones fall in different places.
      scanUv += vec2(fine, variation(p / 4.3 + 17.0)) * .48;
      damp = smoothstep(-.22, .38, broad + fine * .65);
    } else if (PAVING) {
      // Stagger 60 x 45 cm slabs. Each scan contains six slabs per axis.
      vec2 along = vec2(cos(angle), sin(angle));
      slab = vec2(dot(p, along), dot(p, vec2(-along.y, along.x))) / vec2(.6, .45);
      slab.x += .5 * mod(floor(slab.y), 2.0);
      scanUv = slab / 6.0;
    } else if (ROAD) {
      // Reconstruct lateral distance inside the guide's 1 m pixel.
      vec2 across = vec2(-sin(angle), cos(angle));
      float lateral = (street.g - 128.0) * .1 + dot(fract(p) - .5, across);
      float lanes = mod(street.b, 8.0);
      float approach = floor(street.b / 8.0) / 31.0;
      float lane = lateral + mod(lanes, 2.0) * 1.65 + fine * .16;
      float wheel = abs(abs(mod(lane, 3.3) - 1.65) - .79);
      float tracks = (1.0 - smoothstep(.04, .46, wheel)) * detail * approach
                   * (1.0 - smoothstep(1.55, 1.65, abs(lateral) / max(1.0, lanes)));
      float repairs = smoothstep(.66, .72, variation(p / 8.0 + fine * .3) + broad * .25);
      damp = tracks * (.51 + fine * .46) + repairs * .28;
    }
  `, groundWear = `
    vec3 dust = texture2D(dirt, p * .071 + .27).rgb;
    if (LAWN || BEDS) {
      vec2 turned = mat2(.8, -.6, .6, .8) * p;
      vec3 second = SCAN(turned * .21 + broad) * tone;
      diffuseColor.rgb = mix(diffuseColor.rgb, second, smoothstep(-.3, .3, fine));
      float growth = variation(p * 1.3 + fine);
      diffuseColor.rgb *= mix(vec3(.78, .83, .69), vec3(1.23, 1.08, .9), growth);
      // Dry and trodden patches, in two sizes.
      float dry = smoothstep(.45, .85, .6 * variation(p / 31.0 + 9.0) + .4 * variation(p / 7.0 + 3.0));
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.16, .145, .065) * (.8 + .4 * growth), dry * .25);
      if (BEDS) {
        float petals = smoothstep(.68, .83, variation(p * 8.0)) * detail;
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .21, .12), petals * growth);
      }
    } else if (PAVING) {
      vec2 edge = min(fract(slab), 1.0 - fract(slab)) * vec2(.6, .45);
      float joint = 1.0 - smoothstep(.002, .009 + footprint * .5, min(edge.x, edge.y));
      diffuseColor.rgb *= 1.0 + detail * ((randomCell(floor(slab)) - .5) * .29 - .48 * joint);
      diffuseColor.rgb *= 1.0 + .32 * (variation(p * 42.0) - .5) * (1.0 - smoothstep(.006, .03, footprint));
    } else if (ROAD) {
      if (onMall(p)) diffuseColor.rgb *= vec3(${mall.tint});
      // A few thin cracks wander through old stretches.
      float seam = abs(variation(p * .5 + fine) + .1 * variation(p * 7.0) - .54);
      float crack = (1.0 - smoothstep(.001, .005 + footprint * .2, seam)) * detail * smoothstep(.5, .7, variation(p / 19.0 + 5.0));
      diffuseColor.rgb *= 1.0 - .34 * damp - .3 * crack * smoothstep(.0, .25, fine);
    }
    diffuseColor.rgb *= 1.0 + broad * .26 + fine * .12;
    diffuseColor.rgb = mix(diffuseColor.rgb, dust, vColor.r * (.18 + dust.g * .7));
    diffuseColor.rgb *= vColor.g;
  `, groundGloss = `
    // Dry asphalt is too rough to mirror the low sun.
    roughnessFactor = clamp(roughnessFactor + (ROAD ? .22 - .06 * damp : -.22 * damp) + .09 * fine, .35, 1.0);
  `, dryRoad = `
    #include <lights_fragment_end>
    // The rough aggregate breaks up glare when the sun is ahead of the driver.
    if (ROAD) reflectedLight.directSpecular *= .42 + .2 * damp;
  `, roadDetail = `
    if (ROAD) {
      // The stones in the asphalt. They go before a pixel covers more than one.
      float close = 1.0 - smoothstep(.005, .026, footprint);
      if (close > 0.0) {
        float chip = randomCell(floor(p * 65.0) + .5), hollow = variation(p * 44.0);
        diffuseColor.rgb *= 1.0 + close * (.54 * (chip - .5) + .55 * (hollow - .5) + .55 * step(.965, chip));
      }
      // Trenches that were filled again: at most one in each square of 12 m, along the street, with a dark sealed edge. The squares
      // fit into a tile, so the guide knows the street at the middle of each.
      float seen = 1.0 - smoothstep(.12, .5, footprint);
      vec2 square = floor(p / 12.0);
      float luck = randomCell(square + 3.7);
      if (layer > .5 && seen > 0.0 && luck < .55) {
        vec2 dice = vec2(randomCell(square + 11.3), randomCell(square + 29.1)), middle = (square + .5) * 12.0 + (dice - .5) * 5.0;
        vec3 there = floor(texture(streetGuide, vec3(fract(middle / 192.0), layer)).rgb * 255.0 + .5);
        float turn = there.r * 3.14159265 / 255.0 + (dice.x > .6 ? 1.5707963 : 0.0);
        vec2 way = vec2(cos(turn), sin(turn)), size = vec2(mix(.9, 3.2, dice.y), mix(.3, .75, fract(luck * 17.0)));
        vec2 off = abs(vec2(dot(p - middle, way), dot(p - middle, vec2(-way.y, way.x)))) - size;
        float border = max(off.x, off.y) + .02 * (variation(p * 6.0) - .5);
        float inside = 1.0 - smoothstep(-.5 * footprint, .5 * footprint + .004, border), seal = 1.0 - smoothstep(.012, .02 + footprint, abs(border));
        diffuseColor.rgb *= 1.0 + seen * (inside * (fract(luck * 41.0) < .55 ? -.24 : .2) - .4 * seal);
      }
    }
  `, STYLES = ['PATH', 'LAWN', 'BEDS', 'PAVING', 'ROAD'];

  function surface(maps, tint, relief, style = 'PATH') {
    const material = new THREE.MeshStandardMaterial({
      ...maps, color: new THREE.Color(...tint), normalScale: new THREE.Vector2(relief, relief),
      side: THREE.DoubleSide, shadowSide: THREE.BackSide, vertexColors: true
    });
    material.userData = { maps, tint, relief, style };
    // Set these before the first use, or three.js takes the material for a new one and builds its shader twice.
    for (const name of STYLES) material.defines[name] = String(name === style);
    // Anchor weathering to metres across the whole city, independent of tile LOD.
    material.onBeforeCompile = shader => {
      worldUv(shader);
      shader.uniforms.dirt = { value: soil.map };
      shader.uniforms.streetGuide = { value: guide };
      shader.uniforms.scaleMetres = { value: 1 / maps.map.repeat.x };
      shader.fragmentShader = `
        uniform highp sampler2DArray streetGuide;
        uniform float scaleMetres;
        #define SCAN(at) texture2D(map, at).rgb
        ${groundTools}
      ` + shader.fragmentShader
        .replace('#include <lights_fragment_maps>', daylight)
        .replace('#include <lights_fragment_end>', dryRoad)
        .replace('#include <map_fragment>', `
          vec2 p = vMapUv * scaleMetres * vec2(1, -1);
          vec3 tone = diffuse;
          scanUv = vMapUv;
          // Without a guide, count as far from any lane.
          float layer = floor(vColor.a * 255.0 + .5);
          vec3 street = (PAVING || ROAD) && layer > .5 ? floor(texture(streetGuide, vec3(fract(p / 192.0), layer)).rgb * 255.0 + .5) : vec3(0, 255, 0);
          ${groundPlace}
          // Sample every scan, and orient the normal map, in the warped or tiled coordinates.
          #define vMapUv scanUv
          #define vNormalMapUv scanUv
          #define vRoughnessMapUv scanUv
          #define vAoMapUv scanUv
          #include <map_fragment>
        `)
        .replace('#include <color_fragment>', groundWear + roadDetail)
        .replace('#include <roughnessmap_fragment>', `
          #include <roughnessmap_fragment>
          ${groundGloss}
        `);
    };
    material.customProgramCacheKey = () => style;
    return material;
  }
  // From afar, one material draws all kinds of ground but water and structure, so that a tile takes one call and not ten.
  // The alpha of each corner holds its kind. It leaves out the relief, which does not show there.
  function distant(kinds) {
    const sources = [slabs, asphalt, turf, gravel, stone], material = new THREE.MeshStandardMaterial({
      side: THREE.DoubleSide, shadowSide: THREE.BackSide, vertexColors: true
    });
    const looks = kinds.map(kind => {
      const { color, userData: { maps, tint, relief, style, far = color } } = surfaces[kind];
      // The relief of the gravel scan leans to the north-east on average, which darkens it.
      return maps ? { source: sources.indexOf(maps), tint, style: STYLES.indexOf(style), scale: maps.map.repeat.x, lean: maps === gravel ? .48 * relief : 0 }
        : { source: -1, tint: far.toArray(), style: kind === 'kerb' ? 6 : 5, scale: 1, lean: 0 };
    });
    const list = (type, values) => `${type}[](${values.join()})`, number = v => v.toFixed(5);
    material.onBeforeCompile = shader => {
      sources.forEach(({ map, aoMap }, i) => {
        shader.uniforms['scan' + i] = { value: map };
        shader.uniforms['arm' + i] = { value: aoMap };
      });
      shader.uniforms.dirt = { value: soil.map };
      shader.vertexShader = 'flat varying int kind;\nvarying vec2 metres;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
        #include <begin_vertex>
        kind = int(color.a * 255.0 + .5);
        metres = (modelMatrix * vec4(position, 1.0)).xz;
      `);
      shader.fragmentShader = `
        flat varying int kind;
        varying vec2 metres;
        uniform sampler2D ${sources.map((_, i) => `scan${i}, arm${i}`).join()};
        const vec3 tints[${kinds.length}] = ${list('vec3', looks.map(({ tint }) => `vec3(${tint.map(number)})`))};
        const float scales[${kinds.length}] = ${list('float', looks.map(({ scale }) => number(scale)))};
        const float leans[${kinds.length}] = ${list('float', looks.map(({ lean }) => number(lean)))};
        const int sources[${kinds.length}] = ${list('int', looks.map(({ source }) => source))};
        const int styles[${kinds.length}] = ${list('int', looks.map(({ style }) => style))};
        int source, style;
        vec3 scanned(vec2 at, vec2 dx, vec2 dy) {
          ${sources.map((_, i) => `if (source == ${i}) return textureGrad(scan${i}, at, dx, dy).rgb;`).join('\n')}
          return vec3(1);
        }
        vec3 worn(vec2 at, vec2 dx, vec2 dy) {
          ${sources.map((_, i) => `if (source == ${i}) return textureGrad(arm${i}, at, dx, dy).rgb;`).join('\n')}
          return vec3(1, style == 5 ? .86 : 1.0, 0);
        }
        #define SCAN(at) scanned(at, .21 * dFdx(p), .21 * dFdy(p))
        #define LAWN (style == 1)
        #define BEDS (style == 2)
        #define PAVING (style == 3)
        #define ROAD (style == 4)
        ${groundTools}
      ` + shader.fragmentShader
        .replace('#include <lights_fragment_maps>', daylight)
        .replace('#include <lights_fragment_end>', dryRoad)
        .replace('#include <map_fragment>', `
          source = sources[kind];
          style = styles[kind];
          vec2 p = metres;
          vec3 tone = tints[kind], street = vec3(0, 255, 0);
          float scale = PAVING ? 1.0 / 3.0 : scales[kind];
          scanUv = p * vec2(1, -1) * scale;
          vec2 dx = dFdx(p) * scale, dy = dFdy(p) * scale;
          ${groundPlace}
          diffuseColor.rgb = tone * scanned(scanUv, dx, dy);
          vec3 worn = worn(scanUv, dx, dy);
        `)
        .replace('#include <color_fragment>', `if (style < 5) {\n${groundWear}\n}`)
        .replace('#include <roughnessmap_fragment>', `
          float roughnessFactor = worn.g;
          if (style < 5) {\n${groundGloss}\n}
        `)
        .replace('#include <normal_fragment_maps>', `
          if (style == 6) normal = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition)));
          else normal = normalize(normal + mat3(viewMatrix) * vec3(1, 0, -1) * leans[kind]);
        `)
        .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= worn.r;');
    };
    return material;
  }
  const paving = surface(slabs, [1.2, 1.34, 1.52], .74, 'PAVING');
  const road = surface(asphalt, [1.37, 1.33, 1.28], .68, 'ROAD');
  const paint = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0xe1ded1), roughness: .86,
    normalMap: asphalt.normalMap, normalScale: new THREE.Vector2(.35, .35),
    side: THREE.DoubleSide, shadowSide: THREE.BackSide
  });
  const yellow = paint.clone();
  yellow.color.setHex(0xd8a92c);
  // Traffic rubs the paint off the tips of the stones, so the road shows through, and leaves dirt on the rest. From afar only the
  // average of it is left.
  const worn = .25, roadShade = new THREE.Color(.078, .075, .072);
  paint.onBeforeCompile = yellow.onBeforeCompile = shader => {
    worldUv(shader);
    shader.uniforms.tarmac = { value: asphalt.map };
    shader.fragmentShader = `
      uniform sampler2D tarmac;
      ${groundTools}
    ` + shader.fragmentShader.replace('#include <map_fragment>', `
      vec2 p = vNormalMapUv * ${(1 / asphalt.map.repeat.x).toFixed(3)} * vec2(1, -1);
      float footprint = max(length(dFdx(p)), length(dFdy(p))), close = 1.0 - smoothstep(.02, .12, footprint);
      float rubbed = .4 * variation(p * 1.7) + .28 * variation(p * 11.0) + .32 * variation(p * 70.0);
      float gone = mix(${worn}, smoothstep(.5, .62, rubbed), close);
      diffuseColor.rgb *= mix(.9, .74 + .32 * variation(p * 3.1 + 7.0), close);
      diffuseColor.rgb = mix(diffuseColor.rgb, texture2D(tarmac, vNormalMapUv).rgb * vec3(${road.userData.tint}), .85 * gone);
    `);
  };
  for (const material of [paint, yellow]) material.userData.far = material.color.clone().multiplyScalar(.9).lerp(roadShade, .85 * worn);
  // Colour and shadow only. water.js adds the surface in the last pass, where it finds this alpha.
  function water(hex, mark) {
    const material = new THREE.MeshStandardMaterial({ color: new THREE.Color(hex), roughness: 1, envMapIntensity: .6, side: THREE.DoubleSide });
    material.onBeforeCompile = shader => {
      shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>',
        `#include <opaque_fragment>\n gl_FragColor.a = ${mark}.0;`);
    };
    material.customProgramCacheKey = () => 'water' + mark;
    return material;
  }
  const lake = water(0x36452e, LAKE);
  // The water of a model has the colour that the model gives it.
  const pool = water(0xffffff, LAKE);
  pool.vertexColors = true;
  // Both sides cast, or light leaks in where parapets meet the underside.
  const structure = new THREE.MeshStandardMaterial({ color: new THREE.Color(0x897c70), flatShading: true, shadowSide: THREE.DoubleSide, vertexColors: true });
  // River walls are blocks of granite, green and dark up to the line of the tide. map.js marks them with their height.
  structure.onBeforeCompile = shader => {
    shader.uniforms.stone = buildingScans.stone;
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\n varying vec3 place;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n place = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', `
      #include <common>
      uniform sampler2D stone;
      varying vec3 place;
      vec3 along, blocks;
      ${masonry}
    `).replace('#include <color_fragment>', `
      blocks = vec3(1, 0, 0);
      if (vColor.b < .998) {
        vec3 face = normalize(cross(dFdx(place), dFdy(place)));
        // Turn the courses in steps of 45 degrees, so the joints run on round a bend.
        bool top = face.y > .7;
        float turn = top ? 0.0 : floor(atan(face.x, -face.z) / .7854 + .5) * .7854;
        along = vec3(cos(turn), 0, sin(turn));
        vec2 metres = vec2(dot(place, along), top ? place.z : place.y);
        blocks = masonry(stone, metres / 3.8, .559, 3.4);
        float wet = vColor.b * 15.94 - 1.0, stain = texture2D(stone, metres / 23.0).r - .559;
        diffuseColor.rgb = vec3(.25, .235, .205) * blocks.x * (1.0 + stain);
        float tide = 1.0 - smoothstep(.55, 1.0, wet + stain * 1.6 + (blocks.x - 1.0) * .2);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.075, .088, .045) * blocks.x, tide * .85);
      }
    `).replace('#include <normal_fragment_maps>', `
      #include <normal_fragment_maps>
      normal = normalize(normal + .5 * mat3(viewMatrix) * (along * blocks.y + vec3(0, blocks.z, 0)));
    `);
  };
  // Stone tops, faces and gutters share one draw. Keep the narrow joins visible only up close.
  const kerb = new THREE.MeshStandardMaterial({ color: new THREE.Color(0x969389), flatShading: true, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  kerb.onBeforeCompile = shader => {
    shader.vertexShader = 'attribute vec4 color; varying vec3 place; varying vec2 profile;\n' + shader.vertexShader
      .replace('#include <project_vertex>', `
        #include <project_vertex>
        place = (modelMatrix * vec4(transformed, 1.0)).xyz;
        profile = vec2(dot(color.rg, vec2(1.0, 256.0)) / 90.0, color.b) * 255.0;
      `);
    shader.fragmentShader = `
      varying vec3 place;
      varying vec2 profile;
      ${groundTools}
    ` + shader.fragmentShader.replace('#include <lights_fragment_maps>', daylight).replace('#include <map_fragment>', `
      float footprint = max(length(dFdx(place)), length(dFdy(place)));
      float grit = variation((place.xz + place.y) * 47.0) - .5;
      diffuseColor.rgb *= 1.0 + .63 * grit * (1.0 - smoothstep(.006, .03, footprint));
      float way = profile.x, across = profile.y;
      if (across > 250.0) {
        vec3 side = normalize(cross(dFdx(place), dFdy(place)));
        float turn = floor(atan(side.x, -side.z) / .7854 + .5) * .7854;
        way = dot(place.xz, vec2(cos(turn), sin(turn))) / .9;
      } else {
        float gutter = 1.0 - smoothstep(39.0, 62.0, across);
        float seam = smoothstep(233.0, 240.0, across);
        diffuseColor.rgb *= 1.0 - .87 * gutter - .52 * seam;
        diffuseColor.rgb *= .67 + .33 * smoothstep(119.0, 134.0, across);
      }
      float edge = min(fract(way), 1.0 - fract(way)) * .9;
      diffuseColor.rgb *= 1.0 + (1.0 - smoothstep(.15, .6, footprint)) * .34 * (randomCell(vec2(floor(way), 3.0)) - .5);
      diffuseColor.rgb *= 1.0 - .66 * (1.0 - smoothstep(.03, .15, footprint)) * (1.0 - smoothstep(.003, .008 + footprint, edge));
    `);
  };
  const surfaces = {
    guideLayers, setGuide, distant,
    load: size => Promise.all(pictures.map(async fill => {
      await fill(size);
      filled.add(fill);
    })),
    loaded: () => pictures.map(fill => filled.has(fill)),
    // One at a time, so that no frame has to take them all.
    async sharpen(size) {
      if (size <= across) return;
      across = size;
      // One that does not come stays small, and the others go on.
      for (const fill of pictures) await fill(size).catch(console.error);
    },
    river: water(0x4b4a37, RIVER), lake, fountain: lake, pool,
    ground: paving,
    grass: surface(turf, [.42, 1.06, .54], .65, 'LAWN'),
    garden: surface(turf, [.42, 1.06, .54], .65, 'LAWN'),
    scrub: surface(turf, [.37, .93, .46], .9, 'LAWN'),
    flowerbed: surface(turf, [.65, .71, .37], 1.1, 'BEDS'),
    gravel: surface(gravel, [.81, .83, .82], .85),
    construction: surface(gravel, [.82, .66, .51], .95),
    ballast: surface(gravel, [.78, .86, 1], 1.1),
    sand: surface(gravel, [1.18, 1.03, .78], .32),
    setts: surface(stone, [1.5, 1.6, 1.8], .75),
    sett_road: surface(stone, [1.06, 1.14, 1.28], .8),
    cobbles: surface(stone, [.85, .92, 1.1], 1.25),
    plaza: paving, platform: paving,
    pavement: paving, paved_cycleway: paving, paved_road: paving,
    asphalt_path: surface(asphalt, [2.2, 2.1, 1.97], .48, 'ROAD'),
    steps: surface(slabs, [1, 1, 1], .6, 'PAVING'),
    road, cycleway: surface(asphalt, [2.05, 1.96, 1.84], .45, 'ROAD'),
    bus_lane: surface(asphalt, [2.2, .85, .7], .48, 'ROAD'),
    marking: paint, crossing: paint,
    yellow_marking: yellow,
    structure,
    kerb
  };
  return surfaces;
}
