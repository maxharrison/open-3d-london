"""The way to HMS Belfast: the pavilion on its piles, the footbridge to the deck and the two timber dolphins that hold her.
Points are easting less 533000, northing less 180000 and metres above sea level.
The plan comes from OSM way/203708831, 203708833, 203708837 and 1184231799. The heights come from the 1 m survey, the
bars, piles and posts from the photos.
"""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

ORIGIN = np.array([290, 330])
MATERIALS = {"white": (0x949B9C, .1, .55), "grey": (0x565C61, .1, .6), "navy": (0x1D2430, .05, .5), "glass": (0x4E6468, .1, .15),
             "timber": (0x2F2A26, 0, .9), "rust": (0x46392F, .05, .85), "canvas": (0x9C9588, 0, .8), "deck": (0x66625E, 0, .85)}
DEEP = -7
# The middle of the bridge: from the pavilion to the bend and to the side of the ship. The deck rises on the way.
START, BEND, SHIP = np.array([257.3, 316.2]), np.array([322.2, 319.35]), np.array([329.35, 345.75])
LINK, TURN, TOP, QUARTER = 6.2, 6.85, 8.4, 7.72
AHEAD = np.array([-.96662686, .25618845])
PORT = np.array([-AHEAD[1], AHEAD[0]])


class Works(Model):
    def bar(self, name, a, b, w=.12, n=4, ends=False):
        """A round bar with n sides."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, [0, 0, 1] if abs(d[2]) < .8 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        q = np.arange(n) * 2 * np.pi / n + np.pi / n
        ring = (np.cos(q)[:, None] * u + np.sin(q)[:, None] * v) * w / 2 / np.cos(np.pi / n)
        t = []
        for i in range(n):
            j = (i + 1) % n
            t += [[a + ring[i], a + ring[j], b + ring[j]], [a + ring[i], b + ring[j], b + ring[i]]]
        if ends:
            t += [[b + ring[0], b + ring[i], b + ring[i + 1]] for i in range(1, n - 1)] + [[a + ring[0], a + ring[i + 1], a + ring[i]] for i in range(1, n - 1)]
        self.lay(name, t)

    def lay(self, name, t):
        t = np.asarray(t, float).reshape(-1, 3, 3)
        self.add(name, np.stack([t[..., 0] - ORIGIN[0], t[..., 2], ORIGIN[1] - t[..., 1]], -1))

    def solid(self, name, ring, low, high, top=None):
        """A block on a ring of plan points. low and high are one height, or one for each point."""
        ring = np.array(ring, float)
        n = len(ring)
        low, high = (np.broadcast_to(np.asarray(h, float), n) for h in (low, high))
        if not s.LinearRing(ring).is_ccw:
            ring, low, high = ring[::-1], low[::-1], high[::-1]
        a, b = np.c_[ring, low], np.c_[ring, high]
        for i in range(n):
            j = (i + 1) % n
            self.lay(name, [[a[i], a[j], b[j]], [a[i], b[j], b[i]]])
        self.lay(top or name, [[b[0], b[i], b[i + 1]] for i in range(1, n - 1)])
        self.lay(name, [[a[0], a[i + 1], a[i]] for i in range(1, n - 1)])


def strip(a, b, t0, t1):
    """The ring between two lines beside the way from a to b. t is the distance to the left."""
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    return [a + n * t0, b + n * t0, b + n * t1, a + n * t1]


def bridge(m, far):
    """Two trusses of thin tubes with the deck between them."""
    half, tall = 1.25, 1.3
    # The left edge turns the inner corner of the bend.
    out = BEND + np.array([.2, -.2])
    for a, b, h0, h1 in ((START, BEND, LINK, TURN), (BEND, SHIP, TURN, TOP)):
        n = max(2, round(np.linalg.norm(b - a) / 1.5))
        ring = strip(a, b, -half, half)
        m.solid("grey" if not far else "white", ring, [h - .35 for h in (h0, h1, h1, h0)], (h0, h1, h1, h0), "deck")
        d = (b - a) / np.linalg.norm(b - a)
        left = np.array([-d[1], d[0]])
        for way in (1, -1):
            # Each truss stops short at the bend on the inner side.
            inner = way > 0
            cut = half + .1 if inner else -(half + .1)
            f0, f1 = (0, 1 - cut * .9 / np.linalg.norm(b - a)) if a is START else (cut * .9 / np.linalg.norm(b - a), 1)
            if a is START and way < 0:
                f0 = 6.4 / np.linalg.norm(b - a)  # The way from the quay comes in here.
            p = [np.array([*(a + (b - a) * f + left * way * half), h0 + (h1 - h0) * f]) for f in (f0, f1)]
            if far:
                m.solid("white", strip(p[0][:2], p[1][:2], -.12, .12), [q[2] - .35 for q in (p[0], p[1], p[1], p[0])], [q[2] + tall - .1 for q in (p[0], p[1], p[1], p[0])])
                continue
            for h, w in ((-.3, .2), (.1, .12), (tall, .15)):
                m.bar("white", p[0] + [0, 0, h], p[1] + [0, 0, h], w)
            m.bar("white", p[0] + [0, 0, .7], p[1] + [0, 0, .7], .1, 3)
            for i in range(n):
                q, r = p[0] + (p[1] - p[0]) * i / n, p[0] + (p[1] - p[0]) * (i + 1) / n
                m.bar("white", q + [0, 0, -.3], (q + r) / 2 + [0, 0, tall], .1, 3)
                m.bar("white", (q + r) / 2 + [0, 0, tall], r + [0, 0, -.3], .1, 3)
                m.bar("white", q + [0, 0, -.3], q + [0, 0, tall], .1, 3)
    # The corner of the deck at the bend.
    m.solid("grey", [BEND + p for p in ((-1.4, -1.25), (1.35, -1.25), (1.55, 1.1), (-1.2, 1.25))], TURN - .36, TURN - .005, "deck")
    # A pair of tubes with a concrete head near the pavilion, and a braced tower at the bend.
    c = START + (BEND - START) * .3
    h = LINK + (TURN - LINK) * .3 - .35
    m.solid("canvas", [c + p for p in ((-.45, -1.7), (.45, -1.7), (.45, 1.7), (-.45, 1.7))], h - .6, h)
    for q in (-1.2, 1.2):
        m.bar("rust", (*(c + [0, q]), DEEP), (*(c + [0, q]), h - .5), .55, 4 if far else 8)
    c = BEND + [-.6, .3]
    corners = [np.array([*(c + p), DEEP]) for p in ((-1.1, -1.1), (1.1, -1.1), (1.1, 1.1), (-1.1, 1.1))]
    for p, q in zip(corners, corners[1:] + corners[:1]):
        m.bar("timber", p, [*p[:2], TURN - .35], .35)
        if not far:
            for lo, hi in ((.6, 3.4), (3.4, 6.2)):
                m.bar("timber", [*p[:2], lo], [*q[:2], hi], .16)
                m.bar("timber", [*q[:2], lo], [*p[:2], hi], .16)
                m.bar("timber", [*p[:2], hi], [*q[:2], hi], .2)


def landing(m, far):
    """Steps from the end of the bridge down to the deck of the ship. The frame is t metres in from her side."""
    at = lambda along, t: SHIP - AHEAD * along - PORT * t
    ring = lambda a0, a1, t0, t1: [at(a0, t0), at(a1, t0), at(a1, t1), at(a0, t1)]
    m.solid("grey", ring(-1.25, 1.25, -.5, .8), QUARTER - .15, TOP, "deck")
    if far:
        q = [at(-1.25, .8), at(1.25, .8), at(1.25, 2.8), at(-1.25, 2.8)]
        m.solid("grey", q, QUARTER - .15, (TOP, TOP, QUARTER, QUARTER), "deck")
    else:
        for i in range(3):
            m.solid("grey", ring(-1.25, 1.25, .8 + i * .3, 1.1 + i * .3), QUARTER - .15, TOP - (i + 1) * (TOP - QUARTER) / 4, "deck")
    for a in (-1.25, 1.25):
        for t0, t1, h0, h1 in ((-.6, .8, TOP, TOP), (.8, 2.0 if not far else 2.8, TOP, QUARTER)):
            p, q = at(a, t0), at(a, t1)
            if far:
                m.solid("white", strip(p, q, -.1, .1), QUARTER - .15, (h0 + 1.1, h1 + 1.1, h1 + 1.1, h0 + 1.1))
            else:
                for h in (.55, 1.1):
                    m.bar("white", (*p, h0 + h), (*q, h1 + h), .1)
                m.bar("white", (*q, h1), (*q, h1 + 1.1), .1)


def dolphin(m, c, far):
    """A timber frame on raking piles beside the ship. The posts on the ship's side stand up above it."""
    top = 6.05
    at = lambda a, t: np.array(c) + AHEAD * a + PORT * t  # PORT points away from the ship.
    ring = lambda a0, a1, t0, t1: [at(a0, t0), at(a1, t0), at(a1, t1), at(a0, t1)]
    w = 3.15
    for t in (-2.9, -.1, 2.7):
        m.solid("timber", ring(-w, w, t - .2, t + .2), top - .45, top)
    for a in (-w + .2, 0, w - .2):
        m.solid("timber", ring(a - .2, a + .2, -3.1, 2.9), top - .75, top - .3)
    rake = {-2.9: 0, -.1: .4, 2.7: 1.5}
    spots = [(a, t) for t in rake for a in ((-2.9, -1, 1, 2.9) if not far else (-2.9, 2.9))]
    for a, t in spots:
        lean = a * .18 if t > -1 else 0
        m.bar("timber", (*at(a + lean, t + rake[t]), DEEP), (*at(a, t), top - .3), .42, 4 if far else 6)
    if far:
        return
    for a in (-2.9, -1.5, 0, 1.5, 2.9):
        m.bar("timber", (*at(a, -3.25), DEEP), (*at(a, -3.25), top + 1.1), .36, 6, True)
    low, high = 1.2, top - .6
    for t in rake:
        x = lambda a, h: (*at(a * (1 + (.18 if t > -1 else 0) * (top - h) / (top - DEEP)), t + rake[t] * (top - h) / (top - DEEP)), h)
        for a, b in ((-2.9, 2.9), (2.9, -2.9)):
            m.bar("timber", x(a, low), x(b, high), .26)
        m.bar("timber", x(-2.9, 3.5), x(2.9, 3.5), .3)
    for a in (-2.9, 2.9):
        x = lambda t, h: (*at(a * (1 + (.18 if t > -1 else 0) * (top - h) / (top - DEEP)), t + np.interp(t, (-2.9, -.1, 2.7), (0, .4, 1.5)) * (top - h) / (top - DEEP)), h)
        m.bar("timber", x(-2.9, low), x(2.7, high), .26)
        m.bar("timber", x(2.7, low), x(-2.9, high), .26)
        m.bar("timber", x(-2.9, 3.5), x(2.7, 3.5), .3)


# The corners of the pavilion, from way/1184231799: south west, south east, north east and north west.
SW, SE, NE, NW = (np.array(p) for p in ((241.86, 307.21), (254.39, 304.13), (257.69, 317.78), (245.16, 320.79)))
FLOOR, ROOF = 5.9, 9.8


def inside(x, y):
    """A point of the pavilion. x and y go from 0 to 1, to the east and to the north."""
    return SW + (SE - SW) * x + (NW - SW) * y


def pavilion(m, far):
    """Glass towards the river, grey walls to the west and a bar on the terrace on the roof."""
    room = lambda x0, x1, y0, y1: [inside(*p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    m.solid("grey", room(0, 1, 0, 1), FLOOR - .7, FLOOR, "deck")
    m.solid("grey", room(.03, .97, .02, .96), FLOOR, ROOF - .7)
    m.solid("grey", room(-.01, 1.02, -.01, 1.02), ROOF - .75, ROOF, "deck")
    if far:
        m.solid("grey", room(.03, .97, .02, .96), DEEP, FLOOR - .7)
        for a, b in (((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0)), ((0, 0), (0, .78))):
            p, q = inside(*a), inside(*b)
            m.solid("white", strip(p, q, -.2, 0), ROOF, ROOF + 1.1)
    else:
        for (a, b), n, y0 in ((((.05, .965), (.965, .965)), 9, .5), (((.975, .95), (.975, .25)), 8, .5), (((.96, .012), (.1, .012)), 6, .6)):
            p, q = inside(*a), inside(*b)
            for i in range(n):
                u, v = p + (q - p) * (i + .06) / n, p + (q - p) * (i + .94) / n
                m.solid("glass", strip(u, v, 0, .1), FLOOR + .15, ROOF - .9)
        # The rail of the terrace. Its panes are clear, so only the bars are drawn.
        for a, b, n in (((0, 1), (1, 1), 6), ((1, 1), (1, 0), 6), ((1, 0), (0, 0), 6), ((0, 0), (0, .78), 5)):
            p, q = inside(*a), inside(*b)
            m.bar("white", (*p, ROOF + 1.1), (*q, ROOF + 1.1), .1)
            for i in range(n + 1):
                u = p + (q - p) * i / n
                m.bar("white", (*u, ROOF), (*u, ROOF + 1.1), .1)
            for h in (.35, .7):
                m.bar("white", (*p, ROOF + h), (*q, ROOF + h), .1, 3)
        # Steel piles stand close together under the edge.
        for a, b, n in (((0, 1), (1, 1), 12), ((1, 1), (1, .2), 12), ((0, .3), (0, 1), 10)):
            p, q = inside(*a), inside(*b)
            p, q = p + (inside(.5, .5) - p) * .03, q + (inside(.5, .5) - q) * .03
            for i in range(n + 1):
                u = p + (q - p) * i / n
                m.bar("rust", (*u, DEEP), (*u, FLOOR - .7), .35, 6)
        for y in (.3, .65):
            for x in (.25, .5, .75):
                m.bar("rust", (*inside(x, y), DEEP), (*inside(x, y), FLOOR - .7), .35, 6)
        for x, y in ((.55, .45), (.75, .45), (.55, .2), (.75, .2), (.9, .32), (.3, .12)):
            u = inside(x, y)
            m.bar("white", (*u, ROOF), (*u, ROOF + .75), .1)
            m.solid("canvas", [u + p for p in ((-.45, -.45), (.45, -.45), (.45, .45), (-.45, .45))], ROOF + .72, ROOF + .78)
    # The bar, way/1184231798, and the canopy beside it.
    m.solid("navy", [(246.28, 315.4), (250.22, 314.31), (248.89, 308.72), (244.75, 309.74)], ROOF, 12.9)
    c = [inside(*p) for p in ((.52, .98), (.98, .98), (.98, .74), (.52, .74))]
    m.solid("canvas", c, (12.3, 12.7, 12.7, 12.3), (12.42, 12.82, 12.82, 12.42))
    if not far:
        for p in c:
            u = p + (sum(c) / 4 - p) * .06
            m.bar("white", (*u, ROOF), (*u, 12.4), .12)
    # The stairs to the terrace, way/1453770435, start on the quay in the south.
    a, b = np.array([240.75, 307.55]), np.array([243.0, 316.4])
    d = (b - a) / np.linalg.norm(b - a)
    run = np.linalg.norm(b - a)
    low, steps = 5.0, 27
    if far:
        m.solid("grey", strip(a, b, -.75, .75), (low - .3, ROOF - .5, ROOF - .5, low - .3), (low, ROOF, ROOF, low), "deck")
    else:
        for i in range(steps):
            p, q = a + d * run * i / steps, a + d * run * (i + 1) / steps
            h = low + (ROOF - low) * (i + 1) / steps
            m.solid("grey", strip(p, q, -.75, .75), h - .4, h, "deck")
    m.solid("grey", [b + d * -.05 + p for p in (np.array([-d[1], d[0]]) * .75, np.array([d[1], -d[0]]) * .85, np.array([d[1], -d[0]]) * .85 + d * 1.6, np.array([-d[1], d[0]]) * .75 + d * 1.6)], ROOF - .4, ROOF, "deck")
    for way in (.75, -.75):
        n = np.array([-d[1], d[0]]) * way
        p, q, e = a + n, b + n, b + n + d * 1.55
        parts = [(p, q, low, ROOF), (q, e, ROOF, ROOF)] if way > 0 else [(p, q, low, ROOF)]
        if way > 0:
            parts.append((e, e - 2 * n, ROOF, ROOF))
        for u, v, h0, h1 in parts:
            if far:
                m.solid("white", strip(u, v, -.08, .08), (h0 - .3, h1 - .4, h1 - .4, h0 - .3), (h0 + 1.05, h1 + 1.05, h1 + 1.05, h0 + 1.05))
            else:
                for h in (.35, .7):
                    m.bar("white", (*u, h0 + h), (*v, h1 + h), .1, 3)
                k = max(1, round(np.linalg.norm(v - u) / 1.5))
                for i in range(k + 1):
                    m.bar("white", (*(u + (v - u) * i / k), h0 + (h1 - h0) * i / k), (*(u + (v - u) * i / k), h0 + (h1 - h0) * i / k + 1.05), .1, 3)
                m.bar("white", (*u, h0 + 1.05), (*v, h1 + 1.05), .1)
    for h, f in ((7.3, .5), (9.3, .97)):
        u = a + (b - a) * f
        m.bar("rust", (*u, 2), (*u, h - .3), .3)


def link(m, far):
    """Steps from the walk by the river over the edge of the wall, and the deck beside the pavilion to the bridge."""
    a, b = np.array([259.55, 303.0]), np.array([262.25, 315.3])
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    low = 5.08
    foot = a - d * 2.1
    m.solid("grey", strip(a, b, -1.25, 1.25), LINK - .4, LINK, "deck")
    if far:
        m.solid("grey", strip(foot, a, -1.25, 1.25), low - 2.1, (low, LINK, LINK, low), "deck")
    else:
        for i in range(6):
            m.solid("grey", strip(foot + d * .35 * i, foot + d * .35 * (i + 1), -1.25, 1.25), low - 2.1, low + (i + 1) * (LINK - low) / 6, "deck")
    # The deck between the link, the pavilion and the bridge.
    corner = [np.array(p) for p in ((257.2, 314.9), (263.6, 315.15), (263.6, 317.75), (257.6, 317.5))]
    m.solid("grey", corner, LINK - .41, LINK - .005, "deck")
    for way in (1.25, -1.25):
        end = b if way < 0 else b - d * .6
        for u, v, h0, h1 in ((foot + n * way, a + n * way, low, LINK), (a + n * way, end + n * way, LINK, LINK)):
            if far:
                m.solid("white", strip(u, v, -.1, .1), (h0 - .4,) * 4, (h0 + 1.1, h1 + 1.1, h1 + 1.1, h0 + 1.1))
                continue
            k = max(1, round(np.linalg.norm(v - u) / 1.6))
            for h in (.4, .75, 1.1):
                m.bar("white", (*u, h0 + h), (*v, h1 + h), .1)
            for i in range(k + 1):
                p = u + (v - u) * i / k
                m.bar("white", (*p, h0 + (h1 - h0) * i / k), (*p, h0 + (h1 - h0) * i / k + 1.1), .1)
    for u, v in (((257.0, 314.95), (260.2, 315.08)),):
        u, v = np.array(u), np.array(v)
        if far:
            m.solid("white", strip(u, v, -.1, .1), LINK - .4, LINK + 1.1)
        else:
            for h in (.4, .75, 1.1):
                m.bar("white", (*u, LINK + h), (*v, LINK + h), .1)
    for f in (.35, .75):
        for q in (-1, 1):
            p = a + (b - a) * f + n * q
            m.bar("rust", (*p, DEEP), (*p, LINK - .4), .35, 4 if far else 6)


for far in (False, True):
    m = Works(MATERIALS)
    bridge(m, far)
    landing(m, far)
    for i, c in enumerate((((277.24, 350.32)), ((212.05, 368.24)))):
        dolphin(m, c, far)
    pavilion(m, far)
    link(m, far)
    m.save(Path(__file__).with_name("hms-belfast-brow-far.glb" if far else "hms-belfast-brow.glb"))
