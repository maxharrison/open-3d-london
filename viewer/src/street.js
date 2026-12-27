import * as THREE from 'three';
import { setupCopies, thingMaterial } from './copies.js';
import { createFurniture } from './furniture.js';
import { readJson } from './read.js';

// How far away each level still shows, and what a car can hit, in metres.
const NEAR = 60, FAR = 350, SOLID = 60;

// Draw the lamps, benches, post boxes and all else that stands in the streets, round the camera. generator/PIECES.md describes
// the files.
export function setupStreet({ scene, prepare, nearby, redraw }) {
  const files = new Map(), kinds = createFurniture(), before = new THREE.Vector3(Infinity), stood = new THREE.Vector3(Infinity);
  let stale = true, changes = 0, counted, corners = [];
  const copies = setupCopies({ scene, prepare, kinds, material: thingMaterial(), near: NEAR, far: FAR, redraw() {
    stale = true;
    redraw();
  } });
  async function load(cell) {
    files.set(cell, []);
    const found = await readJson(`tiles/${cell.piece}/street_${cell.name}.js`, 'street');
    // Leave out kinds that have no model yet.
    files.set(cell, Object.entries(found).filter(([kind]) => kinds[kind]).map(([kind, list]) => {
      const things = [];
      for (let i = 0; i < list.length; i += 4) {
        things.push({ x: cell.x + list[i] / 10, y: list[i+2] / 100, z: cell.z + list[i+1] / 10, turn: (180 - list[i+3]) * Math.PI / 180 });
      }
      return { kind, things };
    }));
    stale = true;
    changes++;
    redraw();
  }
  const near = (point, reach) => nearby(point, reach).flatMap(cell => files.get(cell) ?? []);
  return {
    update(eye) {
      if (!stale && before.distanceTo(eye) < 5) return;
      before.copy(eye);
      stale = false;
      const low = eye.y < 2 * FAR;
      if (low) for (const cell of nearby(eye, FAR)) if (!files.has(cell)) load(cell).catch(console.error);
      copies.draw(eye, low ? near(eye, FAR) : []);
    },
    // The sides of what stands near a point. The list is a new one once it changes.
    solids(point) {
      if (stood.distanceTo(point) < SOLID / 2 && counted === changes) return corners;
      stood.copy(point);
      counted = changes;
      return corners = copies.edges(point, near(point, SOLID), SOLID);
    }
  };
}
