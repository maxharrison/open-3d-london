import * as THREE from 'three';
import { landingStrips } from './landing.js';

const { clamp, damp } = THREE.MathUtils;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

// Draw a round crop of the static overhead map, with the way ahead at the top. On the ground it stays close.
// In the air it shows more of the city the higher and faster the plane is.
// build.py cuts the map into two pictures for each cell of 768 m, plus one small one of everything. Click to drive from the nearest road.
export function setupMinimap({ travel, cells, area, origin, others }) {
  const canvas = document.querySelector('#minimap canvas'), caption = document.querySelector('#strip');
  const context = canvas.getContext('2d');
  let zoom = 1, scale = 1, turn = 0, flew = false, last = 0, squares = new Map(), overview;
  // Keep the pictures decoded. The browser would decode or send them anew for almost every frame.
  function load(name) {
    const image = new Image(), picture = {};
    image.onload = async () => {
      picture.bitmap = await createImageBitmap(image);
      draw();
    };
    image.src = 'minimap/' + name + '.webp';
    return picture;
  }
  const strips = landingStrips(origin, area);
  function draw() {
    if (!travel.active) return;
    const now = performance.now(), dt = Math.min(.1, (now - last) / 1000), dot = devicePixelRatio;
    last = now;
    const { flight, heading, outlook, pos: { x: px, z: pz } } = travel;
    const wide = canvas.clientWidth, size = wide * dot, half = size / 2;
    if (canvas.width !== size) canvas.width = canvas.height = size;
    // Metres across, and the turn that puts the way ahead at the top. A loop turns the plane round at once, the map not.
    const across = flight && flight.spec.vertical ? clamp(260 + 5 * flight.above + 14 * flight.speed, 300, 4000) : flight ? clamp(900 + 7 * flight.above + 9 * flight.speed, 1000, 6500) : 170;
    const goal = wide / across, angle = outlook - Math.PI;
    const fresh = Boolean(flight) !== flew;
    flew = Boolean(flight);
    scale = fresh ? goal : damp(scale, goal, 1.2, dt);
    turn = fresh || !flight ? angle : turn + clamp(wrap(angle - turn) * (1 - Math.exp(-6 * dt)), -2.2 * dt, 2.2 * dt);
    const ratio = scale * dot * (flight ? 1 : zoom), reach = half / ratio * Math.SQRT2;
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.fillStyle = '#12212b';
    context.fillRect(0, 0, size, size);
    context.translate(half, half);
    context.rotate(turn);
    context.imageSmoothingEnabled = ratio < 4;
    function place({ bitmap }, east, south, metres) {
      // Overlap a little, so that no gaps show between squares.
      if (bitmap) context.drawImage(bitmap, (east - px) * ratio, (south - pz) * ratio, bitmap.width * metres * ratio + .7, bitmap.height * metres * ratio + .7);
    }
    if (ratio < .35) place(overview ??= load('overview'), area.west, area.north, 8);
    // Keep only the pictures in view. The browser caches the files.
    const shown = new Map(), close = ratio > 1;
    if (ratio >= .35) for (const cell of cells.values()) {
      if (cell.x > px + reach || cell.x + 768 < px - reach || cell.z > pz + reach || cell.z + 768 < pz - reach) continue;
      const name = cell.name + (close ? '' : '_far');
      shown.set(name, squares.get(name) ?? load(name));
      // Until the sharp picture has come, show the small one if it is there.
      const other = squares.get(cell.name + (close ? '_far' : ''));
      if (other && !shown.get(name).bitmap) {
        shown.set(cell.name + (close ? '_far' : ''), other);
        place(other, cell.x, cell.z, close ? 2 : .5);
      }
      place(shown.get(name), cell.x, cell.z, close ? .5 : 2);
    }
    for (const [name, picture] of squares) if (!shown.has(name)) picture.bitmap?.close();
    squares = shown;
    if (flight && !flight.spec.vertical) drawStrips(px, pz, half, ratio, dot);
    // Other people. Whoever is outside the map is a smaller dot at its edge.
    for (const { object: { position }, colour } of others()) {
      const x = (position.x - px) * ratio, y = (position.z - pz) * ratio, held = Math.min(1, (half - 9 * dot) / (Math.hypot(x, y) || 1));
      context.beginPath();
      context.arc(x * held, y * held, (held < 1 ? 4.5 : 6) * dot, 0, 7);
      context.fillStyle = colour;
      context.strokeStyle = '#fff';
      context.lineWidth = 2 * dot;
      context.fill();
      context.stroke();
    }
    context.save();
    context.rotate(Math.PI - heading);
    const r = 9 * dot;
    context.beginPath();
    context.moveTo(0, -r);
    context.lineTo(r * .65, r * .75);
    context.lineTo(0, r * .35);
    context.lineTo(-r * .65, r * .75);
    context.closePath();
    context.fillStyle = '#fff';
    context.strokeStyle = '#0c151b';
    context.lineWidth = 2 * dot;
    context.stroke();
    context.fill();
    context.restore();
    // North, at the edge.
    context.save();
    context.translate(0, -(half - 11 * dot));
    context.rotate(-turn);
    write('N', 0, 0, 13 * dot);
    context.restore();
  }
  function write(text, x, y, size) {
    context.font = `700 ${size}px system-ui`;
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    context.lineWidth = size / 4;
    context.strokeStyle = '#0c151b';
    context.fillStyle = '#fff';
    context.strokeText(text, x, y);
    context.fillText(text, x, y);
  }
  // Mark the places to land, and point to the nearest one from the edge of the map.
  function drawStrips(px, pz, half, ratio, dot) {
    let nearest, least = Infinity;
    context.lineCap = 'round';
    for (const { name, ends } of strips) {
      const [ax, az, bx, bz] = ends.map((v, i) => (v - (i % 2 ? pz : px)) * ratio);
      for (const [colour, wide] of [['#0c151b', 8], ['#ffd257', 4.5]]) {
        context.beginPath();
        context.moveTo(ax, az);
        context.lineTo(bx, bz);
        context.strokeStyle = colour;
        context.lineWidth = wide * dot;
        context.stroke();
      }
      const x = (ax + bx) / 2, z = (az + bz) / 2, far = Math.hypot(x, z);
      if (far < least) [least, nearest] = [far, { name, x, z }];
    }
    const text = nearest ? `${nearest.name} · ${(least / ratio / 1000).toFixed(1)} km` : '';
    if (caption.textContent !== text) caption.textContent = text;
    if (!nearest || least < half - 12 * dot) return;
    context.save();
    context.rotate(Math.atan2(nearest.x, -nearest.z));
    context.translate(0, -(half - 6 * dot));
    context.beginPath();
    context.moveTo(0, -4 * dot);
    context.lineTo(8 * dot, 9 * dot);
    context.lineTo(-8 * dot, 9 * dot);
    context.closePath();
    context.fillStyle = '#ffd257';
    context.strokeStyle = '#0c151b';
    context.lineWidth = 3 * dot;
    context.stroke();
    context.fill();
    context.restore();
  }
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    zoom = clamp(zoom * Math.exp(-e.deltaY * .002), .15, 5);
    draw();
  }, { passive: false });
  canvas.addEventListener('click', e => {
    const box = canvas.getBoundingClientRect(), shown = scale * (travel.flight ? 1 : zoom);
    const u = (e.clientX - box.left - box.width / 2) / shown, v = (e.clientY - box.top - box.height / 2) / shown;
    const { x, z } = travel.pos, sin = Math.sin(turn), cos = Math.cos(turn);
    travel.teleport(x + u * cos + v * sin, z + v * cos - u * sin);
  });
  return { draw };
}
