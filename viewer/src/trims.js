import { Vector2 } from 'three';
import { GLASS, measure, setupSquares } from './squares.js';

const PALE = 0xd9d2c3, LEAD = 0x5d6367;

// Run a profile of [out, up] points along a wall. Mitre it where the next wall is a front too, and close it elsewhere.
function moulding({ face }, wall, profile) {
  const { length, start, finish } = wall, at = (end, [o, y]) => [end ? length + o * (finish ?? 0) : -o * (start ?? 0), y, o];
  for (let i = 0; i + 1 < profile.length; i++) {
    face([at(0, profile[i]), at(1, profile[i]), at(1, profile[i+1]), at(0, profile[i+1])]);
  }
  if (start === undefined) face(profile.map(p => at(0, p)));
  if (finish === undefined) face(profile.map(p => at(1, p)).reverse());
}

// Shade the wall just under something that stands out. Its real shadow is finer than the shadow map can show.
function shade({ front }, s0, s1, y, deep) {
  front(s0, s1, y - .45 * deep, y, .006, .8, .4);
  front(s0, s1, y - .9 * deep, y - .45 * deep, .005, .9, .2);
}

// How far each end of a front's mouldings runs on for every metre they stand out. Undefined closes the end.
function mitres(walls) {
  const turn = (one, two) => {
    if (!one.front || !two.front) return;
    const d = one.b.clone().sub(one.a).normalize(), e = two.b.clone().sub(two.a).normalize(), dot = d.dot(e);
    if (dot < -.5) return;
    return Math.sign(d.x * e.y - d.y * e.x) * Math.sqrt(Math.max(0, 1 - dot) / (1 + dot));
  };
  for (const wall of walls) {
    const beside = step => walls[wall.ring + (wall.corner + step + wall.size) % wall.size];
    wall.start = turn(beside(-1), wall);
    wall.finish = turn(wall, beside(1));
  }
}

// Stone on brick, and the wall's own paint on everything else.
const trim = style => style[19] === 1 ? PALE : style[0];

export function cornice(parts, [, bottom, , base], style, [, floors, , ledges], { walls, eaves, end, foot }) {
  const found = ledges.find(([floor]) => floor === floors.length);
  if (!found || end >= eaves || end < foot) return;
  const [, depth, , brackets] = found, high = eaves - end;
  mitres(walls);
  // Only a real cornice is moulded. A parapet stays a wall, with a thin coping on top.
  const moulded = style[11] === 2;
  parts.paint(trim(style));
  for (const wall of walls) {
    if (!wall.front || wall.length < .05) continue;
    parts.on(wall.a, wall.b, base);
    if (!moulded) {
      moulding(parts, wall, [[0, eaves - .07], [depth, eaves - .07], [depth, eaves + .02], [0, eaves + .03]]);
      continue;
    }
    moulding(parts, wall, [[0, end - .02], [.3 * depth, end + .06 * high], [.42 * depth, end + .38 * high], [.9 * depth, end + .55 * high],
      [depth, end + .6 * high], [depth, eaves], [0, eaves + .01]]);
    parts.paint(style[0]);
    shade(parts, 0, wall.length, end, Math.min(.5, depth));
    parts.paint(trim(style));
    if (brackets) for (let s = .4; s < wall.length - .3; s += .8) parts.box(s, s + .16, end, end + .5 * high, 0, .8 * depth, true);
  }
}

function ledges(parts, base, style, [, floors, , list], { walls, end, foot }) {
  mitres(walls);
  parts.paint(trim(style));
  for (const [floor, depth, thickness] of list) {
    if (floor === floors.length) continue;
    const y = floors.slice(0, floor).reduce((sum, [share]) => sum + share, 0) * walls.tall;
    if (y - thickness < foot || y > end) continue;
    for (const wall of walls) {
      if (!wall.front || wall.length < .05) continue;
      parts.on(wall.a, wall.b, base);
      moulding(parts, wall, [[0, y - thickness], [.7 * depth, y - thickness], [depth, y - .5 * thickness], [depth, y], [0, y + .02]]);
      parts.paint(style[0]);
      shade(parts, 0, wall.length, y - thickness, depth);
      parts.paint(trim(style));
    }
  }
}

// The top edge of a window at x from -.5 to .5 of its width, as a share of its height below its highest point.
function drop(head, x, rise) {
  if (head === 1) return .5 * rise * (1 - Math.sqrt(Math.max(0, 1 - 4 * x * x)));
  if (head === 3) return .6 * rise * x * x;
  if (head === 4) return Math.min(.5, .8 * rise) * (Math.abs(x) + 2 * x * x);
  return 0;
}

// kind is 1 for a flat frame, 2 for a hood on brackets, 3 for a pediment and 4 for a curved one.
function surround(parts, wall, middle, width, y0, height, head, kind, colour) {
  const { face, front, box, paint } = parts, rim = .13, proud = .06, left = middle - width / 2, right = middle + width / 2, y1 = y0 + height;
  const rise = Math.min(.5, width / height), spring = y1 - height * drop(head, .5, rise);
  for (const [s0, s1] of [[left - rim, left], [right, right + rim]]) {
    front(s0, s1, y0, spring, proud);
    face([[s0, y0, 0], [s0, y0, proud], [s0, spring, proud], [s0, spring, 0]]);
    face([[s1, y0, proud], [s1, y0, 0], [s1, spring, 0], [s1, spring, proud]]);
  }
  const over = y1 + rim;
  if (!head) box(left - rim, right + rim, y1, over, 0, proud, true);
  else for (let k = 0; k < 8; k++) {
    const [p, q] = [k, k + 1].map(i => {
      const x = i / 8 - .5, y = y1 - height * drop(head, x, rise);
      return [[middle + x * width, y], [middle + x * (width + 2 * rim), y + rim]];
    });
    face([[...p[0], proud], [...q[0], proud], [...q[1], proud], [...p[1], proud]]);
    face([[...p[1], proud], [...q[1], proud], [...q[1], 0], [...p[1], 0]]);
  }
  if (kind < 2) return;
  const wide = width / 2 + rim + .08, slab = over + .1;
  // The frieze between the frame and the slab lies in shadow, and so does the wall beside it.
  paint(wall);
  shade(parts, middle - wide, middle + wide, slab, .22);
  paint(colour);
  box(middle - wide, middle + wide, slab, slab + .08, 0, .26, true);
  if (kind === 2) {
    for (const s of [left - rim, right]) box(s, s + rim, slab - .24, slab, 0, .18, true);
    return;
  }
  const steps = kind === 3 ? 2 : 8, tall = width * (kind === 3 ? .3 : .24), from = slab + .08;
  const at = i => [middle + wide * (2 * i / steps - 1), from + tall * (kind === 3 ? 1 - Math.abs(2 * i / steps - 1) : 1 - (2 * i / steps - 1) ** 2)];
  for (let i = 0; i < steps; i++) {
    const [s, y] = at(i), [t, z] = at(i + 1);
    face([[s, from, .14], [t, from, .14], [t, z, .14], [s, y, .14]], .8, .28);
    // The raking edge stands out over the middle.
    face([[s, y - .02, .24], [t, z - .02, .24], [t, z + .07, .24], [s, y + .07, .24]]);
    face([[s, y + .07, .24], [t, z + .07, .24], [t, z + .07, 0], [s, y + .07, 0]]);
    face([[s, y - .02, .14], [t, z - .02, .14], [t, z - .02, .24], [s, y - .02, .24]], .7, .4);
    // Its foot is closed at both ends.
    if (!i) face([[s, y - .02, 0], [s, y - .02, .24], [s, y + .07, .24], [s, y + .07, 0]]);
    if (i === steps - 1) face([[t, z - .02, .24], [t, z - .02, 0], [t, z + .07, 0], [t, z + .07, .24]]);
  }
}

// Stand each dormer in the middle of a bay, on the slope behind its wall.
export function dormers(parts, row, style, facade, { walls, eaves }) {
  const [rings, , , base, , , , , , , , shape, rise] = row, inset = row[15], [, , , , , , found] = facade;
  if (!found || shape !== 'mansard') return;
  const [kind, every, width, height] = found, points = inset.flat(), roof = Math.abs(style[1]), frame = style[14];
  for (let i = 0; i < walls.length; i++) {
    const { a, b, front, u, next, scale, length, ring, corner, size } = walls[i];
    if (!front || !scale || length < width) continue;
    const along = b.clone().sub(a).normalize(), local = j => {
      const x = points[2 * j] - a.x, z = points[2 * j + 1] - a.y;
      return [x * along.x + z * along.y, x * along.y - z * along.x];
    };
    const [s0, o0] = local(i), [s1, o1] = local(ring + (corner + 1) % size), deep = -(o0 + o1) / 2;
    const high = Math.min(height, .86 * rise - .1);
    if (deep < .2 || high < .7) continue;
    const y0 = eaves + .12 * rise, y1 = y0 + high, back = y => -deep * Math.min(1, (y - eaves) / rise) - .02, o = back(y0) + .06;
    parts.on(a, b, base);
    for (let k = Math.ceil(u - .001); k + 1 <= next + .001; k++) {
      const s = (k + .5 - u) / scale, l = s - width / 2, r = s + width / 2;
      if (k % every !== Math.floor(every / 2) % every || l - .15 < Math.max(0, s0) || r + .15 > Math.min(length, s1)) continue;
      const { face, front: pane, box, paint } = parts, far = back(y1);
      paint(LEAD);
      face([[l, y0, back(y0)], [l, y0, o], [l, y1, o], [l, y1, far]]);
      face([[r, y0, o], [r, y0, back(y0)], [r, y1, far], [r, y1, o]]);
      paint(frame);
      pane(l, r, y0, y1, o);
      paint(GLASS);
      const middle = y0 + .12 + (high - .24) / 2;
      for (const [p, q] of [[y0 + .12, middle - .025], [middle + .025, y1 - .12]]) for (const [m, n] of [[l + .12, s - .02], [s + .02, r - .12]]) pane(m, n, p, q, o + .01, 1, 1);
      paint(kind === 3 ? LEAD : roof);
      if (kind === 3) {
        box(l - .1, r + .1, y1, y1 + .1, far - .1, o + .12, true);
        continue;
      }
      const steps = kind === 1 ? 2 : 6, up = width * (kind === 1 ? .42 : .26);
      const top = i => {
        const x = 2 * i / steps - 1;
        return [s + x * (width / 2 + .1), y1 + up * (kind === 1 ? 1 - Math.abs(x) : 1 - x * x)];
      };
      for (let i = 0; i < steps; i++) {
        const [m, y] = top(i), [n, z] = top(i + 1), end = Math.min(back(y), back(z)) - .1;
        face([[m, y, o + .12], [n, z, o + .12], [n, z, end], [m, y, end]]);
        paint(frame);
        face([[m, y1, o + .04], [n, y1, o + .04], [n, z, o + .04], [m, y, o + .04]]);
        paint(roof);
      }
    }
  }
}

// Clay pots along the top of a chimney.
function pots({ face, on, paint }, [x, z, angle, length], top) {
  const count = Math.max(1, Math.round(length / .5)), dir = [Math.cos(angle), Math.sin(angle)];
  on(new Vector2(x - dir[0] * length / 2, z - dir[1] * length / 2), new Vector2(x + dir[0] * length / 2, z + dir[1] * length / 2), top + 1.2);
  paint(0x7d5745);
  for (let i = 0; i < count; i++) {
    const s = (i + .5) * length / count, ring = (r, y) => Array.from({ length: 6 }, (_, k) => [s + r * Math.cos(k * Math.PI / 3), y, -r * Math.sin(k * Math.PI / 3)]);
    const low = ring(.13, 0), high = ring(.1, .42);
    for (let k = 0; k < 6; k++) face([low[(k + 1) % 6], low[k], high[k], high[(k + 1) % 6]]);
    face([...high].reverse(), .2);
  }
}

// What shows only from close by: ledges, window surrounds and chimney pots.
export function setupTrims([styles, rows, , facades, doors, , stacks], redraw) {
  return setupSquares(rows, {
    size: 64, near: 150, far: 190, wanted: id => stacks[id] || rows[id][7] >= 0 && (facades[rows[id][7]][3].length || facades[rows[id][7]][4].length),
    draw(parts, id) {
      const row = rows[id], [, , top, base, , look, , front, , tall] = row, style = styles[look], facade = facades[front];
      for (let i = 0; i < (stacks[id]?.length ?? 0); i += 4) pots(parts, stacks[id].slice(i, i + 4), top);
      if (!facade) return;
      const place = measure(row, style, facade, doors[id]), { walls, floors, end, foot, taken } = place, list = facade[4];
      walls.tall = tall;
      if (facade[3].length) ledges(parts, base, style, facade, place);
      floors.forEach(({ from, height, window: [across, share, sill, head] }, level) => {
        const [kind, colour] = list[level] ?? [0], y = from + height * sill, high = height * share;
        if (!kind || head === 2 || y <= foot || y + high >= end) return;
        parts.paint(colour);
        walls.forEach(({ a, b, front, u, next, scale }, wall) => {
          // Leave out strips, and windows too close to each other or to a corner.
          if (!front || !scale || (across + .32) * scale > 1) return;
          parts.on(a, b, base);
          for (let k = Math.ceil(u - .5); k + .5 < next; k++) {
            const s = (k + .5 - u) / scale, half = across / 2 + .13;
            if (s < half || s > (next - u) / scale - half || (!level && taken.has(wall + ',' + k))) continue;
            surround(parts, style[0], s, across, y, high, head, kind === 5 ? 3 + Math.abs(k % 2) : kind, colour);
          }
        });
      });
    }
  }, redraw);
}
