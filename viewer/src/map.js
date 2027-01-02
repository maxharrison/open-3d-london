import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { aircraft } from './aircraft.js';
import { helicopter } from './helicopter.js';
import { setupCollision } from './collide.js';
import { setupControls } from './controls.js';
import { detail, setupDetail } from './detail.js';
import { bikes, setupCycling } from './cycle.js';
import { setupDriving } from './drive.js';
import { setupEarth } from './earth.js';
import { setupLight } from './light.js';
import { createSurfaces } from './materials.js';
import { setupInterface } from './interface.js';
import { setupMinimap } from './minimap.js';
import { setupModels } from './models.js';
import { setupNames } from './names.js';
import { setupOcclusion } from './occlusion.js';
import { setupPace } from './pace.js';
import { outfits } from './person.js';
import { places } from './places.js';
import { read, readJson } from './read.js';
import { setupRoaming } from './roam.js';
import { chipClock, testSpeed } from './speed.js';
import { vehicles } from './vehicles.js';
import { setupShops } from './shops.js';
import { setupSites } from './sites.js';
import { setupStream } from './stream.js';
import { setupStreet } from './street.js';
import { setupSurface } from './surface.js';
import { setupTogether } from './together.js';
import { setupTracks } from './tracks.js';
import { setupTrains } from './trains.js';
import { setupVisits } from './visits.js';

const CELL = 768;

// Coordinates here are metres east and south of a corner of cells near the middle of this map. Shaders have few digits, so
// counting from the edge would blur the ground at the other end. The tiles count from the corner of the whole grid.
export function showMap({ origin: [easting, northing], kinds, pieces, cells, packs, lines, search, shops: named, surface: open }) {
  const edges = [0, 1].map(axis => [Math.min(...cells.map(cell => cell[axis])) * CELL, (Math.max(...cells.map(cell => cell[axis])) + 1) * CELL]);
  const [west, north] = edges.map(([low, high]) => Math.round((low + high) / 2 / CELL) * CELL);
  const area = { west: edges[0][0] - west, east: edges[0][1] - west, north: edges[1][0] - north, south: edges[1][1] - north };
  const origin = [easting + west, northing - north];
  // What the view of the whole map shows. approach() makes it smaller.
  const seen = { ...area };
  const ui = setupInterface();
  // Reversed depth stays exact for many kilometres, though the camera also has to see what is 15 cm away.
  // Only the finished picture reaches the screen. occlusion.js smooths the edges before that.
  const renderer = new THREE.WebGLRenderer({ depth: false, reversedDepthBuffer: true });
  // Firefox builds the shaders one after another, and the page stands still meanwhile. It keeps them for the next visit.
  if (!renderer.extensions.has('KHR_parallel_shader_compile')) ui.status('Preparing the graphics. The first visit takes a few seconds longer.');
  // With reversed depth, three.js darkens all that lies beyond the reach of the sun's shadows.
  const { ShaderChunk } = THREE;
  ShaderChunk.shadowmap_pars_fragment = ShaderChunk.shadowmap_pars_fragment.replaceAll('shadowCoord.z <= 1.0', 'shadowCoord.z <= 1.0 && shadowCoord.z >= 0.0');
  const setting = setupDetail(renderer.getContext(), () => {
    whole();
    light.resize();
    render.reset();
    if (sharp) surfaces.sharpen(detail.pictures);
    stream.refresh();
    redraw();
  });
  // pace.js sets the most pixels for a point of the screen, and the share of them that is left each way.
  let ratio, most = Infinity, share = 1;
  // A small screen gets sharper, as far as its pixels stay few.
  function resolve() {
    const few = Math.min(2, Math.sqrt(1.4e6 / (innerWidth * innerHeight)));
    ratio = share * Math.min(devicePixelRatio, most, Math.max(detail.ratio, few));
  }
  function whole() {
    most = Infinity;
    share = 1;
    resolve();
  }
  resolve();
  renderer.setPixelRatio(ratio);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  // What is near hides what is behind it, so draw it first.
  renderer.setOpaqueSort((a, b) => a.renderOrder - b.renderOrder || a.z - b.z || a.id - b.id);
  document.body.append(renderer.domElement);
  const scene = new THREE.Scene();
  // Canary Wharf by Andreas Mischok, CC0 https://polyhaven.com/a/canary_wharf
  async function loadSky() {
    const sky = await new HDRLoader().loadAsync('data:image/vnd.radiance;base64,' + await read('textures/sky.js', 'picture'));
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromEquirectangular(sky).texture;
    sky.dispose();
    pmrem.dispose();
  }
  const camera = new THREE.PerspectiveCamera(40, 1, .1, 18000);
  const light = setupLight(renderer, scene, () => redraw());
  const render = setupOcclusion(renderer, scene, camera, light, redraw);
  const controls = setupEarth({ scene, camera, canvas: renderer.domElement, area, ui, lowest: point => world.lowest(point) });

  const surfaces = createSurfaces(renderer, origin, redraw);
  // Draw nothing until the small pictures are there. The large ones wait for the first view.
  let pictured = false, sharp = false;
  const lit = Promise.all([loadSky(), surfaces.load(512)]);
  // The shaders depend on the light of the sky.
  const prepare = object => lit.then(() => render.prepare(object));
  lit.then(render.start).then(() => {
    performance.mark('shaders');
    pictured = running = true;
    document.body.dataset.shown = '';
    redraw();
  }).catch(error => {
    console.error(error);
    problem('The map did not load', MISSING);
  });
  // The browser can take the graphics chip away, often when memory runs out. release() has emptied the arrays to go on from,
  // so start again, on Low. If that happens twice, leave it to the person.
  renderer.domElement.addEventListener('webglcontextlost', () => {
    problem('The graphics stopped', 'The browser took the graphics chip away, often because memory ran out. The map starts again with less detail.');
    let again = true;
    try {
      again = !sessionStorage.low;
      sessionStorage.low = 1;
      delete localStorage.detail;
    } catch {}
    if (again) renderer.domElement.addEventListener('webglcontextrestored', () => location.reload());
  });

  const frustum = new THREE.Frustum();
  const ray = new THREE.Raycaster();
  ray.ray.direction.set(0, -1, 0);
  const settled = { target: new THREE.Vector3(), time: 0 };
  // The middle and the size of the shadows, and for how many more frames they stay.
  const cast = new THREE.Vector3();
  let still = 0, reach = 0;
  let frame = 0;
  function redraw() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  // Files arrive in quick succession. A frame for each would hold up the next ones on a slow graphics chip.
  let arrival = 0;
  function arrived() {
    arrival ||= setTimeout(() => {
      arrival = 0;
      redraw();
    }, 100);
  }
  // Count the frames that the browser shows while the page draws. Between two frames, the page may just have nothing to draw,
  // so count the browser's own beats, which come late when drawing takes long. At rest, the last number stays. While a place
  // loads, the beats are uneven, and that number would stay.
  let drawn = 0, beating = 0, idle = 0, beats = 0, since = 0, beaten = 0, warm = false, loading = true;
  function beat(now) {
    beating = 0;
    // After a rest, or in a tab that was hidden, start again.
    if (now - beaten > 1000 || loading) [beats, since, warm] = [-1, now, false];
    beaten = now;
    // On a slow computer one frame alone takes longer than that.
    if (now - drawn > 200 && ++idle > 4) {
      beaten = 0;
      // Before a rest, bring the shadows up to date.
      if (still < detail.still) {
        still = 0;
        redraw();
      }
      return;
    }
    beats++;
    if (now - since >= 500) {
      // The first half second is often uneven.
      if (warm) ui.rate(Math.round(beats * 1000 / (now - since)) + ' fps');
      [beats, since, warm] = [0, now, true];
    }
    beating = requestAnimationFrame(beat);
  }
  // The time that a frame took so far, with the work of the graphics chip. The time between frames says little, because a
  // browser may draw only 30 a second to save power.
  const gl = renderer.getContext(), pixel = new Uint8Array(4);
  function cost(start) {
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
    return performance.now() - start;
  }
  let timing = location.hash === '#speed' && (() => {});
  const clock = timing && chipClock(gl);
  // When frames stay slow, turn off ambient occlusion, then lower the resolution, and then the setting. When they are far too
  // slow, begin with the setting. On Low, the resolution follows the time of a frame.
  const pace = setupPace({
    down(ms) {
      offer(ms);
      if (ms > 40 && setting.lower() || render.simplify()) return;
      if (ratio > 1) {
        most = Math.max(1, ratio - .5);
        resolve();
      } else setting.lower();
    },
    up() {
      setting.restore();
      whole();
      render.reset();
    },
    size: {
      may: () => setting.last,
      get value() { return share; },
      set value(next) {
        share = next;
        resolve();
        redraw();
      }
    }
  });
  // Whoever chose a setting that is far too slow here may not know about Auto.
  let offered = false;
  function offer(ms) {
    if (ms < 50 || setting.auto || offered || ui.open) return;
    offered = true;
    ui.say('Too slow? Set Detail to Auto in the menu.', 8000);
  }
  // Once all has come, time a few frames in a row to see whether the setting suits this computer. It may just be busy, so
  // look three times, unless it is far too slow.
  let costs = [], strikes = 0;
  function measure(start) {
    costs.push(cost(start));
    if (costs.length < 12) return redraw();
    const middle = costs.slice(4).sort((a, b) => a - b)[4];
    costs = null;
    offer(middle);
    strikes += middle > 40 ? 3 : 1;
    const smaller = strikes > 2 && pace.shrink([middle, 0]);
    if (middle < 20 || strikes > 2 && !smaller && !setting.lower()) return;
    if (strikes > 2) {
      strikes = 0;
      pace.lowered();
    }
    setTimeout(() => {
      costs = [];
      redraw();
    }, smaller ? 500 : 4000);
  }
  function update(now) {
    frame = 0;
    drawn = now;
    idle = 0;
    // After a rest, the time since the last frame says nothing.
    const steady = beating > 0;
    if (!beating) beating = requestAnimationFrame(beat);
    const start = performance.now();
    // This empties the picture, so do it right before drawing.
    if (renderer.getPixelRatio() !== ratio) renderer.setPixelRatio(ratio);
    controls.step(now);
    const low = driving.active || cycling.active || roaming.walking;
    const target = controls.target;
    const ground = stream.ground(), under = ground.filter(mesh => {
      const x = target.x - mesh.position.x, z = target.z - mesh.position.z;
      const { min, max } = mesh.geometry.boundingBox ?? (mesh.geometry.computeBoundingBox(), mesh.geometry.boundingBox);
      return x >= min.x * mesh.scale.x && x <= max.x * mesh.scale.x && z >= min.z * mesh.scale.z && z <= max.z * mesh.scale.z;
    });
    // High above the ground, the target stays where it is.
    const focus = under.find(({ scale, geometry }) => target.y < geometry.boundingBox.max.y * scale.y + 60);
    // This takes milliseconds, so a few times a second are enough while the view moves.
    if (focus && !travel.active && (!controls.moving || now - settled.time > 150) && !(focus === settled.mesh && target.equals(settled.target))) {
      ray.ray.origin.set(target.x, 300, target.z);
      // Choose the level nearest the target, so that it can rest on a street under a bridge.
      const away = hit => Math.abs(hit.point.y - target.y);
      const [hit] = ray.intersectObject(focus).filter(hit => stream.kindOf(hit) < stream.flat).sort((a, b) => away(a) - away(b));
      if (hit) controls.settle(hit.point.y);
      settled.mesh = focus;
      settled.time = now;
      settled.target.copy(target);
    }
    // Preserve depth precision between the asphalt and deck as we zoom out. Reversed depth does not need it, and then a tower
    // close to the camera stays whole.
    camera.near = roaming.active ? (roaming.walking ? .15 : .35) : Math.max(.1, Math.min(controls.getDistance() * .01, camera.reversedDepth ? .5 : Infinity));
    // While driving or walking, draw only the nearest 1.6 km. Distant tiles then fall
    // outside the frustum, so they neither load nor draw.
    // The start screen covers the left, or the foot of a phone. Move the middle of the picture into the free part.
    const wide = innerWidth > 640;
    if (ui.open === 'start') camera.setViewOffset(innerWidth, innerHeight, wide ? -.17 * innerWidth : 0, wide ? 0 : .24 * innerHeight, innerWidth, innerHeight);
    else camera.clearViewOffset();
    // Far below the street there is only the station to draw.
    camera.far = low && models.depth(camera.position) > 6 ? 500 : low ? 1600 : Math.max(18000, 1.6 * controls.maxDistance);
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse),
      camera.coordinateSystem, camera.reversedDepth);
    stream.update(camera.position, frustum);
    models.update(camera.position, sharp, frustum);
    trains.update(camera.position, models.depth(camera.position));
    street.update(camera.position);
    if (shops) shops.update(camera.position);
    if (surface) surface.update(camera, frustum);
    if (rich) for (const part of [tracks, sites]) part.update(camera.position);
    const waiting = !pictured || !stream.settled(frustum);
    loading = waiting && !travel.active || arriving;
    if (!waiting && !arriving) ui.loaded();
    if (!waiting && !sharp) {
      sharp = true;
      performance.mark('complete');
      // Count for a moment, so that there is a number from the start.
      drawn = now + 1200;
      surfaces.sharpen(detail.pictures);
      approach();
    }
    // A trip can start before the distance has come.
    there = pictured && stream.ground().length > 0 && stream.settled(frustum, true);
    able = travel.active || there;
    if (able && !began) began = performance.mark('able');
    ui.ready(able);
    if (pictured && !timing && !arriving) ui.status(stream.failed ? 'Some of the map did not load. Trying again…' : loading ? 'Loading…' : '');
    // Tests wait for this sign that the page shows all it has for this view.
    if (waiting) delete document.body.dataset.ready;
    else document.body.dataset.ready = 'true';
    const distance = controls.getDistance();
    const { sun } = light;
    sun.shadow.intensity = Number(distance < 3200);
    const extent = Math.max(240, distance * .8);
    // On Low the shadows stay as they are for a few frames, unless the view jumps.
    if (distance < 3200 && (still-- <= 0 || cast.distanceTo(target) > extent * .1 || Math.abs(extent / reach - 1) > .1)) {
      renderer.shadowMap.needsUpdate = true;
      still = detail.still;
      cast.copy(target);
      reach = extent;
    }
    Object.assign(sun.shadow.camera, {
      left: -extent, right: extent, top: extent, bottom: -extent, near: 1, far: 400 + 2 * extent
    });
    sun.shadow.camera.updateProjectionMatrix();
    sun.target.position.copy(target);
    sun.position.copy(light.direction).setLength(350 + extent).add(target);
    // Move the haze back with the camera so the whole map stays legible from above.
    // At street level it hides the edge of what is drawn.
    const water = ground.some(mesh => mesh.userData.water && frustum.intersectsObject(mesh)) || models.wet(frustum);
    if (!pictured) return;
    together.update(now);
    if (timing) clock.begin();
    if (low) render(now, 100, 1500, water, 1500);
    else render(now, Math.max(0, distance - 400) * .3, distance + 2800, water);
    minimap.draw();
    if (timing) {
      const own = performance.now() - start;
      clock.end();
      timing(cost(start), own);
    }
    else if (costs && !waiting && !stream.pending && !travel.active) measure(start);
    else pace.frame(now, steady, () => {
      const own = performance.now() - start;
      return [cost(start), own];
    });
  }
  // A small map covers only a part of its cells. Once all of its ground is there, go closer, so that it fills the window.
  function approach() {
    if (![...stream.cells.values()].every(cell => cell.shown !== 'horizon')) return;
    const { min, max } = stream.ground().reduce((box, mesh) => box.expandByObject(mesh), new THREE.Box3());
    Object.assign(seen, { west: min.x, east: max.x, north: min.z, south: max.z });
    if (!location.hash && !ui.open && !arriving && !travel.active) view('city');
  }
  let able = false, there = false, began;
  const place = { renderer, scene, prepare, west, north, redraw };
  // Without this list the generated buildings stay in place.
  const landmarks = read('tiles/models.js', 'loadLayer').catch(() => []);
  const stream = setupStream({ ...place, redraw: arrived, landmarks, pieces, cells, packs, kinds, surfaces, ui, changed: () => world.updateGround() });
  const trains = setupTrains({ ...place, camera, lines, muted: () => driving.muted });
  const models = setupModels({ ...place, landmarks, hide: stream.hide, pool: surfaces.pool, tunnels: trains });
  const street = setupStreet({ ...place, nearby: stream.nearby });
  // Older tiles have no tracks and no construction sites.
  const rich = kinds.includes('ballast'), tracks = rich && setupTracks({ ...place, nearby: stream.nearby }), sites = rich && setupSites({ ...place, nearby: stream.nearby });
  const shops = named && setupShops({ ...place, nearby: stream.nearby });
  const surface = open && setupSurface({ ...place, area, trains });
  const world = setupCollision(stream, models, rich ? [street, sites] : [street], trains), groundMeshes = stream.detailed;
  // Move the view to a point and wait for its detailed tiles and solid models. Keep the current height, so that
  // a click on a viaduct prefers the same level.
  let arriving = false, arrivals = 0, trips = 0;
  function settle() {
    arrivals++;
    arriving = false;
    delete document.body.dataset.arriving;
  }
  function arrive(x, z, then, y = controls.target.y, heading = 2.53) {
    const id = ++arrivals, asked = performance.now();
    arriving = true;
    there = false;
    document.body.dataset.arriving = '';
    controls.target.set(x, y, z);
    camera.position.copy(controls.target).add(new THREE.Vector3(-42 * Math.sin(heading), 32, -42 * Math.cos(heading)));
    controls.update();
    redraw();
    let frames = 0, drawn = 0;
    (function wait() {
      if (id !== arrivals) return;
      if (++frames < 3 || !there || !models.ready(controls.target) || stream.has(x, z) && !stream.there(x, z)) {
        // Show that it goes on. Nothing else moves meanwhile.
        if (stream.failed) ui.status('Some of the map did not load. Trying again…');
        else {
          const lists = [surfaces.loaded(), stream.needs(frustum, true)].flat();
          ui.status(`Loading ${Math.floor(99 * lists.filter(Boolean).length / lists.length)}%` + (performance.now() - asked < 15000 ? '' : '\nThis can take a minute on a slow line or computer.'));
        }
        return requestAnimationFrame(wait);
      }
      // The first picture of a place can take seconds on a slow computer. Let that pass before the trip starts.
      if (++drawn < 4) {
        redraw();
        return requestAnimationFrame(wait);
      }
      settle();
      trips++;
      then();
      redraw();
    })();
  }
  const driving = setupDriving({
    renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, getOut: () => roaming.getOut(), ui
  });
  const cycling = setupCycling({
    renderer, scene, camera, controls, redraw, groundMeshes, world, arrive, driving, getOff: () => roaming.getOut(cycling), ui
  });
  const roaming = setupRoaming({
    renderer, scene, camera, controls, world, redraw, arrive, driving, cycling, ui, area, highest: stream.highest, shaded: stream.shaded, depth: models.depth, trains
  });
  // Build the shaders of the person now, or the page stands still for them at the first step.
  prepare(roaming.person).catch(console.error);
  const travel = {
    get active() { return driving.active || cycling.active || roaming.active; },
    get flight() { return roaming.flying && roaming.flight; },
    get outlook() { return driving.heading ?? cycling.heading ?? roaming.outlook; },
    get pos() { return roaming.active ? roaming.pos : controls.target; },
    get heading() { return driving.heading ?? cycling.heading ?? roaming.heading; },
    stop() {
      // Whoever goes back while a place loads does not start there after all.
      settle();
      driving.stop();
      cycling.stop();
      roaming.stop();
    },
    teleport(x, z) {
      if (cycling.active) return cycling.teleport(x, z);
      roaming.stop();
      driving.teleport(x, z);
    }
  };
  setupNames({ nearby: stream.nearby, where() {
    if (!driving.active && !cycling.active && !roaming.walking || ui.open) return;
    // Whoever has other ground or water well below stands on a deck.
    const { x, y, z } = travel.pos;
    if (models.depth(travel.pos) > 2) return;
    return { x, z, heading: travel.heading, deck: Boolean(world.floor(x, z, y - 2.5)) && !models.depth({ x, y: y - 2.5, z }) };
  } });
  const together = setupTogether({ ui, scene, camera, redraw, prepare, origin, trains, mine: () => driving.shape || cycling.shape || roaming.shape,
    visit({ way, x, y, z, q, spot }, now) {
      const heading = new THREE.Euler().setFromQuaternion(q, 'YXZ').y, mode = way === 'fly' && !ui.touch ? 'fly' : 'walk', held = document.pointerLockElement;
      stopFocus();
      travel.stop();
      ui.close();
      // Start beside the other one. A phone cannot fly, so it goes to the street below.
      const beside = () => roaming.startAt(mode, { x: x - 2 * Math.cos(heading), y: mode === way || way !== 'fly' ? y : 0, z: z + 2 * Math.sin(heading), heading });
      const start = () => spot ? roaming.join(now, beside) : beside();
      // The menu opens when the mouse gets free while somebody walks, so wait until it is.
      if (held) document.addEventListener('pointerlockchange', start, { once: true });
      else start();
    } });
  const minimap = setupMinimap({ travel, cells: stream.cells, area, origin, others: () => together.people });
  // The places of the start screen that this map holds.
  const spots = places.map(place => {
    const spot = ([east, north, ...rest]) => ({ x: east - origin[0], z: origin[1] - north, y: rest.length > 1 ? rest[0] : 0, heading: Math.PI - THREE.MathUtils.degToRad(rest.at(-1)) });
    return { ...place, walk: spot(place.walk), cycle: spot(place.cycle), drive: spot(place.drive), fly: spot(place.fly) };
  }).filter(({ drive: { x, z }, tube, dlr }) => stream.has(x, z) && (!tube || lines) && (!dlr || open));
  const LINK = document.querySelector('link[rel=canonical]').href + '#';
  const { view, look, stopFocus } = setupControls({ renderer, camera, controls, area: seen, kinds, kindOf: stream.kindOf, shopAt: shops?.at, origin, redraw, travel, ui });
  let shown, outfit = 0;
  ui.connect({
    able: () => able, places: spots, names: search && (() => readJson('tiles/search.js', 'search')),
    look: spot => {
      stopFocus();
      // The search knows a point, a size, and which way a street runs. The height follows from the ground.
      const far = THREE.MathUtils.clamp(.6 * spot.size, 150, 900);
      shown = spot.view && spot;
      look(...spot.view ?? [easting + spot.x, northing - spot.z, 10, -far * Math.sin(spot.heading), .6 * far, -far * Math.cos(spot.heading)]);
      // The picture moves beside the list, even if the view was the same before.
      redraw();
      stream.expect(spot.drive ?? controls.target);
    },
    start(mode, spot) {
      // A plane starts at once, and all else once the place is there.
      if (mode === 'fly') trips++;
      stopFocus();
      travel.stop();
      stream.expect();
      // What the search has found has no starts of its own. On a street, begin right there and look along it.
      if (!spot.view) {
        const at = [controls.target.x, controls.target.z], along = spot.way ? spot.heading : undefined;
        if (mode === 'walk') return roaming.startWalk(...at, along, spot.deck);
        return along === undefined || mode === 'fly' ? this.go(mode) : (mode === 'drive' ? driving : cycling).teleport(...at, undefined, along);
      }
      const { x, y, z, heading } = spot[mode];
      if (mode === 'drive') driving.teleport(x, z, y, heading);
      else if (mode === 'cycle') cycling.teleport(x, z, y, heading);
      else roaming.startAt(mode, mode === 'fly' && roaming.grounded ? spot.walk : spot[mode]);
    },
    kinds: mode => (mode === 'drive' ? vehicles : mode === 'cycle' ? bikes : [...aircraft, helicopter]).map(({ name }) => name),
    go(mode) {
      stopFocus();
      // As long as the view of a place is not moved, start where the start screen would. Its middle can lie in the river.
      const { x, y, z } = travel.pos, away = spot => Math.hypot(spot[mode].x - x, spot[mode].z - z);
      if (!travel.active && shown && x === shown.view[0] - origin[0] && z === origin[1] - shown.view[1]) this.start(mode, shown);
      else if (mode === 'walk' || mode === 'fly') roaming.go(mode);
      else {
        const ride = mode === 'drive' ? driving : cycling;
        if (ride.active || roaming.getIn(ride)) return;
        // From the place of the walk or the flight, or from the middle of the view. A person who walks gets the bike right there.
        const walker = roaming.walking && { x, y, z, heading: roaming.heading }, heading = mode === 'cycle' && walker ? walker.heading : undefined;
        travel.stop();
        if (ride.start(x, z, y, heading)) return;
        // No road is near, such as on a quay. Take the start of a place close by.
        const [place] = spots.toSorted((a, b) => away(a) - away(b));
        if (place && away(place) < 400) this.start(mode, place);
        // Whoever was walking stays there.
        else if (walker) roaming.startAt('walk', walker);
      }
    },
    kind: mode => mode === 'drive' ? driving.kind : mode === 'cycle' ? cycling.kind : mode === 'fly' ? roaming.kind : '',
    step(mode, by) {
      if (mode === 'drive') driving.step(by);
      else if (mode === 'cycle') cycling.step(by);
      else if (mode === 'fly') roaming.step(by);
    },
    // Where one is and looks, in the grid, with a link that opens the page there.
    where() {
      const at = travel.active ? travel.pos : controls.target, way = camera.getWorldDirection(new THREE.Vector3());
      const grid = p => [origin[0] + p.x, origin[1] - p.z, p.y], [east, north, up] = grid(at), aim = at.clone();
      const doing = { walk: 'walking', cycle: 'cycling', drive: 'driving', fly: 'flying' }[document.body.dataset.mode] ?? 'looking around';
      // On the ground, aim the link at the spot where the view meets the ground, but not too far away.
      if (travel.active && !travel.flight) {
        const flat = Math.hypot(way.x, way.z), reach = way.y < 0 ? Math.min(150, (camera.position.y - at.y) * flat / -way.y) : 150;
        aim.set(camera.position.x + way.x / flat * reach, at.y, camera.position.z + way.z / flat * reach);
      }
      const bearing = (THREE.MathUtils.radToDeg(Math.atan2(way.x, -way.z)) + 360) % 360, tilt = THREE.MathUtils.radToDeg(Math.asin(way.y));
      const link = LINK + [...grid(aim), ...camera.position.clone().sub(aim)].map(v => +v.toFixed(1)).join();
      return `BNG E${east.toFixed(1)} N${north.toFixed(1)} · height ${up.toFixed(1)} m · ${doing}, looking to ${Math.round(bearing) % 360}°, ${Math.abs(Math.round(tilt))}° ${tilt < 0 ? 'down' : 'up'} · ${link}`;
    },
    // Whoever plays together brings a friend into the room too.
    link() { return together.joined ? this.place().replace('#', together.query + '#') : this.place(); },
    joined: () => together.joined, offered: together.offered, play: together.play,
    // A link that starts the same trip at this place and looks the same way. In the air it opens only the view.
    place() {
      const mode = roaming.walking ? 'walk' : cycling.active ? 'cycle' : driving.active && 'drive';
      if (!mode) return this.where().split(' · ').at(-1);
      const { x, y, z } = travel.pos, bearing = (Math.PI - (mode === 'walk' ? travel.outlook : travel.heading)) * 180 / Math.PI;
      return LINK + [mode, ...[origin[0] + x, origin[1] - z, y, (bearing % 360 + 360) % 360, ...mode === 'walk' ? [Math.asin(camera.getWorldDirection(new THREE.Vector3()).y) * 180 / Math.PI] : []].map(v => +v.toFixed(1))].join();
    },
    aboard: () => roaming.aboard,
    whole: () => view('city'),
    leave: () => travel.stop(),
    resume() {
      // Without the start screen, the picture moves back to the middle.
      redraw();
      roaming.resume();
    },
    restart: () => (driving.active ? driving : cycling.active ? cycling : roaming).restart(),
    free: () => roaming.lookAround(),
    outfit: () => outfits[outfit].name,
    nextOutfit(by) {
      outfit = (outfit + by + outfits.length) % outfits.length;
      roaming.dress(outfit);
      cycling.dress(outfit);
      driving.dress(outfit);
      together.wear(outfit);
      redraw();
    },
    camera: () => ['Near', 'Middle', 'Far'][(driving.active ? driving : cycling.active ? cycling : roaming).look.reach],
    nextCamera(by) {
      (driving.active ? driving : cycling.active ? cycling : roaming).look.next(by);
      redraw();
    },
    lights: light.titles, light: () => light.chosen.title, nextLight: light.next, detail: () => setting.title,
    nextDetail(by) {
      setting.next(by);
      // Start again with all pixels, and time that.
      whole();
      [costs, strikes] = [[], 0];
      redraw();
    },
    muted: () => driving.muted, mute: () => driving.mute()
  });
  setupVisits({
    // roaming.aboard is true in a train.
    way: () => roaming.aboard ? 'tube' : document.body.dataset.mode ?? 'look',
    // Nobody is in one square who looks at half the city, or at the menu.
    square() {
      if (ui.open || arriving || !travel.active && controls.getDistance() > 1500) return;
      const { x, z } = travel.pos, name = Math.floor((x + west) / CELL) + '_' + Math.floor((z + north) / CELL);
      return stream.cells.has(name) && name;
    },
    trip: () => trips,
    still: () => camera.matrixWorld.elements.map(v => v.toFixed(2)).join()
  });
  // The tests in viewer/tests look inside the page here.
  globalThis.testHook?.({ origin, area, ui, world, stream, travel, roaming, cycling, driving, trains, controls, surface, together });
  if (!location.hash && spots.length) ui.openStart();
  // A link of somebody else starts their trip.
  const [mode, ...at] = location.hash.slice(1).split(','), [e, n, y, bearing, tilt] = at.map(Number), x = e - origin[0], z = origin[1] - n;
  if (['walk', 'cycle', 'drive'].includes(mode) && stream.has(x, z) && Number.isFinite(y + bearing)) {
    const heading = Math.PI - THREE.MathUtils.degToRad(bearing);
    if (mode === 'drive' && !ui.touch) driving.teleport(x, z, y, heading);
    else if (mode === 'cycle' && !ui.touch) cycling.teleport(x, z, y, heading);
    // A start looks for a floor up to 3 m higher, but this height is exact.
    else roaming.startAt('walk', { x, y: y - 2.5, z, heading, tilt: THREE.MathUtils.degToRad(tilt) });
  }
  // Another link in the same tab changes only the end of the address.
  addEventListener('hashchange', () => location.reload());
  if (timing) testSpeed({
    gl, ui, setting, look, clock, spent: stream.spent,
    // Draw a share of the pixels each way. Return how many that is.
    pixels(part) {
      share = part;
      resolve();
      renderer.setPixelRatio(ratio);
      return `${renderer.domElement.width} x ${renderer.domElement.height}`;
    },
    async ready() {
      do await new Promise(requestAnimationFrame);
      while (!document.body.dataset.ready || stream.pending);
      redraw();
    },
    time: count => new Promise(resolve => {
      const list = [];
      timing = (all, own) => {
        if (list.push([all, own]) < count) return redraw();
        timing = () => {};
        resolve(list);
      };
      redraw();
    })
  });
}
