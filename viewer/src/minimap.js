import * as THREE from 'three';
import { landingStrips } from './landing.js';

// Draw a north-up crop of the static overhead map around the car or the orbit target.
// build.py cuts it into 256 m squares, plus one small image of the whole area. Click to drive from the nearest road.
export function setupMinimap({ camera, controls, travel, width, height, origin }) {
  const canvas = document.querySelector('#minimap canvas');
  const context = canvas.getContext('2d');
  let scale = 1.5, squares = new Map();
  function load(name) {
    const image = new Image();
    image.onload = () => draw();
    image.src = 'minimap/' + name + '.webp';
    return image;
  }
  const overview = load('overview'), strips = landingStrips(origin, width, height);
  function centre() {
    const { x, z } = controls.target;
    const heading = travel.heading ?? Math.atan2(x - camera.position.x, z - camera.position.z);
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
    const left = x - size / 2 / ratio, top = z - size / 2 / ratio;
    function place(image, east, south, metres) {
      if (!image.complete || !image.naturalWidth) return;
      // Round to whole pixels, so that no gaps show between squares.
      const [x0, y0, x1, y1] = [east - left, south - top, east - left + image.naturalWidth * metres,
        south - top + image.naturalHeight * metres].map(metre => Math.round(metre * ratio));
      context.drawImage(image, x0, y0, x1 - x0, y1 - y0);
    }
    place(overview, 0, 0, 4);
    // Keep only the squares in view. The browser caches the files.
    const shown = new Map();
    if (ratio > .3) for (let u = Math.max(0, Math.floor(left / 256)); u * 256 < Math.min(width, left + size / ratio); u++) {
      for (let v = Math.max(0, Math.floor(top / 256)); v * 256 < Math.min(height, top + size / ratio); v++) {
        const name = u + '_' + v;
        shown.set(name, squares.get(name) ?? load(name));
        place(shown.get(name), u * 256, v * 256, .5);
      }
    }
    squares = shown;
    if (travel.flying) drawStrips(x, z, size, ratio);
    const dx = Math.sin(heading), dz = Math.cos(heading), r = 9 * devicePixelRatio;
    context.beginPath();
    context.moveTo(size / 2 + dx * r, size / 2 + dz * r);
    context.lineTo(size / 2 - dx * r * .7 + dz * r * .6, size / 2 - dz * r * .7 - dx * r * .6);
    context.lineTo(size / 2 - dx * r * .3, size / 2 - dz * r * .3);
    context.lineTo(size / 2 - dx * r * .7 - dz * r * .6, size / 2 - dz * r * .7 + dx * r * .6);
    context.closePath();
    context.fillStyle = travel.active ? '#ff4d12' : '#a7d8b6';
    context.strokeStyle = '#fff';
    context.lineWidth = 1.5 * devicePixelRatio;
    context.fill();
    context.stroke();
  }
  // While flying, mark the places to land, and point to the nearest one from the edge of the map.
  function drawStrips(x, z, size, ratio) {
    const dot = devicePixelRatio;
    let nearest, least = Infinity;
    context.lineCap = 'butt';
    for (const strip of strips) {
      const [ax, az, bx, bz] = strip.ends.map((v, i) => size / 2 + (v - (i % 2 ? z : x)) * ratio);
      for (const [colour, wide, dash] of [['#12212b', 9, []], ['#a7d8b6', 6, []], ['#12212b', 1.5, [6 * dot, 5 * dot]]]) {
        context.beginPath();
        context.moveTo(ax, az);
        context.lineTo(bx, bz);
        context.strokeStyle = colour;
        context.lineWidth = wide * dot;
        context.setLineDash(dash);
        context.stroke();
      }
      context.setLineDash([]);
      const far = Math.hypot((ax + bx) / 2 - size / 2, (az + bz) / 2 - size / 2);
      if (far < least) {
        least = far;
        nearest = { name: strip.name, x: (ax + bx) / 2 - size / 2, z: (az + bz) / 2 - size / 2 };
      }
    }
    if (!nearest) return;
    const edge = size / 2 - 7 * dot, out = Math.max(Math.abs(nearest.x), Math.abs(nearest.z));
    if (out > edge) {
      context.beginPath();
      context.arc(size / 2 + nearest.x * edge / out, size / 2 + nearest.z * edge / out, 5 * dot, 0, Math.PI * 2);
      context.fillStyle = '#a7d8b6';
      context.strokeStyle = '#12212b';
      context.lineWidth = 2 * dot;
      context.fill();
      context.stroke();
    }
    const text = nearest.name + ' ' + (least / ratio / 1000).toFixed(1) + ' km';
    context.font = `600 ${12 * dot}px system-ui`;
    context.lineWidth = 3 * dot;
    context.strokeStyle = '#12212b';
    context.fillStyle = '#c7efd3';
    context.strokeText(text, 8 * dot, size - 9 * dot);
    context.fillText(text, 8 * dot, size - 9 * dot);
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
    travel.teleport(x + (e.clientX - box.left - box.width / 2) / scale, z + (e.clientY - box.top - box.height / 2) / scale);
  });
  return { draw };
}
