// Long open stretches to land on, as British National Grid eastings and northings of both ends.
const strips = [
  ['Hyde Park', 527656, 180811, 528085, 180174], ['Kensington Gardens', 526828, 180764, 526959, 180236],
  ["Regent's Park", 527552, 183011, 528728, 182846], ['Green Park', 528865, 180125, 529250, 179845],
  ['The Mall', 529955, 180286, 529063, 179729], ['Battersea Park', 528321, 177317, 527602, 177111],
  ['Burgess Park', 533824, 177686, 532515, 177595], ['Waterloo Bridge', 530674, 180715, 530921, 180293],
  ['City Airport', 542077, 180494, 543415, 180464]
];

// Return those inside the map, in its own metres.
export function landingStrips(origin, area) {
  return strips.map(([name, ...ends]) => ({ name, ends: ends.map((v, i) => i % 2 ? origin[1] - v : v - origin[0]) }))
    .filter(({ ends }) => ends.every((v, i) => i % 2 ? v > area.north && v < area.south : v > area.west && v < area.east));
}
