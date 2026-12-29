// The place of one person in 32 bytes, for the page and for server/room.js. Lengths are in millimetres of the National Grid,
// because the origin of a page depends on its tiles.
export const RATE = 10, SIZE = 32, WAYS = ['none', 'walk', 'cycle', 'drive', 'fly'];
const TURN = 32767;

export function writeState(view, { way, kind, air, turn, x, y, z, q, time }) {
  view.setUint8(0, WAYS.indexOf(way));
  view.setUint8(1, kind);
  view.setUint8(2, Number(Boolean(air)));
  view.setInt8(3, Math.max(-127, Math.min(127, Math.round(turn * 100))));
  [x, y, z].forEach((v, i) => view.setInt32(4 + 4 * i, Math.round(v * 1000)));
  [q.x, q.y, q.z, q.w].forEach((v, i) => view.setInt16(16 + 2 * i, Math.round(v * TURN)));
  view.setFloat64(24, time);
}
export function readState(view, at = 0) {
  const [x, y, z] = [4, 8, 12].map(i => view.getInt32(at + i) / 1000), q = [16, 18, 20, 22].map(i => view.getInt16(at + i) / TURN);
  return { way: WAYS[view.getUint8(at)], kind: view.getUint8(at + 1), air: Boolean(view.getUint8(at + 2)), turn: view.getInt8(at + 3) / 100, x, y, z, q, time: view.getFloat64(at + 24) };
}
