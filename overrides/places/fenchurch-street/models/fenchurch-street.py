"""Fenchurch Street station: the grey brick front of 1854 with its curved gable, clock and zigzag canopy, the stepped offices
of 1987 behind it, and the platforms on a brick viaduct with two streets below.

c goes from the south corner of the front to the north, so from right to left for someone who looks at it. l goes from the
front to the east along the tracks, z is the height above the sea, all in metres. The survey gives the offices and the
roofs. It lies 3 to 4 m further north than the OSM outline, and the outline wins. Photo 00 gives the front, photos 01, 03
and 06 the offices behind the gable, photos 07 to 10 the bridge over Cooper's Row, photo 12 the platforms."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 14.13                                # y = 0 of the model
BRICK, WHITE, GRANITE, GLASS, ROOF, BLUE, DARK, PAVING = "brick", "white", "granite", "glass", "roof", "blue", "dark", "paving"
MATERIALS = {BRICK: (0x91897C, 0, .9), WHITE: (0xE2DED2, 0, .7), GRANITE: (0x776C65, .1, .6), GLASS: (0x86A3A8, .1, .12),
             ROOF: (0x8B8F92, .1, .6), BLUE: (0x23559E, 0, .5), DARK: (0x44474A, 0, .85), PAVING: (0xA9A49B, 0, .8)}

START = np.array([-121.91, 16.91])          # c = 0, l = 0, the south corner of the front in OSM
ALONG = np.array([127.93, -33.03]) / np.hypot(127.93, 33.03)
NORTHWARD = np.array([-ALONG[1], ALONG[0]])
BASE = 9.5                                  # 2.5 m below the lowest ground

FRONT, WIDE = .5, 31                        # the front wall, and the width of the station
STREET, PLATFORM, BED = 16.5, 21.6, 20.6    # the ticket hall, and the tracks one storey higher. The survey shows both
MIDDLE, PITCH = 15.5, 2.62                  # the middle of the front, and the distance between its eleven windows
OFFICE, TALL, TAIL = 13.5, 55, 79           # where the stepped offices, the high block and the low roof start
END = 254.5
# Half of the section of the offices, as (distance from the ridge, z), and the skin of each piece.
STEPS = [(14.9, 22.6), (14.9, 34.3), (13.1, 37.6), (10.9, 39), (9.6, 42), (6.7, 43.3), (5.4, 46.4), (2.5, 47), (1.7, 48.4), (0, 49.3)]
SKINS = [GRANITE, GLASS, ROOF, GLASS, ROOF, GLASS, ROOF, GRANITE, ROOF]
RIDGE = 16
# Two streets run under the tracks. Each has its edges at c = 0 and at c = 31, taken from the streets of the map.
STREETS = [((83.3, 95), (109.8, 121.5)), ((146, 157), (127.6, 138.6))]
SPRING, CROWN = 17.3, 19.1                  # photo 07


def at(c, l, z):
    e, n = START + c * NORTHWARD + l * ALONG
    return np.array([e, z - LEVEL, -n])


def en(c, l):
    return tuple(START + c * NORTHWARD + l * ALONG)


def way(c, l, z=0):
    return at(c, l, z) - at(0, 0, 0)


UP, DOWN, LEFT, RIGHT, IN, OUT = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def tri(m, name, a, b, c, look):
    f = np.array([a, b, c])
    m.add(name, f if np.dot(np.cross(b - a, c - a), look) > 0 else f[::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def both(m, name, left, right, look):
    strip(m, name, left, right, look)
    strip(m, name, left, right, -look)


def flat(m, name, c0, c1, l0, l1, z, look=UP):
    quad(m, name, at(c0, l0, z), at(c1, l0, z), at(c1, l1, z), at(c0, l1, z), look)


def box(m, name, c0, c1, l0, l1, z0, z1, skip=()):
    m.hexa(name, [at(c, l, z) for z in (z0, z1) for c, l in ((c0, l0), (c1, l0), (c1, l1), (c0, l1))], skip)


def upright(m, name, c, l0, l1, z0, z1, look):
    """A wall that runs back from the front."""
    quad(m, name, at(c, l0, z0), at(c, l1, z0), at(c, l1, z1), at(c, l0, z1), look)


def facing(m, name, c0, c1, l, z0, z1, look):
    """A wall that runs along the front."""
    quad(m, name, at(c0, l, z0), at(c1, l, z0), at(c1, l, z1), at(c0, l, z1), look)


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, UP if abs(along[1]) < .9 else LEFT)
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def block(m, name, ring, z0, z1, top=None):
    m.prism(name, [en(*p) for p in ring], z0 - LEVEL, z1 - LEVEL, top)


class Face(Front):
    """A front between two points (c, l), measured from the first one, with heights above the sea."""
    def __init__(self, m, a, b, inside, origin=0):
        super().__init__(m, en(*a), en(*b), en(*inside))
        self.origin = origin

    def at(self, s_, h, d):
        return super().at(s_ - self.origin, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [self.origin, LEVEL], d)


def pane(f, shape, d=.05, frame=.12, wood=WHITE, cols=2, rows=2, deep=.12):
    """A window on a wall: glass in a raised frame, with bars."""
    x0, y0, x1, y1 = shape.bounds
    f.relief(GLASS, shape, d, d, "none")
    f.relief(wood, shape.buffer(frame, join_style="mitre").difference(shape), 0, deep)
    bars = [s.box(x0 + (x1 - x0) * k / cols - .05, y0, x0 + (x1 - x0) * k / cols + .05, y1) for k in range(1, cols)]
    bars += [s.box(x0, y0 + (y1 - y0) * k / rows - .05, x1, y0 + (y1 - y0) * k / rows + .05) for k in range(1, rows)]
    for b in bars:
        f.relief(wood, b.intersection(shape), d + .03, d + .03, "none")


def cover(m, name, ring, z, look=UP):
    """A flat shape over a ring of (c, l)."""
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        tri(m, name, *(at(*p, z) for p in list(t.exterior.coords)[:3]), look)


# The front

def bay(k):
    """The middle of a window, counted from the south."""
    return MIDDLE + (k - 5) * PITCH


OPEN = 4, 5, 6                              # the doors to the ticket hall. The others are closed
DOORS = 1, 2, 8, 10                         # blue doors. The remaining openings are shop windows


def low_arch(c, half, z0, z1, rise, n=6):
    """An opening with a flat arched head."""
    x = np.linspace(half, -half, n + 1)
    return s.Polygon([(c - half, z0), (c + half, z0), *zip(c + x, z1 - rise * (x / half) ** 2)])


def disc(z, r, n):
    return s.Point(MIDDLE, z).buffer(r, quad_segs=n)


def curve(top, rise, half, thick, n):
    """A band along an arc over the front: its highest point, its rise and half its width."""
    x = np.linspace(-half, half, n + 1)
    r = (half ** 2 + rise ** 2) / 2 / rise
    line = lambda r_: np.stack([MIDDLE + x / r * r_, top - r + r_ * np.sqrt(1 - (x / r) ** 2)], 1)
    return s.Polygon([*line(r), *line(r - thick)[::-1]])


def gable_edge(c):
    """The top of the brick behind the curved gable."""
    r = (16.2 ** 2 + 4.6 ** 2) / 9.2
    return 35.3 - r + np.sqrt(r * r - (c - MIDDLE) ** 2)


def front(m, detail):
    f = Face(m, (0, FRONT), (1, FRONT), (15, 10))
    n = 24 if detail else 10
    holes = s.union_all([low_arch(bay(k), 1, BASE, 20, .55, 6 if detail else 2) for k in OPEN])
    cs = np.linspace(0, WIDE, n + 1)
    f.relief(BRICK, s.Polygon([(0, BASE), (WIDE, BASE), *[(c, gable_edge(c)) for c in cs[::-1]]]).difference(holes), 0, 0, "none")
    for k in OPEN:
        ring = np.array(low_arch(bay(k), 1, BASE, 20, .55, 6 if detail else 2).exterior.coords)[1:-1]
        for a, b in zip(ring, ring[1:]):
            d = np.array([bay(k), 18]) - (a + b) / 2
            quad(m, BRICK, at(a[0], FRONT, a[1]), at(b[0], FRONT, b[1]), at(b[0], 1.6, b[1]), at(a[0], 1.6, a[1]), way(d[0], 0, d[1]))
    # The hall behind keeps the shape of the gable up to the offices.
    for a, b in zip(cs, cs[1:]):
        quad(m, ROOF, at(a, FRONT, gable_edge(a)), at(b, FRONT, gable_edge(b)), at(b, 9.8, gable_edge(b)), at(a, 9.8, gable_edge(a)), UP)
    for c, look in ((0, RIGHT), (WIDE, LEFT)):
        upright(m, BRICK, c, FRONT, 9.8, BASE, gable_edge(c), look)
        upright(m, BRICK, c, 9.8, OFFICE, BASE, 30, look)
    f.relief(WHITE, curve(35.6, 4.7, 16.2, .95, n), -.5, .7 if detail else .5)
    if detail:
        f.relief(WHITE, curve(35.3, 4.55, 15.9, .35, n), .7, 1)
        f.relief(WHITE, curve(33.9, 3.1, 14, .4, n).intersection(s.box(0, 30.7, WIDE, 40)), 0, .25)
        inner = curve(33.2, 2.45, 11.8, .28, n).union(s.box(MIDDLE - 11.8, 30.75, MIDDLE + 11.8, 31)).difference(disc(32, 1.2, 4))
        f.relief(WHITE, inner, 0, .22)
        f.cornice(WHITE, -.5, WIDE + .5, 30, 30.7, .85)
        f.box(WHITE, 0, WIDE, 28.55, 30, 0, .22, (0,))
    else:
        f.box(WHITE, 0, WIDE, 28.55, 30.7, 0, .5, (0,))
    clock(f, detail)
    if not detail:
        for k in range(11):
            f.relief(GLASS, s.box(bay(k) - .75, 23.6, bay(k) + .75, 27.6), .05, .05, "none")
            if k not in OPEN:
                f.relief(BLUE if k in DOORS else GLASS, s.box(bay(k) - .95, 16.6, bay(k) + .95, 19.8), .05, .05, "none")
        f.box(WHITE, 0, WIDE, 20.6, 21.1, 0, .2, (3, 5))
        return
    # The upper floor: tall round-headed windows between brick pilasters.
    for k in range(11):
        c = bay(k)
        w = f.opening(c, .78, 23.6, 27.65, True, 8)
        pane(f, w, .05, .12, cols=2, rows=1, deep=.12)
        f.relief(WHITE, s.box(c - .78, 26.75, c + .78, 26.95), .1, .1, "none")
        f.relief(WHITE, s.box(c - .78, 24.5, c + .78, 24.6), .1, .1, "none")
        hood = f.opening(c, 1.2, 26.7, 28.05, True, 8).difference(f.opening(c, .9, 26.7, 27.75, True, 8))
        f.relief(WHITE, hood, 0, .28)
        f.box(WHITE, c - .14, c + .14, 27.8, 28.35, 0, .4, (0,))
    for k in range(12):
        c = MIDDLE + (k - 5.5) * PITCH
        f.box(BRICK, c - .42, c + .42, 23.5, 28.1, 0, .3, (0, 1))
        f.box(WHITE, c - .55, c + .55, 28.1, 28.6, 0, .42)
        f.box(WHITE, c - .55, c + .55, 23.2, 23.6, 0, .4)
    f.box(WHITE, 0, WIDE, 23, 23.35, 0, .32)
    # Joints of the corner stones and of the piers below.
    for c in (.42, WIDE - .42):
        for h in np.arange(16.6, 28, .62):
            f.box(BRICK, c - .42, c + .42, h, h + .46, 0, .38, (0,))
    for k in range(12):
        c = MIDDLE + (k - 5.5) * PITCH
        for h in np.arange(17.2, 20.2, .5):
            f.box(BRICK, c - .32, c + .32, h, h + .36, 0, .16, (0, 3))
        f.box(BLUE, c - .4, c + .4, 16.2, 17, 0, .3, (0,))
    # The ground floor.
    f.box(WHITE, 0, WIDE, 20.6, 21.05, 0, .3)
    f.relief(DARK, s.box(.9, 21.25, WIDE - .9, 22.3), .04, .04, "none")
    for k in range(11):
        c = bay(k)
        shape = low_arch(c, 1, 16.5, 20, .55)
        f.relief(BRICK, shape.buffer(.45, join_style="mitre").difference(shape.buffer(.02)).intersection(s.box(0, 19.3, WIDE, 21)), 0, .1)
        if k in OPEN:
            f.relief(WHITE, shape.difference(shape.buffer(-.12)), -.3, -.15)
            f.relief(GLASS, shape.intersection(s.box(0, 19.2, WIDE, 21)), -.25, -.25, "none")
        elif k in DOORS:
            f.relief(GLASS, shape.intersection(s.box(0, 19, WIDE, 21)), .05, .05, "none")
            f.relief(BLUE, shape.intersection(s.box(0, 16, WIDE, 19)), .06, .06, "none")
            for q in (-.5, .5):
                f.relief(GLASS, s.box(c + q - .27, 17.7, c + q + .27, 18.7), .1, .1, "none")
            f.box(BLUE, c - .06, c + .06, 16.5, 19, .06, .14, (0,))
            f.box(WHITE, c - 1, c + 1, 19, 19.12, 0, .14)
        else:
            pane(f, shape.intersection(s.box(0, 17.1, WIDE, 21)), .05, .1, cols=3, rows=2, deep=.12)
            f.box(WHITE, c - 1.15, c + 1.15, 16.95, 17.1, 0, .25)


def clock(f, detail):
    z, n = 32, 5 if detail else 2
    f.relief(WHITE, disc(z, 1.25, n), 0, .35 if detail else .3)
    f.relief(DARK, disc(z, .9, n).difference(disc(z, .5, n)), .37, .37, "none")
    if detail:
        for k in range(12):
            t = np.pi * k / 6
            f.relief(WHITE, s.LineString([(MIDDLE + r * np.cos(t), z + r * np.sin(t)) for r in (.58, .82)]).buffer(.05, cap_style="flat"), .39, .39, "none")
        for t, r in ((-1.75, .45), (-1.3, .72)):
            f.relief(DARK, s.LineString([(MIDDLE, z), (MIDDLE + r * np.cos(t), z + r * np.sin(t))]).buffer(.05, cap_style="flat"), .41, .41, "none")


def canopy(m, detail):
    """Eleven small ridges side by side, with white boards that hang from their front. Photo 04 shows eleven."""
    l0, l1 = FRONT - 3.1, FRONT
    n, high, low = 11, 23.65, 22.65
    w = WIDE / n
    f = Face(m, (0, l0), (1, l0), (15, 10))
    for k in range(n):
        a, b, c = k * w, (k + .5) * w, (k + 1) * w
        for p, q, zp, zq in ((a, b, low, high), (b, c, high, low)):
            face = at(p, l0, zp), at(q, l0, zq), at(q, l1, zq), at(p, l1, zp)
            quad(m, DARK, *face, UP)
            quad(m, DARK, *(x - [0, .15, 0] for x in face), DOWN)
        top = [(c, low), (b, high), (a, low)]
        if detail:
            # The lower edge of the boards curves up under each ridge and ends in teeth.
            teeth = 14
            x = np.linspace(a, c, 2 * teeth + 1)
            edge = 21.75 + .85 * np.clip(1 - ((x - b) / (w / 2)) ** 2, 0, 1) ** .7
            edge[1::2] -= .14
            shape = s.Polygon([*zip(x, edge), *top])
            f.relief(WHITE, s.LineString([(a, low), (b, high), (c, low)]).buffer(.12, cap_style="flat", join_style="mitre"), 0, .14)
        else:
            shape = s.Polygon([(a, 21.75), (b, 22.5), (c, 21.75), *top])
        f.relief(WHITE, shape, 0, 0, "none")
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = f.map(np.array(t), -.1)
        m.add(WHITE, v if f.flip else v[:, ::-1])
    for c, look in ((0, RIGHT), (WIDE, LEFT)):
        upright(m, WHITE, c, l0, l1, 21.8, low, look)
        upright(m, WHITE, c - .05 * np.sign(c - 1), l0, l1, 21.8, low, -look)
    if detail:
        for k in range(n + 1):              # iron brackets
            c = np.clip(k * w, .15, WIDE - .15)
            for a, b in (((l1, 20.7), (l0 + .5, 22.5)), ((l1, 22.45), (l0 + .1, 22.45)), ((l1 - .9, 22.4), (l1 - .9, 21.3))):
                bar(m, DARK, at(c, *a), at(c, *b), .14)
            bar(m, DARK, at(c, l1 - .1, 20.4), at(c, l1 - .1, 22.4), .2)


# The offices

def section(cut=0):
    """The whole section of the offices from south to north, and the skin of each piece."""
    half = STEPS[cut:]
    points = [(RIDGE - x, z) for x, z in half] + [(RIDGE + x, z) for x, z in half[-2::-1]]
    return points, SKINS[cut:] + SKINS[cut:][::-1]


def offices(m, detail):
    points, skins = section()
    for ((a, za), (b, zb)), name in zip(zip(points, points[1:]), skins):
        look = way(-(zb - za), 0, b - a)
        quad(m, name, at(a, OFFICE, za), at(b, OFFICE, zb), at(b, TALL, zb), at(a, TALL, za), look)
        long = np.hypot(b - a, zb - za)
        if name == GLASS and detail:        # frames between the windows
            out = way(-(zb - za), 0, b - a) / long
            for l in np.arange(OFFICE, TALL + .1, 3.75):
                p, q = at(a, l, za) + .08 * out, at(b, l, zb) + .08 * out
                quad(m, GRANITE, p - .25 * IN, p + .25 * IN, q + .25 * IN, q - .25 * IN, out)
            p, q = (at((a + b) / 2, l, (za + zb) / 2) + .06 * out for l in (OFFICE, TALL))
            d = way(b - a, 0, zb - za) / long * .06
            quad(m, GRANITE, p - d, p + d, q + d, q - d, out)
    # Rows of windows in the upright sides.
    for c, look in ((RIDGE - 14.9, RIGHT), (RIDGE + 14.9, LEFT)):
        f = Face(m, (c, 0), (c, 1), (RIDGE, 5))
        for h in (24, 27.6, 31.2):
            f.relief(GLASS, s.box(OFFICE + .8, h, TALL - .8, h + 2), .06, .06, "none")
            if detail:
                for l in np.arange(OFFICE + 3.75, TALL - 1, 3.75):
                    f.relief(GRANITE, s.box(l - .3, h, l + .3, h + 2), .1, .1, "none")
    # The end behind the gable steps back twice and carries an open triangle.
    f = Face(m, (0, 9.8), (1, 9.8), (15, 20))
    tier = [(c, min(z, 39)) for c, z in points if 34 < z < 39.1]
    f.relief(GRANITE, s.Polygon([(1.1, 30), *tier, (30.9, 30)]), 0, 0, "none")
    f.relief(GLASS, s.box(4.8, 36, 27.2, 37.1), .06, .06, "none")
    low, high = [p for p in points if p[1] <= 39.1], [p for p in points if p[1] >= 39]
    for (a, za), (b, zb), name in zip(low, low[1:], [SKINS[k] for k in (0, 1, 2)] + [None] + [SKINS[k] for k in (2, 1, 0)]):
        if name:
            z0, z1 = max(za, 30), max(zb, 30)
            quad(m, name, at(a, 9.8, z0), at(b, 9.8, z1), at(b, OFFICE, z1), at(a, OFFICE, z0), way(-(zb - za), 0, b - a))
    left, right = high[0][0], high[-1][0]
    quad(m, GLASS, at(left, 9.8, 39), at(right, 9.8, 39), at(right - 4.2, OFFICE, 43.3), at(left + 4.2, OFFICE, 43.3), OUT + UP)
    for side, look in ((left, RIGHT), (right, LEFT)):
        d = 4.2 if side < RIDGE else -4.2
        tri(m, GRANITE, at(side, 9.8, 39), at(side, OFFICE, 39), at(side + d, OFFICE, 43.3), look + UP)
    g = Face(m, (0, OFFICE), (1, OFFICE), (15, 20))
    g.relief(GRANITE, s.Polygon([p for p in points if p[1] >= 39]), 0, 0, "none")
    apex = s.Polygon([(RIDGE - 8.2, 43.2), (RIDGE + 8.2, 43.2), (RIDGE, 50.2)])
    hole = s.Polygon([(RIDGE - 2, 47.1), (RIDGE + 2, 47.1), (RIDGE, 48.8)])
    g.relief(GRANITE, apex.difference(hole), -.4, .5, "all")
    if detail:
        g.box(GRANITE, RIDGE - .25, RIDGE + .25, 47, 49, -.2, .45, (0, 1))
        for c in np.arange(7, 26, 2.4):
            f.relief(GRANITE, s.box(c - .15, 36, c + .15, 37.1), .1, .1, "none")
        for x0, x1 in ((RIDGE - 4.2, RIDGE - .4), (RIDGE + .4, RIDGE + 4.2)):
            g.relief(GLASS, s.box(x0, 44.6, x1, 45.6), .55, .55, "none")
        for c in np.linspace(left + 1.6, right - 1.6, 8):
            t = lambda q: np.clip(c + (RIDGE - c) * q * .3, left, right)
            p, q = at(t(0), 9.8, 39) + .1 * UP, at(t(1), OFFICE, 43.3) + .1 * UP
            quad(m, GRANITE, p - .15 * LEFT, p + .15 * LEFT, q + .15 * LEFT, q - .15 * LEFT, OUT + UP)
    tall_block(m, detail)


def tall_block(m, detail):
    """The high block over the platform ends, and the lower house in Crutched Friars."""
    c0, c1, top = 1.1, 30.9, 46.8
    for l, look in ((TALL, OUT), (TAIL, IN)):
        facing(m, GRANITE, c0, c1, l, 26.4, top, look)
    for c, look in ((c0, RIGHT), (c1, LEFT)):
        upright(m, GRANITE, c, TALL, TAIL, 22.6, top, look)
    flat(m, DARK, c0, c1, OFFICE, TAIL, 26.4, DOWN)
    # Its roof rises in two steps.
    rings = [((c0, c1, TALL, TAIL), top), ((c0 + 4.6, c1 - 4.6, TALL + 8, TAIL - 3.6), 50.6), ((c0 + 8.4, c1 - 8.4, TALL + 10, TAIL - 8), 52.6)]
    for (a, za), (b, zb) in zip(rings, rings[1:]):
        p, q = ([at(c, l, z) for c, l in ((r[0], r[2]), (r[1], r[2]), (r[1], r[3]), (r[0], r[3]))] for r, z in ((a, za), (b, zb)))
        for k, look in enumerate((OUT, LEFT, IN, RIGHT)):
            quad(m, GRANITE if za == top else ROOF, p[k], p[k - 3], q[k - 3], q[k], look + UP)
    a = rings[-1][0]
    flat(m, ROOF, *a, 52.6)
    box(m, ROOF, 12.5, 19.5, 67, 70.5, 52.6, 54.3, (0,))
    house = [(-2.3, 53), (-5.6, 55), (-14.6, 60), (-3.6, 80.2), (-1, 80.2), (c0, TAIL), (c0, 53)]
    block(m, GRANITE, house, BASE, 31.8, ROOF)
    block(m, GRANITE, [(-5, 55), (c0 + .4, 55), (c0 + .4, 64), (-5, 64)], 31.8, 50, ROOF)
    # Windows: broad ones between slabs of granite, as photo 11 shows them.
    def rows(a, b, inside, heights, tall=2.3, step=3.3):
        f = Face(m, a, b, inside)
        long = np.hypot(b[0] - a[0], b[1] - a[1])
        f.origin = 0
        for h in heights:
            f.relief(GLASS, s.box(.7, h, long - .7, h + tall), .06, .06, "none")
            if detail:
                n = max(1, round(long / step))
                for k in range(1, n):
                    f.relief(GRANITE, s.box(long * k / n - .45, h, long * k / n + .45, h + tall), .1, .1, "none")
                f.box(GRANITE, 0, long, h - .5, h - .15, 0, .25, (3, 5))
    middle, floors = (16, 67), (28.8, 32.4, 36, 39.6, 43.2)
    rows((c0, TAIL), (c1, TAIL), middle, floors)
    rows((c1, TALL), (c1, TAIL), middle, floors)
    rows((c0, 64.5), (c0, TAIL), middle, floors[1:])
    rows(house[2], house[3], (-3, 66), (17.2, 21, 24.6, 28.2))
    rows((-5, 55), (-5, 64), (0, 60), (33, 36.6, 40.2, 43.8))


# The viaduct

def edge(street, side, c):
    """Where a side of a street under the tracks lies at c."""
    (a, b), (p, q) = STREETS[street]
    return np.interp(c, [0, WIDE], [(a, p), (b, q)][side])


def viaduct(m, detail):
    """Brick walls with two wide arches, 9.6 m high, with a street under each."""
    n = 10 if detail else 4
    for c, look, inner in ((0, RIGHT, (5, 100)), (WIDE, LEFT, (5, 100))):
        f = Face(m, (c, 0), (c, 1), inner)
        l0 = OFFICE if c else 9.8
        wall = s.box(l0, BASE, END - (12 if c else 0), 22.7)
        arches = []
        for k in (0, 1):
            a, b = edge(k, 0, c), edge(k, 1, c)
            x = np.linspace(1, -1, n + 1)
            arches.append(s.Polygon([(a, BASE), (b, BASE), *zip((a + b) / 2 + x * (b - a) / 2, CROWN - (CROWN - SPRING) * x ** 2)]))
        wall = wall.difference(s.union_all(arches))
        f.relief(BRICK, wall, 0, 0, "none")
        if detail:
            for shape in arches:
                f.relief(BRICK, shape.buffer(.75, join_style="mitre").difference(shape).intersection(s.box(0, SPRING, 300, 30)), 0, .12)
            f.box(BRICK, l0, END - (12 if c else 0), 20.2, 20.6, 0, .25, (3, 5))
            f.box(WHITE, l0, END - (12 if c else 0), 22.7, 22.85, -.45, .12, (3, 5))
            for l in np.arange(86, 240, 7.7):
                if all(shape.distance(s.Point(l, 15)) > 2 for shape in arches):
                    f.box(BRICK, l - .5, l + .5, BASE, 20.2, 0, .3, (0,))
        else:
            quad(m, WHITE, *(at(q, l, 22.7) for q, l in ((c, TAIL), (c, END - 12), (abs(c - .45), END - 12), (abs(c - .45), TAIL))), UP)
        # The inside of the parapet.
        upright(m, BRICK, abs(c - .45), OFFICE if c else 9.8, END - (12 if c else 0), BED, 22.7, -look)
    for k in (0, 1):                        # the vaults
        x = np.linspace(-1, 1, n + 1)
        rows = [[((1 - q) * edge(k, 0, c) + (1 + q) * edge(k, 1, c)) / 2 for q in x] for c in (0, WIDE)]
        z = CROWN - (CROWN - SPRING) * x ** 2
        for j in range(n):
            quad(m, BRICK, at(0, rows[0][j], z[j]), at(0, rows[0][j + 1], z[j + 1]), at(WIDE, rows[1][j + 1], z[j + 1]), at(WIDE, rows[1][j], z[j]), DOWN)
        for j, look in ((0, IN), (-1, OUT)):
            quad(m, BRICK, at(0, rows[0][j], BASE), at(WIDE, rows[1][j], BASE), at(WIDE, rows[1][j], SPRING), at(0, rows[0][j], SPRING), look)
    quad(m, BRICK, at(1.7, END, BASE), at(WIDE, 242.4, BASE), at(WIDE, 242.4, BED), at(1.7, END, BED), IN)


ISLANDS = [(5.4, 11.6), (19.6, 26.4)]       # photo 12 and the survey: two islands with a track on each side
TRACKS = [(1.6, 5.4, 1), (11.6, 19.6, 2), (26.4, 30.1, 1)]
BUFFER = 60


def far_end(c):
    """The end of the viaduct is not square to the tracks."""
    return np.interp(c, [1.7, WIDE], [END, 242.4])


def floors(m, detail):
    """The ticket hall in the street, the stairs, and the platforms one storey higher."""
    flat(m, PAVING, .4, WIDE - .4, FRONT, 14, STREET + .08)
    quad(m, PAVING, at(9, FRONT - 1.2, STREET - .05), at(22, FRONT - 1.2, STREET - .05), at(22, FRONT, STREET + .08), at(9, FRONT, STREET + .08), UP)
    c0, c1, foot, head = 9.5, 21.5, 12, 23
    z0 = STREET + .08
    if detail:
        n = 26
        for k in range(n):
            a, b = (foot + (head - foot) * q / n for q in (k, k + 1))
            za, zb = (z0 + (PLATFORM - z0) * q / n for q in (k, k + 1))
            flat(m, PAVING, c0, c1, a, b, zb)
            facing(m, ROOF, c0, c1, a, za, zb, OUT)
        for c in (13.5, 17.5):
            p, q = at(c, foot, z0), at(c, head, PLATFORM)
            for d in (0, .95):
                bar(m, ROOF, p + (.2 + d) * UP, q + (.2 + d) * UP, .1)
    else:
        quad(m, PAVING, at(c0, foot, z0), at(c1, foot, z0), at(c1, head, PLATFORM), at(c0, head, PLATFORM), UP)
    for c, look in ((c0, LEFT), (c1, RIGHT)):
        upright(m, WHITE, c, foot, head, STREET, 26.4, look)
    for a, b in ((.4, c0), (c1, WIDE - .4)):
        facing(m, WHITE, a, b, 12, STREET, 26.4, OUT)
    for c, look in ((.4, LEFT), (WIDE - .4, RIGHT)):
        upright(m, WHITE, c, FRONT, 12, STREET, 26.4, look)
        upright(m, WHITE, c, 23, 79, PLATFORM, 26.4, look)
    facing(m, WHITE, .4, c0, 23, PLATFORM, 26.4, IN)
    facing(m, WHITE, c1, WIDE - .4, 23, PLATFORM, 26.4, IN)
    flat(m, WHITE, .4, WIDE - .4, FRONT + .1, OFFICE, 26.4, DOWN)
    # The upper concourse and the platforms.
    flat(m, PAVING, .4, WIDE - .4, 23, BUFFER, PLATFORM)
    for a, b in [(.4, 1.6), *ISLANDS, (30.1, WIDE - .4)]:
        quad(m, PAVING, at(a, BUFFER, PLATFORM), at(b, BUFFER, PLATFORM), at(b, far_end(b) - .1, PLATFORM), at(a, far_end(a) - .1, PLATFORM), UP)
        quad(m, DARK, *(at(c, far_end(c) - .1, z) for c, z in ((a, BED), (b, BED), (b, PLATFORM), (a, PLATFORM))), IN)
    for a, b, count in TRACKS:
        quad(m, DARK, at(a, BUFFER, BED), at(b, BUFFER, BED), at(b, far_end(b), BED), at(a, far_end(a), BED), UP)
        facing(m, DARK, a, b, BUFFER, BED, PLATFORM, IN)
        for c, look, d in ((a, LEFT, -1), (b, RIGHT, 1)):
            upright(m, DARK, c, BUFFER, far_end(c), BED, PLATFORM, look)
            if detail and 2 < c < 30:
                flat(m, WHITE, *sorted((c, c + d * .35)), BUFFER, far_end(c) - .3, PLATFORM + .02)
                flat(m, WHITE, *sorted((c + d, c + d * 1.12)), BUFFER, far_end(c) - .3, PLATFORM + .02)
        if detail:
            for middle in ((a + b) / 2,) if count == 1 else (a + 1.9, b - 1.9):
                for d in (-.72, .72):
                    box(m, ROOF, middle + d - .06, middle + d + .06, BUFFER + 2, far_end(middle) - .2, BED, BED + .15, (0, 2))
                box(m, BLUE, middle - 1.2, middle + 1.2, BUFFER + .8, BUFFER + 1.5, BED + .6, BED + 1.1)
                for d in (-.75, .75):
                    box(m, DARK, middle + d - .15, middle + d + .15, BUFFER + .1, BUFFER + 1.4, BED, BED + .8, (0,))
    if detail:
        for a, b in ((2, 9), (22, 29)):     # the ticket gates
            for c in np.arange(a, b, 1.1):
                box(m, ROOF, c - .12, c + .12, 44, 45.8, PLATFORM, PLATFORM + 1.05, (0,))
        for c in np.arange(10, 21.5, 1.1):
            box(m, ROOF, c - .12, c + .12, 44, 45.8, PLATFORM, PLATFORM + 1.05, (0,))
        box(m, DARK, 8, 23, 46, 46.4, 24.2, 25.8)


def roofs(m, detail):
    """The low roof behind the offices, the canopies on the islands, and the deep grey edge beside 1 America Square."""
    box(m, ROOF, 0, WIDE, TAIL, 91, 26.4, 27.2)
    for a, b in ISLANDS:
        l1 = np.interp((a + b) / 2, [0, WIDE], [147, 130])
        if detail:
            box(m, ROOF, a, b, 91, l1, 25.6, 25.95)
            box(m, WHITE, a + .4, b - .4, 91, l1, 25.45, 25.6, (1,))
            for l in np.arange(93.5, l1 - 1, 5):
                bar(m, ROOF, at(a + .1, l, 26.02), at(b - .1, l, 26.02), .12)
        else:
            box(m, ROOF, a, b, 91, l1, 25.45, 25.95)
        for l in np.arange(66, 250, 9.2 if detail else 28):
            if l < far_end(b) - 4:
                box(m, BRICK if l < 91 else GRANITE, (a + b) / 2 - .45, (a + b) / 2 + .45, l, l + 1.2 if l < 91 else l + .6, PLATFORM, 26.3 if l < 91 or l > 150 else 25.5, (0, 1))
    # The roof beside the glass block. Its edge runs along the street below.
    west = [(0, 146.2), (WIDE, 128.6)]
    # The glass block, 1 America Square, stands over the tracks from here on. It is a building of its own.
    cover(m, ROOF, [*west, (WIDE, 242.4), (0, 163.4)], 28.6)
    cover(m, DARK, [*west, (WIDE, 242.4), (0, 163.4)], 25.7, DOWN)
    f = Face(m, west[0], west[1], (20, 150))
    f.origin = 0
    long = np.hypot(WIDE, west[0][1] - west[1][1])
    f.relief(ROOF, s.box(0, 25.7, long, 28.6), 0, 0, "none")
    upright(m, ROOF, 0, 146.2, 163.4, 25.7, 28.6, RIGHT)
    upright(m, ROOF, WIDE, 128.6, 242.4, 25.7, 28.6, LEFT)
    if detail:
        for x in np.arange(1.8, long, 1.8):                 # the joints of the metal panels
            f.relief(DARK, s.box(x - .04, 25.7, x + .04, 28.6), .03, .03, "none")
        for h in (26.65, 27.6):
            f.relief(DARK, s.box(0, h - .04, long, h + .04), .03, .03, "none")
        g = Face(m, (0, 146.2), (0, 147.2), (5, 150), 146.2)
        for l in np.arange(148, 163, 1.8):
            g.relief(DARK, s.box(l - .04, 25.7, l + .04, 28.6), .03, .03, "none")
        for l in (150, 157.5):
            bar(m, ROOF, at(.6, l, 22.6), at(.6, l, 25.7), .35, 6)
    wedge(m, detail)


def wedge(m, detail):
    """The part over the tracks between the glass block and the south wall. The survey gives 32.4 m, and no photo shows it."""
    ring = [(0, 163.4), (WIDE, 242.4), (1.7, 254.4), (1.7, 168)]
    inner = [(2.4, 169.4), (WIDE - .4, 241.4), (2.4, 252.6)]
    a, b, c = inner
    cover(m, ROOF, inner, 32.4)
    cover(m, DARK, [(0, 163.4), (WIDE, 242.4), (1.7, 254.4), (.6, 200)], 26, DOWN)
    for p, q, look, z0 in ((c, b, IN, 26), (a, c, RIGHT, 29.3)):
        f = Face(m, p, q, (8, 220))
        f.origin = 0
        long = np.hypot(q[0] - p[0], q[1] - p[1])
        f.relief(GRANITE, s.box(0, z0, long, 32.4), 0, 0, "none")
        f.relief(GLASS, s.box(.8, 30, long - .8, 31.4), .06, .06, "none")
        if detail:
            for x in np.arange(3.3, long - 1, 3.3):
                f.relief(GRANITE, s.box(x - .3, 30, x + .3, 31.4), .1, .1, "none")
    # A lower shelf on the outside.
    cover(m, ROOF, [(0, 163.4), (2.4, 169.4), (2.4, 252.6), (1.7, 254.4), (.6, 200)], 29.3)
    cover(m, ROOF, [(2.4, 252.6), (WIDE - .4, 241.4), (WIDE, 242.4), (1.7, 254.4)], 29.3)
    line = [(0, 163.4), (.6, 200), (1.7, 254.4), (WIDE, 242.4)]
    for (p, q), look in zip(zip(line, line[1:]), (RIGHT, RIGHT, IN)):
        quad(m, GRANITE, at(*p, 26), at(*q, 26), at(*q, 29.3), at(*p, 29.3), look)
    for l in np.arange(172, 250, 9):
        x = np.interp(l, [163, 200, 254.4], [0, .6, 1.7])
        box(m, GRANITE, x + .1, x + .7, l, l + .8, PLATFORM, 26, (0, 1))


def porch(m, detail):
    """The way in from Cooper's Row, beside the bridge: thick granite columns under a glass roof. Photos 07 and 08 show it.
    It lies just outside the outline, in a gap that the map leaves beside 1 America Square."""
    wall = 163.6
    block(m, GRANITE, [(-6.8, wall), (-.1, wall), (-.6, 181)], BASE, 28.6, ROOF)
    box(m, WHITE, -6.8, -.1, wall - 4.2, wall, 19.2, 19.45)
    box(m, GLASS, -6.5, -.4, wall - 4, wall, 19.45, 19.52, (0,))
    f = Face(m, (0, wall), (1, wall), (-3, 170))
    f.relief(DARK, s.box(-5.8, 13, -1.1, 16.4), .05, .05, "none")
    f.relief(GLASS, s.box(-5.4, 13.4, -1.5, 16.1), .1, .1, "none")
    t = np.linspace(0, 2 * np.pi, 13 if detail else 5) + np.pi / 4
    for c in (-6, -3.4, -.8):
        ring = [(c + .55 * np.cos(x), wall - 3.3 + .55 * np.sin(x)) for x in t[:-1]]
        block(m, DARK, ring, BASE, 14.8)
        block(m, GRANITE, ring, 14.8, 19.2)
        if detail:                          # the joints between the drums
            for h in np.arange(15.4, 19.1, .62):
                block(m, DARK, [(c + .57 * np.cos(x), wall - 3.3 + .57 * np.sin(x)) for x in t[:-1]], h, h + .06)
            p, q = at(c, wall - 3.6, 19.5), at(c, wall, 22)
            bar(m, WHITE, p, q, .14)


def fences(m):
    """Walls across the lane that runs through the closed base below the concourse, in the simple file only. The page starts
    people and cars on roads, and would shut them in there. The walls stand closer than a car is wide, so nothing fits there."""
    lane = [(0, 48.7), (18, 40.9), (WIDE, 39.2)]
    for d in (-1.9, 0, 1.9):
        strip(m, BRICK, [at(c, l + d, BASE) for c, l in lane], [at(c, l + d, 16) for c, l in lane], IN)


def build(detail):
    m = Model(MATERIALS)
    front(m, detail)
    canopy(m, detail)
    offices(m, detail)
    viaduct(m, detail)
    floors(m, detail)
    roofs(m, detail)
    porch(m, detail)
    if not detail:
        fences(m)
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
