import * as THREE from 'three';
import { bound } from './layers.js';
import { blocksMesh } from './far.js';
import { daylight, release } from './materials.js';
import { LAKE, RIVER } from './water.js';

// All that lies more than a few kilometres away: squares of 8 by 8 cells, each with a picture from above on a coarse
// ground, and blocks for its large buildings. horizon.py writes them. The alpha of the picture tells water from land.
function groundMaterial(map) {
  const material = new THREE.MeshStandardMaterial({ map, roughness: .9 });
  material.onBeforeCompile = shader => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <map_fragment>', `
      vec4 seen = texture2D(map, vMapUv);
      if (seen.a < .17) discard;
      diffuseColor.rgb = seen.rgb;
    `).replace('#include <lights_fragment_maps>', daylight)
      .replace('#include <opaque_fragment>', `#include <opaque_fragment>
        gl_FragColor.a = seen.a > .83 ? 1.0 : seen.a > .5 ? ${LAKE}.0 : ${RIVER}.0;`);
  };
  return material;
}

export async function horizonMesh({ ground, blocks, shown }, renderer) {
  const map = new THREE.Texture(await createImageBitmap(new Blob([shown]), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = renderer.capabilities.getMaxAnisotropy();
  map.onUpdate = () => map.image.close();
  map.needsUpdate = true;
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(ground.positions, 4, true));
  geometry.setAttribute('normal', new THREE.BufferAttribute(ground.normals, 4, true).onUpload(release));
  geometry.setAttribute('uv', new THREE.BufferAttribute(ground.uv, 2, true).onUpload(release));
  geometry.setIndex(new THREE.BufferAttribute(ground.index, 1));
  bound(geometry, ground.bounds);
  // An array of materials makes three.js draw the groups, and show() sets those.
  const land = new THREE.Mesh(geometry, [groundMaterial(map)]), group = new THREE.Group();
  land.scale.setScalar(32767 * ground.step);
  land.receiveShadow = true;
  land.userData = { kind: 'horizon', sizes: [ground.index.length], water: ground.water, starts: ground.starts };
  group.userData.horizon = true;
  group.add(land);
  if (blocks.index.length) {
    const mesh = blocksMesh(blocks);
    mesh.material = [mesh.material];
    mesh.userData.starts = blocks.starts;
    group.add(mesh);
  }
  return group;
}

// Draw only some of the cells. wanted says yes or no for each, in the order of the file.
export function show(group, wanted) {
  group.visible = wanted.includes(true);
  for (const { geometry, userData: { starts } } of group.children) {
    geometry.clearGroups();
    wanted.forEach((yes, i) => {
      const last = geometry.groups.at(-1), start = starts[i], count = starts[i+1] - start;
      if (!yes || !count) return;
      if (last && last.start + last.count === start) last.count += count;
      else geometry.addGroup(start, count, 0);
    });
  }
}
