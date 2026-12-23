import * as THREE from 'three';

export function setupControls({ renderer, scene, camera, controls, width, height, kinds, origin, redraw, travel }) {
  const labels = {
    trees: 'Mapped tree · estimated canopy', buildings: 'Building · OSM footprint and modelled façade',
    model: 'Building · hand-made model',
    river: 'River Thames · estimated water level',
    lake: 'Mapped water · lake or pond', fountain: 'Fountain basin',
    grass: 'Mapped grass', garden: 'Park or garden · inferred grass',
    scrub: 'Scrub or wetland', flowerbed: 'Flowerbed', construction: 'Construction site',
    sand: 'Sand', gravel: 'Gravel', plaza: 'Square or courtyard · paving',
    setts: 'Stone setts', sett_road: 'Road · stone setts', cobbles: 'Cobblestones',
    structure: 'Bridge structure',
    ground: 'Unclassified ground · paving fallback', road: 'Road · asphalt',
    paved_road: 'Road · paving', pavement: 'Pavement or pedestrian path · paving',
    asphalt_path: 'Pedestrian path · asphalt', steps: 'Steps', kerb: 'Kerb',
    cycleway: 'Cycle lane or track · asphalt', paved_cycleway: 'Cycle track · paving',
    marking: 'Lane marking', yellow_marking: 'Yellow lines · no waiting', crossing: 'Pedestrian crossing',
    bus_lane: 'Bus lane · red asphalt'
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
    if (travel.active || dragged || e.button !== 2) return;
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
    if (travel.active) return;
    if (dragged || Math.hypot(e.clientX - pointer.x, e.clientY - pointer.y) > 4 || e.detail > 1) return;
    const hit = pickSurface(e);
    feature.textContent = hit ? labels[hit.object.userData.kind ?? kinds[hit.face.materialIndex]] : 'Outside the mapped area';
  });

  let focusFrame;
  function stopFocus() {
    cancelAnimationFrame(focusFrame);
  }
  for (const id of ['drive', 'walk', 'fly']) document.getElementById(id).addEventListener('click', stopFocus);
  renderer.domElement.addEventListener('dblclick', e => {
    if (travel.active) return;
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
  // British National Grid eastings and northings, with an optional target height.
  const places = { bank: [532705, 181116], ludgate: [531634, 181175], monument: [532881, 180843],
    circus: [531414, 181560, 17], holborn: [531580, 181511, 16], farringdon: [531580, 181511, 9],
    blackfriars: [531643, 180825, 9], cannon: [532597, 180780, 6], william: [532845, 180692, 12],
    london: [532820, 180570, 12], southwark: [532384, 180658, 9], lion: [531963, 180861, 9],
    thames: [532307, 180696, 3],
    finsbury: [532867, 181617], temple: [531273, 180893], paul: [532082, 181146] };
  function view(mode) {
    if (travel.active) travel.stop();
    stopFocus();
    feature.textContent = 'Click a surface to identify it';
    junction.value = places[mode] ? mode : '';
    const top = mode === 'top';
    const distance = Math.max(height, width / camera.aspect) * (top ? 1.62 : 1.85);
    controls.target.set(width / 2, 0, height / 2);
    if (places[mode]) {
      const [east, north, y = 14] = places[mode];
      controls.target.set(east - origin[0], y, origin[1] - north);
      if (mode === 'holborn') camera.position.set(-34, 17, 43);
      else if (mode === 'farringdon') camera.position.set(5, 5, 32);
      // With buildings drawn, look at the station from the river. The street runs underneath it.
      else if (mode === 'cannon') camera.position.set(...(document.querySelector('#buildings').checked ? [-30, 60, 230] : [-12, 58, 64]));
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
  const hash = location.hash.slice(1);
  view(hash in places ? hash : 'city');
  // Easting, northing and height of the target, then the camera's offset from it.
  const [east, north, y, ...offset] = hash.split(',').map(Number);
  if (offset.length === 3 && ![east, north, y, ...offset].some(Number.isNaN)) {
    controls.target.set(east - origin[0], y, origin[1] - north);
    camera.position.set(...offset).add(controls.target);
    controls.update();
  }
}
