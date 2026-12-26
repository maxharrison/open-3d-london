"""The Shard, London Bridge. OSM way 31110737 and its parts give the plan and blade heights.
The intermediate widths, frame, floors and entrances are estimates from the Commons photos."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"glass": (0xd9ecf5, .7, .08), "glass:shade": (0x6a8797, .7, .08),
           "glass:blind": (0xeef8fc, .7, .08), "rail": (0x334453, .48, .39),
           "spandrel": (0x8b9da7, .38, .38), "steel": (0xe3e6e6, .23, .42),
           "aluminium": (0xaab9c2, .56, .32), "red": (0x9d4341, .4, .38)})
DEEP = -2.1
BASE, DECK = 14, 244
# The station square outside the north and north-west walls, above the lower street.
# It reaches 19 m along the north-west wall. LiDAR has the canopy there at 23.2 m OD.
SQUARE, REACH, CANOPY = 8.3, 19, 19.07
centre = (1, -3)
foot = [(29.82, -59.22), (38.35, -39.8), (22.52, -26.94), (23.85, -25.55), (28.84, -29.01),
        (40.58, -13.15), (31.22, -6.07), (30.82, .7), (33.48, 7.5), (16.8, 21.56),
        (17.94, 24.77), (-2.06, 34.4), (-25.16, 13.05), (-23.59, 10.24), (-33.55, -13.62),
        (-14.91, -25.36), (5.69, -38.35)]
floors = [*np.linspace(BASE, 110, 25), *np.linspace(110, 189, 23)[1:], *np.linspace(189, DECK, 16)[1:]]


def xyz(p, h):
    return np.array([p[0], h, -p[1]])


def quad(name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def slab(name, ring, h, bottom=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        tri = [xyz(p, h) for p in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
        m.add(name, [tri[::-1] if bottom else tri])


class Blade(Front):
    """Straight glass plane leaning from the base line to its tip.
    Each pair of marks locates the two free edges along that plane at a given height."""

    def __init__(self, a, b, tip, height, marks):
        super().__init__(m, a, b, centre)
        self.height = height
        self.slope = np.dot(tip - self.a, self.out) / (height - BASE)
        self.levels = [BASE, *[h for h, _, _ in marks], height]
        self.edges = np.array([[np.dot(p - self.a, self.along) for p in (l, r)]
                               for l, r in [(a, b), *((l, r) for _, l, r in marks), (tip, tip)]])
        self.shape = s.Polygon([*zip(self.edges[:, 0], self.levels), *zip(self.edges[-2::-1, 1], self.levels[-2::-1])])

    def at(self, x, h, d=0):
        return super().at(x, h, d + (h - BASE) * self.slope)

    def map(self, sh, d):
        v = super().map(sh, d)
        return v + (v[..., 1:2] - BASE) * self.slope * self.normal

    def bounds(self, h):
        return [np.interp(h, self.levels, edge) for edge in self.edges.T]

    def edge(self, side, h, d=0):
        return self.at(self.bounds(h)[side], h, d)

    def panel(self, name, shape, depth):
        self.relief(name, self.shape.intersection(shape), 0, depth, "none")


# Anticlockwise from the tall north-east face. The shorter panes cut diagonally
# across the taller ones. On the last few storeys the long edges change pitch.
blades = [
    Blade((32.8, 8.07), (17.9, 20.63), (6.5, -.1), 310,
          [(207, (15, 3), (8.6, 8.8)), (234, (13, 2.3), (3.7, 10.1)), (286, (8.6, .5), (1.65, 6.4))]),
    Blade((17.94, 24.77), (-.15, 33.48), (1.08, 9.07), 252,
          [(207, (7, 10.9), (1, 13.4)), (233, (2.6, 10.2), (1.3, 11))]),
    Blade((-3.8, 32.79), (-25.16, 13.05), (-1.7, .4), 309.6,
          [(222, (-.6, 11.5), (-9.6, 3.7)), (260, (1, 8), (-7.4, .4)), (288, (1.1, 5.6), (-5.4, -.3))]),
    Blade((-23.59, 10.24), (-33.12, -12.59), (-8.1, -4.6), 260,
          [(220, (-9, 2), (-12.3, -6.7)), (240, (-8.3, .6), (-10.8, -6.3))]),
    Blade((-33.55, -13.62), (-15.8, -24.8), (-9, -8.4), 235,
          [(202, (-14, -7.9), (-10, -10.4))]),
    Blade((-14.91, -25.36), (4.9, -37.85), (-2, -6.3), 309.1,
          [(210, (-8.5, -11.7), (3, -18.9)), (246, (-7.4, -8.6), (3, -15.1)),
           (284, (-7.1, -5.1), (3.7, -11.8))]),
    Blade((5.69, -38.35), (22.52, -26.94), (3.98, -13.95), 254,
          [(221, (4, -17.5), (9.8, -13.7))]),
    Blade((23.85, -25.55), (33.3, 6.9), (6.4, -6.7), 290,
          [(224, (10.4, -12.7), (14.1, 1.4)), (262, (7.1, -11.4), (10.5, .1))])
]


def facade(f, index):
    # The outer sheet continues across the observation deck to the point.
    f.relief("glass", f.shape, 0, 0, "none")
    # Floor edges, fine service-floor louvres and a few lowered blinds.
    for i, h in enumerate(floors[:-1]):
        if h >= f.height:
            break
        a, b = f.bounds(h)
        if i in (17, 37, 53):
            f.panel("glass:blind", s.box(-50, h, 50, h + 1.9), .025)
            for y in np.arange(h + .45, h + 1.9, .3):
                f.panel("spandrel", s.box(-50, y, 50, y + .048), .05)
        else:
            for j in range(int(np.ceil(a / 1.5)), int(b / 1.5)):
                k = (i * 41 + j * 23 + i * j * 7 + index * 17) % 29
                if k < 5:
                    f.panel("glass:blind", s.box(j * 1.5, h + .34, j * 1.5 + 1.5, h + (1.4, 2.6, 3.3)[k % 3]), .02)
        f.panel("spandrel", s.box(-50, h, 50, h + .33), .065)
        f.panel("rail", s.box(-50, h, 50, h + .14), .09)
    for x in np.arange(-12, 39, 1.5):
        f.panel("rail", s.box(x - .032, BASE, x + .032, f.height), .105)
    for side in (0, 1):
        for h, y in zip(f.levels, f.levels[1:]):
            m.beam("aluminium", f.edge(side, h), f.edge(side, y), .17, .23, f.normal)


def fracture(f, g, top):
    # Glazed returns and a recessed winter garden behind the projecting glass edges.
    def section(h):
        a, b = f.edge(1, h), g.edge(0, h)

        def back(p):
            inward = xyz(centre, h) - p
            return p + 1.3 * inward / np.linalg.norm(inward)

        return [a, back(a), back(b), b]

    heights = sorted({BASE, top, *[h for h in f.levels + g.levels if h < top]})
    for lo, hi in zip(heights, heights[1:]):
        p, q = section(lo), section(hi)
        for i in range(3):
            quad("glass:shade", p[i], p[i + 1], q[i + 1], q[i])
        for t in (.28, .72):
            a, b = [(1 - t) * r[1] + t * r[2] for r in (p, q)]
            m.beam("rail", a, b, .09, .12, f.normal)
    for h in floors[1:]:
        if h >= top:
            break
        a, b, c, d = section(h)
        setback = .84 if f is blades[1] else .12
        front = [a + (b - a) * setback, d + (c - d) * setback]
        rise = np.array([0, .22, 0])
        quad("rail", front[0] + rise, front[1] + rise, c + rise, b + rise)
        quad("spandrel", b, c, front[1], front[0])
        quad("spandrel", front[0], front[1], front[1] + rise, front[0] + rise)
    return section(BASE), section(top)


for i, f in enumerate(blades):
    facade(f, i)
# The winter gardens stop at different levels behind the eight leaves.
sills = (241, 248, 239, 232, 234, 246, 240, 251)
joints = [fracture(f, g, h) for f, g, h in zip(blades, blades[1:] + blades[:1], sills)]

# Ventilation screens beside the northern fracture, and the guide rails
# held off the arrises by short red brackets.
for f, side in [(blades[1], 1), (blades[2], 0)]:
    for h in np.arange(BASE + .22, 32, .27):
        edge = f.bounds(h)[side]
        a, b = (edge - 3.25, edge + .2) if side else (edge - .2, edge + 1.55)
        f.panel("spandrel", s.box(a, h, b, h + .155), .145)
    for offset in (.25, .54):
        m.beam("aluminium", f.edge(side, BASE - .38, offset), f.edge(side, 92, offset), .1, .1, f.normal)
    for h in floors[:20]:
        m.beam("red", f.edge(side, h), f.edge(side, h, .59), .065, .085, [0, 1, 0])

# Close the occupied volume with a folded roof following those sills.
slab("rail", [(p[0], -p[2]) for bottom, _ in joints for p in bottom], BASE, True)
roof = {(p[0], -p[2]): p for _, top in joints for p in top}
for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(roof.keys()))):
    m.add("rail", [[roof[p] for p in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]])


# Above the gallery, glass also faces into the open spire. The setback
# steelwork can be seen through the gaps and past the edges of the blades.
def crown(f, starts):
    # Both edges start at the roof of the adjoining winter garden.
    edges = []
    for side, start in enumerate(starts):
        levels = [start] + [h for h in f.levels if h > start]
        edges.append([(f.bounds(h)[side], h) for h in levels])
    inner = s.Polygon(edges[0] + edges[1][-2::-1])
    for tri in s.get_parts(s.constrained_delaunay_triangles(inner)):
        points = list(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add("glass", [f.map(points, -.085)[::-1]])
    for h in np.arange(DECK, f.height - .9, 2.85):
        a, b = f.bounds(h)
        # The flush red gasket and a muted reflection of the frame on the glass.
        f.panel("glass:blind", s.box(-50, h, 50, h + .4), .025)
        f.panel("rail", s.box(-50, h, 50, h + .135), .075)
        f.panel("red", s.box(-50, h, 50, h + .032), .095)
        m.beam("aluminium", f.at(a, h, -.21), f.at(b, h, -.21), .19, .25, f.normal)
        for x, start in zip((a, b), starts):
            if h >= start:
                m.beam("steel", f.at(x, h, -.08), f.at(x, h, -.68), .135, .13, [0, 1, 0])
    # The framing behind the opaque map glass is picked out in the tint.
    for h in np.arange(DECK, f.height - 1, 8.55):
        y = min(h + 8.55, f.height)
        a, b = f.bounds(h)
        c, d = f.bounds(y)
        for t in (.28, .72):
            x0, x1 = a + t * (b - a), c + t * (d - c)
            f.panel("glass:blind", s.LineString([(x0, h), (x1, y)]).buffer(.115, cap_style="flat"), .04)
            if h < 286:
                f.panel("glass:blind", s.LineString([(x0, h), ((c + d) / 2, y)]).buffer(.09, cap_style="flat"), .055)
    for edge in edges:
        x, h = edge[0]
        m.beam("steel", f.at(x, h, -.08), f.at(x, h, -.68), .135, .13, [0, 1, 0])
        for (x, h), (z, y) in zip(edge, edge[1:]):
            m.beam("steel", f.at(x, h, -.61), f.at(z, y, -.61), .22, .22, f.normal)


for i, f in enumerate(blades):
    crown(f, (sills[i - 1], sills[i]))


# The lift and plant enclosures step back inside the narrowing galleries.
def platform(h):
    level = (h - DECK) / 2.85
    w = 1 - .021 * level - .04 * (round(level) // 3)
    return [np.array(centre) + np.array(p) * w for p in [(8, 2), (0, 10), (-7.5, 3), (-8, -2), (2, -9), (6, -6)]]


for i, j, width in [(0, 3, .81), (3, 6, .67), (6, 10, .48), (10, 13, .34)]:
    ring = [centre + (p - centre) * width for p in platform(DECK + j * 2.85)]
    m.prism("glass:shade", ring, DECK + i * 2.85 if i else 229, DECK + j * 2.85, "aluminium")


for i in range(16):
    h = DECK + i * 2.85
    ring = platform(h)
    m.prism("rail", ring, h + .02, h + .26, "aluminium")
    slab("aluminium", ring, h + .02, True)
    for j, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        w = Front(m, a, b, centre)
        w.relief("steel", s.box(0, h, w.width, h + .29), 0, .045, "none")
        if i % 3 == 0:
            w.relief("steel", s.box(0, h + 1.2, w.width, h + 1.27), 0, .05, "none")
            for x in np.linspace(0, w.width, 4, endpoint=False):
                w.relief("steel", s.box(x, h + .28, x + .06, h + 1.2), 0, .04, "none")
        if i % 3 == 0 and i < 15:
            high = platform(h + 8.55)
            m.beam("steel", xyz(a, h), xyz(high[j], h + 8.55), .34, .38, w.normal)
            m.beam("steel", xyz(b, h), xyz(high[j], h + 8.55), .2, .24, w.normal)
    for f in (blades[0], blades[2], blades[5], blades[7]):
        a, b = f.bounds(h)
        p = f.at((a + b) / 2, h, -.2)
        m.beam("steel", p, .46 * p + .54 * xyz(centre, h), .32, .29, [0, 1, 0])

# The three high points are tied together just below their tips.
tips = []
for f in (blades[0], blades[2], blades[5]):
    a, b = f.bounds(307.3)
    p = f.at((a + b) / 2, 307.3, -.45)
    tips.append(p)
    footplate = f.at(sum(f.bounds(286.75)) / 2, 286.75, -.2)
    post = .46 * footplate + .54 * xyz(centre, 286.75)
    m.beam("steel", post, p, .31, .34, f.normal)
    for h in np.arange(286.75, 307, 2.85):
        a, b = f.bounds(h)
        m.beam("steel", f.at(a, h, -.38), f.at(b, h, -.38), .13, .21, f.normal)
        if h < 306:
            brace = post + (p - post) * ((h + 2.85 - 286.75) / (307.3 - 286.75))
            m.beam("steel", f.at((a + b) / 2, h, -.35), brace, .14, .18, f.normal)
for a, b in zip(tips, tips[1:] + tips[:1]):
    m.beam("steel", a, b, .26, .34, [0, 1, 0])


def curtain(ring, low, high, pitch):
    m.prism("glass:shade", ring, low, high, "aluminium")
    inside = s.Polygon(ring).centroid.coords[0]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        w = Front(m, a, b, inside)
        for h in np.arange(BASE, high, pitch):
            w.relief("spandrel", s.box(0, h - .48, w.width, h), 0, .035, "none")
            w.relief("rail", s.box(0, h - .13, w.width, h), 0, .06, "none")
        for x in np.linspace(0, w.width, round(w.width / 1.5), endpoint=False):
            w.relief("aluminium", s.box(x, low, x + .075, high), 0, .08, "none")
        w.box("aluminium", 0, w.width, high - .32, high + .14, -.16, .1)


# Two shoulders over the station. The low roofs continue back under the slope.
curtain([foot[16], foot[0], foot[1], foot[2], (16, -21), (5, -29)], BASE, 70, 4)
curtain([foot[3], foot[4], foot[5], foot[6], (24, -5), (18, -20)], BASE, 74, 4)
m.prism("spandrel", [(13, -38), (28, -51), (33, -41), (22, -32)], 70, 71)
w = Front(m, (13, -38), (28, -51), (22, -32))
for j in range(4):
    w.box("aluminium", 1, 18, 71, 71.32, -2 * j - 1.6, -2 * j - .4)

# The double-height lobby follows the stand-in wall. Transoms and post caps
# project just beyond the glass. Door leaves sit in pairs under deep headers.
# The upper lobby cuts across the north corner. The dark soffit rises
# from the head of that inset wall to the lip under the winter garden.
mezz = SQUARE - .15  # Just under the paving, which runs in under the cut corner.
north = Front(m, foot[10], foot[11], centre)
west = Front(m, foot[11], foot[12], centre)
left, right = north.b - 9 * north.along, west.a + 7 * west.along
m.prism("glass:shade", foot, DEEP, mezz, "spandrel")
upper = [*foot[:11], left, right, *foot[12:]]
m.prism("glass:shade", upper, mezz, BASE, "spandrel")
a, b, c, d = joints[1][0]
head_l, head_r = xyz(left, 12.4), xyz(right, 12.4)
quad("spandrel", head_l, head_r, c, b)
m.add("spandrel", [[head_l, b, a], [head_r, d, c], [head_l, a, xyz(left, BASE)], [head_r, xyz(right, BASE), d]])
for u, v in ((head_l, a), (a, b), (b, c), (c, d), (d, head_r)):
    m.beam("rail", u, v, .16, .23, [0, 1, 0])
inset = Front(m, left, right, centre)
for x in np.linspace(0, inset.width, 9):
    inset.box("aluminium", x - .04, x + .04, mezz, 12.4, -.02, .1)
for h in (SQUARE + .3, 10.4, 12.26):
    inset.box("rail", 0, inset.width, h, h + .14, -.03, .13)

for i, (a, b) in enumerate(zip(foot, foot[1:] + foot[:1])):
    w = Front(m, a, b, centre)
    x0, x1 = (7 if i == 11 else 0), (w.width - 9 if i == 10 else w.width)
    n = max(1, round(w.width / 1.55))
    for x in np.linspace(0, w.width, n, endpoint=False):
        top = BASE if x0 <= x < x1 else mezz
        w.relief("aluminium", s.box(x, DEEP, x + .082, top), 0, .105, "none")
    for h in (3.5, 5.9, 9.4, 12.8):
        lo, hi = (0, w.width) if h < mezz else (x0, x1)
        w.box("aluminium", lo, hi, h, h + .13, 0, .12, (3, 4, 5))
    head, sill = (mezz, SQUARE) if i in (10, 11) else (6.7, 0)
    w.relief("spandrel", s.box(0, head - .5, w.width, head), 0, .1, "none")
    if i in (10, 11, 13, 14, 15, 16):
        x = w.width * .5
        w.box("rail", x - 2.7, x + 2.7, sill + 3.16, sill + 3.52, 0, .14)
        for c in (x - 1.28, x + 1.28):
            w.relief("glass", s.box(c - 1.24, sill - .4, c + 1.24, sill + 3.16), .05, .115, "none")
            for t in (-1.24, 0, 1.24):
                w.box("steel", c + t - .034, c + t + .034, sill - .4, sill + 3.16, .08, .145, (0, 1, 4))
            for t in (-.15, .15):
                w.box("steel", c + t - .025, c + t + .025, sill + .84, sill + 1.68, .117, .142)


# The entrance on the station forecourt has a high glazed roof on raking
# steel props. A second row of beams ties them to the lobby at mezzanine level.
# The corresponding BNG lines are stored in models.geojson.
barriers = []


def barrier(w, x0, x1, d0, d1, low, high):
    line = []
    for x, d in [(x0, d0), (x0, d1), (x1, d1), (x1, d0), (x0, d0)]:
        p = w.at(x, 0, d)
        line.append([round(532900 + p[0], 2), round(180130 - p[2], 2)])
    barriers.append(dict(line=line, base=low, height=high))


def canopy(i, width, depth, h, bays):
    w = Front(m, foot[i], foot[i + 1], centre)
    a, b = (w.width - width) / 2, (w.width + width) / 2
    # Above the lobby the wall leans away, so the raised canopies start behind its foot.
    root = -.8 if h > BASE else 0
    w.box("glass", a, b, h, h + .1, root, depth)
    for d in (.16, depth * .52, depth - .18):
        w.box("aluminium", a, b, h - .17, h + .13, d - .07, d + .07)
    for x in np.linspace(a, b, bays * 3 + 1):
        w.box("steel", x - .045, x + .045, h - .14, h + .15, root, depth)
    if i == 11:
        # Fritted strips and glazing beads on the underside of the canopy.
        for d in np.arange(.2, depth, .19):
            w.box("aluminium", a, b, h - .035, h, d, d + .07, (1, 3, 5))
        z = SQUARE
        w.box("aluminium", a, b, z + 6.71, z + 6.98, -.3, 1.7)
        w.box("glass", a, b, z + 6.98, z + 8.21, 1.49, 1.61)
        w.box("steel", a, b, z + 8.21, z + 8.28, 1.46, 1.64)
        for x in np.linspace(a, b, 16):
            w.box("steel", x - .046, x + .046, z + 6.96, z + 8.23, 1.59, 1.68, (0, 1, 4))
        for x in np.linspace(a + 1.5, b - 1.5, 7):
            w.lathe("steel", x, 1.1, [(.012, z + 6.08), (.125, z + 6.08), (.05, z + 6.28), (.018, z + 6.74)], 6)
    for x in np.linspace(a + .55, b - .55, bays + 1):
        # Take the north canopy beams and ties back to the diagonal lobby wall.
        back = root
        if i == 10:
            back = min(root, np.dot(inset.a - w.a - x * w.along, inset.out) / np.dot(w.out, inset.out))
        w.box("steel", x - .13, x + .13, h - .48, h - .16, back, depth - .2)
        w.box("aluminium", x - .21, x + .21, h - .51, h - .44, root, depth - .2)
        if i != 11:
            m.beam("steel", w.at(x, h + 1.75, back), w.at(x, h + .13, depth - .68), .065, .065, w.at(1, 0, 0) - w.at(0, 0, 0))
            continue
        d = depth - 1.4
        rake = 1.85 if x < w.width / 2 else .25
        # The last columns stand past the end of the square, on the street below it.
        floor = SQUARE if x < REACH else 0
        w.box("aluminium", x - .39, x + .39, floor + DEEP, floor + .36, d - .4, d + .4, (0,))
        for x0, x1, z0, z1 in [(-.27, .27, -.27, .27), (-.34, .34, .27, .35), (-.34, .34, -.35, -.27)]:
            m.hexa("steel", [w.at(x + t, y, d + z - r) for y, r in [(floor + .36, 0), (h - .46, rake)]
                             for t, z in [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]], (0, 1))
        lean = lambda y: rake * (y - floor) / (h - floor)
        w.box("steel", x - .16, x + .16, z + 6.96, z + 7.5, 1.42, d - lean(z + 7.2))
        w.box("steel", x - .37, x + .37, h - .82, h - .49, d - rake - .44, d - rake + .44)
        steps = [floor, floor + 2, floor + 6, h - .46]
        for low, high in zip(steps, steps[1:]):
            r = .39 if low == floor else .34
            barrier(w, x - r, x + r, d - r - lean(high), d + r - lean(low), low, high)
    if h < 6:
        barrier(w, a, b, 0, depth, h - .51, 6)


canopy(11, 25, 5.9, CANOPY, 4)
canopy(10, 16, 3.6, SQUARE + 10, 4)
canopy(13, 13, 2.6, 5.25, 3)
canopy(14, 10, 2.25, 5.25, 2)
canopy(15, 12, 2.35, 5.25, 3)
m.save(Path(__file__).with_suffix(".glb"))
