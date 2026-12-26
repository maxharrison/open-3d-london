// Notice when this computer is too slow for what it draws, or fast enough again. Other programs can keep it busy for a
// while, so it takes eight slow seconds to go down, or two when frames take twice as long as they may. After 20 fast
// seconds it goes back up, but only twice, so that it never swings between two settings.
const SLOW = 18, FAST = 15;

// down takes something away and up brings all of it back. cost gives the milliseconds that a frame took, with the work of
// the graphics chip. That holds the frame up, so ask only when it decides something.
export function setupPace({ down, up }) {
  let last = 0, since = 0, frames = 0, late = 0, slow = 0, fast = 0, lowered = false, raised = 0;
  return {
    lowered() { lowered = true; },
    frame(now, cost) {
      const gap = now - last;
      last = now;
      if (gap > 200) {
        since = now;
        frames = late = 0;
        return;
      }
      frames++;
      if (gap > 21) late++;
      if (now - since < 1000) return;
      const ms = late > frames / 3 || lowered ? cost() : 0;
      since = now;
      frames = late = 0;
      slow = ms > SLOW ? slow + (ms > 2 * SLOW ? 4 : 1) : 0;
      fast = ms < FAST ? fast + 1 : 0;
      if (slow >= 8) {
        slow = 0;
        lowered = true;
        down();
      } else if (fast >= 20 && lowered && raised < 2) {
        fast = 0;
        lowered = false;
        raised++;
        up();
      }
    }
  };
}
