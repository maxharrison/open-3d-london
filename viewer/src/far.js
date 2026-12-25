import * as THREE from 'three';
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
  shader.fragmentShader = `uniform float lit, lamp;\nuniform vec3 horizon;\n${varyings}
    float blockHash(vec2 p) {
      vec3 q = fract(p.xyx * vec3(.1031, .1030, .0973));
      q += dot(q, q.yzx + 33.33);
      return fract((q.x + q.y) * q.z);
    }
  ` + shader.fragmentShader.replace('#include <color_fragment>', `
    vec3 across = normalize(cross(dFdx(place), dFdy(place)));
    float upright = step(abs(across.y), .5), glazed = paint.a * upright;
    vec2 spot = vec2(dot(place, normalize(vec3(-across.z, 0, across.x) + vec3(.00001, 0, 0))) / 3.0, place.y / 3.3);
    float near = 1.0 - smoothstep(.12, .4, max(fwidth(spot.x), fwidth(spot.y)));
    vec2 inside = abs(fract(spot) - .5) * 2.0;
    // Walls that are mostly glass have it in bands.
    vec2 side = glazed > .45 ? vec2(1, glazed) : vec2(sqrt(glazed));
    float pane = mix(glazed, step(inside.x, side.x) * step(inside.y, side.y), near * step(.01, glazed));
    // Mortar, sills and grime make real walls darker and greyer than their paint.
    vec3 wall = mix(paint.rgb, mix(vec3(dot(paint.rgb, vec3(.3, .6, .1))), paint.rgb, .85) * .95, upright);
    diffuseColor.rgb = mix(wall, wall * .2 + vec3(.02, .028, .035), pane * step(paint.a, .98));
    // Towers of glass mirror the sky.
    float tower = step(.98, paint.a);
    diffuseColor.rgb *= 1.0 - .7 * tower;
  `).replace('#include <lights_fragment_maps>', daylight)
    .replace('#include <emissivemap_fragment>', `
      #include <emissivemap_fragment>
      float on = mix(lit * .5, step(1.0 - lit, blockHash(floor(spot) + 5.0)) * .7, near);
      totalEmissiveRadiance += vec3(.23, .135, .06) * lamp * on * pane * (1.0 - .75 * tower)
        + horizon * tower * mix(.2, .15 + .1 * blockHash(floor(spot)), near);
    `);
};

export function blocksMesh({ positions, colour, index, large, bounds }) {
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 4, true));
  geometry.setAttribute('paintwork', new THREE.BufferAttribute(colour, 4, true).onUpload(release));
  geometry.setIndex(new THREE.BufferAttribute(index, 1));
  bound(geometry, bounds);
  const mesh = new THREE.Mesh(geometry, material);
  mesh.scale.setScalar(32767 * .02);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.userData = { kind: 'buildings', large };
  return mesh;
}
