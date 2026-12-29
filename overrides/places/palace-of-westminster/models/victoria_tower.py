"""The Victoria Tower, on its own. The plan is that of OSM way/367642689, the tips and the roof are those of the survey.
Strings, windows and stages are measured in the photo of Lambeth Embankment, with the known heights beside it. The parts
below 30 m are hidden there. They come from the photo in Victoria Tower Gardens, fitted to the same heights."""

import numpy as np
import shapely as s
from palace import Flat, octagon, palette, pointed, shift, turret

X0, X1, Y0, Y1 = -39.25, -19.35, -132.6, -112.45
CORNERS = [(-38.75, -132.05), (-19.8, -132.1), (-19.8, -113.05), (-38.75, -113.0)]
R = 2.2                             # the corner turrets
STRINGS = [21.0, 29.0, 46.4, 50.4, 68.0, 72.7, 74.1]
CORNICE, TOP = 75.5, 78.3
MIDDLE = (-29.3, -122.55)
FOOT = 0                            # 4 m below the pavement
# How far down each side shows: the roofs of the south front and of the west front stand against two of them.
SIDES = [FOOT, 22.0, 15.0, FOOT]


def side(m, a, b, low, gate):
    f = Flat(m, a, b, low, CORNICE)
    c = f.length / 2
    for x in (-3.8, 0, 3.8):
        # Two tall storeys of three windows, deep in the wall, with a gallery of small openings over each.
        f.window(c + x, 2.45, 30.6, 42.2, 2, 3, 1.1, .2, head=1.05)
        f.window(c + x, 2.45, 53.3, 64.2, 2, 3, 1.1, .2, head=1.05)
        for h in (47.15, 69.35):
            f.window(c + x, 3.2, h, h + 2.45, 4, 1, .6, .22, "stone")
        for h in (42.2, 64.2):
            # A hood over the window, drawn up to a point with a finial.
            hood = pointed(c + x, 1.62, h - 2.2, h + .62, 1.05).difference(pointed(c + x, 1.36, h - 3, h + .25, 1.05))
            f.relief("ashlar", hood, 0, .22, "none")
            f.relief("ashlar", s.Polygon([(c + x - .5, h + .5), (c + x + .5, h + .5), (c + x, h + 2.4)]), 0, .2)
        for q in (-1.9, 1.9):
            for h0, h1 in ((29.4, 44.0), (52.3, 66.0)):
                f.rib("ashlar", c + x + q * .93, .26, h0, h1, .28)
    for q in (-1, 1):
        for h0, h1 in ((30.6, 36.2), (36.6, 42.2), (53.3, 58.6), (59.0, 64.2)):
            f.panel(c + q * 6.4, .8, h0, h1)
        for h in (47.15, 69.35):
            f.panel(c + q * 6.4, .8, h, h + 2.4)
    f.carved(c - 5.7, c + 5.7, 44.5, 45.9, 9)
    f.carved(c - 5.7, c + 5.7, 50.95, 52.1, 9)
    f.carved(c - 5.7, c + 5.7, 66.6, 67.7, 9)
    f.carved(c - 6.9, c + 6.9, 73.0, 73.9, 12)
    if low < 21:
        # The band of niches with statues of kings and queens.
        for k in range(9):
            x = c + (k - 4) * 1.42
            f.panel(x, 1.0, 21.9, 28.2)
            f.rib("ashlar", x + .71, .2, 21.4, 28.6, .24)
            if k % 2 == 0:
                f.box("ashlar", x - .24, x + .24, 22.4, 26.0, 0, .34, (4,))
                f.box("ashlar", x - .42, x + .42, 26.6, 27.3, 0, .36, (4,))
            else:
                f.panel(x, .5, 22.6, 27.0, "stone")
    if low <= FOOT:
        arch(m, f, c, gate)
    path = [a, b]
    for h in STRINGS:
        if h > low:
            m.course("ashlar", path, h, .3, .55)
    m.course("ashlar", path, 52.5, .25, .45)
    m.course("ashlar", path, CORNICE, .5, .9)
    f.parapet(CORNICE + .3, TOP, 8, .0, .5)
    for k in range(5):
        x, y = f.a + f.along * (c + (k - 2) * 2.9) - f.out * .25
        m.turned("stone", x, y, [(.34, TOP - .6), (.3, TOP + .7), (.45, TOP + .85), (0, TOP + 2.7)], 4)
    f.close()


def arch(m, f, c, gate):
    """The great arch at the foot, in four steps. The Sovereign's Entrance in the west has iron gates, and stays shut.
    The one towards the garden is a window."""
    steps = [(5.3, 20.2, 0), (4.75, 19.4, -.7), (4.25, 18.7, -1.4), (3.75, 18.0, -2.2)]
    f.holes.append(pointed(c, steps[0][0], 2, steps[0][1]))
    for k, ((r, h, d), (q, j, e)) in enumerate(zip(steps, steps[1:])):
        outer, inner = pointed(c, r, 2, h), pointed(c, q, 2, j)
        ring = np.asarray(s.geometry.polygon.orient(outer).exterior.coords)
        f.quadrow("stone", ring[1:], ring[:-1], e, d)
        f.relief("ashlar" if k % 2 else "stone", outer.difference(inner), e, e, "none")
    opening = pointed(c, 3.75, 2, 18.0)
    ring = np.asarray(s.geometry.polygon.orient(opening).exterior.coords)
    f.relief("ashlar", pointed(c, 5.62, 4, 20.7).difference(pointed(c, 5.3, 2, 20.2)), 0, .3)
    for q in (-1, 1):
        # Coats of arms in the corners over the arch.
        f.relief("recess", s.Point(c + q * 5.0, 18.9).buffer(.85, 2), 0, .03)
        f.bump("ashlar", c + q * 5.0, 18.9, .55, .03, .25, 6)
    if gate:
        f.quadrow("recess", ring[1:], ring[:-1], -8.5, -2.2)
        door = pointed(c, 1.9, 2, 9.4)
        f.relief("recess", opening.difference(door), -8.5, -8.5, "none")
        f.relief("iron", door, -8.9, -8.9, "none")
        f.box("stone", c - 3.8, c + 3.8, 2, 4.55, -8.5, -2.2, (0, 3, 4, 5))
        for k in range(12):
            f.box("iron", c - 3.75 + k * .68 - .05, c - 3.75 + k * .68 + .05, 4.6, 10.2, -2.5, -2.4, (0, 1))
        for h, tall in ((5.7, .3), (8.4, .35), (9.7, .3)):
            f.box("gold", c - 3.75, c + 3.75, h, h + tall, -2.53, -2.37)
        for x in (-1.75, 1.75):
            f.box("iron", c + x - .16, c + x + .16, 4.6, 11.0, -2.6, -2.3, (0,))
    else:
        g = Flat(m, f.a, f.b, 2, 3, "stone", -2.2)
        g.window(c, 7.5, 5.4, 18.0, 5, 3, .5, .24, head=1.1)
        g.wall = "stone"
        f.relief("stone", s.box(c - 3.75, 2, c + 3.75, 5.4), -2.2, -2.2, "none")


def crown(m):
    """The iron roof, its gilded gallery, the open crown and the flagpole."""
    x, y = MIDDLE
    box = lambda r: (x - r, x + r, y - r, y + r)
    m.frustum("iron", box(9.2), box(6.0), 77.3, 85.2)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
        # Seams on the roof, the gallery round its top and the arcade of the crown.
        for t in np.linspace(-.8, .8, 7):
            p = np.array([(a + c) / 2 + (c - a) / 2 * t, (b + d) / 2 + (d - b) / 2 * t])
            low, high = p * 9.25 + [x, y], p * 6.05 + [x, y]
            out = np.array([(a + c) / 2, .4, -(b + d) / 2])
            m.beam("iron", [low[0], 77.5, -low[1]], [high[0], 85.3, -high[1]], .22, .2, out / np.linalg.norm(out))
        ring = [(x + a * 5.9, y + b * 5.9), (x + c * 5.9, y + d * 5.9)]
        f = Flat(m, *ring, 85.2, 87.4)
        holes = [s.box(k * 11.8 / 12 + .2, 85.7, (k + 1) * 11.8 / 12 - .2, 86.7) for k in range(12)]
        f.relief("iron", s.box(0, 85.2, 11.8, 86.9).difference(s.union_all(holes)), -.12, 0, "none")
        f.box("gold", 0, 11.8, 86.85, 87.2, -.12, .1)
        f.box("gold", 0, 11.8, 85.15, 85.4, -.12, .1)
        m.crest("gold", *ring, 87.1, .7, 1.)
        g = Flat(m, (x + a * 2.9, y + b * 2.9), (x + c * 2.9, y + d * 2.9), 85.2, 91.4, "iron")
        for k in range(4):
            g.window(.9 + k * 1.33, .85, 86.4, 90.4, 1, 1, .25, bars="iron")
        g.close()
        m.crest("gold", (x + a * 2.95, y + b * 2.95), (x + c * 2.95, y + d * 2.95), 91.3, .8, 1.2)
        # Gilded ribs run up from the corners and the middles to the foot of the pole.
        for p, q in ((a, b), ((a + c) / 2, (b + d) / 2)):
            low, high = np.array([x + p * 2.75, 91.3, -(y + q * 2.75)]), np.array([x + p * .3, 98.0, -(y + q * .3)])
            out = np.array([p, .45, -q]) / np.linalg.norm([p, .45, q])
            m.beam("gold", low, high, .2, .24, out)
            for t in (.2, .4, .6, .8):
                e = low + (high - low) * t
                m.spike("gold", e[0], -e[2], e[1], .16, .5)
        m.turned("iron", x + a * 5.7, y + b * 5.7, [(.4, 85.2), (.34, 88.4), (.5, 88.6), (0, 91.6)], 6)
        m.turned("iron", x + a * 2.9, y + b * 2.9, [(.32, 91.3), (.28, 93), (.4, 93.2), (0, 95.2)], 5)
    m.block("iron", (x - 2.9, x + 2.9, y - 2.9, y + 2.9), 91.2, 91.4)
    m.turned("gold", x, y, [(.5, 97.2), (.62, 98.2), (.34, 98.8)], 8)
    m.turned("iron", x, y, [(.32, 98.0), (.26, 110), (.17, 120.8), (0, 120.9)], 8)
    m.turned("gold", x, y, [(.14, 120.7), (.45, 121.1), (.3, 121.5), (0, 121.8)], 6)
    flag(m, x, y)


def flag(m, x, y):
    """The flag that flies on the tower, from the south-west wind, in two slightly turned halves."""
    w, h, foot = 7.6, 3.8, 116.4
    points = [np.array([x + .2, y]), np.array([x + 3.9, y + 1.1]), np.array([x + 7.4, y + 1.2])]
    for k in (0, 1):
        a, b = points[k], points[k + 1]
        n = np.array([b[1] - a[1], a[0] - b[0]]) / np.linalg.norm(b - a)
        size = np.linalg.norm(b - a)
        part = s.box(k * w / 2, 0, (k + 1) * w / 2, h)
        cross = s.union(s.box(0, h * .4, w, h * .6), s.box(w * .45, 0, w * .55, h))
        white = s.union(s.box(0, h / 3, w, h * 2 / 3), s.box(w * .417, 0, w * .583, h))
        rays = s.union_all([s.LineString([(0, 0), (w, h)]), s.LineString([(0, h), (w, 0)])])
        layers = [("navy", part, 0), ("ashlar", rays.buffer(.38).union(white).intersection(part), .015),
                  ("red", rays.buffer(.13).difference(white).union(cross).intersection(part), .03)]
        for name, shape, d in layers:
            for p in s.get_parts(shape):
                for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                    c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                    for way in (1, -1):
                        e = [a + (b - a) * (u - k * w / 2) / (w / 2) + n * way * (d + .02) for u, _ in c]
                        v = [[q[0], foot + z, -q[1]] for q, (_, z) in zip(e, c)]
                        m.add(name, [v[::way]])


def full():
    m = palette("stone", "ashlar", "recess", "iron", "glass", "gold", "red", "navy")
    ways = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    square = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    for i, way in enumerate(np.array(ways, float)):
        a, b = np.array(square[i]) + way * 2.55, np.array(square[(i + 1) % 4]) - way * 2.55
        side(m, a, b, SIDES[i], i == 3)
    for i, (x, y) in enumerate(CORNERS):
        face = (5, 7, 1, 3)[i]
        low = min(SIDES[i], SIDES[i - 1])
        ring = octagon(x, y, R)
        turret(m, x, y, R, low, 83.0, 101.2, ((.24, 1.), (.5, .74)), 8, [h for h in [12.5, *STRINGS, CORNICE, 79.3] if h > low],
               vane=0, bars=.55, face=face)
        # The shafts on its corners, panels between them, and the pinnacles that stand in front of the open stages.
        for k in (np.arange(-3, 3) + face) % 8:
            a, b = shift(ring, .06, True)[k]
            m.post("ashlar", a, b, max(low, 6), 87.0, .34, turn=np.arctan2(b - y, a - x), tip=2.4)
        for k in (np.arange(-3, 2) + face) % 8:
            f = Flat(m, ring[k], ring[(k + 1) % 8], low, 80)
            for h0, h1 in ((6.5, 12), (13.2, 20.3), (21.7, 28.3), (30, 37.5), (38, 45.5), (47, 49.9), (51, 59), (59.5, 67.3), (69, 72.1), (75.9, 78.9), (79.7, 82.6)):
                if h0 > low:
                    f.panel(f.length / 2, .75, h0, h1)
        m.band("stone", ring, [(.7, FOOT), (.7, 6.0), (.05, 7.0)], True) if low <= FOOT else None
        m.turned("gold", x, y, [(.1, 100.7), (.34, 101.1), (.5, 101.9), (.3, 102.1), (0, 102.9)], 6)
    m.band("stone", [square[3], square[0], square[1]], [(.3, FOOT), (.3, 0)])
    crown(m)
    return m


def far():
    m = palette("stone", "ashlar", "recess", "iron", "glass", "gold", "red", "navy")
    square = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]
    m.block("stone", (X0, X1, Y0, Y1), FOOT, TOP - .5, "iron")
    for i in range(4):
        f = Flat(m, square[i], square[(i + 1) % 4], 0, 1)
        c = f.length / 2
        for x in (-3.8, 0, 3.8):
            for h0, h1 in ((30.6, 42.2), (53.3, 64.2)):
                f.flat("glass", pointed(c + x, 1.2, h0, h1), .08)
            for h in (47.15, 69.35):
                f.flat("glass", s.box(c + x - 1.5, h + .1, c + x + 1.5, h + 2.3), .08)
        for h in (44.5, 66.6, 21.9) if i in (0, 3) else (44.5, 66.6):
            f.flat("recess", s.box(c - 5.7, h, c + 5.7, h + (6.2 if h < 22 else 1.3)), .08)
        if i in (0, 3):
            f.flat("recess", pointed(c, 5.0, 2, 19.8), .08)
            f.flat("glass", pointed(c, 3.75, 4.9, 18.0), .16)
        m.course("stone", [square[i], square[(i + 1) % 4]], CORNICE, .5, .9)
    for x, y in CORNERS:
        m.turned("stone", x, y, [(R + .7, FOOT), (R + .7, 6), (R + .15, 7), (R + .15, 87.4), (R * .74, 88.6), (R * .74, 92.2),
                                 (.8, 95.2), (.36, 98.4), (0, 101)], 8)
        for h0, h1, q in ((83.6, 86.8, 1.0), (89.2, 91.9, .74)):
            for k in range(0, 8, 2):
                ring = octagon(x, y, (R + .15) * q)
                f = Flat(m, ring[k], ring[(k + 1) % 8], 0, 1)
                f.flat("glass", s.box(f.length * .25, h0, f.length * .75, h1), .05)
        m.turned("gold", x, y, [(.42, 101), (0, 102.9)], 4)
    x, y = MIDDLE
    box = lambda r: (x - r, x + r, y - r, y + r)
    m.frustum("iron", box(9.2), box(6.0), TOP - .5, 85.2)
    m.frustum("iron", box(5.95), box(5.95), 85.2, 86.7)
    m.frustum("gold", box(5.95), box(5.95), 86.7, 87.4)
    m.block("iron", box(2.95), 87.4, 91.6)
    m.frustum("iron", box(2.5), box(.4), 91.6, 97.0)
    m.turned("gold", x, y, [(.6, 96.6), (0, 99)], 4)
    m.turned("iron", x, y, [(.34, 98.2), (.2, 120.8), (0, 121.6)], 4)
    flag(m, x, y)
    return m
