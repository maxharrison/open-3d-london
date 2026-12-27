// Notice when this computer is too slow for what it draws, or fast enough again. Other programs can keep it busy for a
// while, so it takes eight slow seconds to go down, or two when frames take twice as long as they may. After 20 fast
// seconds it goes back up, but only twice, so that it never swings between two settings.
const SLOW = 18, FAST = 15;
// The last resort is fewer pixels: down to half as many each way, until a frame takes AIM ms, for 30 frames a second or more.
const LONG = 30, AIM = 24, HALF = .5;

// down takes something away, or much of it if frames take far too long, and up brings all of it back. cost gives the milliseconds that a frame took, with the work of
// the graphics chip, and those of the page alone. That holds the frame up, so ask only when it decides something.
// size is the share of the pixels each way. It has a value, and may() says whether it can change.
export function setupPace({ down, up, size }) {
  let last = 0, since = 0, frames = 0, late = 0, slow = 0, fast = 0, lowered = false, raised = 0, empty = false;
  let long = 0, room = 0, patience = 5, grown = -Infinity;
  // Draw fewer pixels, if that can help. Return whether it did.
  function shrink([ms, own]) {
    if (!size.may() || ms < LONG || size.value <= HALF || ms - own < ms / 3) return false;
    size.value = Math.max(HALF, size.value * Math.max(.7, Math.sqrt(AIM / ms)));
    long = room = 0;
    return lowered = true;
  }
  // Fit the pixels to the time of a frame. Return whether the rest has to wait.
  function fit(now, time) {
    const [ms] = time, next = Math.min(1, size.value * 1.2);
    long = ms > LONG ? long + 1 : 0;
    room = size.value < 1 && ms * (next / size.value) ** 2 < AIM ? room + 1 : 0;
    if (long >= 2 && shrink(time)) {
      // That was too much a moment ago, so wait longer before the next try.
      if (now - grown < 20000) patience = Math.min(80, 2 * patience);
    } else if (room >= patience) {
      size.value = next;
      room = 0;
      grown = now;
    }
    return size.value < 1;
  }
  return {
    shrink,
    lowered() { lowered = true; },
    // steady says that this frame follows right after the one before.
    frame(now, steady, cost) {
      const gap = now - last;
      last = now;
      if (!steady) {
        since = now;
        frames = late = 0;
        return;
      }
      frames++;
      if (gap > 21) late++;
      if (now - since < 1000) return;
      let time = [0, 0];
      if (late > frames / 3 || lowered) {
        time = cost();
        // Older frames can still wait in the graphics chip. That one has emptied it, so the next one counts.
        if (empty = !empty) return;
      }
      const [ms] = time;
      since = now;
      frames = late = 0;
      if (ms && fit(now, time)) {
        slow = fast = 0;
        return;
      }
      slow = ms > SLOW ? slow + (ms > 2 * SLOW ? 4 : 1) : 0;
      fast = ms < FAST ? fast + 1 : 0;
      if (slow >= 8) {
        slow = 0;
        lowered = true;
        down(ms > 2 * SLOW);
      } else if (fast >= 20 && lowered && raised < 2) {
        fast = 0;
        lowered = false;
        raised++;
        up();
      }
    }
  };
}
