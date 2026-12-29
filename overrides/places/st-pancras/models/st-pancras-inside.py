"""The inside of St Pancras station: the arcade on the level of the street with its shops, the ways to it from all streets, the
stairs and escalators to the platforms, the glass walls and gates, the two statues, the long bar, and what stands on the
platforms. st-pancras-station.py has the roofs, the outer walls, the platforms with their openings and the tracks, and explains
the axes u and v. Heights are above the street, which is 16.99 m above the sea.

OSM gives the openings, escalators, stairs, lifts, gates, passages and the places of the statues. The photos give the looks and the
heights. What is guessed: the depth and the goods of the shops, and the places of benches, signs, boards and lamps."""

import importlib
from pathlib import Path

import numpy as np
import shapely as s
from scipy import sparse

from kit import Model

station = importlib.import_module("st-pancras-station")
p3, DECK, STREET, UNDER, NORTH, VOIDS = (getattr(station, name) for name in ("P", "DECK", "STREET", "UNDER", "NORTH", "VOIDS"))

FLOOR, WHITE, STEEL, DARK, CLEAR, AMBER, BLUE, BRICK = "floor", "pale", "steel", "dark", "clear", "amber", "blue", "brick"
TIMBER = AMBER                              # wood and warm light have one colour
MATERIALS = {FLOOR: (0x99917F, 0, .7), WHITE: (0xD9D4C6, 0, .7), STEEL: (0x8E9395, .1, .55), DARK: (0x34373B, 0, .7), CLEAR: (0xB4C6C8, 0, .1),
             AMBER: (0xB38A50, 0, .6), BLUE: (0x24386E, 0, .7), BRICK: (0x85503F, 0, .85)}
UP, DOWN = np.array([0., 1, 0]), np.array([0., -1, 0])


def way(d, z=0):
    return station.way(d[0], d[1]) + z * UP


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks along a direction."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


class Line:
    """A place on the plan: t runs along it, o to the left of it, both from its first point."""

    def __init__(self, a, b):
        self.a, self.b = np.asarray(a, float), np.asarray(b, float)
        self.long = np.linalg.norm(self.b - self.a)
        self.d = (self.b - self.a) / self.long
        self.n = np.array([-self.d[1], self.d[0]])
        self.ahead, self.left = way(self.d), way(self.n)

    def spot(self, t, o=0.):
        return self.a + self.d * t + self.n * o

    def at(self, t, o, z):
        return p3(*self.spot(t, o), z)

    def box(self, m, name, t0, t1, o0, o1, z0, z1, skip=()):
        """An upright box. The faces to skip: 0 foot, 1 top, 2 right side, 3 far end, 4 left side, 5 near end."""
        m.hexa(name, [self.at(t, o, z) for z in (z0, z1) for t, o in ((t0, o0), (t1, o0), (t1, o1), (t0, o1))], skip)

    def wall(self, m, name, t0, t1, o, z0, z1, hand):
        """An upright sheet that looks to the left for hand 1, to the right for -1 and both ways for 0. The heights are numbers or pairs."""
        low, high = (z if hasattr(z, "__len__") else (z, z) for z in (z0, z1))
        for h in (1, -1) if hand == 0 else (hand,):
            quad(m, name, self.at(t0, o, low[0]), self.at(t1, o, low[1]), self.at(t1, o, high[1]), self.at(t0, o, high[0]), self.left * h)

    def end(self, m, name, t, o0, o1, z0, z1, hand):
        """The same across the line. It looks ahead for hand 1."""
        for h in (1, -1) if hand == 0 else (hand,):
            quad(m, name, self.at(t, o0, z0), self.at(t, o1, z0), self.at(t, o1, z1), self.at(t, o0, z1), self.ahead * h)

    def flat(self, m, name, t0, t1, o0, o1, z, look=UP):
        """A level sheet, or a sloping one with a pair of heights."""
        z0, z1 = z if hasattr(z, "__len__") else (z, z)
        quad(m, name, self.at(t0, o0, z0), self.at(t0, o1, z0), self.at(t1, o1, z1), self.at(t1, o0, z1), look)


def bar(m, name, a, b, thick, count=3):
    """A thin round bar."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, d)
    turn = (np.arange(count) + .5) * 2 * np.pi / count
    ring = thick / 2 * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def post(m, name, p, rings, count=6):
    """Turn a profile of (radius, z) about an upright axis at p."""
    t = np.arange(count + 1) * 2 * np.pi / count
    rows = [np.array([p3(p[0] + r * np.cos(a), p[1] + r * np.sin(a), z) for a in t]) for r, z in rings]
    out = np.array([way((np.cos(a), np.sin(a))) for a in (t[:-1] + t[1:]) / 2])
    for low, high, (r0, z0), (r1, z1) in zip(rows, rows[1:], rings, rings[1:]):
        for k in range(count):
            for f in ((low[k], low[k + 1], high[k + 1]), (low[k], high[k + 1], high[k])):
                f = np.array(f)
                n = np.cross(f[1] - f[0], f[2] - f[0])
                if np.linalg.norm(n) > 1e-6:
                    m.add(name, [f if np.dot(n, out[k] * (z1 - z0) + UP * (r0 - r1)) > 0 else f[::-1]])


def cover(m, name, shape, z, up=True):
    """A flat shape at one height, or at a height that depends on the place."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < 1e-4:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [p3(*q, z(*q) if callable(z) else z) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [c if up else c[::-1]])


def sides(m, name, shape, z0, z1, inward=False):
    """Upright faces round a shape."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon":
            continue
        part = s.geometry.polygon.orient(part)
        for ring in (part.exterior, *part.interiors):
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                if np.linalg.norm(b - a) > .02:
                    w = Line(a, b)
                    f = lambda z, p: z(*p) if callable(z) else z
                    w.wall(m, name, 0, w.long, 0, (f(z0, a), f(z0, b)), (f(z1, a), f(z1, b)), 1 if inward else -1)


# Signs. The lines of the digits lie in a field .6 wide and 1 high.
DIGITS = {"0": [[(.3, 0), (.08, .2), (.08, .8), (.3, 1), (.52, .8), (.52, .2), (.3, 0)]], "1": [[(.12, .78), (.34, 1), (.34, 0)]],
          "2": [[(.06, .78), (.2, 1), (.42, 1), (.54, .8), (.5, .58), (.06, 0), (.56, 0)]],
          "3": [[(.06, .9), (.25, 1), (.5, .92), (.5, .62), (.26, .53), (.54, .4), (.52, .1), (.28, 0), (.04, .1)]],
          "4": [[(.44, 0), (.44, 1), (.04, .3), (.58, .3)]], "5": [[(.52, 1), (.12, 1), (.09, .55), (.36, .62), (.54, .42), (.5, .12), (.28, 0), (.05, .08)]],
          "6": [[(.46, .98), (.2, .8), (.07, .45), (.1, .12), (.3, 0), (.52, .14), (.52, .42), (.32, .55), (.1, .4)]], "7": [[(.05, 1), (.55, 1), (.22, 0)]],
          "8": [[(.3, .54), (.1, .7), (.14, .94), (.3, 1), (.46, .94), (.5, .7), (.3, .54), (.06, .34), (.1, .08), (.3, 0), (.5, .08), (.54, .34), (.3, .54)]],
          "9": [[(.14, .02), (.4, .2), (.53, .55), (.5, .88), (.3, 1), (.08, .86), (.08, .58), (.28, .45), (.5, .6)]]}


def number(m, text, high, spot, right, look):
    """A number on an upright face. spot is its middle, right the way of its x."""
    lines = [s.LineString([(x + .72 * k, y) for x, y in line]) for k, char in enumerate(text) for line in DIGITS[char]]
    shape = s.union_all([line.buffer(.075, cap_style="flat", join_style="mitre") for line in lines]).simplify(.04)
    shape = s.affinity.scale(s.affinity.translate(shape, -(.6 + .72 * (len(text) - 1)) / 2, -.5), high, high, origin=(0, 0))
    for part in s.get_parts(shape):
        for tri in s.get_parts(s.constrained_delaunay_triangles(part)):
            f = np.array([spot + x * right + y * UP for x, y in np.asarray(tri.exterior.coords)[:3]])
            m.add(WHITE, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1]])


def lights(m, line, o, z0, z1, t0, t1, hand, seed, rows):
    """Rows of amber light on a dark board, too plain to read. They lie on the sheet at o."""
    rng = np.random.default_rng(seed)
    step = (z1 - z0) / (rows + .5)
    for k in range(rows):
        a, z = t0 + .08 * (t1 - t0), z1 - (k + .8) * step
        line.wall(m, AMBER, a, a + (t1 - t0) * rng.uniform(.4, .84), o, z, z + min(.08, step * .45), hand)


def shop(m, w, z, top, seed, colour, pitch=2.9, deep=.8):
    """The front of a shop on the left of w: lit shelves behind slim posts, and a plain band above."""
    rng = np.random.default_rng(seed)
    band = top - .9
    w.wall(m, AMBER if seed % 3 == 0 else WHITE, 0, w.long, .05, z, band, 1)
    w.wall(m, colour, 0, w.long, deep, band, top, 1), w.flat(m, FLOOR, 0, w.long, .04, deep + .42, z + .004)
    n = max(1, round(w.long / pitch))
    step = w.long / n
    for k in range(n + 1):
        t = np.clip(step * k, .06, w.long - .06)
        w.box(m, DARK, t - .06, t + .06, deep - .12, deep, z, band, (0, 1, 4))
    for k in range(n):
        a = step * k
        if k % 4 == 1:                      # a door that stands open
            continue
        w.wall(m, CLEAR, a, a + step, deep - .06, z, band, 1)
        w.box(m, (TIMBER, DARK, WHITE)[rng.integers(3)], a + .3, a + step - .3, .12, .5, z, z + .9, (0, 2, 4))
        for y in (1.5, 2.3):
            x = a + .2
            while x < a + step - .6:
                wide = rng.uniform(.6, 1.3)
                w.wall(m, (AMBER, BLUE, TIMBER, STEEL, DARK, WHITE)[rng.integers(6)], x, min(x + wide, a + step - .15), .1, z + y, z + y + rng.uniform(.35, .6), 1)
                x += wide + rng.uniform(.15, .35)


def table(m, p, z, turn):
    """A small table with two chairs."""
    t = np.radians(turn)
    w = Line(p, np.add(p, (np.cos(t), np.sin(t))))
    w.box(m, TIMBER, -.36, .36, -.36, .36, z + .7, z + .75), w.box(m, DARK, -.05, .05, -.05, .05, z, z + .7, (0, 1))
    for h in (-1, 1):
        a, b = sorted((.5 * h, .92 * h))
        w.box(m, DARK, a, b, -.21, .21, z + .4, z + .46)
        w.end(m, TIMBER, .92 * h, -.21, .21, z + .46, z + .86, 0)
        for o in (-.16, .16):
            w.box(m, DARK, a + .02, b - .02, o - .03, o + .03, z, z + .4, (0, 1))


def rail(m, line, height, detail, high=1.1):
    """A glass balustrade with a steel rail."""
    for a, b in zip(line, line[1:]):
        if np.linalg.norm(np.subtract(b, a)) < .02:
            continue
        w = Line(a, b)
        z = height(a), height(b)
        w.wall(m, CLEAR if detail else STEEL, 0, w.long, 0, (z[0] - .02, z[1] - .02), (z[0] + high, z[1] + high), 0)
        if detail:
            bar(m, STEEL, w.at(0, 0, z[0] + high), w.at(w.long, 0, z[1] + high), .1)
            if w.long > .8:
                n = max(1, round(w.long / 2.4))
                for k in range(n):
                    t = w.long * k / n
                    bar(m, STEEL, w.at(t, 0, z[0] + (z[1] - z[0]) * k / n), w.at(t, 0, z[0] + (z[1] - z[0]) * k / n + high), .1)


def moving(m, foot, top, half, z0, z1, detail, stair=False):
    """Two escalators side by side, or a stair. The space below is closed near the foot."""
    w = Line(foot, top)
    long = w.long
    z = lambda t: z0 + (z1 - z0) * t / long
    shut = long * min(1, 3.3 / (z1 - z0))   # up to here the space below is closed
    under = .8
    for h in (-1, 1):
        w.wall(m, STEEL, 0, shut, h * half, z0 - .4, (z(0) + .3, z(shut) + .3), h)
        w.wall(m, STEEL, shut, long, h * half, (z(shut) - under, z1 - under), (z(shut) + .3, z1 + .3), h)
    w.end(m, STEEL, shut, -half, half, z0 - .4, z(shut) - under, 1)
    w.flat(m, STEEL, shut, long, -half, half, (z(shut) - under, z1 - under), DOWN)
    if not detail:
        w.flat(m, DARK, -.05, long + .04, -half, half, (z(-.05), z1))
        for h in (-1, 1):
            w.wall(m, STEEL, 0, long, h * half, (z0 + .3, z1 + .3), (z0 + 1.05, z1 + 1.05), h)
            w.wall(m, STEEL, 0, long, h * (half - .02), (z0, z1), (z0 + 1.05, z1 + 1.05), -h)
        return
    if stair:
        n = round((z1 - z0) / .17)
        for k in range(n):
            t, high = long * k / n, (z1 - z0) / n
            w.end(m, DARK, t, -half, half, z0 + high * k, z0 + high * (k + 1), -1)
            w.flat(m, FLOOR, t, t + long / n, -half, half, z0 + high * (k + 1))
        for o in (-half, half):
            w.wall(m, STEEL, 0, long, o, (z0, z1), (z0 + .3, z1 + .3), -np.sign(o))
            w.wall(m, CLEAR, 0, long, o, (z0 + .3, z1 + .3), (z0 + 1.05, z1 + 1.05), 0)
            bar(m, STEEL, w.at(-.3, o, z0 + 1.05), w.at(long + .3, o, z1 + 1.05), .1)
        return
    for h in (-1, 1):
        a, b = sorted((h * .08, h * half))
        w.flat(m, DARK, 0, long, a, b, (z0, z1))
        n = round(long / .55)
        for k in range(1, n):               # the yellow edges of the steps
            t = long * k / n
            w.flat(m, AMBER, t, t + .1, a + .2, b - .2, (z(t) + .03, z(t + .1) + .03))
        for o, look in ((a, -1), (b, 1)):
            w.wall(m, STEEL, 0, long, o, (z0, z1), (z0 + .3, z1 + .3), -look)
            w.wall(m, CLEAR, 0, long, o, (z0 + .3, z1 + .3), (z0 + 1, z1 + 1), 0)
            bar(m, DARK, w.at(0, o, z0 + 1), w.at(long, o, z1 + 1), .13)
            for t0, t1, y in ((-1.1, 0, z0), (long, long + .9, z1)):     # the level ends
                w.wall(m, CLEAR, t0, t1, o, y + .1, y + 1, 0)
                bar(m, DARK, w.at(t0, o, y + 1), w.at(t1, o, y + 1), .13)
        for t0, t1, y in ((-1.1, 0, z0), (long, long + .9, z1)):
            w.flat(m, STEEL, t0, t1, a, b, y + .012)


def lift(m, p, d, r, z0, z1, detail):
    """A glass lift in a dark steel frame."""
    w = Line(p, np.asarray(p, float) + d)
    top = z1 + 2.7
    if not detail:
        w.box(m, STEEL, -r, r, -r, r, z0 - .05, top, (0,))
        return
    for a in (-r, r):
        for b in (-r, r):
            w.box(m, DARK, a - .08, a + .08, b - .08, b + .08, z0, top, (0, 1))
        w.wall(m, CLEAR, -r, r, a, z0, top, 0), w.end(m, CLEAR, a, -r, r, z0, top, 0)
    for z in [*np.arange(z0 + 1.2, z1 - .3, 1.3), z1 - .2, z1 + 2.3]:
        for h in (-1, 1):
            w.wall(m, DARK, -r, r, h * (r + .03), z, z + .16, 0), w.end(m, DARK, h * (r + .03), -r, r, z, z + .16, 0)
    w.box(m, DARK, -r - .1, r + .1, -r - .1, r + .1, top, top + .18)
    w.box(m, STEEL, -r + .2, r - .2, -r + .2, r - .2, z0 + .05, z0 + 2.3, (0,))
    for z in (z0, z1):
        w.end(m, DARK, r + .04, -.5, .5, z + .05, z + 2.1, 1)


def cabinet(m, w, t, z, detail):
    """One cabinet of a line of gates. People walk between two of them. The paddles are folded back."""
    if not detail:
        w.box(m, STEEL, t - .12, t + .12, -.8, .8, z - .2, z + 1.05, (0,))
        return
    w.box(m, STEEL, t - .11, t + .11, -.85, .85, z - .05, z + .98, (0,))
    w.box(m, DARK, t - .18, t + .18, -.3, .3, z + .35, z + 1.2, (0,))


def gates(m, a, b, height, detail, beam=True):
    """A line of gates from a to b, under a blue beam."""
    w = Line(a, b)
    n = max(2, round(w.long / (1.14 if detail else 2.2)))
    for k in range(n + 1):
        t = w.long * k / n
        cabinet(m, w, t, height(w.spot(t)), detail)
    if not detail:
        return
    z = height(w.spot(w.long / 2))
    w.flat(m, DARK, 0, w.long, -.9, .9, (height(a) + .02, height(b) + .02))
    if beam:
        for t in (-.3, w.long + .3):
            post(m, STEEL, w.spot(t), [(.14, z - .05), (.14, z + 3.4)], 6)
        w.box(m, BLUE, -.3, w.long + .3, -.14, .14, z + 2.7, z + 3.3)
        for h in (-1, 1):
            for t, wide in ((w.long * .2, .45), (w.long * .45, 1.6)):
                w.wall(m, WHITE, t, t + wide, .155 * h, z + 2.92, z + 3.1, h)


def fence(m, a, b, height, detail):
    w = Line(a, b)
    z = height(a), height(b)
    w.wall(m, CLEAR if detail else STEEL, 0, w.long, 0, (z[0] - .05, z[1] - .05), (z[0] + 1.25, z[1] + 1.25), 0)
    if detail:
        n = max(1, round(w.long / 3))
        for k in range(n + 1):
            t = w.long * k / n
            w.box(m, STEEL, t - .05, t + .05, -.05, .05, z[0] + (z[1] - z[0]) * k / n - .05, z[0] + (z[1] - z[0]) * k / n + 1.3, (0,))


# Statues, as soft lumps that melt into each other. These helpers come from the model of Paddington.
def ball(middle, radii, turn=None):
    """An ellipsoid. turn has the directions of its axes as rows."""
    middle, radii = np.asarray(middle, float), np.broadcast_to(np.asarray(radii, float), 3)

    def far(p):
        q = p - middle
        q = q @ np.asarray(turn, float).T if turn is not None else q
        k, g = np.linalg.norm(q / radii, axis=-1), np.linalg.norm(q / radii ** 2, axis=-1)
        return k * (k - 1) / np.maximum(g, 1e-9)
    return far


def limb(*points):
    """A bent bar with round ends. Each point is x, y, z and radius."""
    rows = np.asarray(points, float)

    def far(p):
        best = np.full(p.shape[:-1], 1e9)
        for a, b in zip(rows, rows[1:]):
            along = b[:3] - a[:3]
            t = np.clip((p - a[:3]) @ along / (along @ along), 0, 1)
            best = np.minimum(best, np.linalg.norm(p - a[:3] - t[..., None] * along, axis=-1) - a[3] - t * (b[3] - a[3]))
        return best
    return far


def melt(k, *lumps):
    """The union of lumps, with a fillet of about k metres between them."""
    def far(p):
        d = lumps[0](p)
        for lump in lumps[1:]:
            e = lump(p)
            t = np.clip(.5 + .5 * (e - d) / k, 0, 1)
            d = e + (d - e) * t - k * t * (1 - t)
        return d
    return far


def skin(lump, low, high, step):
    """The surface of a lump as corners and triangles, one corner in each cell that it crosses."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    size = np.ceil((high - low) / step).astype(int) + 1
    # Look at every fourth point first, and then only at the points near the surface.
    wide = [low[k] + 4 * step * np.arange(size[k] // 4 + 2) for k in range(3)]
    rough = lump(np.stack(np.meshgrid(*wide, indexing="ij"), -1).reshape(-1, 3)).reshape([len(x) for x in wide])
    i, j, k = np.meshgrid(*[(np.arange(n) + 2) // 4 for n in size], indexing="ij")
    f = rough[i, j, k]
    close = np.abs(f) < 7 * step
    spots = np.stack(np.nonzero(close), -1)
    f[close] = np.concatenate([lump(low + step * part) for part in np.array_split(spots, max(1, len(spots) // 20000))])
    f = np.pad(f, 1, constant_values=step)
    low = low - step
    near = np.zeros([n - 1 for n in f.shape] + [3])
    count = np.zeros([n - 1 for n in f.shape])
    crossings = []
    for axis in range(3):
        a, b = np.moveaxis(f, axis, 0)[:-1], np.moveaxis(f, axis, 0)[1:]
        hit = (a < 0) != (b < 0)
        t = np.where(hit, a / np.where(hit, a - b, 1), 0)
        hit, t = np.moveaxis(hit, 0, axis), np.moveaxis(t, 0, axis)
        crossings.append((hit, np.moveaxis(a, 0, axis) < 0))
        others = [k for k in range(3) if k != axis]
        for i in (0, 1):
            for j in (0, 1):
                part = [slice(None)] * 3
                part[others[0]] = slice(i, f.shape[others[0]] - 1 + i)
                part[others[1]] = slice(j, f.shape[others[1]] - 1 + j)
                h, q = hit[tuple(part)], t[tuple(part)]
                count += h
                near[..., axis] += q
                near[..., others[0]] += i * h
                near[..., others[1]] += j * h
    used = count > 0
    number = np.cumsum(used).reshape(used.shape) - 1
    cells = np.stack(np.nonzero(used), -1)
    corners = low + step * (cells + near[used] / count[used][:, None])
    tris = []
    for axis, (hit, inside) in enumerate(crossings):
        one, two = (axis + 1) % 3, (axis + 2) % 3
        spots = np.stack(np.nonzero(hit), -1)
        first = inside[tuple(spots.T)]
        ring = []
        for i, j in ((1, 1), (0, 1), (0, 0), (1, 0)):
            spot = spots.copy()
            spot[:, one] -= i
            spot[:, two] -= j
            ring.append(number[tuple(spot.T)])
        q = np.stack(ring, 1)
        q = np.where(first[:, None], q, q[:, ::-1])
        tris += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return corners, np.concatenate(tris)


def simplify(v, t, wanted, care=None):
    """Collapse edges until about the wanted number of triangles is left, first where the surface is flat. care gives
    how much more a place counts."""
    v, t = v.copy(), t.copy()

    def planes(v, t):
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        size = np.linalg.norm(n, axis=1)
        return n / np.maximum(size, 1e-12)[:, None], size
    n, size = planes(v, t)
    p = np.column_stack([n, -(n * v[t[:, 0]]).sum(1)])
    each = p[:, :, None] * p[:, None] * size[:, None, None]
    q = np.zeros((len(v), 4, 4))
    for k in range(3):
        np.add.at(q, t[:, k], each)
    if care:
        q *= care(v)[:, None, None]
    refused = np.zeros(0, int)
    for _ in range(400):
        if len(t) <= wanted:
            break
        e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
        a, b = e.T
        both, middle = q[a] + q[b], (v[a] + v[b]) / 2
        weight = 1e-3 * np.trace(both[:, :3, :3], axis1=1, axis2=2)[:, None, None] * np.eye(3) + 1e-12 * np.eye(3)
        spot = np.linalg.solve(both[:, :3, :3] + weight, (weight @ middle[..., None])[..., 0][..., None] - both[:, :3, 3:])[..., 0]
        far = np.linalg.norm(spot - middle, axis=1) > np.linalg.norm(v[a] - v[b], axis=1)
        spot[far] = middle[far]
        whole = np.column_stack([spot, np.ones(len(e))])
        cost = np.einsum("ij,ijk,ik->i", whole, both, whole) + 1e-9 * np.linalg.norm(v[a] - v[b], axis=1)
        # An edge has two triangles. More shared neighbours would fold the surface.
        links = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[a, b], np.r_[b, a])), (len(v), len(v))).tocsr()
        shared = np.asarray(links[a].multiply(links[b]).sum(1)).ravel()
        name = a * len(v) + b
        cost[(shared != 2) | np.isin(name, refused)] = np.inf
        rank = np.empty(len(e), int)
        rank[np.argsort(cost, kind="stable")] = np.arange(len(e))
        # Take an edge when it is the cheapest one around, so that no two of them touch.
        first = np.full(len(v), len(e))
        np.minimum.at(first, a, rank)
        np.minimum.at(first, b, rank)
        around = first.copy()
        np.minimum.at(around, a, first[b])
        np.minimum.at(around, b, first[a])
        at = np.flatnonzero((rank == np.minimum(around[a], around[b])) & (rank < max(.35 * len(e), 40)) & np.isfinite(cost))
        # No triangle may turn over.
        target = np.arange(len(v))
        moved = v.copy()
        owner = np.full(len(v), -1)
        target[b[at]] = a[at]
        moved[a[at]] = moved[b[at]] = spot[at]
        owner[a[at]] = owner[b[at]] = at
        new = target[t]
        left = (new[:, 0] != new[:, 1]) & (new[:, 1] != new[:, 2]) & (new[:, 2] != new[:, 0])
        old, _ = planes(v, t)
        now, big = planes(moved, t)
        bad = left & (((old * now).sum(1) < .3) | (big < 1e-9))
        spoiled = np.setdiff1d(owner[t[bad]], -1)
        refused = np.r_[refused[-4000:], name[spoiled]] if len(at) else refused[:0]
        at = np.setdiff1d(at, spoiled)
        # Stop at the wanted number.
        at = at[np.argsort(rank[at])][:max(1, (len(t) - wanted + 1) // 2)]
        if not len(at):
            continue
        target = np.arange(len(v))
        target[b[at]] = a[at]
        v[a[at]] = spot[at]
        q[a[at]] += q[b[at]]
        t = target[t]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    return v, t


def statue(lump, low, high, step, wanted, care=None):
    """The triangles of a lump, in its own axes: x forward, y up, z to its right."""
    v, t = skin(lump, low, high, step)
    v, t = simplify(v, t, wanted, care)
    return v[t]


# The level of the street. Its rooms are shapes on the plan.
line = lambda half, *points: s.LineString(points).buffer(half, cap_style="flat", join_style="mitre")
WEST_SHOPS, EAST_SHOPS = 12.2, 32           # the fronts of the shops along the arcade
ARCADE = s.box(WEST_SHOPS, 1.2, EAST_SHOPS, 215)
CIRCLE = s.box(3.95, station.PASSAGE[0], 76.05, station.PASSAGE[1])
THAMES = s.box(5, 230.9, 18.4, 235.6)       # the way to the trains that run deep below
LOOP = line(3.6, (40.6, 230.5), (40.2, 292.3), (51, 292.8), (63.2, 289.7), (73.8, 282.7), (80.1, 270.9), (82.3, 257.5), (82.7, 248))
NORTH_WAY = line(2.5, (40.5, 291), (29.6, 306), (27.6, 312), (26.7, station.ROAD[0]))
EAST_WAY = line(1.7, (79, 270.4), (99.62, 270.4))
SOUTHEAST = s.box(76, 231.95, 98.95, 252)
EURO = line(3, (31.5, 95.3), (39.7, 95.3), (55.6, 100.5), (83.2, 100.5)).union(s.box(77, 96.7, 83.3, 104.3))
MIDLAND_WAYS = [line(2, (12.4, 96.3), (-26.45, 100.04)), line(2, (12.4, 116.5), (-24.42, 117.16))]
ROOM = s.union_all([ARCADE, CIRCLE, THAMES, LOOP, NORTH_WAY, EAST_WAY, SOUTHEAST, EURO, *MIDLAND_WAYS]).buffer(.001)
HALLS = s.union_all([s.box(-7.8, 208.5, 4, 232), s.box(76, 213.4, 99.2, 232)])         # their floors and walls are in the station
ROAD = s.box(-8.35, station.ROAD[0], 100.4, station.ROAD[1])
# The open ends of the ways, where a wall of the station has a door or an arch.
DOORS = s.union_all([s.box(-27.4, 97.9, -26.2, 102.2), s.box(-25.3, 115.1, -24.3, 119.3), s.box(83.25, 96.4, 84, 104.6), s.box(99.55, 268, 100, 273), s.box(24, 341.5, 29.4, 342)])
HOLES = s.union_all([s.box(u0, v0, u1, v1) for u0, u1, v0, v1 in VOIDS])
# True opens the floor over the Tube's stair between the eastern escalators and leaves out its gate. The Tube model has to be on
# the map then, and the ground has to be cut there.
TUBE_OPEN = False
TUBE_STAIR = s.Polygon([(89.78, 246), (93.06, 246.13), (93.36, 239.14), (90.06, 239)] if TUBE_OPEN else [])


def level(u, v):
    """The floor. It meets the pavement at the doors to Midland Road and falls a metre to Pancras Road, which lies lower there."""
    if u > 50 and v < 110:
        return float(np.interp(u, [56, 82.8], [STREET, -.5]))
    if u < -20:
        return float(np.interp(u, [-24.4, -22], [.31, STREET]))
    if v > 288 and u < 40:                  # the ground is a little higher in the north
        return float(np.interp(v, [292, 300, 332, 341.6], [STREET, .68, .68, .42]))
    if u > 96 and v > 260:
        return float(np.interp(u, [97, 99.6], [STREET, .14]))
    return STREET


# The parts of the floor that slope. The first one is the way to Pancras Road.
SLOPES = [s.box(56, 90, 90, 110), s.box(-30, 90, -22, 125), s.box(97, 266, 101, 274), *[s.box(20, a, 45, b) for a, b in ((292, 300), (300, 332), (332, 342))]]


def edges(shape, free):
    """The straight pieces of the edge of a room, without those in the free shapes. The room is on the left."""
    for part in s.get_parts(shape):
        part = s.geometry.polygon.orient(part.simplify(.02))
        for ring in (part.exterior, *part.interiors):
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                for piece in s.get_parts(s.LineString([a, b]).difference(free)):
                    if piece.length > .05:
                        p, q = np.asarray(piece.coords)[[0, -1]]
                        yield Line(p, q) if np.dot(q - p, b - a) > 0 else Line(q, p)


def arches(m, w, z, top, n):
    """A brick wall with an arch before each shop."""
    step = w.long / n
    f = np.linspace(0, np.pi, 8)
    holes = [s.Polygon([(c + 1.85, z), *[(c + 1.85 * np.cos(q), 3.05 + 1.5 * np.sin(q)) for q in f], (c - 1.85, z)]) for c in (np.arange(n) + .5) * step]
    wall = s.box(0, z, w.long, top).difference(s.union_all(holes))
    for part in s.get_parts(wall):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.array([w.at(x, 0, y) for x, y in np.asarray(t.exterior.coords)[:3]])
            m.add(BRICK, [c if np.dot(np.cross(c[1] - c[0], c[2] - c[0]), w.left) > 0 else c[::-1]])
    for hole in holes:
        c = np.asarray(hole.exterior.coords)[:-1]
        x = hole.centroid.x
        for a, b in zip(c, c[1:]):          # the sides of the arch, and a pale band round its head
            quad(m, BRICK, w.at(a[0], 0, a[1]), w.at(b[0], 0, b[1]), w.at(b[0], -.4, b[1]), w.at(a[0], -.4, a[1]), w.ahead * (x - (a[0] + b[0]) / 2) + UP * (3 - (a[1] + b[1]) / 2))
            if min(a[1], b[1]) >= 3:
                out = lambda p: (x + (p[0] - x) * 1.12, 3.05 + (p[1] - 3.05) * 1.15)
                quad(m, WHITE, *(w.at(*(q[0], .03, q[1])) for q in (a, b, out(b), out(a))), w.left)


def street(m, detail):
    """The floor, the ceiling, the walls and the fronts of the shops."""
    cover(m, FLOOR, ROOM.difference(HALLS).difference(s.union_all(SLOPES)).difference(TUBE_STAIR), STREET)
    for shape in SLOPES:
        cover(m, FLOOR, ROOM.intersection(shape), level)
    cover(m, STEEL if detail else WHITE, ROOM.difference(HALLS).difference(HOLES), UNDER, False)
    if not detail:                          # sheets below the floors, so that nobody gets in between them and the ground
        for shape in (ARCADE, CIRCLE, EURO.difference(ARCADE).difference(SLOPES[0]), EURO.intersection(SLOPES[0])):
            cover(m, FLOOR, shape, lambda u, v: level(u, v) - .06, False)
    count = 0
    for w in edges(ROOM.union(HALLS), s.union_all([HALLS.buffer(.02), DOORS])):
        a, b = level(*w.spot(.01, .1)), level(*w.spot(w.long - .01, .1))
        c = w.spot(w.long / 2)
        in_arcade = 1 < c[1] < 214.4 and abs(w.d[1]) > .99 and 12 < c[0] < 32.1
        round_circle = 214 < c[1] < 231.5 and abs(w.d[0]) > .99 and w.long > 5
        in_loop = c[1] > 231.5 and LOOP.buffer(.1).contains(s.Point(c)) and w.long > 5 and c[0] < 80
        in_southeast = 232 < c[1] < 251.9 and c[0] > 98 and w.long > 5
        if detail and (in_arcade or round_circle or in_loop or in_southeast) and w.long > 3:
            count += 1
            n = max(1, round(w.long / 4.47))
            for k in range(0, n, 4):        # one shop has about four bays
                t0, t1 = w.long * k / n, w.long * min(k + 4, n) / n
                west = in_arcade and c[0] < 20
                o = -1.2 if west else -.8
                shop(m, Line(w.spot(t0, o), w.spot(t1, o)), STREET, 4.7 if west else UNDER, 31 * count + k, [DARK, BLUE, TIMBER, DARK, STEEL, WHITE][(count + k // 4) % 6], 4.47 if west else 2.98)
                if west:
                    arches(m, Line(w.spot(t0), w.spot(t1)), STREET, UNDER, min(4, n - k))
        else:
            brick = c[0] < 12
            w.wall(m, BRICK if brick and c[1] < 200 else WHITE, 0, w.long, 0, (a, b) if detail else -3.2, UNDER, 1)
    # The coach road, which runs below the platforms from street to street.
    for w in edges(ROAD, s.union_all([s.box(-9, 341.7, -8.2, 350.7), s.box(100.3, 341.7, 101, 350.7)])):
        if abs(w.d[0]) < .9:
            continue
        a, b = sorted(w.long - t if w.d[0] < 0 else t for t in (24.2 + 8.35, 29.2 + 8.35)) if w.a[1] < 345 else (0, 0)
        for t0, t1, z in ((0, a, -3.2), (b, w.long, -3.2), (a, b, 3.2)):
            if t1 - t0 > .1:
                w.wall(m, BRICK, t0, t1, 0, z, station.ROAD[2], 1)
    cover(m, STEEL if detail else WHITE, ROAD, station.ROAD[2], False)
    if detail:
        w = Line((26.7, 341.75), (25.7, 341.75))
        for t in (-2.6, 2.6):               # the frame of the door in the north, below a blue sign
            w.box(m, STEEL, t - .1, t + .1, -.1, .1, 0, 3.2, (0,))
        w.box(m, BLUE, -2.6, 2.6, -.35, -.1, 3.2, 3.9)


COLUMNS = [(u, 7.1 + 4.47 * k) for k in range(46) for u in (15, 29.7)]
PIERS = [(u, v) for v in (217.4, 228.2) for u in (8.5, 34.2, 47, 56, 65, 73) if not (v > 220 and 5 < u < 18)]


def columns(m, detail):
    """The iron columns of 1868 under the platforms, with a ring for the beams below their heads, and the round piers of 2007."""
    for p in COLUMNS:
        if not detail:                      # one upright sheet is enough to stop people
            Line(p, np.add(p, (0, 1))).wall(m, WHITE, -.25, .25, 0, STREET, UNDER, 1 if p[0] < 20 else -1)
            continue
        post(m, WHITE, p, [(.27, STREET), (.2, 3.3), (.46, 3.42), (.21, 3.6), (.2, 4.7), (.48, UNDER)], 6)
    for p in PIERS:
        post(m, WHITE, p, [(.45, STREET), (.45, UNDER)], 8 if detail else 4)


def openings(m, detail):
    """The edges of the openings in the platforms, with a pale beam, and glass rails on top."""
    top = s.box(*np.array(station.LANDING)[[0, 2, 1, 3]])
    for k, (u0, u1, v0, v1) in enumerate(VOIDS):
        shape = s.box(u0, v0, u1, v1)
        shape = shape.difference(top) if k == 1 else shape
        if detail:
            sides(m, WHITE, shape, UNDER - .02, 6.35, True), sides(m, STEEL, shape, 6.35, DECK, True)
        else:
            sides(m, WHITE, shape, UNDER - .02, DECK, True)
    level_ = lambda p: DECK
    gaps = [[(19.5, 24.1, "s")], [(20.9, 23.3, "s")], [(20.95, 24.25, "n")], [(20.4, 25.1, "s"), (21.25, 24.65, "n")], [(85.35, 87.45, "s"), (93.35, 95.45, "s")]]
    for (u0, u1, v0, v1), free in zip(VOIDS, gaps):
        for v, side in ((v0, "s"), (v1, "n")):
            stops = [u0, *[u for a, b, q in free if q == side for u in (a, b)], u1]
            for a, b in zip(stops[::2], stops[1::2]):
                rail(m, [(a, v), (b, v)], level_, detail)
        for u in (u0, u1):
            rail(m, [(u, v0), (u, v1)], level_, detail)
    u0, u1, v0, v1 = station.LANDING
    for u in (u0, u1):
        rail(m, [(u, v0), (u, v1)], level_, detail)


def climbs(m, detail):
    """The stair, the escalators and the lifts between the street and the platforms, and the steps from the forecourt."""
    moving(m, (22.1, 70), (22.1, 56), 1.15, STREET + .01, DECK, detail, True)
    for u, v0, v1 in ((22.6, 133.5, 151), (22.95, 183.5, 201)):
        moving(m, (u, v0), (u, v1), 1.62, STREET + .01, DECK, detail)
    for u in (86.4, 94.4):
        moving(m, (u, 246.7), (u, 235.8), 1, STREET + .01, DECK, detail)
    lift(m, (21.8, 16.35), (0, 1), 2.1, STREET, DECK, detail)
    lift(m, (22.75, 164.7), (0, 1), 2.1, STREET, DECK, detail)
    # From the forecourt on Euston Road through the arch of the hotel. The first steps bridge the parapet of the map's ramp.
    c, half = 56.2, 2.68
    for v0, v1, z0, z1, wide in ((-21.6, -18.6, 5.27, 6.16, 3.2), (-15, -12.6, 6.16, DECK, half)):
        w = Line((c, v0), (c, v1))
        n = 6 if detail else 1
        for k in range(n):
            t, h = w.long / n, (z1 - z0) / n
            if detail:
                w.end(m, WHITE, k * t, -wide, wide, z0 + k * h, z0 + (k + 1) * h, -1)
                w.flat(m, FLOOR, k * t, (k + 1) * t, -wide, wide, z0 + (k + 1) * h)
            else:
                w.flat(m, FLOOR, 0, w.long, -wide, wide, (z0, z1))
        for o in (-wide, wide) if v0 < -20 else ():
            w.wall(m, WHITE, 0, w.long, o, 4, (z0 + .9, z1 + .9), 0)
    w = Line((c, -18.62), (c, -2.9))
    w.flat(m, FLOOR, 0, 3.64, -half, half, 6.16), w.flat(m, FLOOR, 6, w.long, -half, half, DECK)
    for h in (-1, 1):                       # beside the arch the steps are wider than the way behind it
        a, b = sorted((h * half, h * 3.2))
        w.end(m, WHITE, 0, a, b, 4, 6.975, -1)


# The part for the trains to the continent. Nobody gets in without a passport.
GLASS_LINE = [(76.7, 13.8), (32.4, 13.8), (32.4, 243.2), (31, 243.2)]


def closed(m, detail):
    high = DECK + 2.7
    for a, b in zip(GLASS_LINE, GLASS_LINE[1:]):
        w = Line(a, b)
        w.wall(m, CLEAR, 0, w.long, 0, DECK, high, 0)
        if not detail:
            continue
        n = max(1, round(w.long / 2.98))
        for k in range(n + 1):
            t = w.long * k / n
            w.box(m, DARK, t - .06, t + .06, -.1, .1, DECK, high, (0, 1))
        for z in (DECK + 1.1, high):
            w.box(m, STEEL, 0, w.long, -.08, .08, z - .1, z, (0,) if z == high else ())
    for u in (31, 76.25):                   # fences along the platforms in the north
        fence(m, (u, 243.2 if u < 40 else 232), (u, NORTH), lambda p: DECK, detail)
    for a, b in ((31, 35.4), (42, 51.1), (57.7, 67.1), (70.8, 76.25)):      # and across their ends
        fence(m, (a, NORTH - .2), (b, NORTH - .2), lambda p: DECK, detail)
    if not detail:
        return
    for u in (44, 63.5):                    # closed gates in the glass, below blue signs
        w = Line((u - 2.4, 13.8), (u + 2.4, 13.8))
        w.box(m, DARK, 0, w.long, -.14, .14, DECK, DECK + 2.3, (0,))
        for k in (1, 2, 3):
            w.box(m, STEEL, 1.2 * k - .06, 1.2 * k + .06, -.2, .2, DECK, DECK + 2.3, (0,))
        w.box(m, BLUE, -.1, w.long + .1, -.2, .2, DECK + 2.3, DECK + 3.1)
    # The escalators from these platforms down to the hall of the arrivals.
    u0, u1, v0, v1 = station.EXITS
    pit = s.box(u0, v0, u1, v1)
    sides(m, WHITE, pit, STREET, DECK, True), cover(m, FLOOR, pit, STREET)
    for u in (52.55, 57.05):
        moving(m, (u, v0 + .3), (u, v1), .75, STREET + .01, DECK, True)
    rail(m, [(u0, v1), (u0, v0), (u1, v0), (u1, v1)], lambda p: DECK, True)
    rail(m, [(53.4, v1), (56.2, v1)], lambda p: DECK, True)
    # The masts of the platforms: a leaning foot and a long arm with lamps.
    for v in (33, 75, 117, 159, 201):
        for u in (33.8, 46.6, 62.4, 73.4):
            if (33 < u < 34) and v > 40:
                continue
            w = Line((u, v), (u, v + 1))
            w.box(m, DARK, -.5, .5, -.35, .35, DECK, DECK + .35, (0,))
            bar(m, STEEL, w.at(-.2, 0, DECK + .3), w.at(.25, 0, DECK + 4.4), .4, 5)
            half = 1.3 if u < 34 or u > 73 else 4.2
            w.box(m, STEEL, 0, .5, -half, half, DECK + 4.3, DECK + 4.55)
            w.box(m, WHITE, -3, 3.4, -.14, .14, DECK + 4.12, DECK + 4.3)
    for u in (44.6, 60):                    # maps and seats
        for v in (55, 98, 140, 182):
            w = Line((u, v), (u, v + 1))
            w.box(m, BLUE, -.6, .6, -.1, .1, DECK + .3, DECK + 2.6, (0,))
            seat(m, (u + 2.2, v), (0, 1), DECK)


def seat(m, p, d, z, long=2.4):
    """A bench of steel with a back."""
    w = Line(p, np.add(p, d))
    w.box(m, STEEL, -long / 2, long / 2, -.28, .28, z + .4, z + .48, (0,)), w.box(m, STEEL, -long / 2, long / 2, .2, .28, z + .48, z + .9, (0,))
    for t in (-long * .35, long * .35):
        w.box(m, DARK, t - .05, t + .05, -.2, .2, z, z + .4, (0, 1))


def hang(m, u, v, z, wide, along=(1, 0), up=1.2, colour=BLUE):
    """A blue sign on two rods, with plain strokes in the place of words."""
    w = Line((u, v), np.add((u, v), along))
    half = wide / 2
    w.box(m, colour, -half, half, -.08, .08, z, z + .85)
    for t in (-half * .7, half * .7):
        w.box(m, DARK, t - .05, t + .05, -.05, .05, z + .85, z + .85 + up, (0, 1))
    for h in (-1, 1):
        for k, (a, b) in enumerate(((.1, .62), (.1, .78), (.1, .5))):
            w.wall(m, WHITE, -half + a * wide, -half + b * wide, .09 * h, z + .62 - .24 * k, z + .7 - .24 * k, h)
        w.wall(m, AMBER, half - .1 * wide - .22, half - .1 * wide, .09 * h, z + .55, z + .75, h)


def board(m, u, v, z, wide, high, seed, along=(1, 0), panels=2):
    """A dark board with plain rows of amber light."""
    w = Line((u, v), np.add((u, v), along))
    w.box(m, DARK, -wide / 2, wide / 2, -.18, .18, z, z + high)
    each = wide / panels
    for h in (-1, 1):
        for k in range(panels):
            a = -wide / 2 + each * k
            lights(m, w, .19 * h, z + .1, z + high - .1, a + .1, a + each - .1, h, seed + k, max(3, round(high / .3)))


def barriers(m, detail):
    """The gate lines to the Midland trains and to the southeastern trains, open for people who walk."""
    deck = lambda p: DECK
    v = 243.2
    for a, b in ((-7.45, -1.4), (5.6, 9.4), (19.4, 31)):
        fence(m, (a, v), (b, v), deck, detail)
    for a, b in ((-1.4, 5.6), (9.4, 19.4)):
        gates(m, (a, v), (b, v), deck, detail)
    v = 249.4
    for a, b in ((76.25, 77.6), (83.4, 90.6), (97.6, 98.9)):
        fence(m, (a, v), (b, v), deck, detail)
    for a, b in ((77.6, 83.4), (90.6, 97.6)):
        gates(m, (a, v), (b, v), deck, detail)


# The ways down to the Underground, from the notes of its model: the middle of the opening and the way in. Their floors lie at 17 m.
TUBE = {"hall": ((98.76, 214.63), (.587, -.809)), "escalators": ((91.42, 246.07), (.042, -.999))}
TUBE_FLOOR = .01


def shut(m, w, t0, t1, z, high, detail):
    """A plain dark gate between two points of a line, with bars before it and a blue band above. People see its right side."""
    w.box(m, DARK, t0, t1, 0, .12, z - .8, z + high, (0, 1))
    if detail:
        w.box(m, BLUE, t0, t1, -.12, .12, z + high, z + high + .5)
        n = max(2, round((t1 - t0) / .6))
        for k in range(1, n):
            t = t0 + (t1 - t0) * k / n
            w.box(m, STEEL, t - .05, t + .05, -.08, 0, z, z + high, (0, 1, 4))


def underground(m, detail):
    """Plain closed gates before every way down: two of the Tube, those of the trains deep below, and the one in the south."""
    for name, (p, d) in TUBE.items():
        if TUBE_OPEN and name == "escalators":
            continue
        w = Line(p, np.add(p, d))           # t runs into the Tube
        z, deep = TUBE_FLOOR, {"hall": .4, "escalators": 3}[name]
        for h in (-1, 1):
            w.box(m, STEEL, 0, deep, *sorted((h * 1.4, h * 1.62)), z - .8, z + 2.6, (0,))
        w.box(m, BLUE, 0, deep, -1.62, 1.62, z + 2.6, z + 3.05)
        w.box(m, DARK, .06, .16, -1.4, 1.4, z - .8, z + 2.6, (0, 1))
        w.end(m, STEEL, deep, -1.62, 1.62, z - .8, z + 2.6, 1)
        if detail:
            for o in np.linspace(-1.15, 1.15, 5):
                w.box(m, STEEL, 0, .06, o - .05, o + .05, z, z + 2.6, (0, 1, 3))
            w.end(m, WHITE, -.02, -.7, .7, z + 2.75, z + 2.9, -1)
    w = Line((5, 235.45), (18.4, 235.45))   # escalators, a stair and a lift go down here to the platforms deep below
    shut(m, w, .8, 5.6, STREET, 2.6, detail), shut(m, w, 7.6, 12.6, STREET, 2.6, detail)
    shut(m, Line((EAST_SHOPS, 1.45), (WEST_SHOPS, 1.45)), 9.4, 15, STREET, 2.8, detail)


# The statues. Their own axes are x forward, y up and z to the right, in metres for a person of common size.
def lovers():
    """A couple in each other's arms. The man has a bag on his back, the woman holds his face."""
    man = [limb((.22, .05, .12, .08), (.2, .5, .11, .09), (.19, .92, .08, .12)), limb((.2, .05, -.12, .08), (.2, .5, -.11, .09), (.19, .92, -.08, .12)),
           limb((.19, .95, 0, .17), (.18, 1.36, 0, .17)), ball((.17, 1.42, 0), (.13, .1, .24)), ball((.09, 1.7, 0), (.11, .14, .1)),
           limb((.17, 1.42, .23, .065), (.02, 1.2, .29, .06), (-.24, 1.14, .1, .055)), limb((.17, 1.42, -.23, .065), (.02, 1.1, -.29, .06), (-.22, .98, -.08, .055)),
           ball((.42, 1.18, 0), (.13, .25, .18)), ball((.14, .06, .12), (.15, .06, .06)), ball((.12, .06, -.12), (.15, .06, .06))]
    woman = [limb((-.2, .07, .11, .06), (-.2, .5, .1, .08), (-.17, .92, .06, .12)), limb((-.26, .09, -.11, .06), (-.21, .5, -.1, .08), (-.17, .92, -.06, .12)),
             ball((-.15, .05, .11), (.14, .05, .06)), ball((-.2, .06, -.11), (.14, .05, .06)),
             limb((-.18, .75, 0, .17), (-.17, 1, 0, .15), (-.12, 1.3, 0, .13)), ball((-.12, 1.33, 0), (.11, .09, .19)), ball((-.04, 1.6, 0), (.1, .12, .09)), ball((-.12, 1.6, 0), (.1, .14, .11)),
             limb((-.12, 1.34, .18, .05), (.06, 1.36, .25, .045), (.1, 1.62, .1, .045)), limb((-.12, 1.34, -.18, .05), (.1, 1.42, -.25, .045), (.2, 1.5, -.15, .045))]
    return melt(.035, *man, *woman)


def poet():
    """A round man who looks up at the roof and holds his hat. The wind lifts his coat."""
    return melt(.045, limb((.03, .05, .11, .08), (.02, .5, .1, .1), (0, .85, .08, .13)), limb((-.06, .05, -.11, .08), (0, .5, -.1, .1), (0, .85, -.08, .13)),
                limb((0, .8, 0, .2), (.02, 1.1, 0, .23), (-.03, 1.36, 0, .17)), ball((-.03, 1.4, 0), (.13, .1, .24)), ball((-.07, 1.62, 0), (.12, .13, .11)),
                ball((-.14, 1.7, 0), (.19, .05, .19), [(.8, .6, 0), (-.6, .8, 0), (0, 0, 1)]), limb((-.03, 1.4, .22, .07), (-.02, 1.55, .4, .06), (-.12, 1.76, .17, .055)),
                limb((-.03, 1.38, -.23, .07), (.04, 1.1, -.31, .06), (.1, .9, -.3, .05)), ball((.11, .74, -.31), (.16, .13, .05)),
                limb((-.14, 1.2, .1, .1), (-.28, .75, .14, .09), (-.5, .5, .16, .05)), limb((-.14, 1.2, -.1, .1), (-.26, .75, -.14, .09), (-.42, .48, -.18, .05)),
                ball((.1, .05, .11), (.15, .055, .065)), ball((.02, .05, -.11), (.15, .055, .065)))


def stand(m, tris, p, z, face, size):
    f = way(np.asarray(face, float) / np.linalg.norm(face))
    r = np.cross(f, UP)
    x, y, w = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
    m.add(DARK, p3(*p, z) + x[..., None] * f + y[..., None] * UP + w[..., None] * r)


def statues(m, detail):
    """The couple under the clock is 9 m high with its foot. The poet is a little larger than life."""
    a, b = (54, 9.2), (14, 69)
    if not detail:
        for p, r, high in ((a, 1.9, 9), (b, .8, 2.3)):
            post(m, DARK, p, [(r, DECK), (r, DECK + 1.2), (r * .6, DECK + 1.2), (r * .45, DECK + high)], 5)
        return
    post(m, DARK, a, [(2, DECK), (2, DECK + .3), (1.75, DECK + .35), (1.75, DECK + 1.35), (1.85, DECK + 1.4), (1.85, DECK + 1.5), (.01, DECK + 1.5)], 12)
    stand(m, statue(lovers(), (-.5, -.02, -.45), (.65, 1.95, .45), .035, 1500, lambda v: np.where(v[:, 1] > 1.3, 3, 1)), a, DECK + 1.48, (-1, .15), 4.15)
    post(m, STEEL, b, [(.8, DECK), (.8, DECK + .12), (.01, DECK + .13)], 10)
    stand(m, statue(poet(), (-.65, -.02, -.5), (.4, 1.95, .55), .04, 700, lambda v: np.where(v[:, 1] > 1.4, 3, 1)), b, DECK + .12, (.35, -1), 1.15)


def terrace(m):
    """What stands on the level of the platforms: the long bar, the cafes along the western wall, benches, signs and boards."""
    z = DECK
    # The long bar before the glass wall: round seats of dark leather with a table in each.
    for k in range(20):
        v = 57 + 4.75 * k
        if 99 < v < 107:
            continue
        w = Line((31.3, v), (31.3, v + 1))
        w.box(m, DARK, -1.9, 1.9, -.95, -.7, z, z + 1.25, (0,))
        for h in (-1, 1):
            w.box(m, DARK, *sorted((h * 1.9, h * 1.65)), -.7, .75, z, z + 1.15, (0,)), w.box(m, BLUE, *sorted((h * 1.65, h * 1.1)), -.7, .6, z, z + .48, (0,))
        w.box(m, TIMBER, -.55, .55, -.45, .45, z + .7, z + .76), w.box(m, DARK, -.06, .06, -.06, .06, z, z + .7, (0, 1))
        post(m, WHITE, w.spot(1.77, .5), [(.05, z + 1.15), (.05, z + 1.6), (.28, z + 1.62), (.01, z + 1.9)], 5)
    # Its counter on the second bridge, below a dark round roof on posts.
    w = Line((27.4, 99), (27.4, 106.5))
    w.box(m, TIMBER, 0, w.long, -1.6, -1, z, z + 1.1, (0,)), w.box(m, TIMBER, 0, w.long, 1, 1.6, z, z + 1.1, (0,)), w.box(m, WHITE, -.1, w.long + .1, -1.75, 1.75, z + 1.1, z + 1.17)
    w.box(m, DARK, 2.2, 5.3, -.5, .5, z + 1.17, z + 2.5)
    for t in (.3, w.long - .3):
        for o in (-1.3, 1.3):
            w.box(m, STEEL, t - .06, t + .06, o - .06, o + .06, z + 1.1, z + 3, (0, 1))
    shape = s.box(24.6, 98, 30.2, 107.5).buffer(-.8).buffer(.8, quad_segs=3)
    sides(m, DARK, shape, z + 3, z + 3.7), cover(m, DARK, shape, z + 3.7), cover(m, STEEL, shape, z + 3, False)
    # Cafes: tables, umbrellas and low screens of cloth.
    rng = np.random.default_rng(9)
    for v0, v1, roofs in ((27, 45, True), (113, 128, False), (136, 149, True), (170, 182, False)):
        for u in (5.2, 8.9):
            for v in np.arange(v0 + 1.4, v1 - 1, 3.1):
                table(m, (u + rng.uniform(-.2, .2), v + rng.uniform(-.3, .3)), z, rng.uniform(0, 90))
        for a, b in (((10.9, v0), (10.9, v1)), ((3.8, v0), (10.9, v0)), ((3.8, v1), (10.9, v1))):
            w = Line(a, b)
            w.wall(m, STEEL, 0, w.long, 0, z + .1, z + .95, 0)
            for t in np.linspace(0, w.long, max(2, round(w.long / 3) + 1)):
                w.box(m, DARK, t - .05, t + .05, -.05, .05, z, z + 1, (0,))
        for v in np.arange(v0 + 3, v1 - 2, 6) if roofs else ():
            p, r = (7.3, v), 2.5
            post(m, DARK, p, [(.07, z), (.07, z + 3.2)], 4)
            top = p3(*p, z + 3.5)
            c = [(p[0] + x * r, p[1] + y * r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for a, b in zip(c, c[1:] + c[:1]):
                out = way(np.add(a, b) / 2 - p)
                for sign in (1, -1):
                    f = np.array([p3(*a, z + 2.6), p3(*b, z + 2.6), top])
                    m.add(WHITE, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), out + 2 * UP) * sign > 0 else f[::-1]])
                Line(a, b).wall(m, WHITE, 0, 2 * r, 0, z + 2.35, z + 2.6, 0)
    # The dark red feet of the ribs along both walls.
    for k in range(23):
        v = 9.4 + k * (station.SHED - .8 - 9.4) / 22
        for u0, u1 in ((1.95, 3.75), (74.85, 76.7)):
            Line((u0, v), (u1, v)).box(m, BRICK, 0, u1 - u0, -.45, .45, z, z + 1, (0,))
    for u, v, d in ((40, 12.6, (1, 0)), (45, 12.6, (1, 0)), (67, 12.6, (1, 0)), (9.6, 158, (1, 0)), (14, 204, (1, 0)), (19, 204, (1, 0)), (26, 206, (0, 1)), (13, 226, (1, 0)), (22, 226, (1, 0)), (28.5, 233, (0, 1))):
        seat(m, (u, v), d, z, 3)
    # The big board before the gates, on two posts, with a round clock in its middle.
    for h in (-1, 1):
        board(m, 14.4 + 4.1 * h, 238.6, z + 3.4, 6, 2, 40 + h)
        w = Line((14.4 + 7.4 * h, 238.6), (15.4 + 7.4 * h, 238.6))
        w.box(m, STEEL, -.15, .15, -.15, .15, z, z + 5.6, (0,))
    w = Line((14.4, 238.6), (15.4, 238.6))
    w.box(m, DARK, -1.1, 1.1, -.18, .18, z + 3.4, z + 5.4), w.box(m, STEEL, -7.4, 7.4, -.3, .3, z + 5.4, z + 5.6)
    dial(m, w, .2, z + 4.4, .8)
    board(m, 94, 245.2, z + 3.1, 4.4, 1.3, 50), board(m, 80.4, 247.6, z + 3.1, 4.4, 1.3, 52)
    for u, v in ((94, 245.2), (80.4, 247.6)):
        for t in (-1.9, 1.9):
            Line((u + t, v), (u + t + 1, v)).box(m, STEEL, -.07, .07, -.07, .07, z, z + 3.1, (0, 1))
    for u, v, wide in ((8.8, 51, 3.6), (8.8, 104, 3.6), (8.8, 157, 3.6), (14, 210, 4.4), (24, 210, 4.4), (40, 7, 4)):
        w = Line((u, v), (u + 1, v))
        hang(m, u, v, z + 2.7, wide, up=0)
        for t in (-wide / 2 + .2, wide / 2 - .2):
            w.box(m, DARK, t - .06, t + .06, -.06, .06, z, z + 2.7, (0, 1))
    piano(m, (13, 45.5), z)


def dial(m, w, o, z, r):
    """A plain round clock face, seen from both sides."""
    turn = np.linspace(0, 2 * np.pi, 13)
    for h in (-1, 1):
        at = lambda t, q=r: w.at(q * np.cos(t), h * o, z + q * np.sin(t))
        for a, b in zip(turn, turn[1:]):
            f = np.array([w.at(0, h * o, z), at(a), at(b)])
            m.add(BLUE, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), w.left * h) > 0 else f[::-1]])
        for a, q in ((1.1, .45), (2.6, .7)):
            bar(m, WHITE, w.at(0, h * (o + .03), z), w.at(q * np.cos(a), h * (o + .03), z + q * np.sin(a)), .1)


def piano(m, p, z):
    w = Line(p, np.add(p, (1, 0)))
    w.box(m, DARK, -.75, .75, 0, .4, z, z + 1.2, (0,)), w.box(m, DARK, -.75, .75, -.3, 0, z + .6, z + .75), w.box(m, WHITE, -.65, .65, -.27, -.05, z + .75, z + .78, (0,))
    w.box(m, DARK, -.35, .35, -.95, -.6, z + .42, z + .5), w.box(m, DARK, -.3, .3, -.9, -.65, z, z + .42, (0, 1))


def arcade(m):
    """What stands and hangs on the level of the street."""
    z = STREET
    # Lamps in the ceiling: short strips between the columns, and long rows below the bridges and in the hall.
    lamp = lambda u0, u1, v0, v1: cover(m, WHITE, s.box(u0, v0, u1, v1), UNDER - .03, False)
    for u, v in COLUMNS:
        c = 13.6 if u < 20 else 30.9
        lamp(c - .65, c + .65, v + 2.15, v + 2.32)
    for v0, v1 in ((2.5, 13), (44.5, 53.5), (98.3, 107.5), (152.3, 161.5), (202.3, 213.5)):
        for u in (17.5, 20.6, 23.7, 26.8):
            for v in np.arange(v0, v1 - 1.4, 2.6):
                lamp(u - .08, u + .08, v, v + 1.5)
    for u in np.arange(6, 75, 3.4):
        for v in (216.2, 220.3, 224.4, 228.5):
            lamp(u - .08, u + .08, v, v + 1.8)
    for v in np.arange(234, 290, 3.2):
        lamp(39, 42, v, v + .16)
    for v in np.arange(309, 340, 4):
        lamp(26, 28.6, v, v + .16)
    for u in np.arange(36, 82, 4):
        c = np.interp(u, [39.7, 55.6], [95.3, 100.5])
        lamp(u, u + 1.6, c - .1, c + .1)
    for u in np.arange(-22, 11, 4):
        lamp(u, u + 1.6, 98.2 - .096 * (u + 6), 98.4 - .096 * (u + 6)), lamp(u, u + 1.6, 116.7, 116.9)
    # Blue signs.
    for u, v in ((18, 11.5), (26, 11.5), (18, 48), (26, 50), (18, 102), (26, 104), (18, 156), (26, 158), (18.5, 207), (26, 207)):
        hang(m, u, v, 3.7, 3.4, up=.85)
    for u, v in ((14, 221), (24, 224), (34, 221), (46, 224), (58, 221), (70, 224)):
        hang(m, u, v, 3.7, 3.2, (0, 1), .85)
    hang(m, 40.4, 246, 3.7, 3.4, up=.85), hang(m, 40.4, 270, 3.7, 3.4, up=.85)
    # The closed doors of the arrivals from the continent, and the closed gates of the departures.
    w = Line((EAST_SHOPS - .02, 56), (EAST_SHOPS - .02, 64))        # the arcade is on its left
    w.box(m, WHITE, 0, w.long, 0, .12, z, UNDER - .02, (0, 1, 2)), w.box(m, BLUE, .3, w.long - .3, .12, .3, 3.5, 4.4)
    for k in range(4):
        w.wall(m, DARK, 1 + 1.55 * k, 2.4 + 1.55 * k, .14, z, z + 2.5, 1), w.wall(m, STEEL, 1.1 + 1.55 * k, 2.3 + 1.55 * k, .16, z + 1, z + 1.2, 1)
    w = Line((37, 98.2), (51, 102.4))       # the way to Pancras Road is on its right
    shut(m, w, .6, 6.8, z, 2.5, True), shut(m, w, 7.4, 13.4, z, 2.5, True)
    for k in range(5):                      # machines for drinks, and signs above
        Line((56.4 + 1.3 * k, 103.4), (57.4 + 1.3 * k, 103.4)).box(m, (BLUE, DARK, STEEL)[k % 3], 0, 1.1, -.5, .05, level(58, 100), level(58, 100) + 1.9, (0, 4))
    hang(m, 53, 99.8, 3.7, 3.2, (0, 1), .85), hang(m, 72, 100.5, 3.6, 3.2, (0, 1), .95)
    # The round desk of steel, two pianos and benches.
    post(m, STEEL, (22, 48.5), [(2, z), (2, z + .9), (2.15, z + 1.05), (1.6, z + 1.07), (1.6, z + .5)], 12)
    Line((22, 48.5), (23, 48.5)).box(m, DARK, -.35, .35, -.1, .1, z + 1, z + 1.5)
    piano(m, (18.2, 154), z)
    for v in (80, 84, 88, 118, 122, 126, 172, 176):
        for u in (20.6, 23.4) if v not in (172, 176) else (18.6,):
            seat(m, (u, v), (0, 1), z, 3)
    # Kiosks with a counter all round, and tall screens.
    for u, v, long in ((22, 36, 3.2), (19, 168, 2.4)):
        w = Line((u, v - long), (u, v + long))
        w.box(m, WHITE, 0, w.long, -1.5, 1.5, z, z + 1.05, (0, 1)), w.box(m, AMBER, .5, w.long - .5, -1.1, 1.1, z + .9, z + .95, (0,))
        for h in (-1, 1):
            w.wall(m, CLEAR, 0, w.long, 1.5 * h, z + 1.05, z + 1.5, 0), w.box(m, STEEL, 0, w.long, *sorted((1.55 * h, 1.4 * h)), z + 1, z + 1.08)
        for t in (0, w.long):
            w.end(m, CLEAR, t, -1.5, 1.5, z + 1.05, z + 1.5, 0)
        w.box(m, STEEL, w.long / 2 - .5, w.long / 2 + .5, -.6, .6, z + .95, z + 2.2)
    for k, (u, v) in enumerate(((18, 30), (26.4, 74), (17.6, 104), (26.4, 140), (17.6, 196), (34, 222.5), (52, 219), (68, 226), (43, 252))):
        w = Line((u - .6, v), (u + .6, v))
        w.box(m, DARK, 0, 1.2, -.14, .14, z, z + 2.5, (0,))
        for h in (-1, 1):
            w.wall(m, (BLUE, AMBER, WHITE)[(k + h) % 3], .1, 1.1, .15 * h, z + .75, z + 2.35, h)
    board(m, 40.5, 233, 3.6, 5.4, 1.5, 60), board(m, 22.5, 159.5, 3.6, 4.6, 1.4, 63)
    # Machines for tickets, in the wall of the circle and near the gates of the trains deep below.
    for u in [19.5 + 1.3 * k for k in range(5)]:
        w = Line((u, 230.6), (u + 1.1, 230.6))
        w.box(m, BLUE, 0, 1, -.35, .35, z, z + 1.95, (0, 4)), w.wall(m, WHITE, .2, .8, -.36, z + 1, z + 1.5, -1)


def platforms(m):
    z = DECK
    # Dark pillars with the numbers at the heads of the platforms.
    heads = [(-.8, 250.4, "1", 1), (4.6, 250.4, "2", 1), (17.8, 250.4, "3", 1), (27.2, 250.4, "4", 1), (81.2, 250.8, "11", 1), (90.6, 250.8, "12", 1),
             (34.2, 24, "5", 1), (43.4, 24, "6", 1), (49.8, 24.6, "7", 1), (59.2, 24, "8", 1), (65.6, 250.4, "9", 1), (72.4, 250.4, "10", 1)]
    for u, v, text, h in heads:
        w = Line((u - .55, v), (u + .55, v))
        w.box(m, DARK, 0, 1.1, -.2, .2, z, z + 3.1, (0,))
        for k in (-1, 1):
            w.wall(m, BLUE, .05, 1.05, .21 * k, z + .9, z + 2.9, k)
            number(m, text, .62, w.at(.55, .225 * k, z + 1.5), w.ahead * -k, w.left * k)
            lights(m, w, .22 * k, z + 2, z + 2.8, .1, 1, k, 400 + int(text), 3)
    # Red buffers, as in the photos, and rails before them.
    for u0, u1, v0, middles in station.BEDS:
        for c in middles:
            Line((c - 1.25, v0 + 1.5), (c + 1.25, v0 + 1.5)).box(m, BRICK, 0, 2.5, 0, .12, station.BED + .45, station.BED + 1.2, (0,))
        fence(m, (u0 + .05, v0 - .15), (u1 - .05, v0 - .15), lambda p: z, True)
    # Boards, benches and grey boxes along the platforms.
    for u, names in ((2.2, "12"), (14.4, "23"), (28.4, "4"), (79.5, "11"), (94, "12")):
        for v in (290, 345, 400):
            w = Line((u - 1.5, v), (u + 1.5, v))
            for t in (.3, 2.7):
                w.box(m, STEEL, t - .06, t + .06, -.06, .06, z, z + 3.5, (0, 1))
            w.box(m, BLUE, 0, 3, -.1, .1, z + 2.65, z + 3.5)
            for h in (-1, 1):
                w.wall(m, DARK, .95, 2.05, .11 * h, z + 2.72, z + 3.43, h), lights(m, w, .12 * h, z + 2.72, z + 3.4, 1, 2, h, int(v + u), 4)
                for k, text in enumerate([names] if names in ("11", "12") and u > 50 else names):
                    number(m, text, .46, w.at(.5 + 2 * k, .115 * h, z + 3.08), w.ahead * -h, w.left * h)
        for v in (268, 312, 330, 370, 420):
            seat(m, (u, v), (0, 1), z)
        Line((u, 300), (u, 301)).box(m, STEEL, 0, 1.6, -.4, .4, z, z + 1.8, (0,))
        for v in np.arange(262, NORTH - 4, 12):     # lamps on posts
            post(m, STEEL, (u, v), [(.08, z), (.08, z + 4.6)], 4)
            Line((u, v), (u, v + 1)).box(m, WHITE, -.9, .9, -.12, .12, z + 4.5, z + 4.62)


def build(detail):
    m = Model(MATERIALS)
    street(m, detail)
    columns(m, detail)
    openings(m, detail)
    climbs(m, detail)
    closed(m, detail)
    barriers(m, detail)
    underground(m, detail)
    statues(m, detail)
    if detail:
        terrace(m)
        arcade(m)
        platforms(m)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
