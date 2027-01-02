// Lamps for the houses of a pack at dusk, and which way the felt on their roofs lies. Nothing in the file says which panes are one
// window, what is a room, and where a house looks, so find it out from their shape. Lengths are in the steps
// of the pack, and CLOSE, WIDE and the others in metres.

// The steps in a metre. What lies nearer than CLOSE is one window. A wider one is the glass of an office.
const METRE = 250, CLOSE = .18, WIDE = 3.5;
// A shop window begins below LOW and is at least TALL. Its room goes back to DEEP, and a little further to the sides, up and down.
const LOW = 5, TALL = 1.2, DEEP = 8, ASIDE = .5, UP = 1, DOWN = 2.7;
// The kind of what stands in a lit room. models.js lights it, and a lamp has 60.
const ROOM = 13;
// The scan of roofs. Higher numbers turn the felt, up to a quarter at 255.
const TILED = 5;

// Triangles that stand upright, joined where they nearly touch on one plane.
function groups({ positions, normals, index }, from, to, wanted) {
  const found = [];
  for (let i = from; i < to; i += 3) {
    const v = 4 * index[i], nx = normals[v] / 127, nz = normals[v+2] / 127;
    if (Math.abs(normals[v+1]) > 45 || !wanted(v)) continue;
    const box = { nx, nz, deep: positions[v] * nx + positions[v+2] * nz, left: Infinity, right: -Infinity, low: Infinity, high: -Infinity, corners: [] };
    for (let k = 0; k < 3; k++) {
      const p = 4 * index[i+k], along = positions[p+2] * nx - positions[p] * nz;
      box.left = Math.min(box.left, along);
      box.right = Math.max(box.right, along);
      box.low = Math.min(box.low, positions[p+1]);
      box.high = Math.max(box.high, positions[p+1]);
      box.corners.push(p);
    }
    const gap = CLOSE * METRE;
    for (let j = found.length - 1; j >= 0; j--) {
      const other = found[j];
      if (other.nx * nx + other.nz * nz < .99 || Math.abs(other.deep - box.deep) > gap || other.left > box.right + gap || other.right < box.left - gap
        || other.low > box.high + gap || other.high < box.low - gap) continue;
      box.left = Math.min(box.left, other.left);
      box.right = Math.max(box.right, other.right);
      box.low = Math.min(box.low, other.low);
      box.high = Math.max(box.high, other.high);
      box.corners.push(...other.corners);
      found.splice(j, 1);
    }
    found.push(box);
  }
  return found;
}
// A number from 1 to 255 that is always the same for the same place.
function chance(...numbers) {
  let hash = 7;
  for (const number of numbers) hash = Math.imul(hash ^ Math.round(number), 0x5bd1e995) ^ hash >>> 13;
  return 1 + (hash >>> 8) % 255;
}

// Write into finish which window each pane belongs to and how far each roof is turned, and mark the rooms behind the
// shop windows. Four shops of five are lit.
export function addLamps(pack) {
  const { positions, normals, index, finish, split, houses } = pack;
  let solid = 0, clear = split;
  for (const house of houses) {
    const panes = groups(pack, solid, house.solid, v => finish[v+2] === 255);
    for (const { nx, left, right, low, corners } of panes) {
      if (right - left < WIDE * METRE) for (const v of corners) finish[v+3] = chance(nx * 100, left, low);
    }
    if (panes.length) {
      // The widest window looks the way of the house.
      const { nx, nz } = panes.reduce((a, b) => b.right - b.left > a.right - a.left ? b : a), quarter = Math.PI / 2;
      const turned = TILED + Math.round((255 - TILED) * ((Math.atan2(nz, nx) + 2 * Math.PI) % quarter) / quarter);
      for (let i = solid; i < house.solid; i++) {
        const v = 4 * index[i];
        if (finish[v+2] !== 255 && finish[v+3] === TILED) finish[v+3] = turned;
      }
    }
    const shops = groups(pack, clear, split + house.clear, () => true).filter(({ low, high }) => low < LOW * METRE && high - low > TALL * METRE);
    if (shops.length && chance(shops[0].left, shops[0].deep) % 5) {
      for (let i = solid; i < house.solid; i += 3) {
        const corners = [0, 1, 2].map(k => 4 * index[i+k]), [v] = corners;
        // A ceiling with the scan of a wall stays dark, because that of a passage has one too.
        if (finish[v+2] || normals[v+1] < -90 && finish[v+3]) continue;
        // The middle of the box, because it is the same for both halves of a rectangle.
        const least = [0, 1, 2].map(axis => Math.min(...corners.map(at => positions[at+axis])));
        const [x, y, z] = least.map((from, axis) => (from + Math.max(...corners.map(at => positions[at+axis]))) / 2);
        // Only what looks at a window, does not reach down like the walls of a passage, and does not stand before another window.
        // So the outside of the house stays dark.
        const before = shops.some(({ nx, nz, deep, left, right }) => {
          const back = deep - x * nx - z * nz, along = z * nx - x * nz;
          return back < 5 && back > -3 * METRE && along > left - ASIDE * METRE && along < right + ASIDE * METRE;
        });
        const inside = !before && shops.some(({ nx, nz, deep, left, right, low, high }) => {
          const back = deep - x * nx - z * nz, along = z * nx - x * nz, aside = (left + right) / 2 - along, up = (low + high) / 2 - y;
          return back > 5 && back < DEEP * METRE && along > left - ASIDE * METRE && along < right + ASIDE * METRE
            && least[1] > low - DOWN * METRE && y < high + UP * METRE
            && normals[v] * (back * nx - aside * nz) + normals[v+1] * up + normals[v+2] * (back * nz + aside * nx) > 0;
        });
        if (inside) for (const at of corners) finish[at+2] = ROOM;
      }
    }
    solid = house.solid;
    clear = split + house.clear;
  }
  return pack;
}
