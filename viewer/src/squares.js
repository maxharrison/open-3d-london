import * as THREE from 'three';
import { geometryOf } from './layers.js';
import { daylight, windows } from './materials.js';

// Paint that shows glass where pane is 1, with a lamp behind it at dusk. A pane up to .4 lies out of the sun.
const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .62, polygonOffset: true,
  polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
material.onBeforeCompile = shader => {
  Object.assign(shader.uniforms, windows);
  shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute float pane;\nvarying float glazed;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nglazed = pane;');
  shader.fragmentShader = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying float glazed;\nuniform float lit, lamp;')
    .replace('#include <lights_fragment_maps>', daylight + '\niblIrradiance *= vec3(1.18, 1.05, .93);')
    .replace('#include <lights_fragment_end>', `
      #include <lights_fragment_end>
      if (glazed < .5) reflectedLight.directDiffuse *= 1.0 - 2.5 * glazed;
    `)
    .replace('#include <emissivemap_fragment>', `
      #include <emissivemap_fragment>
      if (glazed > .5) {
        roughnessFactor = .12;
        totalEmissiveRadiance += vec3(.23, .135, .06) * lamp * lit;
      }
    `);
};

// Detail near the camera, built in squares and dropped behind it. Doors, shopfronts and dormers show from across the
// street, and ledges, window surrounds and chimney pots only from close by.
// A fast plane would have passed them before they are built, so it does without.
const RANGE = { doors: { near: 260, far: 320, fast: 110 }, trims: { near: 150, far: 190, fast: 60 } };

export function setupSquares(ask, redraw) {
  const group = new THREE.Group();
  let building = 0, last = 0, pace = 0;
  const before = new THREE.Vector3();
  function drop(square) {
    square.mesh?.removeFromParent();
    square.mesh?.geometry.dispose();
    square.mesh = null;
  }
  // Leave out the buildings that a model replaces now.
  async function build(cell, square) {
    square.loading = true;
    building++;
    const hidden = cell.hidden, found = await ask(cell, square, [...hidden]);
    building--;
    square.loading = false;
    if (found && cell.near && square.wanted && hidden === cell.hidden) {
      drop(square);
      const mesh = square.mesh = new THREE.Mesh(geometryOf(found), material);
      mesh.position.set(cell.x, 0, cell.z);
      mesh.updateMatrixWorld();
      mesh.userData = { kind: 'buildings', walls: found.walls };
      mesh.receiveShadow = true;
      group.add(mesh);
      square.stale = false;
    }
    redraw();
  }
  return {
    group,
    update(eye, cells) {
      const now = performance.now(), moved = before.distanceTo(eye) / Math.max(.001, (now - last) / 1000);
      pace = moved < 500 ? THREE.MathUtils.lerp(pace, moved, .1) : 0;
      last = now;
      before.copy(eye);
      for (const cell of cells) for (const square of cell.squares) {
        const { near, far, fast } = RANGE[square.kind], x = cell.x + square.x - eye.x, z = cell.z + square.z - eye.z;
        const distance = Math.sqrt(x * x + z * z + (eye.y - 20) ** 2);
        square.wanted = distance < (square.mesh ? far : pace > fast ? 0 : near);
        if (square.mesh && !square.wanted) drop(square);
        // Build a few at a time, the rest in later frames.
        if (square.wanted && (!square.mesh || square.stale) && !square.loading && building < 3) build(cell, square);
        if (square.mesh) square.mesh.castShadow = distance < 140;
      }
    },
    drop(cell) {
      for (const square of cell.squares) {
        square.wanted = false;
        drop(square);
      }
    }
  };
}
