import * as THREE from 'three';
import { daylight, windows } from './materials.js';

// glow marks lamps and lit glass. They shine as much as the windows do at dusk. Below 0 it marks dark places. Where things are
// painted, pure white takes the colour of the copy.
export function thingMaterial(painted = false) {
  const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6 });
  material.userData.painted = painted;
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, windows);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float glow;\nvarying float glowing;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nglowing = glow;')
      .replace('#include <color_vertex>', `
        #include <color_vertex>
        #ifdef USE_INSTANCING_COLOR
          if (min(color.r, min(color.g, color.b)) < .999) vColor.rgb = color;
        #endif
      `);
    shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float glowing;\nuniform float lit, lamp;')
      .replace('#include <lights_fragment_maps>', daylight)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * max(glowing, 0.0) * 2.5 * lit * lamp;')
      .replace('#include <opaque_fragment>', 'outgoingLight *= 1.0 + min(glowing, 0.0);\n#include <opaque_fragment>');
  };
  return material;
}

// Draw many copies of a few shapes round the camera. kinds holds {near, far, solid} for each name, as in furniture.js. Each kind
// has one mesh for what is close and one for what is farther, however many copies there are. Without a far shape the near one stays.
// A thing is { x, y, z, turn }, with tilt for what leans up at its front and colour for its paint, where the material knows of one.
export function setupCopies({ scene, prepare, redraw, kinds, material, near, far }) {
  const group = new THREE.Group();
  for (const [name, kind] of Object.entries(kinds)) kind.meshes = [kind.near, kind.far].map((shape, i) => {
    if (!shape) return;
    const mesh = new THREE.InstancedMesh(shape, material, 64);
    mesh.count = 0;
    mesh.castShadow = !i;
    mesh.receiveShadow = true;
    mesh.frustumCulled = mesh.visible = false;
    mesh.userData.kind = name;
    if (material.userData.painted) mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(64 * 3), 3);
    return mesh;
  });
  const meshes = Object.values(kinds).flatMap(kind => kind.meshes).filter(Boolean);
  prepare(meshes[0]).then(() => {
    group.add(...meshes);
    scene.add(group);
    redraw();
  });
  function double(old, size) {
    const list = new THREE.InstancedBufferAttribute(new Float32Array(2 * old.array.length), size);
    list.array.set(old.array);
    return list;
  }
  function put(mesh, { x, y, z, turn, tilt = 0, colour }) {
    if (mesh.count === mesh.instanceMatrix.count) {
      mesh.instanceMatrix = double(mesh.instanceMatrix, 16);
      if (mesh.instanceColor) mesh.instanceColor = double(mesh.instanceColor, 3);
      mesh.dispose();
    }
    const sin = Math.sin(turn), cos = Math.cos(turn), up = Math.sin(tilt), flat = Math.cos(tilt);
    mesh.instanceColor?.array.set(colour ?? [1, 1, 1], 3 * mesh.count);
    mesh.instanceMatrix.array.set([cos, 0, -sin, 0, -sin * up, flat, -cos * up, 0, sin * flat, up, cos * flat, 0, x, y, z, 1], 16 * mesh.count++);
  }
  return {
    // groups is a list of { kind, things }.
    draw(eye, groups) {
      for (const mesh of meshes) mesh.count = 0;
      for (const { kind, things } of groups) {
        const [close, simple] = kinds[kind].meshes;
        for (const thing of things) {
          const away = Math.hypot(thing.x - eye.x, thing.y - eye.y, thing.z - eye.z), mesh = away < far && (away < near || !simple ? close : simple);
          if (mesh) put(mesh, thing);
        }
      }
      for (const mesh of meshes) {
        mesh.visible = mesh.count > 0;
        mesh.boundingSphere = null;
        mesh.instanceMatrix.needsUpdate = true;
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      }
    },
    // The sides of what stands within reach of a point, as [x, z, x, z, low, high].
    edges(point, groups, reach) {
      const found = [];
      for (const { kind, things } of groups) if (kinds[kind].solid) for (const { x, y, z, turn } of things) {
        if (Math.hypot(x - point.x, z - point.z) > reach) continue;
        const [w, d, h] = kinds[kind].solid, sin = Math.sin(turn), cos = Math.cos(turn);
        const edge = [[-w, -d], [w, -d], [w, d], [-w, d]].map(([a, b]) => [x + a * cos + b * sin, z - a * sin + b * cos]);
        edge.forEach((from, i) => found.push([...from, ...edge[(i + 1) % 4], y, y + h]));
      }
      return found;
    }
  };
}
