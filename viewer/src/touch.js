// Walking with two thumbs. The left one gets a stick where it lands in the left half, and the right one looks around.
// REACH is how far from its middle the stick has its full effect, in points of the screen. Pushed on to RUN, the person runs.
const REACH = 46, RUN = 70, TURN = .006;

// active tells whether a person walks here. look turns the view by two angles. crouch and act are for the other two buttons. Return what
// the thumbs ask for now.
export function setupTouch(canvas, { active, look, crouch, act }) {
  const stick = document.getElementById('stick'), knob = stick.firstElementChild, jump = document.getElementById('jump');
  const thumb = { x: 0, y: 0, run: false, jump: false };
  let left, right;
  function draw() {
    stick.hidden = !left;
    if (!left) return Object.assign(thumb, { x: 0, y: 0, run: false });
    const x = left.now.x - left.x, y = left.now.y - left.y, far = Math.hypot(x, y), size = Math.min(1, far / REACH) / (far || 1);
    Object.assign(thumb, { x: x * size, y: y * size, run: far > RUN });
    stick.style.translate = `${left.x}px ${left.y}px`;
    knob.style.translate = `${x * Math.min(1, RUN / (far || 1))}px ${y * Math.min(1, RUN / (far || 1))}px`;
    stick.classList.toggle('run', thumb.run);
  }
  canvas.addEventListener('pointerdown', e => {
    if (!active()) return;
    const now = { x: e.clientX, y: e.clientY };
    // Keep the whole stick on the screen.
    if (!left && now.x < innerWidth / 2) left = { id: e.pointerId, now, x: Math.max(REACH + 14, now.x), y: Math.min(innerHeight - REACH - 14, now.y) };
    else right ??= { id: e.pointerId, now };
    draw();
  });
  canvas.addEventListener('pointermove', e => {
    const finger = [left, right].find(finger => finger?.id === e.pointerId), before = finger?.now;
    if (!finger) return;
    finger.now = { x: e.clientX, y: e.clientY };
    if (finger === left) draw();
    else if (active()) look((e.clientX - before.x) * TURN, (e.clientY - before.y) * TURN);
  });
  const lift = e => {
    if (left?.id === e.pointerId) left = undefined;
    if (right?.id === e.pointerId) right = undefined;
    draw();
  };
  for (const type of ['pointerup', 'pointercancel']) canvas.addEventListener(type, lift);
  jump.onpointerdown = () => { thumb.jump = true; };
  for (const type of ['pointerup', 'pointercancel', 'pointerleave']) jump.addEventListener(type, () => { thumb.jump = false; });
  // The other thumb can rest on the screen, and then a phone sends no click.
  const low = document.getElementById('low'), doing = document.getElementById('act');
  low.onpointerdown = crouch;
  doing.onpointerdown = act;
  // Without this, Safari selects text or shows its magnifier while a thumb rests.
  for (const element of [canvas, jump, low, doing]) element.addEventListener('touchstart', e => { if (active()) e.preventDefault(); }, { passive: false });
  // Let go of everything, as when the menu opens.
  thumb.drop = () => {
    left = right = undefined;
    thumb.jump = false;
    draw();
  };
  addEventListener('blur', thumb.drop);
  return thumb;
}
