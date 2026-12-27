import * as THREE from 'three';
import { lampColours } from './glass.js';
import { bound } from './layers.js';
import { daylight, release, sky, windows } from './materials.js';

// The simple blocks that stand for the buildings of a cell from afar. Each corner has its colour and how much of the
// wall is glass. Rows of windows show as faint bands, and some of them light up at dusk.
const material = new THREE.MeshStandardMaterial({ roughness: .8, flatShading: true, shadowSide: THREE.BackSide });
material.onBeforeCompile = shader => {
  Object.assign(shader.uniforms, windows, sky);
  const varyings = 'varying vec4 paint;\nvarying vec3 place, lean;\n';
  shader.vertexShader = 'attribute vec4 paintwork;\n' + varyings + shader.vertexShader.replace('#include <begin_vertex>', `
    #include <begin_vertex>
    paint = vec4(pow(paintwork.rgb, vec3(2.2)), paintwork.a);
    place = mat3(modelMatrix) * position;
  `);
  shader.fragmentShader = `uniform float lit, lamp;\nuniform vec3 horizon;\n${lampColours}\n${varyings}
    float blockHash(vec2 p) {
      vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973));
      q += dot(q, q.yzx + 33.33);
      return fract((q.x + q.y) * q.z);
    }
    // Lit panes, in clusters that grow with the distance and get fainter, so that a district keeps its sparkle.
    float lamps(vec2 pane, float size, float share) {
      return share + (step(1.0 - share, blockHash(floor(pane / size) + 5.0)) - share) / size;
    }
  ` + shader.fragmentShader.replace('#include <color_fragment>', `
    vec3 across = normalize(cross(dFdx(place), dFdy(place)));
    float upright = step(abs(across.y), .5), glazed = paint.a * upright;
    vec2 spot = vec2(dot(place, normalize(vec3(-across.z, 0, across.x) + vec3(.00001, 0, 0))) / 3.0, place.y / 3.3);
    float grain = max(fwidth(spot.x), fwidth(spot.y)), near = 1.0 - smoothstep(.12, .4, grain);
    vec2 inside = abs(fract(spot) - .5) * 2.0;
    // Walls that are mostly glass have it in bands.
    vec2 side = glazed > .45 ? vec2(1, glazed) : vec2(sqrt(glazed));
    float pane = mix(glazed, step(inside.x, side.x) * step(inside.y, side.y), near * step(.01, glazed));
    diffuseColor.rgb = mix(paint.rgb, paint.rgb * .2 + vec3(.02, .028, .035), pane * step(paint.a, .98));
    // Towers of glass mirror the sky.
    float tower = step(.98, paint.a);
    diffuseColor.rgb *= 1.0 - .85 * tower;
  `).replace('#include <lights_fragment_maps>', daylight + `
      // Brick gets more light in the shade, as in layers.js. Its strong colour gives it away.
      vec3 sunlit = reflectedLight.directDiffuse / max(material.diffuseContribution, vec3(.001));
      float brick = upright * smoothstep(.35, .55, 1.0 - paint.b / max(paint.r, .001));
      iblIrradiance *= mix(vec3(1), vec3(1.95, 1.9, 1.85), brick * (1.0 - smoothstep(0.0, .25, max(sunlit.r, sunlit.g))));
    `)
    .replace('#include <emissivemap_fragment>', `
      #include <emissivemap_fragment>
      float share = lit * (1.0 - .4 * tower), reach = log2(max(1.0, grain * 4.0)), size = exp2(floor(reach));
      // The lamps of a glass tower burn in rows, as in layers.js.
      vec2 panes = spot * vec2(2, 1), rows = panes * vec2(1.0 - .6 * tower, 1);
      float on = .7 * mix(lamps(rows, size, share), lamps(rows, 2.0 * size, share), fract(reach));
      // The lit panes of a glass tower fade towards their average, or it outshines the near ones.
      on = mix(on, .7 * share, tower * .65 * smoothstep(.12, .3, grain));
      totalEmissiveRadiance += mix(HOME, OFFICE, tower) * lamp * on * pane * (1.0 - .2 * tower)
        + horizon * vec3(.72, .91, 1.05) * tower * mix(.22, .21 + .2 * step(.94, blockHash(floor(panes))), near) * (1.0 - .35 * near * step(.8, fract(spot.y)))
        + horizon * .05 * pane * (1.0 - tower);
    `);
};

export function blocksMesh({ positions, colour, index, step, bounds }) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4, true));
  geometry.setAttribute('paintwork', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  bound(geometry, bounds);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.scale.setScalar(32767 * step);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.userData.kind = 'buildings';
  return mesh;
}
