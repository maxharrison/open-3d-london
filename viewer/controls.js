import * as THREE from 'three';

export function setupControls({ renderer, scene, camera, controls, width, height, kinds, origin, redraw, driving }) {
  const labels = {
    trees: 'Mapped tree · estimated canopy', buildings: 'Building · OSM footprint and modelled façade',
    river: 'River Thames · estimated water level',
    lake: 'Mapped water · lake or pond', fountain: 'Fountain basin',
    grass: 'Mapped grass', garden: 'Park or garden · inferred grass',
    scrub: 'Scrub or wetland', flowerbed: 'Flowerbed', construction: 'Construction site',
    sand: 'Sand', gravel: 'Gravel', plaza: 'Square or courtyard · paving',
    setts: 'Stone setts', sett_road: 'Road · stone setts', cobbles: 'Cobblestones',
    structure: 'Bridge structure',
    ground: 'Unclassified ground · dry mud fallback', road: 'Road · asphalt',
    paved_road: 'Road · paving', pavement: 'Pavement or pedestrian path · paving',
    asphalt_path: 'Pedestrian path · asphalt', steps: 'Steps', kerb: 'Kerb',
    cycleway: 'Cycle lane or track · asphalt', paved_cycleway: 'Cycle track · paving',
    marking: 'Lane marking', crossing: 'Pedestrian crossing'
  };
  const feature = document.querySelector('#feature');
  const pointer = new THREE.Vector2();
  const pick = new THREE.Raycaster();
  function pickSurface(e) {
    pick.setFromCamera({ x: e.clientX / innerWidth * 2 - 1, y: 1 - e.clientY / innerHeight * 2 }, camera);
    return pick.intersectObjects(scene.children, true)[0];
  }
  let dragged = false;
  renderer.domElement.addEventListener('pointerdown', e => {
    pointer.set(e.clientX, e.clientY);
    dragged = false;
  });
  renderer.domElement.addEventListener('pointermove', e => {
    if (e.buttons && Math.hypot(e.clientX - pointer.x, e.clientY - pointer.y) > 4) dragged = true;
  });
  renderer.domElement.addEventListener('contextmenu', e => e.preventDefault());
  renderer.domElement.addEventListener('pointerup', async e => {
    if (driving.active || dragged || e.button !== 2) return;
    const hit = pickSurface(e);
    if (!hit) {
      feature.textContent = 'Outside the mapped area';
      return;
    }
    const { x, y, z } = hit.point;
    const reference = `BNG E${(origin[0] + x).toFixed(1)} N${(origin[1] - z).toFixed(1)} · height ${y.toFixed(1)} m`;
    try {
      await navigator.clipboard.writeText(reference);
      feature.textContent = `Copied · ${reference}`;
    } catch {
      prompt('Copy this map reference', reference);
    }
  });
  renderer.domElement.addEventListener('click', e => {
    if (driving.active) return;
    if (dragged || Math.hypot(e.clientX - pointer.x, e.clientY - pointer.y) > 4 || e.detail > 1) return;
    const hit = pickSurface(e);
    feature.textContent = hit ? labels[hit.object.userData.kind ?? kinds[hit.face.materialIndex]] : 'Outside the mapped area';
  });

  let focusFrame;
  function stopFocus() {
    cancelAnimationFrame(focusFrame);
  }
  document.querySelector('#drive').addEventListener('click', stopFocus);
  renderer.domElement.addEventListener('dblclick', e => {
    if (driving.active) return;
    const hit = pickSurface(e);
    if (!hit) return;
    stopFocus();
    const start = performance.now();
    const from = controls.target.clone();
    const offset = camera.position.clone().sub(from);
    function move(now) {
      const t = THREE.MathUtils.clamp((now - start) / 320, 0, 1);
      controls.target.lerpVectors(from, hit.point, t * t * (3 - 2 * t));
      camera.position.copy(controls.target).add(offset);
      controls.update();
      if (t < 1) focusFrame = requestAnimationFrame(move);
    }
    focusFrame = requestAnimationFrame(move);
  });
  controls.addEventListener('start', stopFocus);
  addEventListener('keydown', stopFocus);
  controls.listenToKeyEvents(window);

  const junction = document.querySelector('#junction');
  junction.addEventListener('keydown', e => e.stopPropagation());
  const places = { bank: [1738, 1090], ludgate: [667, 1031], monument: [1914, 1363],
    circus: [447, 646, 17], holborn: [613, 695, 16], farringdon: [613, 695, 9],
    blackfriars: [676, 1381, 9], cannon: [1630, 1426, 6], william: [1878, 1514, 12],
    london: [1853, 1636, 12], southwark: [1417, 1548, 9], lion: [996, 1345, 9],
    thames: [1340, 1510, 3],
    finsbury: [1900, 589], temple: [306, 1313], paul: [1115, 1060] };
  function view(mode) {
    if (driving.active) driving.stop();
    stopFocus();
    feature.textContent = 'Click a surface to identify it';
    junction.value = places[mode] ? mode : '';
    const top = mode === 'top';
    const distance = Math.max(height, width / camera.aspect) * (top ? 1.62 : 1.85);
    controls.target.set(width / 2, 0, height / 2);
    if (places[mode]) {
      const [x, z, y = 14] = places[mode];
      controls.target.set(x, y, z);
      if (mode === 'holborn') camera.position.set(-34, 17, 43);
      else if (mode === 'farringdon') camera.position.set(5, 5, 32);
      else if (mode === 'cannon') camera.position.set(-12, 58, 64);
      else if (mode === 'lion') camera.position.set(-59, 56, 81);
      else if (mode === 'thames') camera.position.set(-210, 160, 168);
      else if (['temple', 'paul', 'finsbury'].includes(mode)) camera.position.set(-24, 143, 107);
      else if (['blackfriars', 'william', 'london', 'southwark'].includes(mode)) camera.position.set(-62, 38, 58);
      else if (document.querySelector('#buildings').checked) camera.position.set(-28, 105, 42);
      else camera.position.set(-27, 19, 31);
    } else camera.position.set(0, top ? 1 : .68, top ? .001 : .73).setLength(distance);
    camera.position.add(controls.target);
    controls.update();
    redraw();
  }
  function resize() {
    camera.aspect = innerWidth / innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
    redraw();
  }
  controls.addEventListener('change', redraw);
  document.querySelector('#reset').onclick = () => view('city');
  document.querySelector('#topView').onclick = () => view('top');
  junction.onchange = () => view(junction.value);
  addEventListener('resize', resize);
  resize();
  view(location.hash.slice(1) in places ? location.hash.slice(1) : 'city');
}
