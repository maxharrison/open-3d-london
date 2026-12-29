"""The Great Pagoda in Kew Gardens, by William Chambers, ten storeys on eight sides.

OSM way/4806085 v29, EA 1 m LiDAR and the photos in models.geojson. x runs to the east and y to the north, from the middle,
square to two of the sides. z is above sea level. All in metres.
The plan of the lowest roof is from OSM. The heights and widths of the storeys come from a photo from 56 m away whose camera was
fitted to 79 points of the roofs and rails. It puts the tip 50.7 m above the ground, and the foot of the gilded top at
51.7 m above sea level, where the survey has 52.0. Colours and dragons are as in the photos of 2024."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

HERE = Path(__file__).resolve().parent
LEVEL = 7.2                                 # the ground
MIDDLE = np.array([.40, .35])               # the middle, east and north of E518468 N176077
TURN = np.radians(-3.07)                    # the way of x
DEPTH = LEVEL - 2
FLOOR = 7.3                                 # below the lowest roof
OCT = np.pi / 8                             # from the middle of a side to its corner

# For each storey: the corners of its wall, and of the roof above it with the height of its edge. Then the corners of the rail
# on that roof and its foot. Distances are from the middle.
WALL = [4.285 - .165 * i for i in range(10)]
EAVE = [8.585, 5.99, 5.56, 5.16, 4.89, 4.66, 4.46, 4.23, 4.04, 3.91]
EDGE = [10.71, 16.2, 21.04, 25.6, 29.88, 33.93, 37.76, 41.12, 44.4, 47.38]
RAIL = [4.87, 4.55, 4.22, 3.91, 3.67, 3.48, 3.31, 3.14, 2.99]
FOOT = [12.2, 17.12, 21.87, 26.38, 30.6, 34.64, 38.32, 41.74, 44.75]
HIGH = .88                                  # the rail
COLUMNS = 7.57                              # the corners of the ring of columns

MATERIALS = {
    "brick": (0x746858, 0, .95),
    "cream": (0xC4B5A5, 0, .7),             # rails, columns and window frames, and the stripes below the roofs
    "slate": (0x4A5054, 0, .8),
    "green": (0x14302B, 0, .6),
    "lead": (0x554A51, .1, .65),            # hips, the top roof and the doors
    "leaded": (0x23282C, .1, .35),          # windows
    "gold": (0xAC8736, .3, .45),
    "blue": (0x294A63, .1, .5),             # wings
}
FAR = {k: v for k, v in MATERIALS.items() if k != "blue"} | {"green:stripes": (0x4C5A52, 0, .7)}


class Tower(Model):
    """Takes x, y and z of the pagoda, and turns them into the axes of the map."""
    def add(self, name, tris):
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        c, n = np.cos(TURN), np.sin(TURN)
        super().add(name, np.stack([MIDDLE[0] + t[..., 0] * c - t[..., 1] * n, t[..., 2] - LEVEL,
                                    -MIDDLE[1] - t[..., 0] * n - t[..., 1] * c], -1))


class Face(Front):
    """A wall between two points that has the outside on its right. s counts from the first point, and h is z."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        super().__init__(m, a, b, a + np.array([-way[1], way[0]]))
        self.normal = np.array([*self.out, 0])
        self.flip = False

    def at(self, a, h, d):
        return np.array([*(self.a + self.along * a + self.out * d), h])

    def map(self, sh, d):
        sh = np.asarray(sh, float)
        e = self.a + sh[..., :1] * self.along + self.out * d
        return np.concatenate([e, sh[..., 1:]], -1)


def corner(r, k, z=None):
    """A corner of an octagon. Side k lies between corners k and k + 1, and side 0 looks to the east."""
    t = (k - .5) * np.pi / 4
    p = np.array([r * np.cos(t), r * np.sin(t)])
    return p if z is None else np.array([*p, z])


def side(m, r, k):
    return Face(m, corner(r, k), corner(r, k + 1))


def quads(m, name, a, b, look):
    """The faces between two lines with as many points. look is the way that they look."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    keep = np.linalg.norm(n, axis=1) > 1e-6
    back = n @ np.asarray(look, float) < 0
    t[back] = t[back][:, ::-1]
    m.add(name, t[keep])


def rings(m, rows, look, names):
    """Eight-sided bands between circles of (radius, z). look is the share that they look up. names has one for each band."""
    for (r0, z0), (r1, z1), name in zip(rows, rows[1:], names):
        for k in range(8):
            t = k * np.pi / 4
            quads(m, name, [corner(r0, k, z0), corner(r0, k + 1, z0)], [corner(r1, k, z1), corner(r1, k + 1, z1)],
                  (np.cos(t) * (1 - abs(look)), np.sin(t) * (1 - abs(look)), look))


def turned(m, name, x, y, rows, sides=8, start=0.):
    """A shape turned about an upright axis. rows lists (radius, z) from below."""
    t = start + np.arange(sides + 1) * 2 * np.pi / sides
    ring = lambda r, z: np.stack([x + r * np.cos(t), y + r * np.sin(t), 0 * t + z], -1)
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        a, b = ring(r0, z0), ring(r1, z1)
        v = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
        n = np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
        m.add(name, v[n > 1e-7])


def opening(i):
    """The arch in a side of a storey: half its width, foot and top."""
    foot = FLOOR if i == 0 else FOOT[i - 1]
    if i == 9:
        return .47, foot, 46.5
    return .82 - .042 * i, foot, 10.2 if i == 0 else EDGE[i] - 1.1 + .045 * i


def storey(m, i, full):
    """The brick wall of a storey. The sides to the four winds have windows, and the others blind arches."""
    r, foot = WALL[i], DEPTH if i == 0 else FOOT[i - 1]
    half, low, top = opening(i)
    end = 11.05 if i == 0 else EDGE[i] - .9 + .045 * i
    for k in range(8):
        f = side(m, r, k)
        c, light = f.length / 2, k % 2 == 0 or i == 9
        hole = f.opening(c, half, low, top, i < 9, 9 if full else 3)
        wall = s.box(0, foot, f.length, end)
        if not full:
            if light:
                hole = f.opening(c, half - .1, low, top - .1, i < 9, 3)
                f.relief("brick", wall.difference(hole), 0, 0, "none")
                f.relief("leaded", hole, 0, 0, "none")
            else:
                f.relief("brick", wall, 0, 0, "none")
            continue
        deep = .32
        f.relief("brick", wall.difference(hole), 0, 0, "none")
        f.reveal("brick", hole, -deep, 0)
        if not light:
            f.relief("brick", hole, -deep, -deep, "none")
            continue
        # A cream frame with a rail where the arch begins, and glass behind it.
        spring = top - half if i < 9 else top - .35
        frame = hole.buffer(-.13, join_style="mitre")
        inner = f.opening(c, half - .13, low, top - .13, i < 9, 9)
        f.relief("cream", hole.difference(inner), -deep, -deep + .1, "holes")
        door = i == 0 and k == 2
        f.relief("lead" if door else "leaded", hole.intersection(s.box(0, low, 9, spring)) if door else hole, -deep + .02, -deep + .02, "none")
        if door:
            f.relief("leaded", hole.intersection(s.box(0, spring, 9, 99)), -deep + .02, -deep + .02, "none")
        if i < 9:
            f.box("cream", c - half, c + half, spring - .16, spring, -deep, -deep + .16, (4,))
        f.box("lead", c - .05, c + .05, low, top - .13, -deep, -deep + .05, (0, 1, 4))
        for h in np.arange(low + .75, spring - .4, .75):
            f.box("lead", c - half + .13, c + half - .13, h - .03, h + .03, -deep, -deep + .05, (3, 4, 5))


def soffit(m, i, full):
    """The underside of a roof, green with pale stripes, and its edge."""
    r0, z0, r1, z1 = EAVE[i] - .04, EDGE[i] - .16, WALL[i] - .02, EDGE[i] - 1. + .045 * i
    if full or i == 0:
        rings(m, [(EAVE[i] - .04, EDGE[i] - .16), (EAVE[i], EDGE[i])], 0, ["green"])
    else:
        r0, z0 = EAVE[i], EDGE[i]
    if i == 0:                              # The lowest one has pale boards and is flatter.
        rings(m, [(r0, z0), (r1, 11.02)], -.9, ["cream"])
        return
    if not full:
        rings(m, [(r0, z0), (r1, z1)], -.7, ["green:stripes"])
        return
    q = np.array([0, .1, .18, .25, .33, .58, .66, .73, .81, 1])
    rings(m, [(r0 + (r1 - r0) * t, z0 + (z1 - z0) * t) for t in q], -.7, ["green", "cream"] * 4 + ["green"])


def roof(m, i, full):
    """The top of a roof, up to the rail."""
    if i == 9:
        rows = [(EAVE[9], EDGE[9]), (3., 47.83), (2.2, 48.45), (1.5, 49.3), (.9, 50.35), (.55, 51.5)]
        rows = rows if full else [rows[0], rows[2], rows[3], rows[5]]
        rings(m, rows, .7, ["lead"] * 9)
        if full:
            hips(m, rows, .12)
        return
    r0, z0, r1, z1 = EAVE[i], EDGE[i], RAIL[i] + .1, FOOT[i]
    if not full and i:
        rings(m, [(r0, z0), (WALL[i + 1] - .02, z1)], .7, ["slate"])
        return
    t = np.linspace(0, 1, 5 if i == 0 and full else 3 if i == 0 else 2)
    rows = [(r0 + (r1 - r0) * q, z0 + (z1 - z0) * (q - .35 * q * (1 - q) * (i == 0))) for q in t]
    rings(m, rows, .7, ["slate"] * 9)
    rings(m, [(r1, z1), (WALL[i + 1] - .02, z1)], 1, ["lead"])
    if full:
        hips(m, rows, .3 if i == 0 else .2)


def hips(m, rows, wide):
    """A strip of lead along each corner of a roof."""
    p = np.array(rows)
    for k in range(8):
        a = (k - .5) * np.pi / 4
        out, across = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0])
        mid = out * p[:, :1] + (0, 0, 1) * (p[:, 1:] + .05)
        fall = np.sin(np.pi / 8) * np.gradient(p[:, 1]) / np.gradient(p[:, 0]) * wide / 2
        for g in (-1, 1):
            edge = mid + g * across * wide / 2 + np.stack([0 * fall, 0 * fall, fall - .02], -1)
            quads(m, "lead", mid, edge, (0, 0, 1))


def rail(m, i, full):
    """The timber rail on a roof, in a Chinese pattern."""
    foot = FOOT[i]
    for k in range(8):
        f = side(m, RAIL[i], k)
        n = f.length
        if not full:
            for a, b in ((0, .12), (HIGH - .14, HIGH)):
                f.relief("cream", s.box(0, foot + a, n, foot + b), 0, 0, "none")
            for q in (.02, .5):
                f.relief("cream", s.box(q * n - .06, foot + .12, q * n + .06, foot + HIGH - .14), 0, 0, "none")
            continue
        for h, skip in ((HIGH - .09, ()), (.62, (0,)), (.08, (0,))):
            f.box("cream", 0, n, foot + h, foot + h + .08, -.04, .04, (*skip, 3, 5))
        c = corner(RAIL[i], k)
        turned(m, "cream", *c, [(.09, foot), (.09, foot + HIGH), (0, foot + HIGH)], 4, (k - .5) * np.pi / 4)
        for q, a, b in ((.08, .16, HIGH - .09), (.3, .16, HIGH - .09), (.7, .16, HIGH - .09), (.92, .16, HIGH - .09), (.19, .16, .62), (.81, .16, .62), (.43, .16, .62), (.57, .16, .62), (.5, .7, HIGH - .09)):
            f.box("cream", q * n - .035, q * n + .035, foot + a, foot + b, -.035, .035, (0, 1))
        for q0, q1 in ((.3, .43), (.57, .7)):
            f.box("cream", q0 * n, q1 * n, foot + .36, foot + .43, -.03, .03, (3, 5))


def dragon(m, k, i, full):
    """A dragon that looks out from the corner of a roof."""
    size = 1.5 if i == 0 else 1.05 - .02 * i
    a = (k - .5) * np.pi / 4
    out, across, up = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]), np.array([0, 0, 1.])
    # The animal lies along the hip. d is the way out, and h the height, in its own size.
    inner, foot = (RAIL[i] + .1, FOOT[i]) if i < 9 else (3., 47.83)
    fall = (foot - EDGE[i]) / (EAVE[i] - inner)
    if i == 0:
        fall *= .65
    here = corner(EAVE[i] - .5 * size, k, EDGE[i] + .03 + .5 * size * fall)
    at = lambda d, h, w=0.: here + size * (d * (out - up * fall * (d < .5)) + h * up + w * across)
    if not full:
        for g in (-1, 1):
            m.add("green", [[at(-.6, .1), at(.75, .22), at(.1, .55)][::g]])
        return
    n = 6 if i == 0 else 5

    def tube(name, path, radii):
        p = np.array([at(d, h) for d, h in path])
        ahead = np.gradient(p, axis=0)
        ahead /= np.linalg.norm(ahead, axis=1)[:, None]
        rise = np.cross(across, ahead)
        rise *= np.where(rise @ up < 0, -1, 1)[:, None] if False else 1
        t = np.arange(n + 1) * 2 * np.pi / n
        ring = [c + size * r * (np.cos(t)[:, None] * across + np.sin(t)[:, None] * w) for c, r, w in zip(p, radii, rise)]
        for x, y, c, d in zip(ring, ring[1:], p, p[1:]):
            v = np.concatenate([np.stack([x[:-1], x[1:], y[1:]], 1), np.stack([x[:-1], y[1:], y[:-1]], 1)])
            w = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
            ok = np.linalg.norm(w, axis=1) > 1e-8
            turn = (w * (v.mean(1) - (c + d) / 2)).sum(1) < 0
            v[turn] = v[turn][:, ::-1]
            m.add(name, v[ok])
    tube("green", [(-.62, .34), (-.72, .22), (-.6, .1), (-.4, .1), (-.18, .16), (.06, .24)], [.02, .045, .06, .08, .11, .13])
    tube("green", [(.06, .24), (.24, .36), (.42, .36), (.56, .26)], [.13, .09, .08, .07])
    tube("gold", [(.0, .2), (.1, .1), (.14, .02)], [.1, .12, .02])
    # The head with an open mouth.
    for name, d0, d1, h0, h1, w in (("green", .52, .8, .22, .32, .07), ("gold", .52, .72, .12, .17, .05), ("gold", .5, .6, .3, .39, .08)):
        c = [at(d, h, q) for h in (h0, h1) for d, q in ((d0, -w), (d1, -w * .6), (d1, w * .6), (d0, w))]
        m.hexa(name, c)
    tall = 1. if i == 0 else .72
    # Two raised wings, gold at the front and blue at the back.
    for g in (-1, 1):
        root, tip, low = at(.06, .28, g * .1), at(-.04, tall, g * .34), at(-.3, .5, g * .3)
        front, mid = at(.07, .3 + .3 * tall, g * .24), at(-.12, .45, g * .22)
        for t, name in (([root, front, tip], "gold"), ([root, tip, low], "blue"), ([root, low, mid], "green")):
            m.add(name, [t])
            m.add("gold" if name == "blue" else name, [t[::-1]])
        # Legs.
        c = [at(d, h, g * w) for h in (-.02, .2) for d, w in ((-.02 + h * .3, .1), (.14 + h * .2, .1), (.14 + h * .2, .2), (-.02 + h * .3, .2))]
        m.hexa("green", c, (0, 1))


def walk(m, full):
    """The open walk round the ground floor, on 24 columns."""
    r = 9.4                                 # under the inner edge of the path of the map, which is .05 higher
    rings(m, [(r, DEPTH), (r, FLOOR)], 0, ["cream"])
    rings(m, [(r, FLOOR), (WALL[0] - .02, FLOOR)], 1, ["cream"])
    for k in range(8):
        a, b = corner(COLUMNS, k), corner(COLUMNS, k + 1)
        for q in range(3):
            p = a + (b - a) * q / 3
            t = k * np.pi / 4
            if full:
                turned(m, "cream", *p, [(.17, FLOOR), (.17, 7.42), (.14, 7.48), (.125, 10.1)], 10, t)
                f = Face(m, p - .2 * (b - a) / np.linalg.norm(b - a), p + .2 * (b - a) / np.linalg.norm(b - a))
                f.box("cream", 0, .4, 10.1, 10.34, -.18, .18, (1,))
            else:
                turned(m, "cream", *p, [(.17, DEPTH), (.17, 10.6)], 4, t + np.pi / 4)
        if full:                            # The beam on the columns, and rafters.
            f = Face(m, a, b)
            f.box("cream", 0, f.length, 10.34, 10.62, -.12, .12, (1,))
            for q in np.linspace(.12, .88, 6):
                p, w = corner(EAVE[0] - .12, k), corner(EAVE[0] - .12, k + 1)
                c = p + (w - p) * q
                n = np.array([np.cos(k * np.pi / 4), np.sin(k * np.pi / 4)])
                e = c - n * 3.6
                m.beam("cream", (*c, EDGE[0] - .2), (*e, 10.87), .1, .12, (0, 0, 1))


def spire(m, full):
    """The gilded top, a mast with rings that get smaller."""
    if not full:
        turned(m, "lead", 0, 0, [(.6, 51.5), (.55, 51.7), (0, 51.7)], 4, OCT)
        turned(m, "gold", 0, 0, [(.36, 51.7), (.17, 56.6), (0, 57.9)], 4, 0)
        return
    turned(m, "lead", 0, 0, [(.55, 51.5), (.62, 51.55), (.62, 51.68), (0, 51.72)], 8, OCT)
    turned(m, "gold", 0, 0, [(.17, 51.68), (.13, 56.6), (.2, 56.62), (.2, 56.72), (.12, 56.85), (.14, 57.05), (.05, 57.25), (.04, 57.9), (0, 57.92)], 8)
    size = lambda z: .5 - .32 * (z - 51.9) / 4.7
    t = np.arange(9) * np.pi / 4
    for z in np.linspace(51.95, 56.2, 9):
        r = size(z)
        p = np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], -1)
        for a, b in zip(p, p[1:]):
            n = (a + b) / 2 * (1, 1, 0)
            for g in (-1, 1):
                quads(m, "gold", [a - (0, 0, .05), b - (0, 0, .05)], [a + (0, 0, .05), b + (0, 0, .05)], g * n)
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        w = np.array([np.cos(a), np.sin(a), 0])
        m.beam("gold", w * size(51.7) + (0, 0, 51.7), w * .15 + (0, 0, 56.65), .06, .06, w)


def make(full):
    m = Tower(MATERIALS if full else FAR)
    for i in range(10):
        storey(m, i, full)
        soffit(m, i, full)
        roof(m, i, full)
        if i < 9:
            rail(m, i, full)
        for k in range(8):
            dragon(m, k, i, full)
    walk(m, full)
    spire(m, full)
    m.save(HERE / f"kew-pagoda{'' if full else '-far'}.glb")
    return m


make(True)
make(False)
