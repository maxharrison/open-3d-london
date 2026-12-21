import * as THREE from 'three';

// Draw a north-up crop of the static overhead map (two pixels per metre) around
// the car or the orbit target. Click to drive from the nearest road.
export function setupMinimap({ camera, controls, driving }) {
  const canvas = document.querySelector('#minimap canvas');
  const context = canvas.getContext('2d');
  const image = new Image();
  image.onload = () => draw();
  image.src = 'map.png';
  let scale = 1.5;
  function centre() {
    const { x, z } = controls.target;
    const heading = driving.heading ?? Math.atan2(x - camera.position.x, z - camera.position.z);
    return { x, z, heading };
  }
  function draw() {
    const size = canvas.clientWidth * devicePixelRatio;
    if (canvas.width !== size) canvas.width = canvas.height = size;
    const { x, z, heading } = centre();
    const ratio = scale * devicePixelRatio;
    context.fillStyle = '#12212b';
    context.fillRect(0, 0, size, size);
    context.imageSmoothingEnabled = scale < 2;
    if (image.complete && image.naturalWidth) {
      context.drawImage(image, 2 * (x - size / 2 / ratio), 2 * (z - size / 2 / ratio), size / ratio * 2, size / ratio * 2,
        0, 0, size, size);
    }
    const dx = Math.sin(heading), dz = Math.cos(heading), r = 9 * devicePixelRatio;
    context.beginPath();
    context.moveTo(size / 2 + dx * r, size / 2 + dz * r);
    context.lineTo(size / 2 - dx * r * .7 + dz * r * .6, size / 2 - dz * r * .7 - dx * r * .6);
    context.lineTo(size / 2 - dx * r * .3, size / 2 - dz * r * .3);
    context.lineTo(size / 2 - dx * r * .7 - dz * r * .6, size / 2 - dz * r * .7 + dx * r * .6);
    context.closePath();
    context.fillStyle = driving.active ? '#0758bb' : '#a7d8b6';
    context.strokeStyle = '#fff';
    context.lineWidth = 1.5 * devicePixelRatio;
    context.fill();
    context.stroke();
  }
  function zoom(factor) {
    scale = THREE.MathUtils.clamp(scale * factor, .15, 8);
    draw();
  }
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    zoom(Math.exp(-e.deltaY * .002));
  }, { passive: false });
  document.querySelector('#zoomIn').onclick = () => zoom(1.5);
  document.querySelector('#zoomOut').onclick = () => zoom(1 / 1.5);
  canvas.addEventListener('click', e => {
    const { x, z } = centre();
    const box = canvas.getBoundingClientRect();
    driving.teleport(x + (e.clientX - box.left - box.width / 2) / scale, z + (e.clientY - box.top - box.height / 2) / scale);
  });
  return { draw };
}
