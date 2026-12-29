"""The old City Hall as it was in August 2026: a bare steel frame behind a hoarding, with two cranes.
Points are easting less 533445, northing less 180180 and metres above sea level.
The size and the lean of the floors come from the parts of OSM way/8877349. Their heights, corners and cuts, the core and
the red crane come from the photos of 2026-05-17 and 2026-08-11, fitted together.
These are guesses, because no photo shows them: the floors and the columns in the south, the line of the hoarding away
from the river, the gate, the place of the second crane behind the core, and all that stands on the ground behind the hoarding.
"""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

LEVEL = 5  # y = 0 of the model.
MATERIALS = {"concrete": (0x85827B, 0, .9), "rust": (0x54362E, .1, .8), "steel": (0x66717A, .15, .6), "screen": (0x35313F, 0, .8),
             "sheet": (0xBEBDB7, 0, .8), "hoarding": (0x868B93, 0, .7), "red": (0x8C1C16, .1, .6), "yellow": (0x8E6A28, .1, .6)}
DEEP = 1.  # The hole of the old basement in the map ends here.
# Each floor has its height, the northing of its middle and its radius. The steel stands 2.1 m inside the old glass.
FLOORS = {1: (11.2, 4.2, 20), 2: (15.4, 4.2, 21.5), 3: (19.6, 1.5, 22.2), 4: (23.8, -.1, 22.3), 5: (28., -1.7, 21.9), 6: (32.2, -3.7, 21.2), 7: (36.4, -5.7, 19.8), 8: (40.6, -8, 17.8)}
CORNERS = [25, 55, 85, 115, 145, 180, 215, 245, 275, 305, 335]  # Degrees from north, clockwise.
CORE = [(6.2, 5), (6.2, -12), (-8, -12), (-8, 0), (-3.4, 0), (-3.4, 5)]
TALL = 3.4  # The hoarding: a row of 2.4 m and a low row on top.
# The line of the hoarding, with the ground of the map below it.
FENCE = [(33.5, 13.3, 5.22), (26.9, 16.6, 4.71), (20.4, 19.9, 4.65), (13.9, 23.3, 4.6), (7.3, 26.6, 4.58), (.8, 29.9, 4.64), (-5.8, 33.2, 4.7), (-12.4, 36.5, 4.7), (-18.9, 39.9, 4.68),
         (-25.4, 43.2, 4.7), (-32, 46.5, 4.74), (-37.4, 42, 4.34), (-32.2, 39.3, 4.2), (-27, 36.6, 4.2), (-20.1, 33.9, 4.48), (-13.2, 31.3, 4.65), (-14, 28.2, 4.64), (-18, 25.6, 4.48),
         (-23, 20.6, 4.53), (-27.5, 16.4, 4.73), (-33.5, 12.6, 5.04), (-39.5, 10.8, 5.34), (-39.5, 3.9, 5.91), (-39.5, -3, 6.06), (-35.1, -8, 6.08), (-30.7, -13, 6.11), (-26.3, -18, 6.14),
         (-21.9, -23, 6.15), (-17.5, -28, 6.16), (-11, -28.5, 6.12), (-4.5, -29.1, 6.07), (2, -29.6, 6.01), (11, -29.4, 5.94), (19, -27.4, 5.81), (25, -19.5, 5.45), (28.6, -13.2, 5.28),
         (32.3, -7, 5.24), (32.7, -.2, 5.18), (33.1, 6.5, 5.28)]
CRANE, SECOND = (-31.5, 3), (6.5, -27)


class Site(Model):
    def lay(self, name, t):
        t = np.asarray(t, float).reshape(-1, 3, 3)
        self.add(name, np.stack([t[..., 0], t[..., 2] - LEVEL, -t[..., 1]], -1))

    def quad(self, name, a, b, c, d):
        self.lay(name, [[a, b, c], [a, c, d]])

    def flat(self, name, shape, h, down=False):
        """h is a height or a function of the place."""
        at = h if callable(h) else lambda x, y: h
        for p in s.get_parts(shape):
            if p.geom_type == "Polygon" and p.area > .01:
                for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                    c = [(x, y, at(x, y)) for x, y in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                    self.lay(name, [c[::-1] if down else c])

    def sides(self, name, shape, low, high):
        lo, hi = (h if callable(h) else lambda x, y, h=h: h for h in (low, high))
        for p in s.get_parts(shape):
            p = s.geometry.polygon.orient(p)
            for ring in (p.exterior, *p.interiors):
                c = [q[:2] for q in ring.coords]
                for a, b in zip(c, c[1:]):
                    self.quad(name, (*a, lo(*a)), (*b, lo(*b)), (*b, hi(*b)), (*a, hi(*a)))

    def block(self, name, shape, low, high, top=None, under=False):
        self.sides(name, shape, low, high)
        self.flat(top or name, shape, high)
        if under:
            self.flat(name, shape, low, True)

    def bar(self, name, a, b, w=.12, n=4, ends=False, h=None):
        """A straight bar with n sides. With h it is a beam of that height, else round."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, [0, 0, 1] if abs(d[2]) < .9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        if h:
            ring = np.array([(1, -1), (1, 1), (-1, 1), (-1, -1)]) / 2 @ np.array([u * w, v * h])
        else:
            q = np.arange(n) * 2 * np.pi / n + np.pi / n
            ring = (np.cos(q)[:, None] * u + np.sin(q)[:, None] * v) * w / 2
        n, t = len(ring), []
        if np.dot(np.cross(ring[1] - ring[0], ring[2] - ring[0]), d) < 0:
            ring = ring[::-1]
        for i in range(n):
            j = (i + 1) % n
            t += [[a + ring[i], a + ring[j], b + ring[j]], [a + ring[i], b + ring[j], b + ring[i]]]
        if ends:
            t += [[b + ring[0], b + ring[i], b + ring[i + 1]] for i in range(1, n - 1)] + [[a + ring[0], a + ring[i + 1], a + ring[i]] for i in range(1, n - 1)]
        self.lay(name, t)


box = s.box


# ---- The floors.
def corner(k, degrees, inside=0.):
    h, y, r = FLOORS[k]
    q = np.radians(degrees)
    return np.array([(r - inside) * np.sin(q), y + (r - inside) * np.cos(q)])


def inner(k, way):
    """The column on each side of the notch in the north. Low down it stands further out."""
    return np.array([way * (6.4 if k <= 2 else 4.2), 10.6 if k <= 2 else 12.4 if k < 6 else 9.6])


def plate(k):
    """A floor with its notch. The two highest floors have lost their northern part."""
    ring = [corner(k, q) for q in CORNERS]
    shape = s.Polygon([*ring, inner(k, -1), (-3.4, 5), (6.2, 5), inner(k, 1)])
    if k == 1:  # Only the south and the west of the lowest floor stand.
        shape = shape.intersection(s.Polygon([(0, 0), (-40, 8), (-40, -40), (30, -40), (30, -20)]))
    if k == 7:
        shape = shape.intersection(box(-40, -40, 0, 6.5).union(box(0, -40, 40, 3)))
    if k == 8:
        shape = shape.intersection(box(-40, -40, 40, 0))
    return shape.difference(s.Polygon(CORE)).buffer(0)


def floors(m, far):
    core = s.Polygon(CORE).buffer(.1)
    for k, (h, y, r) in FLOORS.items():
        for part in s.get_parts(plate(k)):
            if part.area < 4:
                continue
            part = s.geometry.polygon.orient(part)
            m.flat("concrete", part, h)
            m.flat("steel", part, h - (1 if far else .3), True)
            c = [np.array(q) for q in part.exterior.coords]
            for a, b in zip(c, c[1:]):
                length = np.linalg.norm(b - a)
                middle = s.Point((a + b) / 2)
                if not far:
                    m.quad("concrete", (*a, h - .3), (*b, h - .3), (*b, h), (*a, h))
                if not far and (length < .3 or core.distance(middle) < .05):
                    continue
                along = (b - a) / length
                out = np.array([along[1], -along[0]])
                # The rusty beam under the edge. From the notch to the core and at the cuts it is grey.
                edge = abs(np.hypot((a + b)[0] / 2, (a + b)[1] / 2 - y) - r) < 1.2 or k <= 6 and middle.y > 12
                name = "rust" if edge and (k, round(middle.x)) != (5, -18) else "steel"
                p, q = a - out * .2, b - out * .2
                if far:
                    m.quad(name, (*a, h - 1), (*b, h - 1), (*b, h), (*a, h))
                    if core.distance(middle) < .05 or k == 1 or not edge:
                        continue
                    m.quad("screen", (*p, h), (*q, h), (*q, h + 1.1), (*p, h + 1.1))
                    m.quad("screen", (*q, h), (*p, h), (*p, h + 1.1), (*q, h + 1.1))
                    continue
                m.bar(name, (*p, h - .65), (*q, h - .65), .3, h=.7)
                m.bar(name, (*(p + out * .1), h - .97), (*(q + out * .1), h - .97), .4, h=.08)
                rail(m, a - out * .15, b - out * .15, h, k * 7 + int(abs(middle.x) * 3))
            if far:
                continue
            # Beams run from the core to the corners.
            for q in np.arange(25, 340, 15 if k == 2 else 30):
                line = s.LineString([(-1, -4), corner(k, q, .3)]).intersection(part)
                for piece in s.get_parts(line):
                    if piece.length > 3:
                        a, b = np.array(piece.coords)[[0, -1]]
                        m.bar("rust", (*a, h - .6), (*b, h - .6), .22, h=.55)
        if 2 <= k <= 6:
            # Grey beams tie the two halves together across the notch, and to the core.
            m.bar("steel", (*inner(k, 1), h - .55), (*inner(k, -1), h - .55), .35, h=.7)


def rail(m, a, b, h, seed):
    """A temporary rail: posts, two tubes and dark panels of mesh between them."""
    length = np.linalg.norm(b - a)
    n = max(1, round(length / 2.4))
    for i in range(n + 1):
        p = a + (b - a) * i / n
        m.bar("steel", (*p, h), (*p, h + 1.3), .1, 3)
    for up in (.6, 1.2):
        m.bar("steel", (*a, h + up), (*b, h + up), .1, 3)
    for i in range(n):
        if (i * 5 + seed) % 11 == 0:
            continue  # Some panels are missing.
        p, q = a + (b - a) * (i + .04) / n, a + (b - a) * (i + .96) / n
        m.quad("screen", (*p, h + .08), (*q, h + .08), (*q, h + 1.08), (*p, h + 1.08))
        m.quad("screen", (*q, h + .08), (*p, h + .08), (*p, h + 1.08), (*q, h + 1.08))


def columns(m, far):
    """Steel tubes from corner to corner, so they lean with the floors."""
    n, w = (3, .85) if far else (8, .78)
    for k in range(2, 8):
        top = plate(k + 1).buffer(.5)
        for q in CORNERS:
            a, b = corner(k, q, .35), corner(k + 1, q, .35)
            if far and k > 6:
                continue
            if top.contains(s.Point(b)) and plate(k).buffer(.5).contains(s.Point(a)):
                m.bar("steel", (*a, FLOORS[k][0]), (*b, FLOORS[k + 1][0] - .3), w, n)
                if not far:
                    m.bar("concrete", (*(b + (a - b) * .16), FLOORS[k + 1][0] - .97), (*b, FLOORS[k + 1][0] - .3), w + .1, n)
        if k < 6 and not far:
            for way in (1, -1):
                m.bar("steel", (*inner(k, way), FLOORS[k][0]), (*inner(k + 1, way), FLOORS[k + 1][0] - .3), w, n)
    for q in CORNERS:
        a = corner(2, q, .35)
        m.bar("steel", (*a, 4.4), (*a, 15.1), w + .05, n)
    for way in (1, -1):
        m.bar("steel", (way * 9.5, 7.5, 4.5), (*inner(2, way), 15.1), w, n)


# ---- The core.
def core(m, far):
    top = 43.9
    m.block("concrete", s.Polygon(CORE), DEEP, top)
    # A dark slot runs up the front between two piers, with a landing at each floor.
    if far:
        m.quad("screen", (3.2, 5.05, 9), (.4, 5.05, 9), (.4, 5.05, 41.5), (3.2, 5.05, 41.5))
    else:
        for k in range(1, 9):
            h = FLOORS[k][0]
            m.quad("screen", (3.2, 5.06, h + .25), (.4, 5.06, h + .25), (.4, 5.06, h + 3.5), (3.2, 5.06, h + 3.5))
            for y in (-2, -7):
                m.quad("screen", (6.26, y, h), (6.26, y + 1.4, h), (6.26, y + 1.4, h + 2.3), (6.26, y, h + 2.3))
        for x in (3.35, .25):
            m.block("concrete", box(x - .15, 5, x + .15, 5.4), 5, top)
        for x in np.arange(-7, 6, 2.4):  # The marks of the forms in the concrete.
            y = 5.03 if x > -3.4 else .03
            m.quad("steel", (x + .1, y, 12), (x, y, 12), (x, y, 41.6), (x + .1, y, 41.6)) if not .2 < x < 3.4 else None
    # Two lower shafts for stairs stand beside it. In May they had white sheets round them.
    for shape, low, high in ((box(6.2, -5, 11.4, 1.6), 32.2, 42), (box(-12.2, -5, -8, 1.6), 32.2, 41.8), (box(-10.6, -9, -8, -4), 40, 44.2)):
        m.block("concrete", shape, low, high)
    m.block("screen", box(7.4, 1.55, 9, 1.66), 32.3, 34.6)
    # The head of the core: a deck of scaffolding with white sheets round it.
    cap = box(-9.2, -13.2, 7.4, 6)
    m.block("sheet", cap, 44, 46.6, "steel", True)
    if far:
        m.sides("steel", cap.buffer(-.4, join_style="mitre"), 42, 44)
        return
    m.flat("sheet", cap.buffer(-1, join_style="mitre"), 46.65)
    ring = np.array(s.geometry.polygon.orient(cap).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        length = np.linalg.norm(b - a)
        d = (b - a) / length
        out = np.array([d[1], -d[0]])
        n = round(length / 2.1)
        for i in range(n + 1):
            p = a + (b - a) * i / n + out * .06
            m.bar("steel", (*p, 41.4), (*p, 47.6 + .5 * (i % 3 == 0)), .1, 3)
            if i < n:
                q = a + (b - a) * (i + 1) / n + out * .06
                m.bar("steel", (*p, 41.5 if i % 2 else 43.9), (*q, 43.9 if i % 2 else 41.5), .1, 3)
        for h in (41.5, 42.7, 43.9, 45.3, 47.3):
            m.bar("steel", (*(a + out * .06), h), (*(b + out * .06), h), .1, 3)
    for x, y in ((3, 2), (-1, -6)):  # Ladders.
        for w in (0, .5):
            m.bar("steel", (x + w, y, 46.6), (x + w + .3, y, 49.2), .1, 3)
        for h in (47.2, 47.8, 48.4, 49):
            m.bar("steel", (x + .1, y, h), (x + .7, y, h), .1, 3)


# ---- The cranes, built like those of the map: a mast of 1.8 m, a cab, a frame for the ropes and a jib that slants up.
def crane(m, at, foot, top, way, tilt, bays, far, base):
    """way is where the jib points, as east and north. top is where the mast ends."""
    at = np.array(at, float)
    d = np.array(way, float) / np.hypot(*way)
    e = np.array([d[1], -d[0]])
    p = lambda ahead, side, h: np.array([*(at + d * ahead + e * side), top + h])
    square = [(.84, .84), (.84, -.84), (-.84, -.84), (-.84, .84)]
    n = round((top - foot) / 3)
    for i, (x, y) in enumerate(square):
        m.bar("red", p(x, y, foot - top), p(x, y, 0), .5 if far else .24, 3 if far else 4)
        u, w = square[i], square[(i + 1) % 4]
        for j in range(0 if far else n):
            lo, hi = foot - top + (top - foot) * j / n, foot - top + (top - foot) * (j + 1) / n
            m.bar("red", p(*(u if j % 2 else w), lo), p(*(w if j % 2 else u), hi), .12, 3)
            m.bar("red", p(*u, hi), p(*w, hi), .12, 3)
    base(m, far)
    # The slewing ring, the short arm with its weights, and the cab.
    turn = lambda x0, x1, y0, y1: s.Polygon([at + d * x + e * y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])
    if not far:
        m.block("red", turn(-1.05, 1.05, -1.05, 1.05), top - .1, top + 1.3, under=True)
        m.block("steel", turn(-4.9, -2, -.7, .7), top + 1.75, top + 2.9)
        m.block("screen", turn(.3, 1.86, .94, 2.26), top + .9, top + 2.1)
    m.block("red", turn(-7, 1.5, -.95, .95), top + (.3 if far else 1.3), top + 1.75, under=True)
    m.block("concrete", turn(-7.1, -5.2, -1.15, 1.15), top + .1, top + 3, under=True)
    m.block("sheet", turn(-.1, 1.8, 1, 2.2), top + .3, top + 2.4, under=True)
    # The frame that holds the ropes.
    peak = 9.2
    for y in (1, -1):
        m.bar("red", p(.2, .75 * y, 1.6), p(-3.4, .3 * y, peak), .3 if far else .22, 3 if far else 4)
        m.bar("red", p(-5.4, .75 * y, 1.6), p(-3.4, .3 * y, peak), .24 if far else .16, 3 if far else 4)
    if not far:
        for h, x, y in ((4, -.9, .62), (6.4, -2.1, .45), (peak, -3.4, .35)):
            m.bar("red", p(x, -y, h), p(x, y, h), .14)
        for i in range(5):
            m.bar("steel", p(-6.8 + 1.5 * i, .98, 1.7), p(-6.8 + 1.5 * i, .98, 2.8), .1, 3)
        m.bar("steel", p(-6.8, .98, 2.8), p(-.8, .98, 2.8), .1, 3)
    # The jib: two bars below and one above, in bays of 4 m.
    c, z = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    jib = lambda far_, up, side: p(1.4 + far_ * c - up * z, side, 2.1 + far_ * z + up * c)
    long = 4 * bays + 1.2
    for y in (.7, -.7):
        m.bar("red", jib(0, 0, y), jib(long, 0, y), .3 if far else .2, 3)
    m.bar("red", jib(0, .3, 0), jib(4, 1.5, 0), .2, 3)
    m.bar("red", jib(4, 1.5, 0), jib(long - 2, 1.5, 0), .3 if far else .22, 3)
    m.bar("red", jib(long - 2, 1.5, 0), jib(long, 0, 0), .2, 3)
    step = 16 if far else 2
    for i, x in enumerate(np.arange(0, long - 1.5, step)):
        for y in (.7, -.7)[:1 if far else 2]:
            up = 1.5 if x + step / 2 >= 3 else .9
            m.bar("red", jib(x, 0, y), jib(x + step / 2, up, 0), .2 if far else .1, 3)
            if not far:
                m.bar("red", jib(x + step / 2, up, 0), jib(x + step, 0, y), .1, 3)
        if not far:
            m.bar("red", jib(x, 0, -.7), jib(x, 0, .7), .1, 3)
    for y in (.3, -.3)[:1 if far else 2]:
        m.bar("steel", p(-3.4, y, peak), jib(long - 1, .4, y), .12 if not far else .2, 3)
    end = jib(long, -.3, 0)
    low = end[2] - 26
    m.bar("steel", end, (*end[:2], low), .12 if not far else .16, 3)
    if not far:
        m.bar("yellow", (*end[:2], low), (*end[:2], low - .9), .5, 6, True)


def portal(m, far):
    """The red crane stands on a red steel frame with four legs, high enough for lorries."""
    x, y = CRANE
    for w in (-2.2, 2.2):
        m.block("red", box(x - 5, y + w - .45, x + 5, y + w + .45), 9.8, 11, under=True)
        for v in (-4.4, 4.4):
            m.block("red", box(x + v - .35, y + w - .35, x + v + .35, y + w + .35), DEEP + 2, 9.8)
    if far:
        return
    for v in (-.95, .95):
        m.block("red", box(x + v - .3, y - 2.2, x + v + .3, y + 2.2), 10, 11.05, under=True)
    # Rails round the frame and the scaffold tower with the stairs.
    ring = [(-5, -3), (5, -3), (5, 3), (-5, 3)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        a, b = np.array(a) + CRANE, np.array(b) + CRANE
        for h in (11.6, 12.1):
            m.bar("steel", (*a, h), (*b, h), .1, 3)
        for i in range(4):
            q = a + (b - a) * i / 4
            m.bar("steel", (*q, 10.9), (*q, 12.1), .1, 3)
    for a in ((-7.6, -1), (-5.3, -1), (-5.3, 1), (-7.6, 1)):
        m.bar("steel", (x + a[0], y + a[1], 5.4), (x + a[0], y + a[1], 12.6), .1, 3)
    for i, h in enumerate((7.4, 9.4, 11.2)):
        m.block("steel", box(x - 7.6, y - 1, x - 5.3, y + 1), h, h + .12, under=True)
        for w in (-1, 1):
            m.bar("steel", (x - 7.6, y + w, h + 1), (x - 5.3, y + w, h + 1), .1, 3)
            m.bar("steel", (x - 7.6 if i % 2 else x - 5.3, y + w, h - 2), (x - 5.3 if i % 2 else x - 7.6, y + w, h), .1, 3)


def cranes(m, far):
    crane(m, CRANE, 11, 50.4, (.9, .42), 65, 10, far, portal)
    # Two arms hold the mast of the red crane to the seventh floor.
    x, y = CRANE
    for h in (37.8, 38.3):
        m.block("yellow" if h > 38 else "red", box(x - 1.3, y - 1.3, x + 1.3, y + 1.3).difference(box(x - .98, y - .98, x + .98, y + .98)), h, h + .3, under=True)
    for name, a, b in (("yellow", (x + 1.2, y + 1.1, 38.45), (-15.2, 4.6, 36.9)), ("red", (x + 1.2, y + .8, 37.9), (-15.6, 3.6, 36.6)), ("red", (x + 1.2, y - 1, 37.9), (-19.2, -1.5, 36.4))):
        m.bar(name, a, b, .4, h=.45)

    def foot(m, far):
        m.block("concrete", box(SECOND[0] - 2.1, SECOND[1] - 2.1, SECOND[0] + 2.1, SECOND[1] + 2.1), 4.5, 6.6)
    crane(m, SECOND, 6.6, 61.3, (.9, .42), 68, 11, far, foot)


# ---- The ground and the hoarding.
def hoarding(m, far):
    """Grey panels, each in a frame. Its line follows the ground, so the top slopes with it."""
    # The simple file leaves out points on the straight parts.
    line = [np.array(q) for i, q in enumerate(FENCE) if not (far and (0 < i < 10 or 24 < i < 28) and i % 2)]
    if s.LinearRing([q[:2] for q in line]).is_ccw:
        line = line[::-1]
    for i, (a, b) in enumerate(zip(line, line[1:] + line[:1])):
        d = (b - a)[:2] / np.linalg.norm((b - a)[:2])
        out = np.array([-d[1], d[0]])  # Clockwise, so the outside is on the left.
        # Neighbours overlap a little, so no slit opens at a corner.
        p, q = a[:2] - d * .05, b[:2] + d * .05
        if far:
            u, v = (*a[:2], a[2] - 1.2), (*b[:2], b[2] - 1.2)
            m.quad("hoarding", v, u, (*a[:2], a[2] + TALL), (*b[:2], b[2] + TALL))
            m.quad("hoarding", u, v, (*b[:2], b[2] + TALL), (*a[:2], a[2] + TALL))
            continue
        ring = s.Polygon([p + out * .06, q + out * .06, q - out * .06, p - out * .06])
        top = lambda x, y: a[2] + (b[2] - a[2]) * np.clip(np.dot((x, y) - a[:2], d) / np.linalg.norm((b - a)[:2]), 0, 1) + TALL
        m.block("hoarding", ring, lambda x, y: top(x, y) - TALL - 1.2, top)
        n = max(1, round(np.linalg.norm(q - p) / 2.4))
        for j in range(n):
            f = (j + .5) / n
            c = a + (b - a) * f
            for w in (-.5, .5):
                e = c[:2] + d * w * np.linalg.norm(q - p) / n
                k = s.Polygon([e - d * .06 + out * .1, e + d * .06 + out * .1, e + d * .06 - out * .02, e - d * .06 - out * .02])
                m.block("hoarding", k, c[2] - .3, c[2] + TALL - .02)
            # Props behind the panels.
            if j % 2:
                m.bar("yellow", (*(c[:2] - out * .1), c[2] + 2.6), (*(c[:2] - out * 1.9), c[2] + .1), .12, 3)
        for up in (.12, 2.4, TALL - .1):
            m.bar("hoarding", (*(p + out * .1), a[2] + up), (*(q + out * .1), b[2] + up), .1, h=.14)
        if i % 2:  # Small white lamps on the top.
            c = (a + b) / 2
            m.block("sheet", box(c[0] - .2, c[1] - .12, c[0] + .2, c[1] + .12), c[2] + TALL, c[2] + TALL + .14)


def ground(m, far):
    """A slab closes the hole of the old basement. It slopes with the ground round it, from 6.2 m in the south to 4.6 m in the north."""
    slope = lambda x, y: 5.38 - .0285 * y
    a = np.arange(12 if far else 32) * 2 * np.pi / (12 if far else 32)
    disc = s.Polygon([(24.9 * np.cos(q), -.3 + 27.9 * np.sin(q)) for q in a]).intersection(s.Polygon([q[:2] for q in FENCE]).buffer(-.3))
    m.block("concrete", disc, DEEP, slope)


def yard(m):
    """What stands behind the hoarding. From the air in July it is full of pale things, so all of this is a guess."""
    def turned(x, y, w, d, degrees):
        q = np.radians(degrees)
        r = np.array([[np.cos(q), np.sin(q)], [-np.sin(q), np.cos(q)]])
        return s.Polygon(np.array([(-w, -d), (w, -d), (w, d), (-w, d)]) / 2 @ r + (x, y))
    # Site cabins of 7.2 by 2.5 by 2.6 m, as elsewhere in the map.
    for x, y, t in ((28.2, 2.5, 88), (28, -5.2, 84), (-23.5, -14.5, -49), (-28.4, -9, -49)):
        c = turned(x, y, 7.2, 2.5, t)
        m.block("sheet", c, 4.8, 8.2)
        m.block("steel", c.buffer(.06, join_style="mitre"), 5.6, 5.8)
        q = np.array(s.geometry.polygon.orient(c).exterior.coords)
        for i in (0, 2):
            u, v = q[i], q[i + 1]
            d = (v - u) / np.linalg.norm(v - u)
            o = np.array([d[1], -d[0]]) * .04
            for f in (.35, .68):
                k, w = u + (v - u) * f + o, u + (v - u) * (f + .2) + o
                m.quad("screen", (*k, 6.6), (*w, 6.6), (*w, 7.6), (*k, 7.6))
    # A container by the river side, stacks of beams and boards, and bags.
    m.block("yellow", turned(-25, 38.6, 6, 2.4, -27), 4.2, 7.1)
    for x, y, t, name, h in ((-16, 35, -27, "rust", 5.5), (-9, 31.6, -27, "steel", 5.4), (-34.5, 9, 0, "rust", 6), (24.5, 14, -27, "yellow", 5.9), (-20, 30, 20, "steel", 5.3), (16, -24.3, 20, "rust", 6.9), (20.8, -20.5, 40, "sheet", 7)):
        m.block(name, turned(x, y, 3.6, 1.4, t), 4, h)
        m.block(name, turned(x + .3, y + .2, 3, .8, t + 4), h, h + .35)
    # Light masts, orange in the photo.
    for x, y in ((-20, 14.5), (-31.4, 43.2)):
        m.bar("red", (x, y, 4), (x, y, 10.4), .24, 4, True)
        m.block("sheet", box(x - .1, y - .5, x + .9, y + .5), 9.7, 10.2, under=True)
        for q in range(4):
            a = np.pi / 2 * q + .4
            m.bar("sheet", (x, y, 7), (x + 1.1 * np.cos(a), y + 1.1 * np.sin(a), 6.3), .1, 3)


for far in (False, True):
    m = Site(MATERIALS)
    floors(m, far)
    columns(m, far)
    core(m, far)
    cranes(m, far)
    hoarding(m, far)
    ground(m, far)
    if not far:
        yard(m)
    m.save(Path(__file__).with_name("old-city-hall-far.glb" if far else "old-city-hall.glb"))
