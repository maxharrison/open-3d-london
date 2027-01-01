import * as THREE from 'three';

// Places on a track. points are its corners, and along has the metres to each of them.

// The point so many metres along a track.
export function place({ points, along }, s, to = new THREE.Vector3()) {
  let low = 0, high = along.length - 1;
  while (high - low > 1) {
    const middle = (low + high) >> 1;
    if (along[middle] <= s) low = middle;
    else high = middle;
  }
  return to.lerpVectors(points[low], points[high], (s - along[low]) / (along[high] - along[low]));
}
// What runs on two points of a track lies between them and looks ahead.
export function lay(row, s, reach) {
  const back = place(row, s - reach), front = place(row, s + reach), middle = back.clone().lerp(front, .5);
  return { middle, yaw: Math.atan2(front.x - back.x, front.z - back.z), tilt: Math.atan2(front.y - back.y, Math.hypot(front.x - back.x, front.z - back.z)) };
}
