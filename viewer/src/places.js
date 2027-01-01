// The places on the start screen. view is where to look at each from: the easting, northing and height of a point, and the
// camera's offset from it to the east, up and to the south. walk, cycle and drive are where to start, with a height near the
// ground there and a compass bearing. fly has no height, because the plane clears what lies ahead.
// One with tube shows only on a map with trains, and one with dlr only where the trains in the open run.
export const places = [
  { title: 'Tower Bridge', view: [533500, 180350, 95, 700, 120, 130], walk: [533505, 180165, 6, 45], cycle: [533600, 180085, 10, 20], drive: [533600, 180085, 10, 20], fly: [534500, 180150, 275] },
  { title: 'The Shard', view: [532880, 180170, 120, 330, 170, -480], walk: [532829, 180620, 15, 172], cycle: [532833.5, 180620.6, 14, 172], drive: [532855.4, 180716.2, 15, 190], fly: [534100, 180250, 262] },
  { title: 'St Paul’s', view: [532040, 181130, 45, -60, 80, 330], walk: [532050, 180960, 12, 0], cycle: [531815, 181148.7, 14, 102], drive: [531815, 181148.7, 14, 102], fly: [532000, 180200, 5] },
  { title: 'Big Ben', view: [530290, 179620, 35, 330, 80, -100], walk: [530530, 179666, 9, 265], cycle: [530559, 179655.9, 9, 271], drive: [530559, 179655.9, 9, 271], fly: [530480, 180650, 195] },
  { title: 'Buckingham Palace', view: [529080, 179680, 15, 260, 80, -110], walk: [529200, 179720, 6, 245], cycle: [529453.1, 179939.6, 6, 236], drive: [529453.1, 179939.6, 6, 236], fly: [530200, 180250, 240] },
  { title: 'Hyde Park', view: [527500, 180230, 15, 420, 100, 200], walk: [527560, 180146, 15, 205], cycle: [527560, 180147.5, 15, 280], drive: [527069.6, 180294.7, 22, 4], fly: [528300, 180050, 285] },
  { title: 'Battersea Power Station', view: [528920, 177470, 45, 90, 90, -430], walk: [528900, 177918, 6, 178], cycle: [528553.5, 177898.2, 11, 172], drive: [528553.5, 177898.2, 8, 172], fly: [529500, 178500, 215] },
  { title: 'Tube at Clapham Common', view: [529432, 175291, 24, 22, 8, 22], walk: [529476.3, 175313.1, 3, 63], cycle: [529446.7, 175280.9, 22, 40], drive: [529446.7, 175280.9, 22, 40], fly: [529300, 174700, 20], tube: true },
  { title: 'Canary Wharf', view: [537650, 180250, 110, -850, 170, 330], walk: [537440, 179948, 6, 25], cycle: [537203.8, 180364.2, 8, 99], drive: [537203.8, 180364.2, 8, 99], fly: [536000, 179800, 70] },
  { title: 'DLR at Poplar', view: [537722, 180614, 9, 75, 28, 60], walk: [537728, 180620, 9.5, 280], cycle: [537203.8, 180364.2, 8, 99], drive: [537203.8, 180364.2, 8, 99], fly: [536600, 180850, 105], dlr: true },
  { title: 'The O2', view: [539130, 180060, 15, 80, 140, 480], walk: [539190, 179850, 5, 345], cycle: [539073.6, 179715.9, 3, 356], drive: [539073.6, 179715.9, 3, 356], fly: [539300, 178800, 350] },
  { title: 'Greenwich', view: [538700, 177750, 20, 230, 170, 520], walk: [538890, 177390, 45, 345], cycle: [538486.9, 177727.9, 5, 60], drive: [538486.9, 177727.9, 5, 60], fly: [538900, 176700, 345] },
  { title: 'City Airport', view: [542400, 180480, 8, -420, 110, 330], walk: [542080, 180400, 6, 60], cycle: [542257.2, 180271.8, 3, 120], drive: [542258, 180273.1, 5, 120], fly: [540300, 180540, 92] },
  { title: 'Kew Gardens', view: [518656, 176948, 12, 260, 90, 200], walk: [518721, 177067, 6, 209], cycle: [518721, 177067, 6, 209], drive: [518931.5, 177128.9, 6, 209], fly: [520000, 177700, 240] },
  { title: 'Wembley', view: [519367, 185530, 30, 120, 170, -560], walk: [519357, 185950, 40, 179], cycle: [519357, 185900, 35, 179], drive: [519118.7, 185810.1, 45, 88], fly: [522000, 185300, 275] },
  { title: 'Crystal Palace', view: [533977, 171219, 150, -120, 130, 520], walk: [533930, 170960, 105, 20], cycle: [533772.3, 170964.5, 105, 21], drive: [533772.3, 170964.5, 105, 21], fly: [533780, 171000, 0] }
];
