"""St Paul's Cathedral above its main cornice: the dome, the two west towers, the pediments, the balustrade and the
statues. st-pauls-cathedral.py draws the church below. church.py explains the axes and the heights.

The survey gives the shape of the lead dome, the gallery and the attic. It misses the golden cross. The heights of the
lantern and the towers come from a photo taken with a long lens from the south bank, which was fitted to the survey, and
stretched above the dome so that the cross ends 111 m above the ground."""

from pathlib import Path

import numpy as np
import shapely as s

from church import DOME, HIGH_LINE, LEVEL, RAIL, TOP, Face, arc, arched, at, band, box, column, finish, flat, frame, mirrored, offset, pediment, quad, saints, stand, turned
from kit import Model

STONE, SOFT, WARM, LEAD, GOLD, DARK, STATUE = "stone", "stone:round", "stone:warm", "lead", "gold", "dark", "stone:statue"
MATERIALS = {STONE: (0xACA698, 0, .9), SOFT: (0xACA698, 0, .9), WARM: (0xA39270, 0, .9), LEAD: (0x7F868B, 0, .75), GOLD: (0xA98E50, .3, .5),
             DARK: (0x2F2E2C, 0, .9), STATUE: (0xA39D90, 0, .9)}

N = 32                                      # columns, windows and ribs all go by this number
PART = 2 * np.pi / N
FIRST = -np.pi / 2 + PART / 2               # a gap between two columns looks due south
RING = 19.75                                # the middle of the columns
WALL = 16.7                                 # the wall behind them, and the attic above
BASE, HEAD = 57.9, 69.9                     # the foot of the columns and the top of their capitals
GALLERY = 72.35                             # the floor of the Stone Gallery
SPRING, RISE, LEADS = 84., 16.5, 15.65      # the foot, the rise and the radius of the lead dome
TOWERS = (-77.45, -20.45)                   # the middle of the south-west tower


def round_(r, n=N, start=FIRST, x=0., y=0.):
    t = start + np.arange(n) * 2 * np.pi / n
    return [(x + r * np.cos(a), y + r * np.sin(a)) for a in t]


def baluster(m, x, y, z0, z1, way, w=.13):
    """A square baluster that is thick in the middle."""
    c, t = np.cos(way), np.sin(way)
    ring = lambda k, z: np.array([at(x + k * (a * c - b * t), y + k * (a * t + b * c), z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    a, b = ring(w, z0), ring(w * .75, z1)
    for i in range(4):
        j = (i + 1) % 4
        m.add(STONE, [[a[i], a[j], b[j]], [a[i], b[j], b[i]]])


def balusters(m, a, b, z0, z1, pitch=.52):
    """A row of balusters between two points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    size = np.linalg.norm(b - a)
    n = max(1, round(size / pitch))
    for k in range(n):
        baluster(m, *(a + (b - a) * (k + .5) / n), z0, z1, np.arctan2(*(b - a)[::-1]))


def drum(m):
    n = 2 * N
    turned(m, SOFT, 0, 0, [(21.25, 47), (21.25, 56.7), (21.65, 56.9), (21.65, 57.2), (21, 57.35), (21, BASE)], n, FIRST)
    turned(m, STONE, 0, 0, [(21, BASE), (WALL, BASE)], N, FIRST)
    ring = round_(WALL)
    walls = [Face(m, a, b) for a, b in zip(ring, ring[1:] + ring[:1])]
    # The gap that looks south has number N - 1. Every fourth one is closed, and stands beside the axes.
    closed = {k for k in range(N) if k % 4 == 1}
    for k, f in enumerate(walls):
        c = f.size / 2
        f.relief(STONE, s.box(0, BASE, f.size, HEAD), 0, 0, "none")
        x, y = np.cos(FIRST + k * PART), np.sin(FIRST + k * PART)
        column(m, RING * x, RING * y, BASE, HEAD, .62, 1.3, 9, 0, STONE, SOFT, FIRST + k * PART)
        if k in closed:
            pier(m, k)
        else:
            f.relief(DARK, s.box(c - .75, 58.6, c + .75, 62.4), .04, .04, "none")
            f.box(STONE, 0, f.size, 62.9, 63.4, 0, .25, (4,))
            f.box(STONE, c - .8, c + .8, 64.6, 67.4, 0, .08, (0, 4))
    turned(m, STONE, 0, 0, [(WALL, HEAD), (20.35, HEAD)], N, FIRST)
    turned(m, SOFT, 0, 0, [(20.35, HEAD), (20.42, 70.6), (20.6, 70.7), (20.45, 70.8), (20.45, 71.25), (21.75, 71.45), (21.95, 71.95), (21, 72.2), (21, 72.75), (20.9, 72.85)], n, FIRST)
    for t in FIRST + (np.arange(3 * N) + .5) * PART / 3:
        o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]) * .16
        c = [at(*(o * r + q * w), z) for z in (71.05, 71.44) for r, q in ((20.44, -1), (21.3, -1), (21.3, 1), (20.44, 1))]
        m.hexa(STONE, c, (1, 5))
    # The balustrade of the Stone Gallery, with a pedestal over each column.
    turned(m, STONE, 0, 0, [(20.4, 72.85), (20.4, GALLERY), (17, GALLERY)], N, FIRST)
    turned(m, STONE, 0, 0, [(20.9, 72.85), (20.4, 72.85)], N, FIRST)
    turned(m, SOFT, 0, 0, [(20.35, 74.3), (21, 74.3), (21, 74.7), (20.35, 74.7), (20.35, 74.3)], n, FIRST)
    for k in range(N):
        t = FIRST + k * PART
        o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]) * .62
        m.hexa(STONE, [at(*(o * r + q * w), z) for z in (72.8, 74.35) for r, q in ((20.38, -1), (20.97, -1), (20.97, 1), (20.38, 1))], (0, 1))
        for j in range(5):
            a = t + PART * (.2 + .6 * (j + .5) / 5)
            baluster(m, 20.65 * np.cos(a), 20.65 * np.sin(a), 72.85, 74.3, a)


def pier(m, k):
    """A closed gap between two columns, with a shell niche in stone that was never cleaned."""
    t0, t1 = FIRST + k * PART, FIRST + (k + 1) * PART
    r = RING * np.cos(PART / 2) + .1
    a, b = ((r / np.cos(PART / 2) * np.cos(t), r / np.cos(PART / 2) * np.sin(t)) for t in (t0, t1))
    f = Face(m, a, b)
    c, niche = f.size / 2, arched(f.size / 2, .72, 60.4, 64.7, 6)
    f.relief(WARM, s.box(0, BASE, f.size, HEAD).difference(niche), 0, 0, "none")
    f.reveal(WARM, niche, -.6)
    f.relief(WARM, niche, -.6, -.6, "none")
    frame(f, WARM, niche, .22, .16)
    f.box(WARM, c - 1, c + 1, 59.5, 59.9, 0, .25, (4,))
    f.box(WARM, c - .75, c + .75, 66, 67.2, 0, .12, (4,))
    f.box(STONE, c - 1.1, c + 1.1, 68.3, 69.4, 0, .2, (4,))
    # The walls that join it to the drum, each with an arched recess.
    for t, turn in ((t0, 1), (t1, -1)):
        o = np.array([np.cos(t), np.sin(t)])
        p, q = o * WALL, o * (RING - .1)
        w = Face(m, *((p, q) if turn > 0 else (q, p))) if turn < 0 else Face(m, p, q)
        look = np.array([np.sin(t), -np.cos(t)]) * turn
        u = w.size / 2
        for name, shape, d in ((STONE, s.box(0, BASE, w.size, HEAD), 0), (DARK, arched(u, .62, 60, 62.6, 6), .03), (DARK, s.Point(u, 66.3).buffer(.5, quad_segs=2), .03)):
            for tri in s.get_parts(s.constrained_delaunay_triangles(shape)):
                e = np.asarray(tri.exterior.coords)[:3]
                v = np.array([at(*(p + o * (x if turn > 0 else w.size - x) + look * d), z) for x, z in e])
                up = np.array([look[0], 0, -look[1]])
                m.add(name, [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), up) > 0 else v[::-1]])


def attic(m):
    ring = round_(WALL + .05)
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        f = Face(m, a, b)
        c = f.size / 2
        window = s.box(c - .64, 77.4, c + .64, 79.45)
        f.relief(STONE, s.box(0, GALLERY, f.size, 80.45).difference(window), 0, 0, "none")
        f.reveal(STONE, window, -.45, .1)
        f.relief(DARK, window, -.45, -.45, "none")
        frame(f, STONE, window, .22, .1)
        t = FIRST + k * PART
        o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]) * .5
        m.hexa(STONE, [at(*(o * r + q * w), z) for z in (GALLERY, 80.45) for r, q in ((WALL - .2, -1), (WALL + .28, -1), (WALL + .28, 1), (WALL - .2, 1))], (0, 1, 5))
    turned(m, SOFT, 0, 0, [(WALL + .3, 80.45), (WALL + .35, 80.8), (17.45, 80.95), (17.5, 81.3), (16.95, 81.35), (16.9, 82.5), (17.05, 82.6), (16.9, 82.75)], 2 * N, FIRST)
    turned(m, LEAD, 0, 0, [(16.9, 82.75), (16.5, 82.8), (16.5, 83.2), (16.6, 83.45), (16.3, 83.7), (15.95, 83.75), (15.95, 84)], 2 * N, FIRST)


def bowl(z):
    """The radius of the lead dome at a height."""
    return LEADS * np.sqrt(max(0, 1 - ((z - SPRING) / RISE) ** 2))


def leads(m):
    """The dome: 32 ribs with sunk panels between them. Each panel ends in a round scallop."""
    marks = [(0, 1), (.17, 1), (.21, 0), (.5, 0), (.79, 0), (.83, 1)]
    rows = [84, 85.05, 86.8, 88.8, 90.8, 93, 95.2, 97.2, 98.7, 99.7]
    points = []
    for i, z in enumerate(rows):
        line = []
        for k in range(N):
            for q, up in marks:
                y = z
                if i == 1:                  # the scallop
                    y = {.21: 85.75, .79: 85.75, .5: 85.05, .17: 85.75, .83: 85.75}.get(q, 85.4)
                r = bowl(y) + (.27 if up or i < 1 else 0)
                line.append((r, FIRST + (k + q) * PART, y))
        points.append(np.array([at(r * np.cos(t), r * np.sin(t), y) for r, t, y in line + line[:1]]))
    for low, high in zip(points, points[1:]):
        m.add(LEAD, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))
    # The dark edge under each scallop.
    turned(m, STONE, 0, 0, [(4.2, 99.4), (4.2, 100.9), (4.45, 101), (4.9, 101.35), (4.95, 101.75), (4.75, 101.85), (2.5, 101.85)], N, FIRST)


def lantern(m):
    """The stone lantern on a cross-shaped plan, with the golden ball and cross."""
    for k in range(28):                     # the railing of the Golden Gallery
        t = k * 2 * np.pi / 28
        x, y = 4.72 * np.cos(t), 4.72 * np.sin(t)
        box(m, DARK, x - .05, x + .05, y - .05, y + .05, 101.8, 103.2, (0, 1))
    turned(m, DARK, 0, 0, [(4.67, 103.1), (4.78, 103.1), (4.78, 103.25), (4.67, 103.25), (4.67, 103.1)], 28)

    def cross(w, r):
        return [(r, -w), (r, w), (w, w), (w, r), (-w, r), (-w, w), (-r, w), (-r, -w), (-w, -w), (-w, -r), (w, -r), (w, -w)]
    band(m, STONE, cross(1.95, 3.25), [(0, 101.8), (0, 105.3), (.15, 105.4), (.15, 105.75), (-.05, 105.8)], True)
    flat(m, STONE, s.Polygon(cross(1.95, 3.25)), 105.78)
    band(m, STONE, cross(1.75, 2.35), [(0, 105.7), (0, 110.7)], True)
    band(m, STONE, cross(1.9, 3.15), [(0, 110.6), (.03, 111.05), (.4, 111.25), (.45, 111.55), (-.2, 111.65)], True)
    for up, z in ((False, 110.6), (True, 111.64)):
        flat(m, STONE, s.Polygon(cross(1.9, 3.15)), z, up)
    for k in range(4):
        t = k * np.pi / 2
        o, w = np.array([np.cos(t), np.sin(t)]).round(6), np.array([-np.sin(t), np.cos(t)]).round(6)
        f = Face(m, o * 2.35 - w * 1.75, o * 2.35 + w * 1.75)
        f.relief(DARK, s.box(1.2, 106.5, 2.3, 109.8), .04, .04, "none")
        frame(f, STONE, s.box(1.2, 106.5, 2.3, 109.8), .16, .1)
        f = Face(m, o * 3.25 - w * 1.95, o * 3.25 + w * 1.95)
        f.relief(DARK, arched(1.95, .42, 102, 104, 4), .03, .03, "none")
        for q in (-1.6, -.95, .95, 1.6):
            p = o * 2.9 + w * q
            turned(m, SOFT, *p, [(.27, 105.75), (.23, 110.1)], 6)
            box(m, STONE, *(p[0] + np.array([-.26, .26])), *(p[1] + np.array([-.26, .26])), 110.1, 110.65, (1,), .08)
        for q in (-1, 1):                   # vases on the corners
            p = o * 2.95 + w * q * 1.65
            turned(m, SOFT, *p, [(.2, 111.6), (.12, 111.9), (.28, 112.3), (.06, 112.75), (0, 113.2)], 5)
    ring = round_(2.2, 8, np.pi / 8)
    band(m, STONE, ring, [(0, 111.6), (0, 114.6), (.1, 114.7), (.32, 115), (.32, 115.3), (-.1, 115.4)], True)
    for a, b in list(zip(ring, ring[1:] + ring[:1]))[1::2]:
        f = Face(m, a, b)
        f.relief(DARK, s.Point(f.size / 2, 113.4).buffer(.42, quad_segs=2), .04, .04, "none")
    turned(m, LEAD, 0, 0, [(2.2, 115.35), (2.15, 116.2), (1.85, 117.2), (1.3, 118), (.95, 118.4)], 16)
    turned(m, GOLD, 0, 0, [(.95, 118.4), (1, 118.7), (.7, 119), (.8, 119.5), (.75, 120.2), (.42, 120.7), (.4, 121.3), (.6, 121.7), (.4, 121.95)], 10)
    turned(m, GOLD, 0, 0, [(1.02 * np.sin(q), 122.9 - 1.02 * np.cos(q)) for q in np.radians((22, 50, 75, 90, 105, 130, 158))] + [(.5, 123.95), (.2, 124.3)], 14)
    # The cross looks west and east.
    box(m, GOLD, -.17, .17, -.2, .2, 124.1, 127.9, (0,))
    box(m, GOLD, -.16, .16, -1.5, 1.5, 126.05, 126.45, ())
    for y, z in ((-1.45, 126.25), (1.45, 126.25), (0, 127.75)):
        box(m, GOLD, -.18, .18, y - .3, y + .3, z - .3, z + .3, ())


def dial(f, c, z, clock):
    """The ring in the side of a tower: a clock, or an opening in a stone disc."""
    disc = lambda r, n=5: s.Point(c, z).buffer(r, quad_segs=n)
    f.relief(STONE, disc(2.75).difference(disc(2.35)), 0, .3)
    if not clock:
        f.relief(STONE, disc(2.35).difference(disc(1.2)), .08, .08, "none")
        f.reveal(STONE, disc(1.2), -.8, .08)
        f.relief(DARK, disc(1.2), -.8, -.8, "none")
        return
    f.relief(DARK, disc(2.35), .06, .06, "none")
    f.relief(GOLD, disc(2.35).difference(disc(2.22)), .1, .1, "none")
    for k in range(12):
        a = k * np.pi / 6
        o, w = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)]) * (.17 if k % 3 else .24)
        f.relief(GOLD, s.Polygon([(c, z) + o * r + q * w for r, q in ((1.45, -1), (2.1, -1), (2.1, 1), (1.45, 1))]), .1, .1, "none")
    for a, r, w in ((np.radians(305), 1.25, .1), (np.radians(60), 1.95, .07)):
        o, v = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)]) * w
        f.relief(GOLD, s.Polygon([(c, z) - o * .3 - v, (c, z) - o * .3 + v, (c, z) + o * r]), .16, .16, "none")


def tower(m, cx, cy, clocks):
    """A west tower above the cornice. clocks says which of its sides, east, north, west and south, have a dial."""
    def square(h):
        return [(cx + h, cy - h), (cx + h, cy + h), (cx - h, cy + h), (cx - h, cy - h)]
    band(m, STONE, square(6), [(0, TOP - .1), (0, 49.2), (-.3, 49.3), (-.3, 50.1), (-.75, 50.15)], True)
    ring = square(5.25)
    for (a, b), clock in zip(zip(ring, ring[1:] + ring[:1]), clocks):
        f = Face(m, a, b)
        c = f.size / 2
        f.relief(STONE, s.box(0, 50.1, f.size, 55.1).difference(s.Point(c, 53.55).buffer(1.2 if not clock else .01, quad_segs=5)), 0, 0, "none")
        dial(f, c, 53.55, clock)
        # The round hood over the ring breaks through the cornice.
        t = np.linspace(np.radians(28), np.radians(152), 11)
        arch = lambda r, d: np.array([f.at(c + r * np.cos(q), 53.55 + r * np.sin(q), d) for q in t])
        for p, q in ((arch(2.85, .1), arch(2.95, .75)), (arch(2.95, .75), arch(3.35, .8)), (arch(3.35, .8), arch(3.35, -1.6))):
            v = np.concatenate([np.stack([p[:-1], p[1:], q[1:]], 1), np.stack([p[:-1], q[1:], q[:-1]], 1)])
            m.add(STONE, v if not f.flip else v[:, ::-1])
        f.relief(STONE, s.Polygon([(c + 3 * np.cos(q), 53.55 + 3 * np.sin(q)) for q in t] + [(c - 2.6, 55), (c + 2.6, 55)]), .02, .02, "none")
        for x0, x1 in ((-.75, c - 2.95), (c + 2.95, f.size + .75)):
            f.box(STONE, max(x0, 0), min(x1, f.size), 55.1, 55.35, -.3, .35, (1, 4))
            f.box(STONE, x0, x1, 55.35, 55.85, -1, .75, (4,))
    flat(m, STONE, s.Polygon(square(5.25)), 55.8)
    # The plan of the storey of columns: four corners cut off, and four round sides.
    edge = []
    for k in range(4):
        t = k * np.pi / 2
        for x, y in [*arc(-3.2, 0, 8, -15.5, 15.5, 4), (5.35, 3.35), (3.35, 5.35)]:
            edge.append((cx + x * np.cos(t) - y * np.sin(t), cy + x * np.sin(t) + y * np.cos(t)))
    band(m, STONE, edge, [(-.1, 55.7), (-.1, 59.4), (.1, 59.5), (.1, 59.95), (-.1, 60.05)], True)
    flat(m, STONE, s.Polygon(edge), 60.03)
    band(m, STONE, edge, [(-.15, 66.05), (-.1, 66.5), (.4, 66.75), (.5, 67.25), (-.1, 67.4)], True)
    flat(m, STONE, s.Polygon(offset(edge, -.15, True)), 66.05, False)
    flat(m, STONE, s.Polygon(offset(edge, -.1, True)), 67.4)
    core = round_(3.05, 8, np.pi / 8, cx, cy)
    band(m, STONE, core, [(0, 60), (0, 66.1)], True)
    for k in range(4):
        t = k * np.pi / 2
        o, w = np.array([np.cos(t), np.sin(t)]).round(6), np.array([-np.sin(t), np.cos(t)]).round(6)
        f = Face(m, core[(2 * k - 1) % 8], core[2 * k])
        c = f.size / 2
        for z0, z1 in ((60.2, 62.6), (63.3, 65.5)):
            f.relief(DARK, s.box(c - .62, z0, c + .62, z1), .04, .04, "none")
        d, e = (o + w) / np.sqrt(2), (w - o) / np.sqrt(2)
        middle = np.array([cx, cy])
        spots = [middle + o * 4.25 + w * q for q in (-1, 1)] + [middle + d * 5.6 + e * q for q in (-.95, .95)]
        for p in spots:
            turned(m, SOFT, *p, [(.5, 60), (.5, 60.3), (.37, 60.45), (.32, 65.2), (.54, 66.1)], 6, t)
        p = middle + d * 3.9               # a pier behind the pair on the corner
        m.hexa(STONE, [at(*(p + d * a + e * b), z) for z in (60, 66.1) for a, b in ((-.9, -.75), (.75, -.75), (.75, .75), (-.9, .75))], (0, 1))
        # Above it, a buttress that leans on the upper drum, with two vases.
        low = [middle + d * a + e * b for a, b in ((2, -.8), (5.3, -.8), (5.3, .8), (2, .8))]
        m.hexa(STONE, [at(*q, 67.3) for q in low] + [at(*(middle + d * a + e * b), z) for a, b, z in ((2, -.6, 71.2), (4.3, -.6, 69.3), (4.3, .6, 69.3), (2, .6, 71.2))], (0,))
        for a, z in ((5.1, 67.35), (3.7, 69.6)):
            for b in ((-.75, .75) if a > 5 else (0,)):
                p = middle + d * a + e * b
                turned(m, SOFT, *p, [(.28, z), (.16, z + .5), (.36, z + 1), (.2, z + 1.5)], 5)
                turned(m, GOLD, *p, [(.24, z + 1.5), (0, z + 2)], 4)
    drum_ = round_(2.95, 16, np.pi / 16, cx, cy)
    band(m, STONE, drum_, [(0, 67.3), (0, 70.3), (.2, 70.4), (.2, 70.65), (-.2, 70.7), (-.3, 73.6), (.05, 73.75), (.05, 74), (-.35, 74.05), (-.45, 75.3), (-.1, 75.5), (-.1, 75.65)], True)
    for k in range(8):
        a, b = drum_[(2 * k - 1) % 16], drum_[2 * k]
        f = Face(m, a, b)
        c, w = f.size / 2, .45 if k % 2 == 0 else .3
        f.relief(DARK, arched(c, .4, 67.9, 69.2, 4), .04, .04, "none")
        f.relief(DARK, arched(c, w, 70.95, 72.4 if k % 2 == 0 else 72, 4), -.14, -.14, "none")
        f.relief(DARK, s.box(c - .3, 74.3, c + .3, 74.95), -.32, -.32, "none")
    turned(m, LEAD, cx, cy, [(2.85, 75.65), (2.4, 76.1), (1.95, 76.9), (1.75, 77.6), (1.85, 77.75), (1.7, 77.95), (1.5, 78.8), (1.05, 79.5), (.75, 79.9)], 14)
    turned(m, GOLD, cx, cy, [(.75, 79.9), (.8, 80.15), (.5, 80.35), (.6, 80.8), (.35, 81.2), (.5, 81.45)], 8)
    turned(m, GOLD, cx, cy, [(.5, 81.45), (.78, 81.9), (.8, 82.4), (.6, 82.9), (.3, 83.2), (0, 83.4)], 7, 0, .15)


def parapet(m):
    """The balustrade on the outer walls, south half. It is solid over the pilasters."""
    line = HIGH_LINE[5:]                    # from the tower to the apse. The towers have their own base
    start = next(i for i, p in enumerate(line) if p == (-70.6, -27.4))
    line = line[start:]
    low = [(x, y) for x, y in line]
    band(m, STONE, low, [(-.15, TOP - .02), (-.15, 48.4)])
    band(m, STONE, low[::-1], [(.85, TOP - .02), (.85, 48.4)])
    a, b = offset(low, -.15), offset(low, -.85)
    top = lambda z: [quad(m, STONE, at(*p, z), at(*q, z), at(*r, z), at(*t, z), (0, 0, 1)) for p, q, r, t in zip(a, a[1:], b[1:], b)]
    top(48.4)
    band(m, STONE, low, [(-.2, 49.6), (-.1, 49.7), (-.1, RAIL)])
    band(m, STONE, low[::-1], [(.85, 49.6), (.85, RAIL)])
    top(RAIL)
    for p, q in zip(line, line[1:]):
        size = np.hypot(q[0] - p[0], q[1] - p[1])
        x, y = (np.array(p) + q) / 2
        f = Face(m, p, q)
        apse = x > 61.5 and y > -9
        solid = apse or size < 2.6 or 3.2 < size < 4.6 and not abs(y + 37.2) < .1 or y == -37.8
        if solid:
            f.relief(STONE, s.box(0, 48.4, f.size, 49.7), -.12, -.12, "none")
            f.relief(STONE, s.box(0, 48.4, f.size, 49.7), -.86, -.86, "none")
            w = Face(m, q, p)
            w.relief(STONE, s.box(0, 48.4, w.size, 49.7), .86, .86, "none")
            continue
        n = max(1, round(f.size / 4.2)) if f.size > 5 else 1
        for k in range(n + 1):              # a pedestal at both ends and between the rows
            c = k * f.size / n
            f.box(STONE, max(0, c - .35), min(f.size, c + .35), 48.35, 49.65, -.84, -.13, (0, 1))
        for k in range(n):
            d = -.5
            p0, p1 = (f.start + f.step * t + np.array([f.step[1], -f.step[0]]) * d for t in (k * f.size / n + .4, (k + 1) * f.size / n - .4))
            balusters(m, p0, p1, 48.35, 49.65)


def apse_wall(m):
    """The wall that rises above the apse, with a round window and scrolls at its ends."""
    n = 10
    for r, a, b in ((9, -48, 48), (8, 48, -48)):
        line = arc(61.1, 0, r, a, b, n)
        band(m, STONE, line, [(0, TOP), (0, 51.6)] + ([(.35, 51.8), (.4, 52.1), (-.1, 52.2)] if r == 9 else [(0, 52.2)]))
    flat(m, STONE, s.Polygon(arc(61.1, 0, 8.95, -48, 48, n) + arc(61.1, 0, 8, 48, -48, n)), 52.18)
    for q in (-1, 1):
        t = np.radians(48) * q
        o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]) * q
        p = np.array([61.1, 0])
        curve = [(0, 52.1), (.5, 51), (1.4, 50.1), (2.6, 49.9), (2.9, 49.2), (2.6, 48.4), (0, 48.4)]
        inner, outer = ([p + o * r + w * a for a, _ in curve] for r in (8.1, 8.95))
        for (x, z), (y, u), i, j in zip([(a, c[1]) for a, c in zip(inner, curve)], [(a, c[1]) for a, c in zip(inner[1:], curve[1:])], outer, outer[1:]):
            quad(m, STONE, at(*x, z), at(*i, z), at(*j, u), at(*y, u), (*w, .8))
        for side, look in ((inner, -o), (outer, o)):
            v = np.array([at(*x, z) for x, (_, z) in zip(side, curve)])
            for i in range(1, len(v) - 1):
                tri = np.array([v[-1], v[i - 1], v[i]])
                n_ = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                m.add(STONE, [tri if np.dot(n_, [look[0], 0, -look[1]]) > 0 else tri[::-1]])
    f = Face(m, (70.12, -1.4), (70.12, 1.4))
    f.relief(DARK, s.Point(1.4, 50.1).buffer(.62, quad_segs=3), .06, .06, "none")
    f.relief(STONE, s.Point(1.4, 50.1).buffer(.95, quad_segs=3).difference(s.Point(1.4, 50.1).buffer(.62, quad_segs=3)), .04, .2)


def statues(m):
    """The apostles on the three pediments, and the seated ones at the corners."""
    one, two, three, seat = saints()

    def block(x, y, z0, z1, h=.75):
        box(m, STONE, x - h, x + h, y - h, y + h, z0, z1)
    # The west front: St Paul in the middle, and four seated figures at the foot of each tower.
    block(-85.8, 0, 52, 53.5, .8)
    stand(m, STATUE, one, -85.8, 0, 53.5, 180, 2.05)
    for y, who in ((9.6, two), (-9.6, three)):
        block(-85.4, y, 47.7, 49.7, .8)
        stand(m, STATUE, who, -85.4, y, 49.7, 180, 1.85)
    for q in (-1, 1):
        for y in (14.9, 26.2):
            block(-83.6, q * y, 47.7, 49, .85)
            stand(m, STATUE, seat, -83.7, q * y, 49, 180, 1.75)
        # The transepts: three standing on the pediment and two seated beside it.
        block(0, q * 37.6, 51.8, 53.3, .75)
        stand(m, STATUE, (one, None, two)[q + 1], 0, q * 37.6, 53.3, 90 * q, 2.05)
        for p in (-1, 1):
            block(p * 9.3, q * 37.4, 48, 50.4, .75)
            stand(m, STATUE, two if p == q else three, p * 9.3, q * 37.4, 50.4, 90 * q, 1.9)
            block(p * 17, q * 36.6, 48.3, 50.5, .85)
            stand(m, STATUE, seat, p * 17, q * 36.6, 50.5, 90 * q, 1.7)


def core(m):
    """A thin post in the middle of the church below, out of sight. The build wants a model that stands alone to reach the ground."""
    box(m, STONE, -.3, .3, -.3, .3, 14, 48, ())


def full():
    m, half = Model(MATERIALS), Model(MATERIALS)
    parapet(half)
    mirrored(m, half)
    pediment(Face(m, (-86, 10.65), (-86, -10.65)), STONE, 11.55, 52.75, 56, 1)
    pediment(Face(m, (-9.1, -37.8), (9.1, -37.8)), STONE, 9.95, 52.5, 6, 3, 2.9)
    pediment(Face(m, (9.1, 37.8), (-9.1, 37.8)), STONE, 9.95, 52.5, 6, 4, 2.9)
    drum(m), attic(m), leads(m), lantern(m), apse_wall(m), statues(m)
    tower(m, TOWERS[0], TOWERS[1], (True, False, True, True))
    tower(m, TOWERS[0], -TOWERS[1], (False, False, False, False))
    core(m)
    return m


def simple():
    m = Model(MATERIALS)
    n = 18
    turned(m, SOFT, 0, 0, [(21.25, 47), (21.3, BASE)], n)
    turned(m, SOFT, 0, 0, [(21.3, BASE), (WALL + 1.2, BASE)], n)
    turned(m, DARK, 0, 0, [(WALL + 1.2, BASE), (WALL + 1.2, HEAD)], n)
    turned(m, SOFT, 0, 0, [(WALL + 1.2, HEAD), (20.5, HEAD), (21.9, 71.6), (21, 72.3), (21, 74.7), (20.4, 74.7), (20.4, GALLERY), (WALL + .2, GALLERY), (WALL + .2, 80.7), (17.3, 81.2)], n)
    turned(m, LEAD, 0, 0, [(17.3, 81.2), (16.6, 83.2)] + [(bowl(z) + .15, z) for z in (84, 88, 92.5, 96.5, 99.3)], n)
    for k in range(N):
        t = FIRST + k * PART
        o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)]) * .6
        c = [o * (RING - .5) - w, o * (RING + .65), o * (RING - .5) + w]
        for a, b in zip(c, c[1:]):
            quad(m, STONE, at(*a, BASE), at(*b, BASE), at(*b, HEAD), at(*a, HEAD), (*(a + b), 0))
        if k % 4 == 1:
            a, b = ((RING * np.cos(q), RING * np.sin(q)) for q in (t, t + PART))
            quad(m, WARM, at(*a, BASE), at(*b, BASE), at(*b, HEAD), at(*a, HEAD), (*(np.array(a) + b), 0))
        q = t + PART / 2
        o, w = np.array([np.cos(q), np.sin(q)]) * (WALL + .3), np.array([-np.sin(q), np.cos(q)]) * .7
        quad(m, DARK, at(*(o - w), 77.3), at(*(o + w), 77.3), at(*(o + w), 79.6), at(*(o - w), 79.6), (*o, 0))
    turned(m, STONE, 0, 0, [(4.2, 98.5), (4.9, 101.4), (4.8, 103), (3.3, 103), (2.9, 110.7), (3.4, 111.5), (2.3, 111.7), (2.3, 115.4)], 8, np.pi / 8)
    turned(m, LEAD, 0, 0, [(2.3, 115.4), (1.7, 117.4), (.9, 118.5)], 8, np.pi / 8)
    turned(m, GOLD, 0, 0, [(.9, 118.5), (.5, 121.7), (1.05, 122.9), (.3, 124.1)], 6)
    box(m, GOLD, -.25, .25, -.25, .25, 124, 127.9, (0,))
    box(m, GOLD, -.25, .25, -1.6, 1.6, 126, 126.5, ())
    for q in (-1, 1):
        cx, cy = TOWERS[0], q * -TOWERS[1]
        for h, z0, z1 in ((6, TOP - .1, 50.1), (5.25, 50.1, 55.1), (5.9, 55.1, 55.9)):
            box(m, STONE, cx - h, cx + h, cy - h, cy + h, z0, z1)
        for k in range(4):
            t = k * np.pi / 2
            o, w = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
            p = np.array([cx, cy])
            f = Face(m, p + o * 5.25 - w * 5.25, p + o * 5.25 + w * 5.25)
            f.relief(DARK, s.Point(5.25, 53.55).buffer(2.3 if q < 0 and k != 1 else 1.2, quad_segs=2), .06, .06, "none")
            d, e = (o + w) / np.sqrt(2), (w - o) / np.sqrt(2)
            c = p + d * 5
            m.hexa(STONE, [at(*(c + d * a + e * b), z) for z in (60, 66.1) for a, b in ((-1.7, -1.3), (1, -1.3), (1, 1.3), (-1.7, 1.3))], (0, 1))
            m.hexa(STONE, [at(*(p + d * a + e * b), 67.3) for a, b in ((2, -.8), (5.5, -.8), (5.5, .8), (2, .8))] + [at(*(p + d * a + e * b), z) for a, b, z in ((2, -.6, 71.2), (4.2, -.6, 70), (4.2, .6, 70), (2, .6, 71.2))], (0,))
        turned(m, STONE, cx, cy, [(5.6, 55.8), (5.6, 60), (3.4, 60)], 8, np.pi / 8)
        turned(m, DARK, cx, cy, [(3.4, 60), (3.4, 66.1)], 8, np.pi / 8)
        turned(m, STONE, cx, cy, [(3.4, 66.1), (5.6, 66.1), (6, 67.3), (3, 67.4), (2.6, 75.6)], 8, np.pi / 8)
        turned(m, LEAD, cx, cy, [(2.7, 75.6), (1.8, 77.3), (.75, 79.9)], 8, np.pi / 8)
        turned(m, GOLD, cx, cy, [(.7, 79.9), (.4, 81.2), (.8, 82.1), (0, 83.4)], 5)
        # The balustrade is a plain wall here.
        line = [(-70.6, -27.3), (-53.8, -27.3), (-53.8, -18.9), (-25.6, -18.9), (-25.6, -25.6), (-19.2, -25.6), (-19.2, -37.5), (19.2, -37.5), (19.2, -25.6), (25.6, -25.6),
                (25.6, -18.9), (63.4, -18.9), (63.4, -8.7)]
        half = Model(MATERIALS)
        a, b = offset(line, -.1), offset(line, -.85)
        band(half, STONE, a, [(0, TOP - .1), (0, RAIL)])
        band(half, STONE, b[::-1], [(0, TOP - .1), (0, RAIL)])
        for i in range(len(line) - 1):
            quad(half, STONE, at(*a[i], RAIL), at(*a[i + 1], RAIL), at(*b[i + 1], RAIL), at(*b[i], RAIL), (0, 0, 1))
        # Statues are slim blocks.
        for x, y, h, z0, z1 in ((-83.6, -14.9, .8, 47.7, 51.4), (-83.6, -26.2, .8, 47.7, 51.4), (-85.4, -9.6, .6, 47.7, 52.9), (0, -37.5, .6, 52, 57), (-9.3, -37.4, .6, 48, 53.8), (9.3, -37.4, .6, 48, 53.8),
                                (-17, -36.6, .8, 49, 53), (17, -36.6, .8, 49, 53)):
            box(half, STATUE, x - h, x + h, y - h, y + h, z0, z1, (0, 1), -h)
        for name, parts in half.tris.items():
            for t in parts:
                m.add(name, t if q < 0 else (t * [1, 1, -1])[:, ::-1])
    box(m, STATUE, -86.4, -85.2, -.6, .6, 52, 57.2, (0, 1), -.6)
    for r, a, b in ((9.1, -50, 50), (8, 50, -50)):
        band(m, STONE, arc(61.1, 0, r, a, b, 6), [(0, TOP), (0, 52.2)])
    flat(m, STONE, s.Polygon(arc(61.1, 0, 9.1, -50, 50, 6) + arc(61.1, 0, 8, 50, -50, 6)), 52.2)
    core(m)
    return m


here = Path(__file__).resolve()
POINT = np.array([532055, 181143])
model = full()
print({k: sum(map(len, v)) for k, v in model.tris.items()})
finish(model, POINT, here.with_suffix(".glb"), {SOFT: 50, LEAD: 50, GOLD: 28, STATUE: 60})
finish(simple(), POINT, here.with_name("st-pauls-dome-far.glb"), {SOFT: 40, LEAD: 50})
