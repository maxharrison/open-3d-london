import * as THREE from 'three';
import { createFurniture } from './furniture.js';
import { daylight, windows } from './materials.js';
import { readJson } from './read.js';

// How far away each level still shows, and what a car can hit, in metres.
const NEAR = 60, FAR = 350, SOLID = 60;

// glow marks lamps and lit glass. They shine as much as the windows do at dusk. Below 0 it marks dark places.
const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6 });
material.onBeforeCompile = shader => {
  Object.assign(shader.uniforms, windows);
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float glow;\nvarying float glowing;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nglowing = glow;');
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float glowing;\nuniform float lit, lamp;')
    .replace('#include <lights_fragment_maps>', daylight)
    .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += diffuseColor.rgb * max(glowing, 0.0) * 2.5 * lit * lamp;')
    .replace('#include <opaque_fragment>', 'outgoingLight *= 1.0 + min(glowing, 0.0);\n#include <opaque_fragment>');
};

// Draw the lamps, benches, post boxes and all else that stands in the streets, round the camera. Each kind has one mesh for
// what is close and one for what is farther, however many there are. generator/PIECES.md describes the files.
export function setupStreet({ scene, prepare, nearby, redraw }) {
  const files = new Map(), kinds = createFurniture(), group = new THREE.Group(), before = new THREE.Vector3(Infinity), stood = new THREE.Vector3(Infinity);
  let stale = true, changes = 0, counted, corners = [];
  for (const [name, kind] of Object.entries(kinds)) kind.meshes = [kind.near, kind.far].map((shape, i) => {
    const mesh = new THREE.InstancedMesh(shape, material, 64);
    mesh.count = 0;
    mesh.castShadow = !i;
    mesh.receiveShadow = true;
    mesh.frustumCulled = mesh.visible = false;
    mesh.userData.kind = name;
    return mesh;
  });
  const meshes = Object.values(kinds).flatMap(kind => kind.meshes);
  prepare(meshes[0]).then(() => {
    group.add(...meshes);
    scene.add(group);
    stale = true;
    redraw();
  });
  async function load(cell) {
    files.set(cell, []);
    const found = await readJson(`tiles/${cell.piece}/street_${cell.name}.js`, 'street');
    // Leave out kinds that have no model yet.
    files.set(cell, Object.entries(found).filter(([kind]) => kinds[kind]).map(([kind, list]) => {
      const things = [];
      for (let i = 0; i < list.length; i += 4) {
        things.push({ x: cell.x + list[i] / 10, y: list[i+2] / 100, z: cell.z + list[i+1] / 10, turn: (180 - list[i+3]) * Math.PI / 180 });
      }
      return { ...kinds[kind], things };
    }));
    stale = true;
    changes++;
    redraw();
  }
  function put(mesh, { x, y, z, turn }) {
    if (mesh.count === mesh.instanceMatrix.count) {
      const old = mesh.instanceMatrix;
      mesh.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(2 * old.array.length), 16);
      mesh.instanceMatrix.array.set(old.array);
      mesh.dispose();
    }
    const sin = Math.sin(turn), cos = Math.cos(turn);
    mesh.instanceMatrix.array.set([cos, 0, -sin, 0, 0, 1, 0, 0, sin, 0, cos, 0, x, y, z, 1], 16 * mesh.count++);
  }
  return {
    update(eye) {
      if (!stale && before.distanceTo(eye) < 5) return;
      before.copy(eye);
      stale = false;
      const cells = eye.y < 2 * FAR ? nearby(eye, FAR) : [];
      for (const cell of cells) if (!files.has(cell)) load(cell).catch(console.error);
      for (const mesh of meshes) mesh.count = 0;
      for (const { meshes: [close, simple], things } of cells.flatMap(cell => files.get(cell) ?? [])) for (const thing of things) {
        const away = Math.hypot(thing.x - eye.x, thing.y - eye.y, thing.z - eye.z);
        if (away < FAR) put(away < NEAR ? close : simple, thing);
      }
      for (const mesh of meshes) {
        mesh.visible = mesh.count > 0;
        mesh.boundingSphere = null;
        mesh.instanceMatrix.needsUpdate = true;
      }
    },
    // The sides of what stands near a point, as [x, z, x, z, low, high]. The list is a new one once it changes.
    solids(point) {
      if (stood.distanceTo(point) < SOLID / 2 && counted === changes) return corners;
      stood.copy(point);
      counted = changes;
      corners = [];
      for (const { solid, things } of nearby(point, SOLID).flatMap(cell => files.get(cell) ?? [])) if (solid) for (const { x, y, z, turn } of things) {
        if (Math.hypot(x - point.x, z - point.z) > SOLID) continue;
        const [w, d, h] = solid, sin = Math.sin(turn), cos = Math.cos(turn);
        const edge = [[-w, -d], [w, -d], [w, d], [-w, d]].map(([a, b]) => [x + a * cos + b * sin, z - a * sin + b * cos]);
        edge.forEach((from, i) => corners.push([...from, ...edge[(i + 1) % 4], y, y + h]));
      }
      return corners;
    }
  };
}
