"""The Institute of Education on Bedford Way, by Denys Lasdun and Partners, 1970 to 1976: a long dark range of glass and bronze panels with
three concrete stair towers, a low library and a wing that steps down to the garden beside an open stair.

u goes along Bedford Way from north-west to south-east, v points at the street, so the back has negative v, and z is above sea level, all in
metres. OSM gives the plan with all the steps, the survey the height of every roof. The photos give the bays, the towers and the stair."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 25.01, 19.3
BRONZE, GLASS, DARK, CONCRETE, PALE, ROOF = "bronze", "glass", "dark", "concrete", "concrete:pale", "roof"
LOOKS = {BRONZE: (0x54565A, .2, .6), GLASS: (0x3B464C, .1, .2), DARK: (0x26272A, .1, .6), CONCRETE: (0xA79E8B, 0, .95), PALE: (0x9E9C95, 0, .95),
         ROOF: (0x5E6062, 0, .9)}
STOREY, PANEL = 3.25, 1.15
TOP = [47.5 - k * STOREY for k in range(8)]  # the tops of the bands of panels: 47.5, 44.25, 41, 37.75, 34.5, 31.25, 28, 24.75
END, BACK, SET = 146.3, -18.1, -2.5          # the range: its south end, where the Institute of Advanced Legal Studies goes on, its back wall,
                                             # and the wall of the highest storey on the street
UNDER = TOP[4] - PANEL                       # the underside of the storeys that stand out over the street
TOWERS, WIDE = (21.0, 69.1, 116.7), 11.5
BLOCKS = ((21.2, 32.3), (69.1, 79.8), (117.0, 127.6))


class Institute(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529920.84, 182204.54), (530005.75, 182085.38), LEVEL)
        self.near = near

    def along_edges(self, path, closed):
        path = np.asarray(path, float)
        ends = zip(path, np.roll(path, -1, 0)) if closed else zip(path, path[1:])
        for a, b in ends:
            way = b - a
            yield self.front(a, b, (a + b) / 2 + np.array([-way[1], way[0]]))

    def storey(self, path, top, closed=False, low=None, panel=True, window=True):
        """One storey along a line in plan: a band of glass, and a band of bronze panels above it."""
        low = top - STOREY if low is None else low
        head = top - PANEL
        if not self.near:
            if window:
                self.sweep(GLASS, path, [(0, low), (0, head)], closed)
            if panel:
                self.sweep(BRONZE, path, [(0, head), (0, top)], closed)
            return
        if window:
            self.sweep(GLASS, path, [(-.28, low), (-.28, head)], closed)
            self.sweep(DARK, path, [(-.26, head - .62), (-.22, head - .62), (-.22, head - .52), (-.26, head - .52)], closed)
        if panel:
            self.sweep(BRONZE, path, [(-.3, head), (0, head), (.04, head + .12), (.04, top - .08), (-.35, top)], closed)
        for w in self.along_edges(path, closed):
            long = w.length
            n = max(1, round(long / 1.22))
            for k in range(1, n) if long > 1.5 else ():
                c = k * long / n
                if window:
                    w.box(DARK, c - .05, c + .05, low, head, -.28, -.1, (0, 1, 4))
                if panel:
                    w.relief(DARK, s.box(c - .05, head + .12, c + .05, top - .08), .055, .055, "none")

    def rail(self, path, z):
        """A thin railing along the edge of a terrace."""
        if self.near:
            path = np.asarray(path, float)
            self.sweep(DARK, path, [(-.4, z + .9), (-.3, z + .9), (-.3, z + 1.0), (-.4, z + 1.0), (-.4, z + .9)])
            for w in self.along_edges(path, False):
                n = max(1, round(w.length / 2.5))
                for k in range(n + 1):
                    c = min(max(k * w.length / n, .4), w.length - .4)
                    w.box(DARK, c - .05, c + .05, z - .05, z + .9, -.4, -.3, (0, 1))


def cut(a, corner, b, d=.9):
    """A corner with its point cut off, as two places."""
    a, c, b = (np.array(p, float) for p in (a, corner, b))
    return [tuple(c + d * (p - c) / np.linalg.norm(p - c)) for p in (a, b)]


def range_(m):
    """The long range on Bedford Way."""
    # The highest storey stands back from the street.
    ring = [(0, BACK), (END, BACK), (END, SET), (0, SET)]
    m.storey(ring, TOP[0], True)
    m.flat(ROOF, s.Polygon(ring), TOP[0] - .05)
    front = [(0, BACK), (END, BACK), (END, 0), (0, 0)]
    for top in TOP[1:4]:
        m.storey(front, top, True)
    m.flat(ROOF, s.box(0, SET, END, 0), TOP[1] - .05)
    # Below them the back goes on, and the panels run round the street side.
    m.storey([(0, BACK), (END, BACK)], TOP[4])
    m.sweep(CONCRETE, [(TOWERS[0], BACK), (128.1, BACK)], [(0, FOOT), (0, TOP[5])])
    for a, b in ((0, TOWERS[0]), (128.1, END)):
        for top in TOP[5:7]:
            m.storey([(a, BACK), (b, BACK)], top)
        m.sweep(CONCRETE, [(a, BACK), (b, BACK)], [(0, FOOT), (0, TOP[7])])
    m.storey([(END, 0), (0, 0)], TOP[4], window=False)
    m.flat(CONCRETE, s.box(0, -2.9, END, 0), UNDER, False)
    m.sweep(GLASS if m.near else DARK, [(END, -2.9), (0, -2.9)], [(0, FOOT), (0, UNDER)])
    m.sides(CONCRETE, s.box(-.02, -2.9, .5, -.1), FOOT, UNDER)
    m.sweep(CONCRETE, [(0, -2.9), (0, BACK)], [(0, FOOT), (0, UNDER)])
    # Both ends are plain walls, because the range goes on in the buildings next door.
    m.sweep(CONCRETE, [(END, BACK), (END, 0)], [(0, FOOT), (0, TOP[4])])
    m.sides(CONCRETE, s.box(END - .5, -2.9, END, -.1), FOOT, UNDER)
    # The colonnade between the blocks: fins with a low parapet, which leaves out the doors.
    for a, b in ((0, 21.2), (32.3, 69.1), (79.8, 117.0), (127.6, END)):
        n = max(1, round((b - a) / 5.2))
        at = [a + .5 + k * (b - a - 1) / n for k in range(n + 1)]
        for c in at:
            m.box(CONCRETE, c - .45, -2.95, c + .45, -.12, FOOT, UNDER, (0, 1))
        for p, q in zip(at, at[1:]):
            door = any(p < u < q for u in (98.3, 107.5))
            if door:
                if m.near:
                    w = m.front((p, -2.9), (q, -2.9), (p, -9))
                    mid = w.length / 2
                    for x in (mid - 1.8, mid - .9, mid, mid + .9, mid + 1.8):
                        w.box(DARK, x - .05, x + .05, FOOT, 28.6, 0, .08, (0, 1))
                    w.box(DARK, .45, w.length - .45, 28.6, 28.9, 0, .1, (1,))
                continue
            m.box(PALE, p + .45, -.75, q - .45, -.3, FOOT, 28.3)
            if m.near:
                m.box(DARK, p + .5, -.32, q - .5, -.28, FOOT, 26.9, (0, 1))
                m.flat(ROOF, s.box(p + .45, -2.9, q - .45, -.75), 28.0)
                w = m.front((p, -2.9), (q, -2.9), (p, -9))
                for x in np.arange(1.7, w.length - .6, 1.25):
                    w.box(DARK, x - .05, x + .05, 28, UNDER, 0, .1, (0, 1))
                w.box(DARK, .45, w.length - .45, 30.5, 30.9, 0, .1, (1,))
            else:
                m.flat(ROOF, s.box(p + .45, -2.9, q - .45, -.75), 28.0)
    for a, b in BLOCKS:                      # the closed blocks that stand out to the pavement
        m.box(CONCRETE, a, -.1, b, 3.6, FOOT, 34.4)
        if m.near:                           # joints of the boards
            for z in (27.6, 30.9):
                m.sweep(DARK, [(b + .012, 0), (b + .012, 3.612), (a - .012, 3.612), (a - .012, 0)], [(0, z), (0, z + .06)])


def towers(m):
    """The three towers for stairs and lifts."""
    high, low = 60.3, 59.1
    for u in TOWERS:
        a, b, back, mid = u, u + WIDE, -20.85, -11.3
        if m.near:                           # a slot in the back, dark above and closed with a panel below
            m.box(CONCRETE, a, back, a + 4.9, mid, FOOT, high)
            m.box(CONCRETE, a + 6.1, back, b, mid, FOOT, high)
            m.box(CONCRETE, a + 4.9, back + 1.2, a + 6.1, mid, FOOT, high - .4)
            m.box(ROOF, a + 4.9, back + .35, a + 6.1, back + 1.2, FOOT, 46.4)
            w = m.front((a + 4.9, back + 1.2), (a + 6.1, back + 1.2), (a + 5, 0))
            w.relief(DARK, s.box(0, 46.4, 1.2, high - .5), .02, .02, "none")
            for z in np.arange(46.9, high - .6, .7):
                w.box(BRONZE, 0, 1.2, z, z + .12, .02, .16, (2, 4))
        else:
            m.box(CONCRETE, a, back, b, mid, FOOT, high)
            w = m.front((a, back), (b, back), (a + 5, 0))
            w.relief(DARK, s.box(4.9, 46.4, 6.1, high - .5), .04, .04, "none")
        # Towards the street a wide box and a narrow one hang over the roof, with a lower part between them.
        m.box(CONCRETE, a + 7.7, mid, b, -4.6, 50.6, high, ())
        m.box(CONCRETE, a, mid, a + 2.9, -4.6, 48.6, high, ())
        m.box(CONCRETE, a + 2.9, mid, a + 7.7, -8.6, 47.4, low)
        w = m.front((a + 2.9, -4.6), (a + 2.9, -8.6), (a, -6))
        w.relief(DARK, s.box(1.6, 48.8, 4.0, high - .4), .03, .03, "none")
        if m.near:
            m.box(DARK, a + 8.4, mid, b - .7, -7.2, 47.4, 50.6, (0, 1))
            m.box(DARK, a + .5, mid, a + 2.9, -7.2, 47.4, 48.6, (0, 1))
    # Low plant rooms on the roof at both ends.
    m.box(ROOF, 131.5, -10.4, 145.0, -6.6, 47.4, 50.2)
    if m.near:
        m.box(ROOF, 131.8, -16.8, 145.2, -10.4, 47.4, 48.2)
        m.box(ROOF, 1.5, -15.5, 18.5, -9.0, 47.4, 48.2)


def library(m):
    """The library behind the range: two storeys of glass on a base of concrete."""
    base = [(21.5, -42.2), (80.35, -42.2), (80.35, -26.9), (77.7, -26.9), (77.7, -20.8), (21.5, -20.8)]
    m.sides(PALE, s.Polygon(base), FOOT, 28.6)
    m.flat(ROOF, s.Polygon(base), 28.06)
    if m.near:
        m.sweep(PALE, base, [(0, 28.55), (0, 28.6), (-.25, 28.6), (-.25, 28.06)], True)
    low = [(23.1, -21), (23.1, -39.3), (78.5, -39.3), (78.5, -27)]
    high = [(23.1, -21), (23.1, -36.6), (78.4, -36.6), (78.4, -30.8), (77.7, -30.8), (77.7, -20.9)]
    path = [low[0], *cut(low[0], low[1], low[2], .7), *cut(low[1], low[2], low[3], .7), low[3]]
    m.storey(path, 31.15, low=28.0)
    m.flat(ROOF, s.Polygon(path), 31.1)
    path = [high[0], *cut(high[0], high[1], high[2], .7), *cut(high[1], high[2], high[3], .7), *high[3:]]
    m.storey(path, 34.4, low=31.1)
    roof = s.Polygon(path).difference(s.box(30.8, -23.9, 70.4, -20))
    m.flat(ROOF, roof, 34.35)
    m.sweep(CONCRETE, [(30.8, -20.9), (30.8, -23.9), (70.4, -23.9), (70.4, -20.9)][::-1], [(0, FOOT), (0, 34.35)])
    m.box(ROOF, 61.5, -23.9, 70.4, BACK, FOOT, 31.0, (0,))
    # A pillar of pale concrete in the end wall, and three roof lights.
    m.box(PALE, 78.2, -34.8, 78.75, -33.3, 28, 34.42)
    for u in (36.5, 45.5, 54.5):
        half = 1.9
        c = [(u - half, -32.6), (u + half, -32.6), (u + half, -28.8), (u - half, -28.8)]
        for k in range(4):
            a, b = c[k], c[(k + 1) % 4]
            way = np.array([(a[0] + b[0]) / 2 - u, (a[1] + b[1]) / 2 + 30.7])
            m.face(GLASS, [(*a, 34.35), (*b, 34.35), (u, -30.7, 35.7)], (*way, 1.5))


def foyer(m):
    """The entrance from the square behind: a glass front below a deep band of concrete, with an outside stair."""
    a, b, v = 80.4, 115.6, -26.9
    f = m.front((a, v), (b, v), (100, 0))
    long = b - a
    if m.near:
        f.box(CONCRETE, 0, long, 29.6, 32.4, -.4, 0)
        d = m.front((a, v + .9), (b, v + .9), (100, 0))
        d.relief(GLASS, s.box(0, FOOT, long, 29.65), 0, 0, "none")
        for k in range(1, 14):
            c = k * long / 14
            d.box(DARK, c - .05, c + .05, FOOT, 29.6, 0, .1, (0, 1))
        d.box(DARK, 0, long, 28.75, 28.9, 0, .1)
        m.flat(CONCRETE, s.box(a, v, b, v + .9), 29.6, False)
        for c in (6.4, 11.2):                # two pairs of doors
            d.box(BRONZE, c - 1.2, c + 1.2, 28.6, 28.8, 0, .25)
    else:
        f.relief(GLASS, s.box(0, FOOT, long, 29.6), 0, 0, "none")
        f.box(CONCRETE, 0, long, 29.6, 32.4, -.4, 0, (0,))
    m.flat(ROOF, s.box(77.7, v, 116.7, BACK), 31.1)
    m.sweep(CONCRETE, [(80.4, v + .4), (80.4, v)], [(0, 28), (0, 32.4)])
    m.face(CONCRETE, [(77.7, v, 28), (80.4, v, 28), (80.4, v, 31.1), (77.7, v, 31.1)], (0, -1, 0))
    # The outside stair: a landing with closed parapets, and a flight down to the door.
    w = m.front((78.6, -30.4), (85.4, -30.4), (80, 0))
    side = s.Polygon([(0, 28.6), (0, 30.7), (2.9, 30.7), (6.8, 28.0), (6.8, FOOT), (.4, FOOT), (.4, 28.6)])
    w.relief(PALE, side, -2.9, 0)
    other = m.front((85.4, -27.5), (78.6, -27.5), (80, -30))
    other.relief(PALE, s.transform(side, lambda p: np.stack([6.8 - p[:, 0], p[:, 1]], -1)), 0, 0, "none")


# The wing. For each storey: how far it goes to the garden on both sides of the stair, and its side to the south-east.
RIGHT = ((-35.4, 129.4), (-49.8, 129.4), (-53.1, 129.4), (-57.0, 129.4), (-61.4, 132.8), (-66.8, 139.1))
LEFT = (-30.4, -45.1, -48.7, -51.2, -54.3, -57.5)
SPINE = (119.9, 122.3)


def wing(m):
    """The wing that steps down to the garden."""
    for k, ((low, side), other) in enumerate(zip(RIGHT, LEFT)):
        top = TOP[k]
        path = [(SPINE[1], low), *cut((SPINE[1], low), (side, low), (side, -20))]
        path += [(side, -20.0), (128.1, -20.0)] if side < 130 else [(side, -41.7), (129.4, -41.7), (129.4, -20.0), (128.1, -20.0)]
        m.storey(path, top)
        m.flat(ROOF, s.Polygon([*path, (SPINE[1], -20.0)]), top - .05)
        if k and side < 133:
            m.rail(path, top)
        path = [(115.6, -20.8), (115.6, other), (SPINE[0], other)]
        m.storey(path, top)
        m.flat(ROOF, s.box(115.6, other, SPINE[0], -20.8), top - .05)
    m.flat(ROOF, s.box(SPINE[0], -31.8, SPINE[1], -20.8), TOP[0] - .05)
    # The lowest storey, under a terrace with a parapet of pale concrete, and the slanting concrete round it.
    ring = [(SPINE[1], -71.3), (144.65, -71.3), (144.65, -42.2), (142.35, -42.2), (142.35, -24.0), (129.4, -24.0)]
    m.sweep(DARK, ring, [(-.9, FOOT), (-.9, 27.0)])
    m.sweep(CONCRETE, [(129.4, -25.2), (129.4, -20.0), (128.1, -20.0)], [(0, FOOT), (0, 28.05)])
    m.sweep(PALE, ring, [(-.9, 26.9), (0, 26.9), (0, 28.85), (-.25, 28.85), (-.25, 28.06)] if m.near else [(-.9, 26.9), (0, 26.9), (0, 28.85), (-.25, 28.06)])
    m.flat(ROOF, s.Polygon([*ring, (129.4, -41.7), (SPINE[1], -41.7)]), 28.06)
    m.rail([(SPINE[1], -71.3), (144.65, -71.3), (144.65, -42.2)], 28.6)
    m.sides(CONCRETE, s.box(115.6, -61.0, SPINE[0], -26.9), FOOT, 28.06)
    m.flat(ROOF, s.box(115.6, -61.0, SPINE[0], -50), 28.06)
    out, high = [(120.1, -75.0), (148.75, -75.0), (148.25, -35.0)], 26.75
    inner = [(120.1, -71.6), (144.95, -71.6), (144.95, -35.0)]
    for (a, b), (c, d), way in (((out[0], out[1]), (inner[0], inner[1]), (0, -1)), ((out[1], out[2]), (inner[1], inner[2]), (1, 0))):
        z = (25.55, 25.0) if way[0] == 0 else (25.0, 24.2)
        m.face(PALE, [(*a, z[0]), (*b, z[1]), (*d, high), (*c, high)], (*way, 3))
        m.face(PALE, [(*a, FOOT), (*b, FOOT), (*b, z[1]), (*a, z[0])], (*way, 0))
    m.flat(PALE, s.Polygon([inner[0], inner[1], inner[2], (141.4, -35), (141.4, -43.2), (143.7, -43.2), (143.7, -70.4), (SPINE[1], -70.4)]), high)
    m.face(PALE, [(141.4, -35, FOOT), (143.7, -35, FOOT), (143.7, -35, high), (141.4, -35, high)], (0, 1, 0))
    w = m.front((148.35, -35.0), (143.7, -35.0), (146, -40))   # an upstand closes the end of the slope
    end = s.Polygon([(0, FOOT), (0, 25.1), (3.4, 27.6), (4.65, 27.6), (4.65, FOOT)])
    w.relief(PALE, end, -.35, 0)
    back = m.front((143.7, -35.35), (148.35, -35.35), (146, -30))
    back.relief(PALE, s.transform(end, lambda p: np.stack([4.65 - p[:, 0], p[:, 1]], -1)), 0, 0, "none")
    # The open stair that climbs from terrace to terrace: a landing for each storey, and the flight behind it.
    a, b = SPINE
    ends, tops = (-69.8, -65.7, -61.5, -57.3, -53.1, -43.5), [31.4 + k * STOREY for k in range(6)]
    m.box(PALE, a, -71.7, b, -67.6, FOOT, 28.1)
    m.box(PALE, a, -75.0, a + .35, -71.5, FOOT, 27.7)
    for k, (v, z) in enumerate(zip(ends, tops)):
        w = m.front((a - .1, v), (a - .1, v + 6.2), (b, v))
        side = s.Polygon([(0, z - 1.35), (0, z), (1.9, z), (5.6, z - 2.7), (5.6, z - 3.95), (2.2, z - 1.35)])
        w.relief(PALE, side, -(b - a) - .2, 0)
        back = m.front((b + .1, v + 6.2), (b + .1, v), (a, v))
        back.relief(PALE, s.transform(side, lambda p: np.stack([6.2 - p[:, 0], p[:, 1]], -1)), 0, 0, "none")
        last = ends[k + 1] if k < 5 else -31.8
        up = tops[k + 1] - 1.36 if k < 5 else 47.2
        core = s.Polygon([(0, FOOT), (0, z - .6), (last - v - 1.6 if k < 5 else 4.5, up), (last - v + .1, up), (last - v + .1, FOOT)])
        for w, d, turn in ((m.front((a + .15, v + 2.0), (a + .15, last + 2.1), (b, v)), 0, False), (m.front((b - .15, last + 2.1), (b - .15, v + 2.0), (a, v)), 0, True)):
            w.relief(CONCRETE, s.transform(core, lambda p: np.stack([w.length - p[:, 0], p[:, 1]], -1)) if turn else core, -(b - a) + .3 if not turn else 0, 0, "none" if turn else "all")


HERE, POINT = Path(__file__).parent, (529955, 182130)
for near, end in ((True, ""), (False, "-far")):
    m = Institute(near)
    range_(m)
    towers(m)
    library(m)
    foyer(m)
    wing(m)
    m.finish(HERE / f"institute-of-education{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
