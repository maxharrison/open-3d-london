import * as THREE from 'three';
import { LAKE, RIVER } from './water.js';

export const buildingScans = {};
// The share of windows with a lamp on, and how bright the lamps are.
export const windows = { lit: { value: 0 }, lamp: { value: 1 } };
// The sky that windows reflect and the background shows. sunshine is what a white wall facing the sun gives back.
const vector = () => ({ value: new THREE.Vector3() });
export const sky = { sunward: vector(), zenith: vector(), horizon: vector(), glow: vector(), sunshine: vector(), cloud: { value: 0 } };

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
    iblIrradiance *= sky > 0.0 ? mix(vec3(1.06, .90, .72), vec3(.38, .35, .32), sky) : mix(vec3(1.06, .90, .72), vec3(1.1, 1.25, 1.35), -sky);
    radiance *= 1.0 - .55 * material.roughness;
  #endif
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

export function createSurfaces(renderer, width, height, redraw) {
  // Use the same world coordinates across tile boundaries, at each scan's scale.
  const loader = new THREE.TextureLoader();
  // Walls need more samples than the ground does to stay sharp at a slant.
  function repeat(key, samples = 16) {
    const texture = loader.load(scans[key], redraw);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.anisotropy = Math.min(samples, renderer.capabilities.getMaxAnisotropy());
    return texture;
  }
  // Pack a wall scan's brightness and the two slopes of its surface into one texture. A shader can read only 16.
  function pack(paint, relief) {
    const canvas = document.createElement('canvas'), texture = new THREE.Texture(canvas);
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.anisotropy = Math.min(16, renderer.capabilities.getMaxAnisotropy());
    const image = key => Object.assign(new Image(), { src: scans[key] });
    const sources = [image(paint), image(relief)];
    Promise.all(sources.map(source => source.decode())).then(() => {
      canvas.width = sources[0].width;
      canvas.height = sources[0].height;
      const context = canvas.getContext('2d', { willReadFrequently: true });
      const [value, slope] = sources.map(source => {
        context.drawImage(source, 0, 0, canvas.width, canvas.height);
        return context.getImageData(0, 0, canvas.width, canvas.height);
      });
      for (let i = 0; i < value.data.length; i += 4) {
        value.data[i] = (value.data[i] + value.data[i+1] + value.data[i+2]) / 3;
        value.data[i+1] = slope.data[i];
        value.data[i+2] = slope.data[i+1];
      }
      context.putImageData(value, 0, 0);
      texture.needsUpdate = true;
      redraw();
    });
    return texture;
  }
  // The building shader reads relative brightness, so leave these scans unconverted. Plaster borrows the concrete relief.
  for (const [name, paint, relief] of [
    ['brick', 'brick_wall_09', 'brick_wall_09'], ['stone', 'sandstone_blocks_08', 'sandstone_blocks_08'],
    ['concrete', 'concrete_wall_004', 'concrete_wall_004'], ['render', 'grey_plaster_02', 'concrete_wall_004']
  ]) buildingScans[name] = { value: pack(paint + '_diff', relief + '_nor_gl') };
  for (const [name, source] of Object.entries({
    ballast: 'gravel_stones', felt: 'bitumen', slate: 'roof_slates_02', clay: 'clay_roof_tiles_02'
  })) {
    buildingScans[name] = { value: repeat(source + '_diff') };
  }
  function scan(name, metres) {
    function channel(key) {
      const texture = repeat(name + '_' + key, 8);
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
  const guide = loader.load(scans.guide, redraw);
  guide.flipY = false;
  guide.generateMipmaps = false;
  guide.minFilter = guide.magFilter = THREE.NearestFilter;

  function surface(maps, tint, relief, style = 'PATH') {
    const material = new THREE.MeshStandardMaterial({
      ...maps, color: new THREE.Color(...tint), normalScale: new THREE.Vector2(relief, relief),
      side: THREE.DoubleSide, shadowSide: THREE.BackSide, vertexColors: true
    });
    // Anchor weathering to metres across the whole city, independent of tile LOD.
    material.onBeforeCompile = shader => {
      worldUv(shader);
      shader.uniforms.dirt = { value: soil.map };
      shader.uniforms.streetGuide = { value: guide };
      shader.uniforms.citySize = { value: new THREE.Vector2(width, height) };
      shader.uniforms.scaleMetres = { value: 1 / maps.map.repeat.x };
      shader.defines[style] = 1;
      shader.fragmentShader = `
        uniform sampler2D dirt, streetGuide;
        uniform vec2 citySize;
        uniform float scaleMetres;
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
      ` + shader.fragmentShader
        .replace('#include <lights_fragment_maps>', daylight)
        .replace('#include <map_fragment>', `
          vec2 p = vMapUv * scaleMetres * vec2(1, -1);
          float footprint = max(length(dFdx(p)), length(dFdy(p)));
          float detail = 1.0 - smoothstep(.04, .38, footprint);
          float broad = variation(p / 56.0) - .5;
          float fine = (variation(p / 5.7) - .5) * (1.0 - smoothstep(.6, 3.0, footprint));
          float damp = 0.0;
          scanUv = vMapUv;
          #if defined(PAVING) || defined(ROAD)
            vec3 street = floor(texture2D(streetGuide, p / citySize).rgb * 255.0 + .5);
            float angle = street.r * 3.14159265 / 255.0;
          #endif
          #if defined(LAWN) || defined(BEDS)
            // Warp the scan gradually so repeated stones fall in different places.
            scanUv += vec2(fine, variation(p / 4.3 + 17.0)) * .48;
            damp = smoothstep(-.22, .38, broad + fine * .65);
          #elif defined(PAVING)
            // Stagger 60 x 45 cm slabs. Each scan contains six slabs per axis.
            angle = radians(5.0) * floor(degrees(angle) / 5.0 + .5);
            vec2 along = vec2(cos(angle), sin(angle));
            vec2 slab = vec2(dot(p, along), dot(p, vec2(-along.y, along.x))) / vec2(.6, .45);
            slab.x += .5 * mod(floor(slab.y), 2.0);
            scanUv = slab / 6.0;
          #elif defined(ROAD)
            // Reconstruct lateral distance inside the guide's 1 m pixel.
            vec2 across = vec2(-sin(angle), cos(angle));
            float lateral = (street.g - 128.0) * .1 + dot(fract(p) - .5, across);
            float lanes = mod(street.b, 8.0);
            float approach = floor(street.b / 8.0) / 31.0;
            float lane = lateral + mod(lanes, 2.0) * 1.65 + fine * .16;
            float wheel = abs(abs(mod(lane, 3.3) - 1.65) - .79);
            float tracks = (1.0 - smoothstep(.04, .37, wheel)) * detail * approach
                         * (1.0 - smoothstep(1.55, 1.65, abs(lateral) / max(1.0, lanes)));
            float repairs = smoothstep(.66, .72, variation(p / 8.0 + fine * .3) + broad * .25);
            damp = tracks * (.26 + fine * .32) + repairs * .48;
          #endif
          // Sample every scan, and orient the normal map, in the warped or tiled coordinates.
          #define vMapUv scanUv
          #define vNormalMapUv scanUv
          #define vRoughnessMapUv scanUv
          #define vAoMapUv scanUv
          #include <map_fragment>
        `)
        .replace('#include <color_fragment>', `
          vec3 dust = texture2D(dirt, p * .071 + .27).rgb;
          #if defined(LAWN) || defined(BEDS)
            vec2 turned = mat2(.8, -.6, .6, .8) * p;
            vec3 second = texture2D(map, turned * .21 + broad).rgb * diffuse;
            diffuseColor.rgb = mix(diffuseColor.rgb, second, smoothstep(-.3, .3, fine));
            float growth = variation(p * 1.3 + fine);
            diffuseColor.rgb *= mix(vec3(.78, .83, .69), vec3(1.23, 1.08, .9), growth);
            #ifdef BEDS
              float petals = smoothstep(.68, .83, variation(p * 8.0)) * detail;
              diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.62, .21, .12), petals * growth);
            #endif
          #elif defined(PAVING)
            vec2 edge = min(fract(slab), 1.0 - fract(slab)) * vec2(.6, .45);
            float joint = 1.0 - smoothstep(.002, .009 + footprint * .5, min(edge.x, edge.y));
            diffuseColor.rgb *= 1.0 + detail * ((randomCell(floor(slab)) - .5) * .19 - .32 * joint);
          #elif defined(ROAD)
            float seam = abs(variation(p * .68 + fine) + .08 * variation(p * 12.0) - .54);
            float crack = (1.0 - smoothstep(.001, .006 + footprint * .2, seam)) * detail;
            diffuseColor.rgb *= 1.0 - .34 * damp - .44 * crack * smoothstep(.06, .3, fine);
          #endif
          diffuseColor.rgb *= 1.0 + broad * .26 + fine * .12;
          diffuseColor.rgb = mix(diffuseColor.rgb, dust, vColor.r * (.18 + dust.g * .7));
          diffuseColor.rgb *= vColor.g;
        `)
        .replace('#include <roughnessmap_fragment>', `
          #include <roughnessmap_fragment>
          roughnessFactor = clamp(roughnessFactor - .22 * damp + .09 * fine, .35, 1.0);
        `);
    };
    material.customProgramCacheKey = () => style;
    return material;
  }
  const paving = surface(slabs, [1.32, 1.36, 1.43], .52, 'PAVING');
  const road = surface(asphalt, [.82, .84, .88], .48, 'ROAD');
  const paint = new THREE.MeshStandardMaterial({
    color: new THREE.Color(0xe1ded1), roughness: .86,
    normalMap: asphalt.normalMap, normalScale: new THREE.Vector2(.35, .35),
    side: THREE.DoubleSide, shadowSide: THREE.BackSide
  });
  const yellow = paint.clone();
  yellow.color.setHex(0xd8a92c);
  paint.onBeforeCompile = yellow.onBeforeCompile = worldUv;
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
  return {
    river: water(0x4b4a37, RIVER), lake, fountain: lake,
    ground: paving,
    grass: surface(turf, [.37, 1.15, .64], .65, 'LAWN'),
    garden: surface(turf, [.43, 1.02, .61], .65, 'LAWN'),
    scrub: surface(turf, [.31, .77, .34], 1.15, 'LAWN'),
    flowerbed: surface(turf, [.65, .71, .37], 1.1, 'BEDS'),
    gravel: surface(gravel, [.81, .83, .82], .85),
    construction: surface(gravel, [.82, .66, .51], .95),
    sand: surface(gravel, [1.18, 1.03, .78], .32),
    setts: surface(stone, [1.5, 1.6, 1.8], .75),
    sett_road: surface(stone, [1.06, 1.14, 1.28], .8),
    cobbles: surface(stone, [.85, .92, 1.1], 1.25),
    plaza: paving,
    pavement: paving, paved_cycleway: paving, paved_road: paving,
    asphalt_path: surface(asphalt, [1.32, 1.3, 1.26], .48),
    steps: surface(slabs, [1, 1, 1], .6, 'PAVING'),
    road, cycleway: surface(asphalt, [1.04, 1.03, 1], .45),
    bus_lane: surface(asphalt, [1.45, .52, .44], .48, 'ROAD'),
    marking: paint, crossing: paint,
    yellow_marking: yellow,
    structure,
    kerb: new THREE.MeshStandardMaterial({ color: new THREE.Color(0x958f83),
      flatShading: true, side: THREE.DoubleSide })
  };
}
