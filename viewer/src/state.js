// What a person looks like and where they are, in 32 bytes, for the page and for server/room.js. Lengths are in millimetres of the
// National Grid, because the origin of a page depends on its tiles. Whoever rides in a train also says where in the car that is.
// The car, the track and the last digits of the number of the train take the places of kind, air and turn.
export const RATE = 10, SIZE = 32, WAYS = ['none', 'walk', 'cycle', 'drive', 'fly', 'ride'];
const TURN = 32767, ANGLE = 1e4;

export function writeState(view, { way, kind, air, turn, x, y, z, q, spot, time }) {
  view.setUint8(0, WAYS.indexOf(way));
  view.setUint8(1, kind);
  view.setUint8(2, Number(air));
  if (spot) view.setUint8(3, turn & 255);
  else view.setInt8(3, Math.max(-127, Math.min(127, Math.round(turn * 100))));
  [x, y, z].forEach((v, i) => view.setInt32(4 + 4 * i, Math.round(v * 1000)));
  const rest = spot ? [spot.x * 1000, spot.y * 1000, spot.z * 1000, spot.facing * ANGLE] : [q.x * TURN, q.y * TURN, q.z * TURN, q.w * TURN];
  rest.forEach((v, i) => view.setInt16(16 + 2 * i, Math.round(v)));
  view.setFloat64(24, time);
}
export function readState(view, at = 0) {
  const way = WAYS[view.getUint8(at)], kind = view.getUint8(at + 1), air = view.getUint8(at + 2), [x, y, z] = [4, 8, 12].map(i => view.getInt32(at + i) / 1000);
  const [a, b, c, d] = [16, 18, 20, 22].map(i => view.getInt16(at + i)), place = { way, kind, x, y, z, time: view.getFloat64(at + 24) };
  return way === 'ride' ? { ...place, air: false, turn: 0, q: [0, 0, 0, 1], spot: { row: air, number: view.getUint8(at + 3), car: kind, x: a / 1000, y: b / 1000, z: c / 1000, facing: d / ANGLE } } :
    { ...place, air: Boolean(air), turn: view.getInt8(at + 3) / 100, q: [a, b, c, d].map(v => v / TURN) };
}
