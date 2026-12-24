import { GLASS, STONE, measure, setupSquares } from './squares.js';
import { cornice, dormers } from './trims.js';

const BRASS = 0xb9975a, STEP = .17;

// A garage door in five long panels, with a frame round it.
function garage({ front, box, paint }, left, right, height, colour, frame) {
  paint(frame);
  // Reach below the ground, which can slope.
  box(left - .08, left, -.4, height, 0, .06);
  box(right, right + .08, -.4, height, 0, .06);
  box(left - .08, right + .08, height, height + .1, 0, .06, true);
  paint(colour);
  front(left, right, -.4, height, .02, .5);
  for (let i = 0; i < 5; i++) front(left, right, i * height / 5 + .015, (i + 1) * height / 5 - .015, .03);
}

// Types are single, double, arched and garage. A shop or a lobby has glass in its doors.
function door(build, [, along, width, height, type, paint, steps, porch], style, glazed) {
  const { face, front, box, arch, column } = build, [wall, , , , , , , , , , , , , , frame] = style;
  const left = along - width / 2, right = along + width / 2;
  if (type === 3) return garage(build, left, right, height, paint, frame);
  const foot = steps * STEP, head = foot + height;
  const trim = Math.abs(style[19] === 4 ? wall : STONE);
  const spring = type === 2 ? head - width / 2 : head, porched = porch === 2 ? Math.min(.95, .6 + .1 * steps) : 0;
  build.paint(STONE);
  // Steps stay within a metre of the wall. Under a porch the top one reaches the columns.
  for (let i = 0, tread = porched ? .28 : Math.min(.3, .9 / steps); i < steps; i++) {
    const side = (porched ? .45 : .2) + .05 * i;
    box(left - side, right + side, -1, foot - i * STEP, 0, porched + (i + 1) * tread);
  }
  build.paint(frame);
  const rim = .09, proud = .07, low = steps ? foot : -.4;
  box(left - rim, left, low, spring, 0, proud);
  box(right, right + rim, low, spring, 0, proud);
  if (type === 2) {
    arch(along, spring, width / 2, width / 2 + rim, proud);
    box(left, right, spring - .05, spring + .03, 0, .05, true);
    build.paint(GLASS);
    arch(along, spring, 0, width / 2, .02, 1, 1);
  } else {
    box(left - rim, right + rim, head + .38, head + .47, 0, proud, true);
    box(left, right, head, head + .06, 0, .05, true);
    box(left - rim, left, head, head + .38, 0, proud);
    box(right, right + rim, head, head + .38, 0, proud);
    build.paint(GLASS);
    front(left, right, head + .06, head + .38, .02, 1, 1);
  }
  const top = type === 2 ? spring - .05 : head, leaves = type === 1 ? 2 : 1, leaf = width / leaves;
  for (let i = 0; i < leaves; i++) {
    const s = left + i * leaf;
    build.paint(paint);
    front(s + .008, s + leaf - .008, low, top, .02);
    if (glazed) {
      build.paint(GLASS);
      front(s + .1, s + leaf - .1, foot + .25, top - .1, .03, 1, 1);
      continue;
    }
    // Two tall panels above two short ones, or one of each on a narrow leaf.
    const across = leaf > .8 ? 2 : 1, wide = (leaf - .12 * (across + 1)) / across;
    for (let k = 0; k < across; k++) for (const [low, high] of [[.2, .85], [1, top - foot - .16]]) {
      const edge = s + .12 + k * (wide + .12);
      front(edge, edge + wide, foot + low, foot + high, .026, .4);
      front(edge + .03, edge + wide - .03, foot + low + .03, foot + high - .03, .032, 1.3);
    }
    // A house door has a brass letter box.
    build.paint(BRASS);
    if (leaves === 1) front(s + leaf / 2 - .13, s + leaf / 2 + .13, foot + .895, foot + .955, .032);
  }
  build.paint(trim);
  if (porch === 1) {
    box(left - .28, right + .28, head + .55, head + .67, 0, .6, true);
    for (const s of [left - .2, right + .1]) box(s, s + .1, head + .25, head + .55, 0, .4, true);
  } else if (porch === 2) {
    const up = head + .5;
    for (const s of [left - .22, right + .22]) {
      column(s, porched - .16, .14, up);
    }
    box(left - .45, right + .45, up, up + .35, 0, porched + .02, true);
    box(left - .52, right + .52, up + .35, up + .45, 0, porched + .09, true);
  }
}

// A sign board across the top of the ground floor, an awning under it, and the low wall under the windows.
// gaps are the stretches of wall that doors take.
function shopfront({ face, box, paint }, length, height, [, sign, awning], frame, stall, gaps) {
  const under = height - .68;
  if (sign >= 0) {
    paint(sign);
    box(0, length, under, height - .08, 0, .12, true);
    paint(frame);
    box(-.06, length + .06, height - .08, height, 0, .2, true);
  }
  if (awning >= 0 && under > 2.6) {
    paint(awning);
    const s0 = .12, s1 = length - .12, out = 1, low = Math.max(2.3, under - .5), hem = low - .18;
    face([[s0, low, out], [s1, low, out], [s1, under, .02], [s0, under, .02]]);
    face([[s0, under, .02], [s1, under, .02], [s1, low, out], [s0, low, out]].map(([s, y, o]) => [s, y - .02, o]), .6);
    face([[s0, hem, out], [s1, hem, out], [s1, low, out], [s0, low, out]], .9);
    face([[s1, hem, out], [s0, hem, out], [s0, low, out], [s1, low, out]].map(([s, y, o]) => [s, y, o - .01]), .6);
    for (const [s, turn] of [[s0, 0], [s1, 1]]) {
      // The cheeks show from both sides.
      const cheek = [[s, low, .02], [s, low, out], [s, under, .02]];
      face(cheek, turn ? .6 : .8);
      face([...cheek].reverse(), turn ? .8 : .6);
    }
  }
  if (stall > 0) {
    paint(frame);
    let from = 0;
    for (const [a, b] of [...gaps.sort((x, y) => x[0] - y[0]), [length, length]]) {
      if (a - from > .1) box(from, a, -.6, stall, 0, .06);
      from = Math.max(from, b);
    }
  }
}

// What shows from across the street: doors, shopfronts, cornices and dormers.
export function setupDoors([styles, rows, , facades, doors], redraw) {
  return setupSquares(rows, {
    size: 96, near: 260, far: 320, wanted: id => rows[id][7] >= 0,
    draw(parts, id) {
      const row = rows[id], [, bottom, , base, , look, , front, , , paint] = row, style = styles[look], facade = facades[front];
      const list = doors[id] ?? [], [kind, colour, , , stall] = facade[2] || [], place = measure(row, style, facade), { walls, floors } = place;
      for (const item of list) {
        parts.on(walls[item[0]].a, walls[item[0]].b, base + item[8]);
        door(parts, item, style, kind === 3 || kind === 4);
      }
      const height = floors[0].height;
      if (paint && bottom <= base && height > 2.4) walls.forEach(({ a, b, length, front }, wall) => {
        if (length < 1.5 || !front) return;
        parts.on(a, b, base);
        const gaps = list.filter(item => item[0] === wall).map(([, along, width]) => [along - width / 2 - .1, along + width / 2 + .1]);
        shopfront(parts, length, height, paint, colour, stall, gaps);
      });
      cornice(parts, row, style, facade, place);
      dormers(parts, row, style, facade, place);
    }
  }, redraw);
}
