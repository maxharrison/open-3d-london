// Where a train is at any time. All pages with the same clock get the same trains, so that people can ride together. Lengths are
// in metres and times in seconds.
const FAST = 16, PUSH = 1;
// Between two trains, with open doors, for the doors to slide, and how much longer the doors stay open at the end of the line.
export const EVERY = 90, OPEN = 15, SLIDE = 1.2, LAST = 12;

// The course of a train along a track, in parts with one acceleration each. It comes out of the dark 230 m before its first stop,
// and is gone at the end of the tunnel. half is half the length of the train.
export function courseOf(stops, length, half) {
  const parts = [], arrivals = [], end = length - half - 1, last = stops.length - 1;
  let t = 0, s = Math.max(half + 1, stops[0].at - 230);
  function go(stop, speed, push, time) {
    if (time <= 0) return;
    parts.push({ t, s, stop, speed, push });
    t += time;
    s += speed * time + push * time * time / 2;
  }
  stops.forEach(({ at }, i) => {
    const top = Math.min(FAST, Math.sqrt((i ? 1 : 2) * PUSH * (at - s)));
    if (i) go(i, 0, PUSH, top / PUSH);
    go(i, top, 0, (at - s - top * top / 2 / PUSH) / top);
    go(i, top, -PUSH, top / PUSH);
    s = at;
    arrivals.push(t);
    const shut = OPEN + (i === last ? LAST : 0);
    parts.push({ t, s, stop: i, speed: 0, push: 0, shut });
    t += shut + SLIDE;
  });
  const top = Math.min(FAST, Math.sqrt(2 * PUSH * Math.max(0, end - s)));
  go(last + 1, 0, PUSH, top / PUSH);
  go(last + 1, top, 0, (end - s) / top);
  return { parts, arrivals, total: t };
}
// A train so many seconds after its start, or nothing before and after its trip. stop is where it stands or goes next, and doors
// how far they are open, from 0 to 1.
export function trainAt({ parts, total }, time) {
  if (time < 0 || time >= total) return;
  const { t, s, stop, speed, push, shut } = parts.findLast(({ t }) => t <= time), past = time - t;
  return { s: s + speed * past + push * past * past / 2, speed: speed + push * past, push, stop, standing: shut !== undefined, stood: past, shut,
    doors: shut === undefined ? 0 : Math.max(0, Math.min(1, (past - .8) / SLIDE, (shut + SLIDE - past) / SLIDE)) };
}
