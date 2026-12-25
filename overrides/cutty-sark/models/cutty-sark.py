"""The Cutty Sark in her dry dock at Greenwich.
The ship frame is s metres forward from the stern, t metres to port and h metres above the ground.
The heights and spar lengths come from eight photos, fitted together on the OSM outlines of the hull and the canopy.
"""
from pathlib import Path

import numpy as np
import shapely as s
from scipy.interpolate import PchipInterpolator

from kit import Model

ORIGIN = np.array([538307, 177867])
MATERIALS = {"black": (0x15181D, .1, .5), "white": (0xDFE2E2, 0, .55), "wood": (0x6A4634, 0, .6),
             "gold": (0xCB9A42, .35, .4), "deck": (0xA39580, 0, .85), "steel": (0x858D92, .3, .5),
             "glass": (0x3A6E9E, .1, .15), "dark": (0x454646, .05, .45)}
# The viewer mirrors brick houses in upright glass. The real wall is dark, so it is not called glass.
# The centre line runs through the bow and stern of way/25608663, moved 0.35 m to port to halve both outlines.
AHEAD = np.array([-20.13, 64.67]) / np.hypot(20.13, 64.67)
PORT = np.array([-AHEAD[1], AHEAD[0]])
STERN = np.array([538315.35, 177835.10]) + .35 * PORT
# Way/969672514 without the repeated first point.
CANOPY = np.array([
    (285.94, 898.37), (286.12, 900.47), (286.64, 902.55), (287.42, 904.43), (288.63, 906.33), (290.18, 907.74),
    (292.28, 908.77), (294.29, 909.03), (296.57, 908.67), (298.42, 907.95), (300.22, 906.83), (301.54, 905.59),
    (303.06, 903.76), (304.23, 902.00), (305.05, 900.20), (305.90, 898.15), (324.08, 840.04), (324.55, 837.92),
    (324.85, 835.88), (324.89, 833.83), (324.76, 831.68), (324.23, 829.67), (323.43, 827.75), (322.21, 825.85),
    (320.69, 824.48), (318.63, 823.48), (316.54, 823.20), (314.46, 823.45), (312.35, 824.29), (310.52, 825.53),
    (309.03, 826.83), (307.73, 828.42), (306.67, 830.09), (305.68, 832.03), (304.76, 834.12), (286.52, 892.40),
    (286.21, 894.23), (285.99, 896.34)]) + [538000, 177000]


def curve(points):
    """A smooth curve through (s, value) pairs, flat beyond both ends."""
    x, y = np.array(points, float).T
    f = PchipInterpolator(x, y)
    return lambda v: f(np.clip(v, x[0], x[-1]))


def place(p):
    """Ship frame to model frame."""
    p = np.asarray(p, float)
    plan = STERN - ORIGIN + p[..., :1] * AHEAD + p[..., 1:2] * PORT
    return np.stack([plan[..., 0], p[..., 2], -plan[..., 1]], -1)


class Ship(Model):
    def put(self, name, t):
        self.add(name, place(t))

    def quad(self, name, a, b, c, d):
        t = np.array([[a, b, c], [a, c, d]], float)
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        self.put(name, t[area > 2e-3])

    def loft(self, name, rows, closed=True, ends=True):
        """Join rows of points. Seen from the end of the loft, each row runs anticlockwise."""
        rows = [np.asarray(r, float) for r in rows]
        n = len(rows[0])
        for lo, hi in zip(rows, rows[1:]):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n
                self.quad(name, lo[i], lo[j], hi[j], hi[i])
        if ends:
            for r in (rows[0][::-1], rows[-1]):
                for i in range(1, n - 1):
                    if np.linalg.norm(np.cross(r[i] - r[0], r[i + 1] - r[0])) > 2e-3:
                        self.put(name, [[r[0], r[i], r[i + 1]]])

    def spar(self, name, path, n=6, ends=True):
        """A round bar along (point, radius) pairs in one straight line."""
        pts = np.array([p for p, _ in path], float)
        axis = pts[-1] - pts[0]
        axis /= np.linalg.norm(axis)
        u = np.cross(axis, [0, 0, 1] if abs(axis[2]) < .8 else [0, 1, 0])
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        a = np.arange(n) * 2 * np.pi / n
        ring = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
        self.loft(name, [p + r * ring for p, (_, r) in zip(pts, path)], ends=ends)

    def rope(self, a, b, w=.1, name="dark"):  # Lighter than tar, because no rope may be thinner than .1 m.
        """A three-sided line, open at both ends. w is its thickness."""
        self.spar(name, [(a, w * .62), (b, w * .62)], 3, False)

    def box(self, name, s0, s1, t0, t1, h0, h1):
        self.loft(name, [[(s0, t0, h), (s1, t0, h), (s1, t1, h), (s0, t1, h)] for h in (h0, h1)])

    def slab(self, name, ring, h0, h1):
        self.loft(name, [[(*p, h) for p in ring] for h in (h0, h1)])


# ---- Hull. Each level is a closed curve round the ship, with its ends, its height and its half breadth.
RAIL = curve([(0, 6.62), (4, 6.53), (8, 6.41), (14, 6.29), (20, 6.24), (30, 6.32), (38, 6.47), (45, 6.72), (50, 6.95),
              (55, 7.25), (60, 7.56), (64, 7.88), (66.6, 8.2), (69.9, 8.02)])
WHITE = curve([(0, 5.2), (8, 5.08), (14, 5), (20, 5.01), (30, 5.05), (40, 5.13), (45, 5.26), (51, 5.42), (55, 5.68),
               (60, 5.96), (64, 6.38), (66.7, 6.78), (68.5, 7.35), (69.9, 7.92)])
JOIN = curve([(2, 4.45), (4, 4.1), (8, 3.72), (14, 3.4), (20, 3.3), (33, 3.42), (44, 3.8), (55, 4.22), (63, 4.68),
              (67.5, 5.36)])
BEAM = [(5.7, 4.3), (17, 4.62), (31, 5), (43, 4.95), (54, 4.5), (60, 3.6)]
LEVELS = [  # stern, bow, height, half breadth
    (4.5, 66.6, lambda v: 0 * v + 2.4, curve([(4.5, 0), (7, 1.6), (12, 3.3), (20, 4.2), (31, 4.7), (45, 4.3), (54, 3.2), (60, 1.8), (66.6, 0)])),
    (2.3, 67.5, JOIN, curve([(2.3, 0), (3.2, .9), (5.5, 2.4), (9, 3.7), (17, 4.45), (31, 4.9), (45, 4.7), (54, 3.8), (60, 2.5), (64, 1.25), (67.5, 0)])),
    (.95, 69.9, WHITE, curve([(.95, 0), (1.05, 1.1), (1.5, 2.2), (2.6, 3.3), *BEAM, (64.4, 1.9), (67.4, .62), (69.9, 0)])),
    (0, 70, lambda v: RAIL(v) - .33, curve([(0, 0), (.12, 1.1), (.7, 2.35), (2.1, 3.5), *BEAM, (64.4, 2.05), (67, .85), (70, 0)])),
    (.3, 70, RAIL, curve([(.3, 0), (.42, 1.1), (1, 2.3), (2.3, 3.4), *BEAM, (64.4, 2.15), (67, .9), (70, 0)]))]
FINE = np.r_[0, .0017, .006, .014, .028, .05, .08, .115, .16, np.linspace(.21, .76, 10), .8, .84, .875, .905, .93, .95, .965, .98, 1]
COARSE = np.r_[0, .012, .045, .115, .3, .5, .7, .84, .92, .965, 1]


def hull_grid(u):
    """Points on the port side, by level and station."""
    rows = []
    for s0, s1, height, half in LEVELS:
        v = s0 + (s1 - s0) * u
        rows.append(np.stack([v, half(v), height(v)], 1))
    return np.array(rows)


class Skin:
    """Finds points on the hull side, to lay lines and scrollwork on it."""
    def __init__(self):
        self.u = np.linspace(0, 1, 1601) ** 1.6
        self.g = hull_grid(self.u)

    def at(self, station, h, side, out=0.):
        """station is s on the white line, or minus the distance round the stern from the centre."""
        g = self.g
        q = np.interp(station, g[2, :, 0], np.arange(len(self.u)))
        i = int(min(q, len(self.u) - 2))
        p = g[:, i] + (q - i) * (g[:, i + 1] - g[:, i])
        k = int(np.clip(np.searchsorted(p[:, 2], h) - 1, 0, 3))
        f = (h - p[k, 2]) / (p[k + 1, 2] - p[k, 2])
        o = p[k] + f * (p[k + 1] - p[k])
        # Across the stern the far side of the curve is the mirror of the near one.
        before = g[k, i - 12] if i >= 12 else g[k, 12 - i] * [1, -1, 1]
        n = np.cross(p[k + 1] - p[k], g[k, min(i + 12, len(self.u) - 1)] - before)
        n /= np.linalg.norm(n)
        o = o + n * out
        return o * [1, side, 1]


def hull(m, far):
    u = COARSE if far else FINE
    g = hull_grid(u)
    for k in range(4):
        for i in range(len(u) - 1):
            a, b, c, d = g[k, i], g[k, i + 1], g[k + 1, i + 1], g[k + 1, i]
            m.quad("black", b, a, d, c)
            m.quad("black", *(p * [1, -1, 1] for p in (a, b, c, d)))
    for i in range(len(u) - 1):
        a, b = g[0, i], g[0, i + 1]
        m.quad("black", a, b, b * [1, -1, 1], a * [1, -1, 1])
        if far:
            a, b = g[4, i], g[4, i + 1]
            m.quad("deck", a * [1, -1, 1], b * [1, -1, 1], b, a)


def main_deck(v):
    return RAIL(v) - 1.2


POOP, FOCSLE = 10.5, 60.8


def decks(m):
    """The bulwarks inside, the rail and three decks of planks with dark seams."""
    v = LEVELS[4][0] + (69.7 * FINE)
    v = np.unique(np.r_[v, POOP, FOCSLE])
    v = v[v < 67.2]
    for side in (1, -1):
        outer = np.stack([v, LEVELS[4][3](v) + .07, RAIL(v)], 1) * [1, side, 1]
        for i in range(len(v) - 1):
            # The rail cap is a flat wooden strip with a lip.
            a, b = outer[i], outer[i + 1]
            inner = lambda p: np.array([p[0] + .36 * max(0, 1 - abs(p[1]) / 2) * (p[0] < 9), side * max(abs(p[1]) - .36, 0), p[2]])
            up = np.array([0, 0, .09])
            c, d = inner(b), inner(a)
            face = (lambda *q: m.quad("wood", *q)) if side < 0 else (lambda *q: m.quad("wood", *q[::-1]))
            face(a + up, b + up, c + up, d + up)
            face(a, b, b + up, a + up)
            hull_a, hull_b = a - [0, side * .1, 0], b - [0, side * .1, 0]
            face(hull_a, hull_b, b, a)
            mid = (v[i] + v[i + 1]) / 2
            low = -1.2 if POOP < mid < FOCSLE else -.12 if mid < POOP else -.45
            face(d + up, c + up, c + [0, 0, low], d + [0, 0, low])
    for s0, s1, drop, n in ((.4, POOP, .12, 5), (POOP, FOCSLE, 1.2, 15), (FOCSLE, 67, .45, 5)):
        x = np.linspace(s0, s1, n + 1)
        half = LEVELS[4][3](x) - .15
        edges = np.arange(-5.25, 5.3, .75)
        for a, b, ha, hb in zip(x, x[1:], half, half[1:]):
            bay = s.Polygon([(a, -ha), (b, -hb), (b, hb), (a, ha)])
            for lo in edges:
                for name, strip in (("deck", (lo + .04, lo + .71)), ("black", (lo - .04, lo + .04))):
                    part = bay.intersection(s.box(a, strip[0], b, strip[1]))
                    if part.area < .01:
                        continue
                    for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                        c = np.array(s.geometry.polygon.orient(t).exterior.coords)[:3]
                        m.put(name, [[(p[0], p[1], np.interp(p[0], (a, b), (RAIL(a) - drop, RAIL(b) - drop))) for p in c]])
    # The breaks of the poop and the forecastle.
    for x, drop, face in ((POOP, .12, 1), (FOCSLE, .45, -1)):
        half = LEVELS[4][3](x) - .15
        m.box("wood", min(x, x + .12 * face), max(x, x + .12 * face), -half, half, main_deck(x) - .1, RAIL(x) - drop + .03)
        for t in (-1.6, 1.6):
            for k in range(5):
                q = (k + .5) / 5
                m.box("wood", *sorted((x + face * (.15 + .8 * (1 - q)), x + face * (.45 + .8 * (1 - q)))), t - .4, t + .4,
                      main_deck(x) + q * (1.2 - drop) - .05, main_deck(x) + q * (1.2 - drop) + .02)


def band(m, skin, name, stations, height, w, out):
    """A moulding along both sides of the hull."""
    for side in (1, -1):
        rows = []
        for v in stations:
            h = height(v)
            lo, hi = skin.at(v, h - w / 2, side), skin.at(v, h + w / 2, side)
            rows.append([lo, skin.at(v, h - w / 2, side, out), skin.at(v, h + w / 2, side, out), hi])
        for a, b in zip(rows, rows[1:]):
            for i in range(3):
                q = (a[i], b[i], b[i + 1], a[i + 1])
                m.quad(name, *(q if side < 0 else q[::-1]))


def ribbon(m, skin, points, w, side, out=.07, name="gold"):
    """A flat line of carving through (station, height) points on one side."""
    p = np.array(points, float)
    d = np.gradient(p, axis=0)
    n = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    w = np.broadcast_to(w, len(p))[:, None] / 2
    lo, hi = [[skin.at(*q, side, out) for q in r] for r in (p - n * w, p + n * w)]
    for i in range(len(p) - 1):
        q = (lo[i], lo[i + 1], hi[i + 1], hi[i])
        a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        outward = skin.at(*p[i], side, .5) - skin.at(*p[i], side)
        m.quad(name, *(q if np.dot(a, outward) > 0 else q[::-1]))


def curl(c, r, a0, a1, end=.25, n=7):
    """A spiral, from radius r down to end * r."""
    a = np.radians(np.linspace(a0, a1, n))
    q = np.linspace(1, end, n) * r
    return np.stack([c[0] + q * np.cos(a), c[1] + q * np.sin(a)], 1)


GOLD_LOW = curve([(63.5, 5.7), (66.3, 6.02), (67.8, 6.62), (69, 7.15), (69.75, 7.5)])


def trim(m, skin):
    span = lambda a, b, n: np.linspace(a, b, n)
    stern = np.r_[.95, 1.0, 1.08, 1.25, 1.5, 2, 2.8, 4, 6, 9]
    rail = lambda v: RAIL(v) - .36
    band(m, skin, "white", np.r_[stern, span(13, 60, 13)], WHITE, .2, .09)
    band(m, skin, "white", span(61.4, 63.6, 3), WHITE, .2, .09)
    band(m, skin, "wood", np.r_[stern, span(13, 59.5, 13)], rail, .11, .06)
    # Bow: two gilt mouldings meet in a scroll below the figurehead (01, 09 and 22).
    band(m, skin, "gold", span(63.6, 69.75, 11), WHITE, .17, .11)
    band(m, skin, "gold", span(63.5, 69.75, 11), GOLD_LOW, .15, .1)
    for side in (1, -1):
        # The carving is one long wavy stem. At each wave a scroll fills the hollow and two leaves the crest.
        mid = lambda v: (WHITE(v) + GOLD_LOW(v)) / 2
        gap = lambda v: WHITE(v) - GOLD_LOW(v) - .14
        wave = lambda v: mid(v) + .22 * gap(v) * np.sin((v - 65.5) * 2 * np.pi / 1.1)
        ribbon(m, skin, [(v, wave(v)) for v in span(65.4, 69.3, 36)], .08, side)
        for k, v in enumerate(np.arange(65.775, 69.2, .55)):
            up = -1 if k % 2 == 0 else 1
            g = gap(v)
            ribbon(m, skin, curl((v, mid(v) + up * .16 * g), .3 * g, 90 * up + 180, 90 * up + 180 + 400 * up, .2, 12), np.linspace(.09, .05, 12), side, .1)
            for d, lean in ((-.22, -1), (.2, 1), (.02, .3)):
                w = v + d
                ribbon(m, skin, [(w, wave(w)), (w + .07 * lean, wave(w) - up * .17 * g), (w + .2 * lean, wave(w) - up * .3 * g)], [.05, .12, .02], side, .12)
        # The smaller spray on the after half.
        ribbon(m, skin, [(v, mid(v) + .07 * np.sin((v - 63.7) * 6)) for v in span(63.7, 65.1, 9)], [.05, .08, .1, .1, .1, .1, .09, .07, .04], side)
        for v, up in ((63.75, 1), (63.8, -1), (64.15, 1), (64.4, -1), (64.7, 1), (64.85, -1)):
            ribbon(m, skin, [(v, mid(v)), (v + .1, mid(v) + .12 * up), (v + .27, mid(v) + .19 * up)], [.06, .13, .03], side, .09)
        # A gilt chain of lozenges below the rail.
        x = span(61.2, 67.6, 17)
        line = RAIL(x) - .62 - .1 * (x > 66)
        plate = (x > 63.1) & (x < 65.2)
        for up in (1, -1):
            zig = np.stack([x, line + up * np.where(plate, .13, .13 * (np.arange(17) % 2))], 1)
            ribbon(m, skin, zig, .07, side, .05)
        # Portholes with brass rims.
        for v in (47, 51.5, 55.5, 59.5, 62.6):
            a = np.linspace(0, 2 * np.pi, 7)
            ribbon(m, skin, np.stack([v + .16 * np.cos(a), WHITE(v) - .72 + .16 * np.sin(a)], 1), .08, side, .04)
        stern_carving(m, skin, side)
    star = lambda r, h, n, turn=0: [(r * np.cos(a), h + r * np.sin(a)) for a in np.arange(n) * 2 * np.pi / n + turn]
    # The star and the badge on the centre line of the stern (00).
    for r, name, x in ((.42, "gold", 0), (.26, "wood", .05), (.17, "gold", .1)):
        ring = star(r, 5.98, 10)
        back = float(skin.at(0, 5.98, 1)[0])
        m.loft(name, [[(back + .2 - e, t, h) for t, h in ring[::-1]] for e in (0, .3 + x)][::-1])
    ring = [(-.5, 5.38), (.5, 5.38), (.42, 5.62), (0, 5.74), (-.42, 5.62)]
    m.loft("gold", [[(x, t, h) for t, h in ring] for x in (.7, 1)])


def stern_carving(m, skin, side):
    """A gilt rope rises from the quarter and crosses the stern, with leaves above it."""
    t = lambda x: float(np.interp(x, skin.g[2, :401, 1], skin.g[2, :401, 0]))
    across = np.r_[.35, .8, 1.3, 1.8, 2.3, 2.75, 3.1, 3.35]
    rope = [(t(x), 5.9 - .47 * (x / 3.35) ** 2.2) for x in across]
    ribbon(m, skin, rope, .16, side, .1)
    ribbon(m, skin, [(t(x), 6.13 - .47 * (x / 3.35) ** 2.2) for x in across[:7]], .08, side, .08)
    ribbon(m, skin, [(2.8, 5.45), (3.4, 5.6), (4.1, 5.58), (4.8, 5.5), (5.6, 5.42), (6.6, 5.36), (7.8, 5.26)],
           [.18, .18, .17, .15, .13, .11, .06], side, .1)
    for v, up in ((3.3, 1), (3.6, -1), (4, 1), (4.4, -1), (4.9, 1), (5.4, -1), (6, 1), (6.6, -1)):
        ribbon(m, skin, curl((v, 5.52 - .045 * (v - 3.3) + .09 * up), .2 - .02 * (v - 3), 200, 200 + 330 * up, .25, 9), .075, side, .12)
        ribbon(m, skin, [(v + .15, 5.5), (v + .4, 5.48 + .11 * up), (v + .7, 5.43 + .15 * up)], [.05, .13, .03], side, .13)
    for x in (.6, .85, 1.1, 1.35, 1.6, 1.85, 2.1):
        h = 6.03 - .47 * (x / 3.35) ** 2.2
        ribbon(m, skin, [(t(x), h - .06), (t(x + .1), h + .07), (t(x + .24), h + .1)], [.05, .1, .02], side, .12)
    ribbon(m, skin, curl((2.55, 5.55), .27, 0, 330, .8, 8), .1, side, .13)
    ribbon(m, skin, [(t(2.05), 5.72), (t(2.0), 5.5), (t(1.95), 5.33)], [.3, .2, .04], side, .1)


# ---- Masts. Each has a foot s at 10 m, the slope aft, and the heights of its parts.
MASTS = {
    "fore": dict(s=50.5, rake=.087, top=19.9, cap=24.5, tree=32, dark=35.4, truck=45.3,
                 yards=[(18.3, 12.3, .3, 1), (24.4, 10.75, .22, 0), (28.2, 9.9, .2, 1), (35.5, 7.4, .15, 0), (40.7, 5.8, .12, 0)]),
    "main": dict(s=31.7, rake=.1, top=20.4, cap=24.8, tree=32.4, dark=36, truck=49.2,
                 yards=[(18.4, 12.25, .3, 1), (24.9, 10.9, .22, 0), (28.6, 9.9, .2, 1), (36, 7.5, .15, 1), (41.5, 5.8, .12, 0), (46.1, 4.8, .1, 0)]),
    "mizzen": dict(s=15, rake=.138, top=19, cap=22.6, tree=28.2, dark=31, truck=37.8,
                   yards=[(17.2, 9.35, .21, 0), (22.1, 8.35, .17, 0), (25, 7.5, .15, 0), (31.1, 5.8, .11, 0), (34.5, 4.8, .1, 0)])}
SHROUDS = {"fore": (6, 41.8, 49.6), "main": (6, 24.9, 30.8), "mizzen": (5, 9.2, 14.2)}


def axis(k, h, ahead=0.):
    q = MASTS[k]
    return np.array([q["s"] - q["rake"] * (h - 10) + ahead, 0, h])


def rail_point(v, side, drop=0.):
    return np.array([v, side * (float(LEVELS[4][3](v)) - .1), float(RAIL(v)) - drop])


def masts(m, far):
    for k, q in MASTS.items():
        size = .8 if k == "mizzen" else 1
        low = float(RAIL(q["s"])) - 1.4
        if far:
            m.spar("white", [(axis(k, low), .43 * size), (axis(k, q["cap"]), .36 * size)], 6)
            m.spar("wood", [(axis(k, q["cap"], .1), .3), (axis(k, q["truck"]), .26)], 4)
            for h, half, r, _ in q["yards"]:
                r = max(r, .29)
                m.spar("black", [((axis(k, h)[0] + .6, -half, h), r), ((axis(k, h)[0] + .6, half, h), r)], 4)
            m.slab("black", [axis(k, q["top"])[:2] + p for p in ((-1.3, -1.8), (1.1, -1.2), (1.1, 1.2), (-1.3, 1.8))], q["top"] - .3, q["top"] + .3)
            continue
        m.spar("white", [(axis(k, low), .43 * size), (axis(k, q["top"]), .37 * size), (axis(k, q["cap"]), .3 * size)], 10)
        m.spar("white", [(axis(k, q["top"] - .5, .62), .24 * size), (axis(k, q["cap"], .62), .24 * size)], 8)
        m.spar("wood", [(axis(k, q["cap"] - .1, .55), .24 * size), (axis(k, q["tree"] + .3, .5), .21 * size)], 8)
        m.spar("white", [(axis(k, q["tree"] - .3, .1), .2 * size), (axis(k, q["dark"], .1), .17 * size)], 8)
        m.spar("white", [(axis(k, q["tree"] - .5, .5), .2 * size), (axis(k, q["dark"], .5), .17 * size)], 8)
        m.spar("wood", [(axis(k, q["dark"] - .1, .4), .17 * size), (axis(k, q["truck"], .3), .09)], 6)
        m.spar("gold", [(axis(k, q["truck"], .3), .06), (axis(k, q["truck"] + .15, .3), .17), (axis(k, q["truck"] + .4, .3), .05)], 6)
        # The cap that joins the two spars, bands on the lower mast, and the brackets under the top.
        c = axis(k, q["cap"])
        m.box("white", c[0] - .4, c[0] + .95, -.38, .38, c[2] - .2, c[2] + .12)
        for h in np.linspace(low + 3.4, q["top"] - 2.4, 3):
            m.spar("white", [(axis(k, h), .47 * size), (axis(k, h + .16), .47 * size)], 10)
        top(m, k, q, size)
        for i, (h, half, r, booms) in enumerate(q["yards"]):
            yard(m, k, h, half, r, booms, i)


def top(m, k, q, size):
    """The half-round platform on the lower mast, and the crosstrees above it."""
    c, h = axis(k, q["top"]), q["top"]
    a = np.linspace(-100, 100, 9) * np.pi / 180
    ring = [(c[0] + .2 + 1.5 * size * np.cos(x), c[1] + 1.95 * size * np.sin(x)) for x in a] + [(c[0] - 1.5 * size, 1.7 * size), (c[0] - 1.5 * size, -1.7 * size)]
    m.slab("black", ring, h - .1, h + .1)
    inner = [(c[0] + (x - c[0]) * .8, y * .8) for x, y in ring]
    m.slab("deck", inner, h + .1, h + .13)
    for side in (1, -1):
        m.spar("white", [((c[0] - 1.1 * size, side * .4, h - .18), .12), ((c[0] + 1.3 * size, side * .4, h - .18), .12)], 4)
        m.spar("white", [((c[0], side * .3, h - 1.3), .12), ((c[0] + .1, side * 1.5 * size, h - .15), .09)], 4)
        # Futtock shrouds under the edge of the top.
        for d in (-.9, -.3, .3):
            m.rope(axis(k, h - 1.9) + [0, side * .35, 0], (c[0] + d * size, side * 1.75 * size, h))
        m.rope((c[0] - 1.4 * size, side * 1.55 * size, h + .1), (c[0] - 1.4 * size, side * 1.55 * size, h + 1.0))
    m.rope((c[0] - 1.4 * size, 1.55 * size, h + 1), (c[0] - 1.4 * size, -1.55 * size, h + 1))
    c, h = axis(k, q["tree"]), q["tree"]
    for d in (-.45, .75):
        m.spar("white", [((c[0] + d, -1.3 * size, h), .09), ((c[0] + d, 1.3 * size, h), .09)], 4)
    for side in (1, -1):
        m.spar("white", [((c[0] - .8, side * .32, h - .1), .1), ((c[0] + 1.1, side * .32, h - .1), .1)], 4)
        m.spar("white", [((c[0] - .4, side * .3, h + .05), .07), ((c[0] - 2.3 * size, side * 1.7 * size, h + .1), .06)], 4)


def yard(m, k, h, half, r, booms, i):
    x = axis(k, h)[0] + (.95 if i < 3 else .75)
    at = lambda t, up=0., on=0.: np.array([x + on, t, h + up])
    m.spar("black", [(at(-half), .4 * r), (at(-.55 * half), .85 * r), (at(0), r), (at(.55 * half), .85 * r), (at(half), .4 * r)], 6)
    m.spar("black", [(at(0), .12), (axis(k, h), .12)], 4)
    for side in (1, -1):
        # The rope that people stand on hangs below the yard.
        foot = [at(side * half * f, -d) for f, d in ((.96, .1), (.66, .62), (.33, .62), (.04, .3))]
        for a, b in zip(foot, foot[1:]):
            m.rope(a, b, .1, "deck")
        if booms:
            lift = .1 if i == 0 else .32
            a, b = at(side * half * .42, lift, .42 if i == 0 else .05), at(side * half * 1.2, lift, .42 if i == 0 else .05)
            c = a + .86 * (b - a)
            m.spar("gold", [(a, .1), (c, .085)], 5)
            m.spar("black", [(c, .085), (b, .06)], 5)
            for f in (.55, .97):
                m.box("black", x - .05, x + .5, *sorted((side * half * f - .05, side * half * f + .05)), h - .1, h + lift + .12)


def rigging(m):
    for k, q in MASTS.items():
        n, a, b = SHROUDS[k]
        size = .8 if k == "mizzen" else 1
        feet = np.linspace(b, a, n)
        for side in (1, -1):
            head = axis(k, q["top"] + .3) + [0, side * .25, 0]
            for v in feet:
                foot = rail_point(v, side, .1)
                m.rope(foot, head, .11)
                # The lower end, with its deadeyes and white seizing.
                d = head - foot
                m.spar("black", [(foot + d * .02, .13), (foot + d * .035, .13)], 4)
                m.spar("white", [(foot + d * .1, .085), (foot + d * .118, .085)], 4)
            lo, hi = rail_point(feet[0], side, .1), rail_point(feet[-1], side, .1)
            m.rope(lo + .09 * (head - lo), hi + .09 * (head - hi), .1)
            for f in np.arange(.14, .97, .045):
                m.rope(lo + f * (head - lo), hi + f * (head - hi), .1)
            # Topmast shrouds from the edge of the top to the crosstrees.
            c = axis(k, q["top"] + .1)
            tip = axis(k, q["tree"] - .1, .4) + [0, side * .2, 0]
            low = [c + [d * size, side * 1.8 * size, 0] for d in (.55, -.05, -.65, -1.25)]
            for p in low:
                m.rope(p, tip)
            for f in np.arange(.08, .9, .08):
                m.rope(low[0] + f * (tip - low[0]), low[-1] + f * (tip - low[-1]))
            # Topgallant shrouds from the crosstrees.
            c = axis(k, q["tree"])
            for d in (.75, -.45):
                m.rope(c + [d, side * 1.25 * size, 0], axis(k, q["yards"][-2][0] + .5, .35))
            # Backstays to the rail behind the shrouds.
            for j, h in enumerate((q["tree"], q["tree"] + .2, q["dark"] + .4, q["yards"][-2][0] + .6, q["truck"] - .6)):
                m.rope(rail_point(max(a - .9 - .85 * j, 1.2), side, .1), axis(k, h, .3))
            # Lifts from the yardarms up to the mast.
            for i, (h, half, r, _) in enumerate(q["yards"]):
                up = (q["cap"], q["cap"] + .4, q["tree"], q["dark"] + 1.5, q["truck"] - 1, q["truck"] - .3)[i]
                up = max(up, h + 2.2) if h + 2.2 < q["truck"] else q["truck"] - .1
                m.rope((axis(k, h)[0] + .8, side * half * .95, h), axis(k, up, .3), .1, "deck")
    # Fore and aft stays. In 20 and 22 the lowest pair comes down behind the bowsprit cap.
    f, a, z = "fore", "main", "mizzen"
    for t in (-.25, .25):
        m.rope(axis(f, 20.6) + [0, t, 0], (71.6, t, 10.7), .13)
        m.rope(axis(a, 20.8) + [0, t, 0], (54, 3.2 * t, main_deck(54) + .2), .13)
        m.rope(axis(z, 19.4) + [0, t, 0], (34, 2 * t, main_deck(34) + .2), .12)
        m.rope(axis(f, 31.8) + [0, t, 0], (78, .7 * t, 12.6), .11)
        m.rope(axis(a, 32) + [0, t, 0], axis(f, 20.2) + [0, t, 0], .11)
        m.rope(axis(z, 27.9) + [0, t, 0], axis(a, 20.6) + [0, t, 0], .1)
    for k, h, to in ((f, 34.9, (78.3, 0, 12.7)), (f, 39, (82.7, 0, 14.2)), (f, 40.4, (83, 0, 14.3)), (f, 45, (83.6, 0, 14.6)),
                     (a, 35.6, axis(f, 24.6)), (a, 40.5, axis(f, 32.2)), (a, 45.3, axis(f, 35.5)), (a, 48.9, axis(f, 44.6)),
                     (z, 30.6, axis(a, 25)), (z, 34, axis(a, 28)), (z, 37.4, axis(a, 32.6))):
        m.rope(axis(k, h, .35), to)
    # Braces turn the yards. They lead aft, and those of the mizzen lead forward.
    lead = {f: [(33, 7), (30.6, 20.4), (30.6, 24), (30.3, 31), (30, 35.8)],
            a: [(3, 6.4), (14, 18.6), (14, 22.2), (13, 27.6), (12.4, 30.6), (12, 34)],
            z: [(31, 8.4), (30.4, 20.5), (30.2, 24.4), (29.4, 32), (29, 35)]}
    for k, ends in lead.items():
        for (h, half, _, _), (v, to) in zip(MASTS[k]["yards"], ends):
            for side in (1, -1):
                end = rail_point(v, side) if to < 9 else (v, side * .3, to)
                m.rope((axis(k, h)[0] + .7, side * half * .96, h), end, .1, "deck")
    # Under the bowsprit: the white strut and the chains that hold the jib boom down.
    foot = np.array([74.2, 0, 6.8])
    m.spar("white", [((72.95, 0, 9.5), .09), (foot, .06)], 5)
    for t in (-1, 1):
        for x, h in ((78.1, 12.1), (80.6, 13), (83.2, 14)):
            m.rope(foot + [0, .1 * t, .15], (x, .12 * t, h), .1)
        for h in (.1, .7):
            m.rope(foot + [0, .1 * t, h], (67.4, .75 * t, 6.55 + .3 * h), .1)
        # Guys spread from the jib boom to the catheads.
        for x, h in ((78.1, 12.3), (83.2, 14.1)):
            m.rope((x, .15 * t, h), (62.5, 2.9 * t, 7.6), .1)


def bowsprit(m, far):
    boom = lambda x, up=0.: np.array([x, 0, 10.5 + .341 * (x - 72.6) + up])
    if far:
        m.spar("white", [(boom(65.8, -.35), .62), (boom(73, -.35), .5)], 6)
        m.spar("wood", [(boom(73, 0), .3), (boom(84.4), .26)], 4)
        return
    m.spar("white", [(boom(65.6, -.78), .42), (boom(70, -.72), .46), (boom(72.7, -.7), .4)], 10)
    m.spar("white", [(boom(67.4), .3), (boom(72.7), .27)], 8)
    m.spar("wood", [(boom(72.7), .25), (boom(78), .22), (boom(83.4), .15)], 8)
    m.spar("white", [(boom(83.4), .15), (boom(84.4), .07)], 8)
    m.spar("black", [(boom(77.8), .3), (boom(78.3), .3)], 8)
    m.spar("black", [(boom(83.05), .2), (boom(83.4), .2)], 8)
    c = boom(72.7, -.35)
    m.spar("white", [(c - [.3, 0, .12], .72), (c + [.28, 0, .12], .72)], 8)
    m.box("white", 66, 66.75, -.85, .85, 7.9, 8.9)
    for t in (-1, 1):
        m.box("black", 65.6, 66.3, *sorted((.62 * t, 1.25 * t)), 7.6, 8.75)


def figurehead(m):
    """The witch in white, with her left arm out and a horse's tail in her hand."""
    parts = [((69.2, 6.95), .14, .1), ((69.5, 7.2), .27, .25), ((69.95, 7.55), .32, .36), ((70.32, 7.9), .26, .3),
             ((70.56, 8.14), .13, .18), ((70.76, 8.34), .2, .25), ((70.88, 8.5), .13, .23), ((70.95, 8.59), .06, .07),
             ((71, 8.67), .11, .11), ((71.07, 8.78), .13, .12), ((71.08, 8.9), .06, .06)]
    a = np.arange(8) * np.pi / 4
    up, ahead = np.array([-.64, 0, .77]), np.array([.77, 0, .64])
    # Each ring lies across the leaning body.
    m.loft("white", [[(np.array([x, 0, h]) - 1.2 * d * np.cos(b) * up + 1.2 * w * np.sin(b) * np.array([0, 1, 0])) for b in a] for (x, h), d, w in parts])
    m.spar("white", [((70.82, .2, 8.42), .08), ((71.25, .27, 8.44), .065)], 5)
    m.spar("white", [((71.25, .27, 8.44), .065), ((71.85, .2, 8.62), .05)], 5)
    m.spar("white", [((70.8, -.2, 8.42), .08), ((70.55, -.36, 8.05), .06)], 5)
    m.spar("black", [((71.88, .2, 8.72), .05), ((71.92, .2, 8.4), .1), ((71.98, .2, 7.95), .04)], 5)
    for t in (-1, 1):
        m.spar("gold", [((69.62, .05 * t, 7.7), .24), ((69.62, .22 * t, 7.7), .2)], 8)
        m.spar("wood", [((69.62, .2 * t, 7.7), .1), ((69.62, .26 * t, 7.7), .08)], 6)


def gaffs(m, far):
    r = .27 if far else .15
    n = 4 if far else 8
    m.spar("white", [((14, 0, 8.75), r if far else .2), ((-2.1, 0, 8.75), r if far else .14)], n)
    m.spar("white", [((13.2, 0, 17.8), r), ((3.9, 0, 22.45), r if far else .1)], n)
    m.spar("white", [((30.2, 0, 18.9), r), ((21, 0, 22.7), r if far else .09)], n)
    if far:
        return
    for a, b in (((3.9, 0, 22.4), (12.6, 0, 27.6)), ((8, 0, 20.4), (12.9, 0, 22.5)), ((-1.6, 0, 8.9), (12.9, 0, 21.6)),
                 ((21, 0, 22.7), (30, 0, 27.5)), ((-1.2, 0, 8.6), (1.4, 0, 6.9))):
        m.rope(a, b)
    for t in (-1, 1):
        m.rope((3.9, 0, 22.4), (2, 3 * t, 6.6))
        m.rope((21, 0, 22.7), (20.5, 4.4 * t, 6.3))
        m.rope((-1.4, 0, 8.7), (.9, 1.9 * t, 6.7))


def boat(m, s0, s1, t, keel, beam, depth, cover):
    rows = []
    for q in (0, .06, .2, .42, .65, .85, .96, 1):
        half = beam / 2 * (1 - abs(2 * q - 1) ** 2.6) + .03
        sheer = depth * (1 + .28 * (2 * q - 1) ** 2)
        x, rise = s0 + (s1 - s0) * q, .3 * depth * abs(2 * q - 1) ** 6
        rows.append([(x, t, keel + sheer + (.22 if cover else -.02)), (x, t - half, keel + sheer), (x, t - .82 * half, keel + .45 * depth + rise * .5),
                     (x, t - .3 * half, keel + .08 * depth + rise), (x, t + .3 * half, keel + .08 * depth + rise),
                     (x, t + .82 * half, keel + .45 * depth + rise * .5), (x, t + half, keel + sheer)])
    m.loft("white", rows)


def house(m, s0, s1, half, far):
    a, b = main_deck(s0), main_deck(s1)
    base = lambda d, up: [(s0 - d, -half - d, a + up), (s1 + d, -half - d, b + up), (s1 + d, half + d, b + up), (s0 - d, half + d, a + up)]
    m.loft("wood", [base(0, -.1), base(0, 1.75)])
    m.loft("white", [base(.12, 1.75), base(.12, 1.9)])
    if far:
        return
    # Panels between raised stiles, with round windows.
    for side in (1, -1):
        n = int((s1 - s0) / .95)
        for i in range(n + 1):
            x = s0 + (s1 - s0) * i / n
            h = float(np.interp(x, (s0, s1), (a, b)))
            m.box("wood", x - .07, x + .07, *sorted((side * half, side * (half + .05))), h, h + 1.72)
        for i in range(1, n, 3):
            x = s0 + (s1 - s0) * (i + .5) / n
            h = float(np.interp(x, (s0, s1), (a, b))) + 1.2
            m.spar("black", [((x, side * half * .99, h), .17), ((x, side * (half + .04), h), .17)], 8)
    for x, d in ((s0 - .03, a), (s1 + .03, b)):
        m.box("black", x - .03, x + .03, .4, 1.15, d + .1, d + 1.65)


def deck_works(m, far):
    house(m, 36.8, 46, 2.1, far)
    house(m, 19.9, 27.6, 1.9, far)
    if far:
        for s0, s1, t, h in ((36.2, 43.7, 1.3, 7.2), (36.2, 43.7, -1.3, 7.2), (18.2, 25.7, 3, 7.3), (18.2, 25.7, -3, 7.3)):
            m.slab("white", [(s0, t), (s0 + 2, t - 1), (s1 - 2, t - 1), (s1, t), (s1 - 2, t + 1), (s0 + 2, t + 1)], h, h + 1)
        m.box("wood", 5, 9, -1, 1, RAIL(6) - .3, RAIL(6) + .65)
        return
    for t in (1.3, -1.3):
        boat(m, 36.2, 43.7, t, 7.25, 2.2, .8, True)
        boat(m, 18.2, 25.7, t * 2.3, 7.3, 2.2, .95, t < 0)
    for x in (37.8, 42.3):
        h = float(main_deck(x))
        m.box("white", x - .12, x + .12, -4.4, 4.4, h + 1.9, h + 2.12)
    for x in (19.9, 24.1):
        h = float(main_deck(x))
        m.box("white", x - .14, x + .14, -4.75, 4.75, h + 2.02, h + 2.27)
        for side in (1, -1):
            for d in (-.75, .75):
                t = side * (3 + d)
                m.box("white", x - .08, x + .08, t - .25, t + .25, h + 2.27, h + 2.75)
            m.box("white", x - .1, x + .1, side * 4.55 - .1, side * 4.55 + .1, h + 1.1, h + 2.1)
    # Curved white davits beside the boats (02 and 05).
    for x in (18.1, 24.2):
        for side in (1, -1):
            pts = [np.array([x, side * 4.75, 5.4]), np.array([x, side * 4.75, 8.7])]
            pts += [np.array([x, side * (4.75 - 1.15 * (1 - np.cos(a))), 8.7 + 1.45 * np.sin(a)]) for a in np.radians((30, 60, 90, 125))]
            for a, b in zip(pts, pts[1:]):
                m.spar("white", [(a, .1), (b, .1)], 6)
            m.rope(pts[-1], (x, side * 3.1, 8.4))
    hatch = lambda x, l, w, up: (m.box("wood", x - l, x + l, -w, w, main_deck(x) - .1, main_deck(x) + up), m.box("white", x - l + .12, x + l - .12, -w + .12, w - .12, main_deck(x) + up, main_deck(x) + up + .05))
    hatch(34.2, .8, 1.1, .5)
    hatch(48.2, .7, .9, .45)
    hatch(55.2, 1.1, 1.1, .5)
    # The glazed head of the visitors' lift stands behind the after deckhouse (34 and 41).
    h = float(main_deck(18))
    m.box("dark", 17.1, 19.3, -1.5, .7, h - .1, h + 2.25)
    m.box("steel", 17, 19.4, -1.6, .8, h + 2.25, h + 2.45)
    # Fife rails and pumps at the masts.
    for x in (49, 30.2):
        h = float(main_deck(x))
        m.box("wood", x - .1, x + .1, -1.5, 1.5, h + .95, h + 1.08)
        for t in (-1.4, 0, 1.4):
            m.box("wood", x - .09, x + .09, t - .09, t + .09, h - .05, h + 1)
        for t in np.linspace(-1.2, 1.2, 7):
            m.box("white", x - .16, x + .16, t - .05, t + .05, h + .75, h + 1.3)
    # On the poop: the cabin roof, the skylight, the binnacle, the wheel and its box.
    h = float(RAIL(6)) - .12
    m.box("wood", 7.4, 9.6, -1.1, 1.1, h - .05, h + .8)
    m.box("white", 7.3, 9.7, -1.2, 1.2, h + .8, h + .9)
    m.loft("wood", [[(x, -.85, h), (x, .85, h), (x, .85, h + .45), (x, 0, h + .8), (x, -.85, h + .45)] for x in (4.7, 6.6)])
    m.spar("white", [((3.9, 0, h), .2), ((3.9, 0, h + .9), .2), ((3.9, 0, h + 1.15), .08)], 8)
    m.box("wood", 1.5, 2.8, -.45, .45, h, h + .75)
    hub = np.array([3.05, 0, h + .85])
    a = np.arange(10) * np.pi / 5
    rim = np.stack([0 * a, .62 * np.cos(a), .62 * np.sin(a)], 1)
    for p, q in zip(rim, np.roll(rim, -1, 0)):
        m.spar("wood", [(hub + p, .05), (hub + q, .05)], 4)
    for p in rim[::2]:
        m.spar("wood", [(hub - 1.25 * p, .035), (hub + 1.25 * p, .035)], 4)
    m.spar("wood", [(hub - [.3, 0, 0], .1), (hub + [.08, 0, 0], .1)], 6)
    # The windlass, bollards and vents on the forecastle.
    h = float(RAIL(63)) - .45
    m.spar("black", [((62.8, 0, h - .05), .4), ((62.8, 0, h + .55), .25), ((62.8, 0, h + .9), .42)], 8)
    for x, t in ((61.6, 1.7), (61.6, -1.7), (64.6, .9), (64.6, -.9)):
        m.spar("white" if x > 63 else "black", [((x, t, h), .14), ((x, t, h + .95), .14)], 6)
    m.box("wood", 58.4, 60, -.7, .7, main_deck(59) - .1, main_deck(59) + 1.3)


def rails(m):
    """White iron rails round the poop and on the forecastle."""
    def run(points, height, wires=2):
        for p in points:
            m.spar("white", [(p, .05), (p + [0, 0, height], .05)], 4)
        for a, b in zip(points, points[1:]):
            for q in np.linspace(height, height * .5, wires):
                m.rope(a + [0, 0, q], b + [0, 0, q], .1 if q == height else .1, "white")
    edge = lambda v, side: np.array([v, side * max(float(LEVELS[4][3](v)) - .12, 0), float(RAIL(v)) + .05])
    for side in (1, -1):
        run([edge(v, side) for v in (POOP, 9, 7.4, 5.8, 4.3, 3, 1.9, 1.1, .7)] + ([edge(.55, side) * [1, 0, 1]] if side > 0 else []), .75)
        run([edge(v, side) for v in (61, 62.4, 63.7, 64.9, 65.8)], .75)
    run([edge(.7, -1), edge(.55, 1) * [1, 0, 1]], .75)
    x = POOP - .1
    for t in ((-4.2, -2.1), (-1.1, 1.1), (2.1, 4.2)):
        run([np.array([x, q, float(RAIL(x)) - .1]) for q in np.linspace(*t, 3)], .9)


def ground_tackle(m):
    """The catheads and the anchors at the break of the forecastle."""
    for side in (1, -1):
        m.spar("black", [((60.8, side * 2.4, 7.25), .2), ((61.3, side * 4.9, 7.6), .17)], 4)
        m.rope((61.3, side * 4.8, 7.5), (60.6, side * 4, 6.1), .12)
        m.spar("black", [((61, side * 3.85, 6.75), .11), ((60.4, side * 4.05, 5.3), .13)], 6)
        m.spar("black", [((59.6, side * 4.15, 5.9), .06), ((60.4, side * 4.05, 5.25), .13)], 5)
        m.spar("black", [((61.3, side * 3.75, 5.75), .06), ((60.4, side * 4.05, 5.25), .13)], 5)
        m.spar("black", [((61, side * 3.1, 6.75), .07), ((61, side * 4.6, 6.75), .07)], 5)


# ---- Canopy.
# The ring reaches the height of the glass in the 1 m LiDAR survey, 2 m in from the edge.
EAVE = curve([(-12, 3.3), (-5, 2.85), (0, 2.5), (8, 2.05), (30, 1.95), (54, 2.2), (66, 2.65), (72, 2.93), (77, 3.18)])
RING = curve([(-12, 1.4), (0, 1.45), (20, 1.35), (45, 1.3), (66, 1.25), (77, 1.2)])


def canopy(m, far):
    """A ring of leaning triangles stands on a glass wall. A flatter roof runs from its top to the hull."""
    p = CANOPY - STERN
    ship = np.stack([p @ AHEAD, p @ PORT], 1)[::-1]
    corner = []
    for a, b in zip(ship, np.roll(ship, -1, 0)):
        n = max(1, round(np.hypot(*(b - a)) / 2.15))
        corner += [a + (b - a) * i / n for i in range(n)]
    corner = np.array(corner)
    if far:
        long = (corner[:, 0] > 2) & (corner[:, 0] < 63)
        keep = [i for i in range(len(corner)) if (i % 5 == 0 if long[i] else i % 2 == 0)]
        corner = corner[keep]
    if not s.Polygon(corner).exterior.is_ccw:
        corner = corner[::-1]
    n = len(corner)
    nxt = lambda a: np.roll(a, -1, 0)
    lift = lambda q, h: np.c_[q, h]

    def inward(q, d):
        """Move a point towards the spine of the ship."""
        spine = np.stack([np.clip(q[:, 0], 0, 67), 0 * q[:, 0]], 1)
        v = spine - q
        return q + v * (d / np.linalg.norm(v, axis=1))[:, None]
    eave = lift(corner, EAVE(corner[:, 0]))
    knee = inward((corner + nxt(corner)) / 2, 2.)
    knee = lift(knee, EAVE(knee[:, 0]) + RING(knee[:, 0]))
    # The inner edge follows the hull just inside its side.
    v = np.clip(2.35 + (knee[:, 0] + 9.6) * (65.1 / 84.6), 2.35, 67.45)
    blend = np.clip(np.minimum(knee[:, 0] - 6, 62 - knee[:, 0]) / 12, 0, 1)
    v = np.where((knee[:, 0] > 2.4) & (knee[:, 0] < 67.4), v + blend * (knee[:, 0] - v), v)
    v = np.where(knee[:, 0] <= 0, 2.4, np.where(knee[:, 0] >= 69.5, 67.5, v))
    side = np.sign(knee[:, 1])
    joint = np.stack([v, side * np.maximum(LEVELS[1][3](v) - .12, 0), JOIN(v)], 1)
    middle = (knee + joint) / 2
    middle[:, 2] += .03 * np.linalg.norm(knee[:, :2] - joint[:, :2], axis=1)
    tri = lambda name, *q: m.put(name, [q]) if np.linalg.norm(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))) > .02 else None
    # In the simple file the wall is upright at the outline, so nobody catches on the overhang.
    foot = corner if far else inward(corner, np.interp(corner[:, 0], (-12, -5, 8), (.9, .5, .15)))
    for i in range(n):
        j = (i + 1) % n
        a, b, k, l = eave[i], eave[j], knee[i], knee[j]
        tri("glass", a, b, k)
        tri("glass", b, l, k)
        tri("glass", k, l, middle[i])
        tri("glass", l, middle[j], middle[i])
        tri("glass", middle[i], middle[j], joint[i])
        tri("glass", middle[j], joint[j], joint[i])
        down, over = lift(foot, 0 * foot[:, 0] - 3), lift(foot, EAVE(corner[:, 0]) - .06)
        m.quad("dark", down[i], down[j], over[j], over[i])
        m.quad("steel", over[i], over[j], b - [0, 0, .06], a - [0, 0, .06])
        m.quad("steel", a - [0, 0, .06], b - [0, 0, .06], b, a)
    if far:
        ring = s.Polygon(foot)
        for t in s.get_parts(s.constrained_delaunay_triangles(ring)):
            m.put("steel", [[(*c, -3) for c in list(s.geometry.polygon.orient(t).exterior.coords)[2::-1]]])
        return

    def strut(a, b, w=.06, up=.05):
        """A steel bar with two faces, on the glass."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        if np.linalg.norm(b - a) < .4:
            return
        out = np.array([0, 0, 1.])
        mid = (a + b) / 2
        out[:2] = (mid[:2] - [np.clip(mid[0], 0, 67), 0]) * .06
        q = np.cross(b - a, out)
        q *= w / np.linalg.norm(q)
        lift_ = out / np.linalg.norm(out) * up
        for x, y in ((q, 0 * q), (0 * q, -q)):
            c = [a + x + (lift_ if not x.any() else 0), b + x + (lift_ if not x.any() else 0), b + y + (lift_ if not y.any() else 0), a + y + (lift_ if not y.any() else 0)]
            m.quad("steel", *c)
    for i in range(n):
        j = (i + 1) % n
        strut(eave[i], knee[i])
        strut(eave[j], knee[i])
        strut(knee[i], knee[j])
        strut(knee[i], middle[i])
        strut(knee[j], middle[i])
        strut(middle[i], middle[j])
        if i % 2 or np.linalg.norm(joint[i] - joint[j]) > .3:
            strut(middle[i], joint[i])
        # The rounded gutter, the wall posts and the plinth.
        up = np.array([0, 0, .05])
        d = (eave[i][:2] - foot[i]) / np.linalg.norm(eave[i][:2] - foot[i]) * .1
        e = (eave[j][:2] - foot[j]) / np.linalg.norm(eave[j][:2] - foot[j]) * .1
        a, b = eave[i] + [*d, 0], eave[j] + [*e, 0]
        m.quad("steel", eave[i] - 2 * up, eave[j] - 2 * up, b - up, a - up)
        m.quad("steel", a - up, b - up, b + up, a + up)
        m.quad("steel", a + up, b + up, eave[j] + up, eave[i] + up)
        w = (foot[j] - foot[i]) / np.linalg.norm(foot[j] - foot[i]) * .05
        o = d * .5
        top_ = float(EAVE(corner[i, 0])) - .05
        m.quad("black", (*(foot[i] - w + o), -.5), (*(foot[i] + w + o), -.5), (*(foot[i] + w + o), top_), (*(foot[i] - w + o), top_))
        a, b = foot[i] + d * .9, foot[j] + e * .9
        m.quad("steel", (*a, -3), (*b, -3), (*b, .14), (*a, .14))
        m.quad("steel", (*a, .14), (*b, .14), (*foot[j], .14), (*foot[i], .14))
    doors(m, foot)


def doors(m, foot):
    """Two framed doors face the river, one on each bow (08, 15 and 22)."""
    for side in (1, -1):
        a, b = np.array([75.72, 4.2 * side]), np.array([74.5, 5.6 * side])
        if side < 0:
            a, b = b, a
        along = (b - a) / np.linalg.norm(b - a)
        out = np.array([along[1], -along[0]])
        length = np.linalg.norm(b - a)

        def part(name, x0, x1, h0, h1, d0, d1):
            ring = [a + along * x + out * d for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))]
            if not s.Polygon(ring).exterior.is_ccw:
                ring = ring[::-1]
            m.slab(name, ring, h0, h1)
        part("steel", 0, .28, -1, 2.55, -.4, .22)
        part("steel", length - .28, length, -1, 2.55, -.4, .22)
        part("steel", .28, length - .28, 2.2, 2.55, -.4, .22)
        part("black", .28, length - .28, -1, 2.2, -.4, .08)


def gangway(m, far):
    """The covered bridge from the ticket building, way/1368457449, to the main deck."""
    h = float(main_deck(16.7))
    m.box("black", 15.95, 17.45, -13.15, -4.6, h - .3, h + (.02 if not far else .25))
    if far:
        for x in (15.95, 16.95):
            m.box("black", x, x + .5, -13.15, -4.6, h + .25, h + 1.25)
        return
    for x in (15.95, 17.37):
        m.box("black", x, x + .08, -13.15, -4.75, h, h + 1.15)
        m.box("steel", x - .04, x + .12, -13.15, -4.75, h + 1.15, h + 1.25)
    m.box("white", 17.45, 17.5, -10.5, -5.8, h + .2, h + .95)


for far in (False, True):
    m = Ship(MATERIALS)
    hull(m, far)
    masts(m, far)
    bowsprit(m, far)
    gaffs(m, far)
    deck_works(m, far)
    canopy(m, far)
    gangway(m, far)
    skin = Skin()
    if far:
        band(m, skin, "white", np.array([.95, 1.2, 2.5, 6, 17, 31, 47, 60]), WHITE, .3, .08)
        band(m, skin, "gold", np.array([63.6, 66.5, 68.5, 69.7]), lambda v: (WHITE(v) + GOLD_LOW(v)) / 2, .7, .08)
    else:
        decks(m)
        trim(m, skin)
        rigging(m)
        figurehead(m)
        rails(m)
        ground_tackle(m)
    m.save(Path(__file__).with_name("cutty-sark-far.glb" if far else "cutty-sark.glb"))
