import { buildingAt, contributionPath } from './contribute.js';

export function setupControls({ renderer, camera, controls, area, kinds, kindOf, shopAt, origin, redraw, travel, ui }) {
  const labels = {
    trees: 'Mapped tree · estimated canopy', buildings: 'Building · OSM footprint and modelled façade',
    model: 'Building · hand-made model', horizon: 'Too far away to name · zoom in',
    river: 'River Thames · estimated water level',
    lake: 'Mapped water · lake or pond', fountain: 'Fountain basin',
    grass: 'Mapped grass', garden: 'Park or garden · inferred grass',
    scrub: 'Scrub or wetland', flowerbed: 'Flowerbed', construction: 'Construction site',
    ballast: 'Railway · ballast', track: 'Railway track', platform: 'Platform',
    sand: 'Sand', gravel: 'Gravel', plaza: 'Square or courtyard · paving',
    setts: 'Stone setts', sett_road: 'Road · stone setts', cobbles: 'Cobblestones',
    structure: 'Bridge structure',
    ground: 'Unclassified ground · paving fallback', road: 'Road · asphalt',
    paved_road: 'Road · paving', pavement: 'Pavement or pedestrian path · paving',
    asphalt_path: 'Pedestrian path · asphalt', steps: 'Steps', kerb: 'Kerb',
    cycleway: 'Cycle lane or track · asphalt', paved_cycleway: 'Cycle track · paving',
    marking: 'Lane marking', yellow_marking: 'Yellow lines · no waiting', crossing: 'Pedestrian crossing',
    bus_lane: 'Bus lane · red asphalt',
    lamp: 'Street lamp', lamp_guess: 'Street lamp · estimated', lamp_old: 'Old street lamp', signal: 'Traffic light', beacon: 'Beacon of a zebra crossing',
    bus_stop: 'Bus stop', bus_shelter: 'Bus shelter', phone_red: 'Red phone box', phone: 'Phone box', post_box: 'Post box', bench: 'Bench',
    bollard: 'Bollard', bin: 'Bin', cycle_stand: 'Cycle stand', tube_entrance: 'Stairs to the Underground',
    site: 'Unfinished building · invented', hoarding: 'Hoarding', gate: 'Gate of a construction site', cabin: 'Site cabin', cabin_stairs: 'Site cabin', digger: 'Digger', lorry: 'Lorry',
    heap: 'Heap of earth', materials_0: 'Planks', materials_1: 'Bricks', materials_2: 'Pipes', materials_3: 'Steel bars', ...Object.fromEntries(
      ['base', 'mast', 'top', 'top_luffing', 'jib', 'tip', 'hook'].map(part => ['crane_' + part, 'Tower crane · invented']))
  };
  renderer.domElement.addEventListener('contextmenu', e => e.preventDefault());
  controls.addEventListener('copy', async e => {
    const hit = controls.pick(e.x, e.y);
    if (!hit) {
      ui.say('Outside the mapped area');
      return;
    }
    const { x, y, z } = hit.point;
    const reference = `BNG E${(origin[0] + x).toFixed(1)} N${(origin[1] - z).toFixed(1)} · height ${y.toFixed(1)} m`;
    try {
      await navigator.clipboard.writeText(reference);
      ui.say(`Copied · ${reference}`);
    } catch {
      prompt('Copy this map reference', reference);
    }
  });
  let inspection = 0;
  controls.addEventListener('tap', async ({ x, y }) => {
    const inspect = ++inspection;
    const hit = controls.pick(x, y);
    if (!hit) {
      ui.say('Outside the mapped area');
      return;
    }
    const kind = hit.object.userData.kind ?? kinds[kindOf(hit)], house = hit.object.userData.houseAt?.(hit.faceIndex);
    const shop = shopAt?.(hit.point);
    // Shops change more often than the map, so whoever sees a wrong name can go and correct it.
    const element = shop && [['n', 'node'], ['w', 'way'], ['r', 'relation']].find(([letter]) => letter === shop.id[0]);
    const links = element ? [['Wrong name? Correct it in OpenStreetMap', `https://www.openstreetmap.org/${element[1]}/${shop.id.slice(1)}`, true]] : [];
    ui.say([shop?.name ?? house?.name, labels[kind]].filter(Boolean).join(' · '), links.length ? 9000 : undefined, links);
    if (!CONTRIBUTE || (kind !== 'buildings' && kind !== 'model')) return;
    const east = origin[0] + hit.point.x, north = origin[1] - hit.point.z;
    const model = house?.key ?? hit.object.userData.model ?? hit.object.parent?.userData.model;
    const building = await buildingAt(east, north, model);
    if (inspect !== inspection) return;
    const [e, n] = building?.point ?? [east, north];
    const target = new URLSearchParams({ e: e.toFixed(2), n: n.toFixed(2) });
    const centre = controls.target;
    target.set('back', [origin[0] + centre.x, origin[1] - centre.z, centre.y,
      camera.position.x - centre.x, camera.position.y - centre.y, camera.position.z - centre.z]
      .map(value => value.toFixed(3)).join(','));
    if (model) target.set('model', model);
    if (building?.id) target.set('id', building.id);
    const description = [...new Set([shop?.name ?? house?.name, building?.name, building?.status ?? labels[kind], building?.credit])].filter(Boolean);
    ui.say(description.join(' · '), 9000, [['View on contribution map →', contributionPath + '?' + target], ...links]);
  });

  // British National Grid eastings and northings, with an optional target height.
  const places = { bank: [532705, 181116], ludgate: [531634, 181175], monument: [532881, 180843],
    circus: [531414, 181560, 17], holborn: [531580, 181511, 16], farringdon: [531580, 181511, 9],
    blackfriars: [531643, 180825, 9], cannon: [532597, 180780, 6], william: [532845, 180692, 12],
    london: [532820, 180570, 12], southwark: [532384, 180658, 9], lion: [531963, 180861, 9],
    thames: [532307, 180696, 3],
    finsbury: [532867, 181617], temple: [531273, 180893], paul: [532082, 181146] };
  function view(mode) {
    if (travel.active) travel.stop();
    const top = mode === 'top';
    const distance = Math.max(area.south - area.north, (area.east - area.west) / camera.aspect) * (top ? 1.62 : 1.85);
    controls.maxDistance = Math.max(14000, distance);
    controls.target.set((area.west + area.east) / 2, 0, (area.north + area.south) / 2);
    if (places[mode]) {
      const [east, north, y = 14] = places[mode];
      controls.target.set(east - origin[0], y, origin[1] - north);
      if (mode === 'holborn') camera.position.set(-34, 17, 43);
      else if (mode === 'farringdon') camera.position.set(5, 5, 32);
      // Look at the station from the river. The street runs underneath it.
      else if (mode === 'cannon') camera.position.set(-30, 60, 230);
      else if (mode === 'lion') camera.position.set(-59, 56, 81);
      else if (mode === 'thames') camera.position.set(-210, 160, 168);
      else if (['temple', 'paul', 'finsbury'].includes(mode)) camera.position.set(-24, 143, 107);
      else if (['blackfriars', 'william', 'london', 'southwark'].includes(mode)) camera.position.set(-62, 38, 58);
      else camera.position.set(-28, 105, 42);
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
  addEventListener('resize', resize);
  resize();
  const hash = location.hash.slice(1);
  view(hash in places ? hash : 'city');
  // Easting, northing and height of the target, then the camera's offset from it.
  function look(east, north, y, ...offset) {
    controls.target.set(east - origin[0], y, origin[1] - north);
    camera.position.set(...offset).add(controls.target);
    controls.update();
  }
  const numbers = hash.split(',').map(Number);
  if (numbers.length === 6 && !numbers.some(Number.isNaN)) look(...numbers);
  return { view, look, stopFocus: controls.stop };
}
