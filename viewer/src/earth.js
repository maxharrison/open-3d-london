import * as THREE from 'three';

const { clamp, damp } = THREE.MathUtils;
// How steeply a line of sight has to go down, as the height it loses in a metre. Below LOW the ground runs away towards the
// horizon, so no drag goes farther. Whoever takes hold of the sky, a far block or a tower above the camera holds a point
// at STEEP instead.
const LOW = .07, HOLD = .087, STEEP = .25;
// The milliseconds in which a second tap has to follow.
const AGAIN = 300;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a));

// The free view, by touch, mouse, trackpad and keys, as in Google Earth. target is the point in the middle of the view.
// step() moves the camera, once for each frame that the page draws. A 'change' event asks for such a frame.
// lowest tells how low the camera may go at a point.
export function setupEarth({ scene, camera, canvas, area, ui, lowest }) {
  const controls = new THREE.EventDispatcher(), target = new THREE.Vector3(), eye = camera.position;
  const compass = document.getElementById('compass');
  const change = () => controls.dispatchEvent({ type: 'change' });
  // yaw turns the picture clockwise. tilt is 0 straight down.
  let yaw = 0, tilt = 0, placed = true;
  const euler = new THREE.Euler(0, 0, 0, 'YXZ'), way = new THREE.Vector3(), back = new THREE.Vector3();

  function face() {
    camera.quaternion.setFromEuler(euler.set(tilt - Math.PI / 2, yaw, 0));
    back.setFromSphericalCoords(1, tilt, yaw);
    compass.style.setProperty('--north', yaw + 'rad');
  }
  // Point way from the camera through a spot of the screen.
  function sight(x, y) {
    const { offsetX = 0, offsetY = 0 } = camera.view?.enabled ? camera.view : {}, half = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    way.set(((x + offsetX) / innerWidth * 2 - 1) * half * camera.aspect, (1 - (y + offsetY) / innerHeight * 2) * half, -1);
    return way.applyQuaternion(camera.quaternion).normalize();
  }
  const caster = new THREE.Raycaster();
  // What shows at a spot of the screen. This is slow, so ask once for a gesture. The horizon takes longest and lies behind
  // all else, so look there last.
  function pick(x, y) {
    const near = [], far = [];
    scene.traverseVisible(object => { if (object.isMesh) (object.parent.userData.horizon ? far : near).push(object); });
    caster.set(eye, sight(x, y));
    return caster.intersectObjects(near, false)[0] ?? caster.intersectObjects(far, false)[0];
  }
  const distance = () => eye.distanceTo(target);

  // Put the target where the middle of the view meets the ground, at this height. Stay over the map.
  function aim(y) {
    const { x, z } = target;
    if (y < eye.y - 1) target.copy(eye).addScaledVector(back, (y - eye.y) / back.y);
    else target.copy(eye).addScaledVector(back, -controls.minDistance);
    const east = clamp(target.x, Math.min(area.west, x), Math.max(area.east, x)) - target.x;
    const south = clamp(target.z, Math.min(area.north, z), Math.max(area.south, z)) - target.z;
    for (const point of [target, eye]) {
      point.x += east;
      point.z += south;
    }
  }
  // Keep the camera out of the ground and of buildings. Back away from a point, so that it stays at its place on the screen.
  function clear(point) {
    for (let i = 0; i < 6; i++) {
      const need = lowest(eye), more = (need - point.y) / (eye.y - point.y);
      if (eye.y >= need) return;
      trail = [];
      if (more > 1 && more < 4) eye.sub(point).multiplyScalar(more).add(point);
      else eye.y = need;
    }
    eye.y = Math.max(eye.y, lowest(eye));
  }

  // Take hold of what shows at a spot of the screen, or of the level ground there at a known height.
  function hold(x, y, height) {
    let far = Infinity, point;
    if (height === undefined) {
      const hit = pick(x, y);
      if (hit) ({ point, distance: far } = hit);
    } else if (sight(x, y).y < 0) {
      far = (height - eye.y) / way.y;
      point = way.clone().multiplyScalar(far).add(eye);
    }
    if (point?.y < eye.y && way.y < -HOLD) return { point, shift: 0 };
    const { offsetY = 0 } = camera.view?.enabled ? camera.view : {}, half = innerHeight / 2;
    const shift = half * (1 + Math.tan(Math.asin(STEEP) + tilt - Math.PI / 2) / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2))) - y - offsetY;
    return { point: sight(x, y + shift).clone().multiplyScalar(Math.min(far, 3 * distance())).add(eye), shift };
  }
  // Move the camera so that what one holds lies at a spot of the screen. high is the height of the camera above it.
  function pin({ point, shift }, x, y, high) {
    sight(x, y + shift);
    if (way.y > -LOW) {
      way.y = 0;
      way.setLength(Math.sqrt(1 - LOW * LOW)).y = -LOW;
    }
    eye.copy(point).addScaledVector(way, high / way.y);
    clear(point);
  }
  // How much of a zoom is possible. Less than 1 goes closer.
  const limit = (by, point) => clamp(by, Math.min(1, controls.minDistance / eye.distanceTo(point)), Math.max(1, controls.maxDistance / distance()));
  function zoomBy(by, point) {
    const { x, y, z } = eye, free = by < 1 && y >= lowest(eye);
    eye.sub(point).multiplyScalar(limit(by, point)).add(point);
    // On the way in, stop before a building. On the way out, go over it.
    if (free && eye.y < lowest(eye)) eye.set(x, y, z);
    clear(point);
  }
  // Move on at a speed. Rise softly before a roof or a hill that comes up in the next half second.
  const next = new THREE.Vector3();
  function slide(speed, dt) {
    const need = lowest(next.copy(eye).addScaledVector(speed, .5));
    if (need > eye.y) eye.y = damp(eye.y, need, 8, dt);
    eye.addScaledVector(speed, dt);
    eye.y = Math.max(eye.y, lowest(eye));
  }
  function turnBy(turn, up, point) {
    const reach = eye.distanceTo(point);
    // The point has to lie in the middle of the view.
    yaw += turn;
    tilt = clamp(tilt + up, .001, controls.maxPolarAngle);
    face();
    eye.copy(point).addScaledVector(back, reach);
    clear(point);
  }

  // What goes on without a finger: a glide in metres a second, a zoom that is still to come, a turn to north, and the keys.
  let glide = new THREE.Vector3(), zoom, swing, trail = [], last = 0, busy = false;
  const keys = new Set(), drift = { right: 0, ahead: 0, turn: 0, up: 0, zoom: 0 };
  function stop() {
    glide.set(0, 0, 0);
    zoom = swing = undefined;
  }
  function wake() {
    if (!busy) last = performance.now();
    busy = true;
    change();
  }
  // Zoom by a factor. pace is how fast the rest of the way shrinks.
  function zoomTo(factor, point, pace) {
    zoom = { left: Math.log(factor) + (zoom?.left ?? 0), point, pace };
    wake();
  }
  function swingTo(up) {
    stop();
    swing = { start: performance.now(), yaw: wrap(yaw), tilt, up };
    wake();
  }

  // The fingers, or the mouse with a button down. was is where the camera last followed them to.
  const fingers = new Map();
  let doing = '', grip, height, tap, tapped, naming, pinch;
  function regrip() {
    height = grip?.point.y ?? height;
    grip = undefined;
    trail = [];
    pinch = { turn: 0, up: 0 };
  }
  function follow(now) {
    const [a, b] = fingers.values();
    if (!a || ![a, b].some(finger => finger && (finger.x !== finger.was.x || finger.y !== finger.was.y))) return;
    const { x, y } = a.was, dx = a.x - x, dy = a.y - y;
    if (b) followBoth(a, b);
    else if (doing === 'turn') turnBy(-dx * 2 * Math.PI / innerHeight, -dy * Math.PI / innerHeight, grip.point);
    else if (doing === 'zoom') {
      if (!tap.still) zoomBy(Math.exp(-dy * .008), grip.point);
    } else {
      grip ??= hold(x, y, height);
      pin(grip, a.x, a.y, eye.y - grip.point.y);
      trail.push({ now, x: eye.x, z: eye.z });
    }
    for (const finger of [a, b]) if (finger) finger.was = { x: finger.x, y: finger.y };
    placed = false;
    aim(target.y);
  }
  function followBoth(a, b) {
    const x = (a.was.x + b.was.x) / 2, y = (a.was.y + b.was.y) / 2, ya = a.y - a.was.y, yb = b.y - b.was.y;
    let turn = wrap(Math.atan2(b.y - a.y, b.x - a.x) - Math.atan2(b.was.y - a.was.y, b.was.x - a.was.x));
    // Only what both do together tilts. A pinch with a resting thumb does not.
    let up = ya * yb > 0 ? Math.sign(ya) * Math.min(Math.abs(ya), Math.abs(yb)) : 0;
    pinch.turn += turn;
    pinch.up += up;
    // No pinch is quite straight, so a turn and a tilt start only once they are meant.
    pinch.turning ||= Math.abs(pinch.turn) > .1;
    pinch.tilting ||= Math.abs(pinch.up) > 12;
    if (!pinch.turning) turn = 0;
    if (!pinch.tilting) up = 0;
    grip ??= hold(x, y, height);
    if (up) {
      const level = grip.point.y, middle = back.y > LOW && eye.y > level ? eye.clone().addScaledVector(back, (level - eye.y) / back.y) : target.clone();
      turnBy(0, -up * Math.PI / innerHeight, middle);
      grip = hold(x, y + up, level);
    }
    yaw += turn;
    face();
    const apart = (p, q) => Math.max(24, Math.hypot(p.x - q.x, p.y - q.y));
    pin(grip, (a.x + b.x) / 2, (a.y + b.y) / 2, eye.y - grip.point.y);
    zoomBy(apart(a.was, b.was) / apart(a, b), grip.point);
  }

  canvas.style.touchAction = 'none';
  canvas.addEventListener('pointerdown', e => {
    if (!controls.enabled) return;
    canvas.setPointerCapture(e.pointerId);
    const gliding = glide.lengthSq() > 0;
    stop();
    follow(e.timeStamp);
    clearTimeout(naming);
    const finger = { x: e.clientX, y: e.clientY, was: { x: e.clientX, y: e.clientY }, from: { x: e.clientX, y: e.clientY } };
    fingers.set(e.pointerId, finger);
    regrip();
    if (fingers.size > 1) {
      tap.fingers = fingers.size;
      doing = 'two';
      // Two fingers that land together hold what lies between them.
      const [a, b] = fingers.values();
      if (tap.still) grip = hold((a.x + b.x) / 2, (a.y + b.y) / 2);
      return;
    }
    height = undefined;
    const again = tapped && e.timeStamp - tapped.time < AGAIN && Math.hypot(e.clientX - tapped.x, e.clientY - tapped.y) < 40;
    tap = { time: e.timeStamp, still: true, fingers: 1, again, gliding };
    tapped = undefined;
    doing = e.button || e.ctrlKey || e.shiftKey ? 'turn' : again && e.pointerType !== 'mouse' ? 'zoom' : 'drag';
    // Look now what is there. At the first move, the picture would stand still for a moment.
    grip = doing === 'turn' ? pick(innerWidth / 2, innerHeight / 2) ?? { point: target.clone() } : hold(finger.x, finger.y);
  });
  canvas.addEventListener('pointermove', e => {
    const finger = fingers.get(e.pointerId);
    if (!finger) return;
    finger.x = e.clientX;
    finger.y = e.clientY;
    // A finger is less steady than a mouse.
    if (Math.hypot(finger.x - finger.from.x, finger.y - finger.from.y) > (e.pointerType === 'mouse' ? 4 : 10)) tap.still = false;
    change();
  });
  function lift(e) {
    if (!fingers.has(e.pointerId)) return;
    follow(e.timeStamp);
    const [a, b] = fingers.values(), { x, y } = b ? { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 } : a;
    if (tap.fingers === 2 && b) Object.assign(tap, { x, y });
    fingers.delete(e.pointerId);
    change();
    if (fingers.size) {
      regrip();
      if (fingers.size === 1) doing = 'drag';
      return;
    }
    if (e.type === 'pointercancel') return;
    if (!tap.still) {
      // The speed of the last tenth of a second. Whoever rests before letting go wants no glide.
      const recent = trail.filter(({ now }) => e.timeStamp - now < 100), first = recent[0], end = recent.at(-1);
      if (doing !== 'drag' || !end || end.now - first.now < 15 || e.timeStamp - end.now > 50) return;
      glide.set(end.x - first.x, 0, end.z - first.z).multiplyScalar(1000 / (end.now - first.now)).clampLength(0, 3 * distance());
      wake();
    } else if (e.button === 2) controls.dispatchEvent({ type: 'copy', x, y });
    else if (doing === 'turn') return;
    else if (tap.fingers === 2) {
      if (e.timeStamp - tap.time < AGAIN) zoomTo(2, hold(tap.x, tap.y).point, 9);
    } else if (tap.again) zoomTo(.5, hold(x, y).point, 9);
    else if (tap.fingers === 1) {
      tapped = { time: e.timeStamp, x, y };
      // A second tap can still come. A tap that only stops a glide names nothing.
      if (!tap.gliding) naming = setTimeout(() => { if (controls.enabled) controls.dispatchEvent({ type: 'tap', x, y }); }, AGAIN + 20);
    }
  }
  canvas.addEventListener('pointerup', lift);
  canvas.addEventListener('pointercancel', lift);
  // Safari would zoom the page as well.
  for (const type of ['gesturestart', 'gesturechange']) document.addEventListener(type, e => e.preventDefault());

  let rolled = { time: -Infinity };
  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    if (!controls.enabled || fingers.size) return;
    // One raycast is enough until the pointer moves on, or the wheel has rested.
    if (e.timeStamp - rolled.time > 250 || Math.hypot(e.clientX - rolled.x, e.clientY - rolled.y) > 8) {
      if (!zoom) stop();
      rolled = { x: e.clientX, y: e.clientY, point: hold(e.clientX, e.clientY).point };
    }
    rolled.time = e.timeStamp;
    // A wheel comes in steps, which need smoothing. A trackpad comes in small parts, and follows at once.
    // A pinch on it comes as a wheel with Ctrl.
    const size = e.deltaMode ? e.deltaY * 33 : e.deltaY, step = Math.abs(size) >= 50;
    const by = e.ctrlKey && !step ? size * .01 : clamp(size, -240, 240) * .002;
    glide.set(0, 0, 0);
    swing = undefined;
    zoomTo(Math.exp(by), rolled.point, step ? 20 : zoom?.pace === 20 ? 20 : 1000);
  }, { passive: false });

  const action = e => e.key === '+' || e.key === '=' ? 'in' : e.key === '-' || e.key === '_' ? 'out' : e.code;
  let shift = false;
  addEventListener('keydown', e => {
    shift = e.shiftKey;
    if (!controls.enabled || ui.open || e.metaKey || e.ctrlKey || e.altKey || e.target.closest?.('input')) return;
    stop();
    const what = action(e);
    if (what === 'KeyN') swingTo(tilt);
    else if (what === 'KeyR') swingTo(0);
    else if (what === 'in' || what === 'out' || what.startsWith('Arrow')) {
      e.preventDefault();
      keys.add(what);
      wake();
    }
  });
  addEventListener('keyup', e => {
    shift = e.shiftKey;
    // The same key gives another sign once Shift is up.
    keys.delete(e.code);
    if (!e.code.startsWith('Arrow')) for (const what of ['in', 'out']) keys.delete(what);
  });
  addEventListener('blur', () => keys.clear());
  compass.onclick = () => swingTo(tilt);

  // Follow the keys, and slow down softly without them. Return whether it still moves.
  function press(dt) {
    const held = (plus, minus) => keys.has(plus) - keys.has(minus), across = held('ArrowRight', 'ArrowLeft'), ahead = held('ArrowUp', 'ArrowDown');
    const wanted = { right: shift ? 0 : across, ahead: shift ? 0 : ahead, turn: shift ? -across : 0, up: shift ? ahead : 0, zoom: held('out', 'in') };
    let moves = keys.size > 0;
    for (const name in drift) {
      drift[name] = damp(drift[name], wanted[name], 12, dt);
      if (Math.abs(drift[name]) > .01) moves = true;
      else if (!wanted[name]) drift[name] = 0;
    }
    if (!moves) return false;
    // Near the horizon the middle of the view is far away, so go by the height as well.
    const speed = Math.min(distance(), 4 * (eye.y - target.y)), sin = Math.sin(yaw), cos = Math.cos(yaw);
    if (drift.right || drift.ahead) {
      slide(way.set(drift.right * cos - drift.ahead * sin, 0, -drift.right * sin - drift.ahead * cos).multiplyScalar(speed), dt);
      aim(target.y);
    }
    if (drift.turn || drift.up) turnBy(drift.turn * 1.4 * dt, drift.up * .8 * dt, target);
    if (drift.zoom) zoomBy(Math.exp(1.6 * drift.zoom * dt), target);
    return true;
  }
  function step(now) {
    const dt = clamp((now - last) / 1000, 0, .05);
    last = now;
    if (!controls.enabled || ui.open && ui.open !== 'start') {
      stop();
      keys.clear();
      fingers.clear();
      for (const name in drift) drift[name] = 0;
      busy = false;
      return;
    }
    follow(now);
    busy = false;
    if (swing) {
      const t = clamp((now - swing.start) / 400, 0, 1), part = t * t * (3 - 2 * t);
      const turn = swing.yaw * (1 - part) - yaw, up = swing.tilt + (swing.up - swing.tilt) * part - tilt;
      turnBy(turn, up, target);
      if (t === 1) swing = undefined;
      busy = true;
    }
    if (zoom) {
      const part = zoom.left * (1 - Math.exp(-zoom.pace * dt));
      zoomBy(Math.exp(part), zoom.point);
      zoom.left -= part;
      if (Math.abs(zoom.left) < .001) zoom = undefined;
      busy = true;
    }
    if (glide.lengthSq()) {
      slide(glide, dt);
      glide.multiplyScalar(Math.exp(-dt / .35));
      if (glide.length() < .007 * distance()) glide.set(0, 0, 0);
      busy = true;
    }
    if (press(dt)) busy = true;
    if (busy) {
      placed = false;
      aim(target.y);
      change();
    }
  }

  Object.defineProperty(controls, 'moving', { get: () => busy || fingers.size > 0 });
  return Object.assign(controls, {
    target, enabled: true, minDistance: 4, maxDistance: 14000, maxPolarAngle: Math.PI * .47, getDistance: distance, pick, stop, step,
    // Take over a camera and a target that something else has set.
    update() {
      stop();
      regrip();
      height = undefined;
      const { x, y, z } = back.copy(eye).sub(target), far = clamp(back.length(), controls.minDistance, controls.maxDistance);
      if (Math.hypot(x, z) > 1e-9) yaw = Math.atan2(x, z);
      tilt = clamp(Math.atan2(Math.hypot(x, z), y), .001, controls.maxPolarAngle);
      face();
      eye.copy(target).addScaledVector(back, far);
      placed = true;
      change();
    },
    // The ground below the target lies at this height. A view that something else has set moves up or down as a whole.
    // Otherwise the picture must not jump, so only the target moves, along the line of sight.
    settle(y) {
      if (placed) {
        eye.y += y - target.y;
        target.y = y;
      } else aim(y);
    }
  });
}
