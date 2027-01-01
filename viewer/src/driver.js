import * as THREE from 'three';
import { createPerson } from './person.js';

// Somebody at a steering wheel, without the legs and the rucksack, which nobody can see. A seat says where the hips are, how far
// the back leans, and where the wheel is: its middle, its radius and how far its top leans away.
export function createDriver() {
  const { person, hold, dress } = createPerson(0, true), hips = new THREE.Vector3(), palms = [new THREE.Vector3(), new THREE.Vector3()];
  return { person, dress, steer({ at, back, wheel: [x, y, z], ring, tilt }, turn) {
    palms.forEach((palm, i) => {
      const angle = (i ? -1.05 : 1.05) - turn;
      palm.set(x - ring * Math.sin(angle), y + ring * Math.cos(angle) * Math.cos(tilt), z + ring * Math.cos(angle) * Math.sin(tilt));
    });
    hold(hips.fromArray(at), palms, turn * .3, -back);
  } };
}
