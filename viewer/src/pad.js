import * as THREE from 'three';

const { clamp, damp } = THREE.MathUtils;

export function gamepad() {
  for (const pad of navigator.getGamepads?.() ?? []) if (pad?.connected) return pad;
}
// The browser numbers the buttons alike on every pad. Use the names printed on this one.
const printed = {
  playstation: { a: '✕', b: '○', x: '□', y: '△', l1: 'L1', r1: 'R1', l2: 'L2', r2: 'R2', l3: 'L3', r3: 'R3', view: 'Create', menu: 'Options' },
  xbox: { a: 'A', b: 'B', x: 'X', y: 'Y', l1: 'LB', r1: 'RB', l2: 'LT', r2: 'RT', l3: 'LS', r3: 'RS', view: 'View', menu: 'Menu' }
};
export const names = pad => printed[/054c|dualsense|dualshock|playstation/i.test(pad.id) ? 'playstation' : 'xbox'];
export const press = (pad, i) => pad?.buttons[i]?.pressed ?? false;
export const squeeze = (pad, i) => pad?.buttons[i]?.value ?? 0;

// Read a stick as one round shape. It starts from zero at the edge of the dead zone, and grows gently from there.
export function stick(pad, first, dead, curve) {
  const x = pad?.axes[first] ?? 0, y = pad?.axes[first + 1] ?? 0, r = Math.hypot(x, y);
  const scale = r > dead ? Math.min(1, (r - dead) / (.96 - dead)) ** curve / r : 0;
  return { x: x * scale, y: y * scale };
}

// Turn the camera round what it follows. The right stick sets how fast it turns, not where it points.
// It waits this many seconds without input, and then slides back to the middle in about as many.
export const WAIT = 3;
const SLIDE = 3;
const TURN = 2.2, TILT = 1.25, SETTLE = 20;
// Slide an angle to zero. Start gently and settle softly, alike at any frame rate.
export function setupSlide() {
  const pull = 4.7 / SLIDE;
  let speed = 0;
  return (angle, dt, active) => {
    if (!active) {
      speed = 0;
      return angle;
    }
    const push = speed + pull * angle, left = Math.exp(-pull * dt), next = (angle + push * dt) * left;
    speed = (speed - pull * push * dt) * left;
    return Math.abs(next) < .0005 ? 0 : next;
  };
}
export function setupLook(low, high) {
  let across = 0, up = 0, idle = 0, zoom = 0;
  const slideYaw = setupSlide(), slidePitch = setupSlide();
  // How far a speed that settles on a new value goes in one frame. The result is the same at any frame rate.
  const travel = (speed, wanted, dt) => wanted * dt + (speed - wanted) * (1 - Math.exp(-SETTLE * dt)) / SETTLE;
  const look = {
    yaw: 0, pitch: 0, behind: false,
    get idle() { return idle; },
    get zoom() { return [1, 1.6, 2.5][zoom]; },
    get reach() { return zoom; },
    next(by = 1) { zoom = (zoom + by + 3) % 3; },
    reset() { look.yaw = look.pitch = across = up = idle = 0; },
    add(yaw, pitch) {
      look.yaw = Math.atan2(Math.sin(look.yaw + yaw), Math.cos(look.yaw + yaw));
      look.pitch = clamp(look.pitch + pitch, low, high);
      if (yaw || pitch) idle = 0;
    },
    // Return the turn and tilt of the stick in this frame.
    step(dt, pad) {
      // A worn stick can rest a fifth of the way out.
      const { x, y } = stick(pad, 2, .24, 1.8), turn = -x * TURN, tilt = -y * TILT;
      const moved = [travel(across, turn, dt), travel(up, tilt, dt)];
      across = damp(across, turn, SETTLE, dt);
      up = damp(up, tilt, SETTLE, dt);
      idle = x || y ? 0 : idle + dt;
      return moved;
    },
    // Follow the stick. Slide back behind after a while without it.
    follow(dt, pad) {
      const [yaw, pitch] = look.step(dt, pad), rest = idle;
      look.add(yaw, pitch);
      idle = rest;
      look.yaw = slideYaw(look.yaw, dt, idle > WAIT);
      look.pitch = slidePitch(look.pitch, dt, idle > WAIT);
    }
  };
  return look;
}

// Pull the camera in at once where a wall is in the way, and let it out again slowly.
export function setupBoom(world) {
  let held = 1;
  return (from, to, radius, dt) => {
    const free = world.sweep(from, to, radius).distanceTo(from) / to.distanceTo(from);
    held = Math.min(free, dt ? damp(held, 1, 2.5, dt) : 1);
    return to.copy(from.clone().lerp(to, held));
  };
}
