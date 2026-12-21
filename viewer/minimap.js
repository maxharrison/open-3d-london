// Draw a north-up crop of the static overhead map (two pixels per metre) around
// the car or the orbit target. Click to drive from the nearest road.
function setupMinimap({ camera, controls, driving, race }) {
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
    // Trace the time trial loop and mark the next gate.
    const at = (px, pz) => [size / 2 + (px - x) * ratio, size / 2 + (pz - z) * ratio];
    if (race.active) {
      context.beginPath();
      for (const [px, pz] of race.route) context.lineTo(...at(px, pz));
      context.closePath();
      context.strokeStyle = '#2fd9ffd0';
      context.lineWidth = 3 * devicePixelRatio;
      context.lineJoin = 'round';
      context.stroke();
      context.beginPath();
      context.arc(...at(race.next.x, race.next.z), 5 * devicePixelRatio, 0, 2 * Math.PI);
      context.fillStyle = '#fff';
      context.fill();
    }
    const dx = Math.sin(heading), dz = Math.cos(heading), r = 9 * devicePixelRatio;
    context.beginPath();
    context.moveTo(size / 2 + dx * r, size / 2 + dz * r);
    context.lineTo(size / 2 - dx * r * .7 + dz * r * .6, size / 2 - dz * r * .7 - dx * r * .6);
    context.lineTo(size / 2 - dx * r * .3, size / 2 - dz * r * .3);
    context.lineTo(size / 2 - dx * r * .7 - dz * r * .6, size / 2 - dz * r * .7 + dx * r * .6);
    context.closePath();
    context.fillStyle = driving.active ? '#ff4d12' : '#a7d8b6';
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
