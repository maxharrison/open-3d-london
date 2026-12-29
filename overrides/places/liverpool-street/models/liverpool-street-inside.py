"""The inside of Liverpool Street station: the walkways at street level round the hall, with their shops, the stairs and escalators
down to it, the ticket gates, the departure board, the shops below the walkways, and platforms 11 to 17 with the hall that leads to
them. liverpool-street.py has the roof, the walls, the towers, the floor of the hall and platforms 1 to 10, and explains the axes u and v.
Heights are measured from 12.99 m above sea level.

OSM gives the walkways, the shops, the stairs, the gates and the platforms. The photos give their looks and the height of the
ceilings. What is guessed: the places of benches, signs, machines and the information desk, the columns between platforms 11 and 17,
and the goods in the shops."""

import importlib
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

station = importlib.import_module("liverpool-street")
HALL, STREET, CEILING, DEEP = station.HALL, station.FLOOR, station.CEILING, station.DEEP

FLOOR, STEEL, DARK, CLEAR, AMBER, BLUE, WHITE, RED = "floor", "steel", "dark", "clear", "amber", "blue", "white", "red"
MATERIALS = {FLOOR: (0xAFABA2, 0, .4), STEEL: (0x8F9294, .1, .55), DARK: (0x303337, 0, .75), CLEAR: (0xA9BABC, 0, .1), AMBER: (0xD59A2E, 0, .6),
             BLUE: (0x2A3054, 0, .7), WHITE: (0xDDDCD6, 0, .6), RED: (0x8E2B2B, 0, .7)}
TIMBER = STEEL                              # benches and goods
UP, DOWN = np.array([0, 1., 0]), np.array([0, -1., 0])
box_ = s.box


def p3(u, v, z):
    return np.array([u, z, -v], float)


def way(d, z=0):
    return np.array([d[0], z, -d[1]], float)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    f = f[np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-6]
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def cover(m, name, shape, z, up=True):
    """A flat shape at one height, or at a height that depends on the place."""
    f = z if callable(z) else (lambda u, v: z)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part)) if q.area > 1e-4]
            t = np.array([[p3(u, v, f(u, v)) for u, v in q] for q in t])
            m.add(name, t if up else t[:, ::-1])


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


def shop(m, w, z, top, seed, colour, deep=.8):
    """The front of a shop on the left of w: lit shelves behind slim posts, and a plain band above."""
    rng = np.random.default_rng(seed)
    band = top - (.7 if top - z > 2.5 else .55)
    w.wall(m, WHITE, 0, w.long, .05, z, band, 1)
    w.box(m, colour, 0, w.long, deep - .15, deep, band, top, (1, 2))
    w.flat(m, WHITE, 0, w.long, .05, deep, band, DOWN)
    n = max(1, round(w.long / 2.7))
    step = w.long / n
    for k in range(n + 1):
        t = np.clip(step * k, .06, w.long - .06)
        w.box(m, DARK, t - .06, t + .06, deep - .12, deep, z, band, (0, 1))
    for k in range(n):
        a = step * k
        if k % 4 == 1:                      # a door that stands open
            continue
        w.wall(m, CLEAR, a, a + step, deep - .06, z, band, 1)
        w.box(m, (TIMBER, DARK, WHITE)[rng.integers(3)], a + .2, a + step - .2, .12, .5, z, z + .9, (0, 2))
        for y in (1.4, 2.):
            if z + y + .35 > band:
                continue
            x = a + .15
            while x < a + step - .5:
                wide = rng.uniform(.45, .95)
                w.wall(m, (AMBER, BLUE, TIMBER, STEEL, DARK, AMBER)[rng.integers(6)], x, min(x + wide, a + step - .15), .1, z + y, z + y + rng.uniform(.28, .46), 1)
                x += wide + rng.uniform(.1, .25)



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
    n = max(2, round(w.long / (1.14 if detail else 1.7)))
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
        n = max(1, round(w.long / 2.2))
        for k in range(n + 1):
            t = w.long * k / n
            w.box(m, STEEL, t - .05, t + .05, -.05, .05, z[0] + (z[1] - z[0]) * k / n - .05, z[0] + (z[1] - z[0]) * k / n + 1.3, (0,))


def bench(m, points, z):
    """A bench of timber along a bent line, with seats on both sides of its back."""
    line = s.LineString(points)
    back, seat = line.buffer(.16, quad_segs=3), line.buffer(.72, quad_segs=4)
    cover(m, TIMBER, seat.difference(back), z + .44), sides(m, TIMBER, seat, z + .1, z + .44), sides(m, DARK, line.buffer(.55, quad_segs=2), z, z + .1)
    cover(m, TIMBER, back, z + .85), sides(m, TIMBER, back, z + .44, z + .85)


def bow(u, v, r, a0, a1):
    """Points on a piece of a circle, from one angle to another."""
    return [(u + r * np.cos(np.radians(a)), v + r * np.sin(np.radians(a))) for a in np.linspace(a0, a1, 7)]


# The walkways at street level. OSM gives their edges; those in Bishopsgate lie 4 m further west here, beside the gable of the survey.
SOFFIT = CEILING + .05
WALKS = {"west": [(.8, 6.8), (3, 6.8), (3, 25.3), (.8, 25.3)], "north": [(.8, 25.3), (113.05, 25.3), (113.05, 40.2), (97, 40.2), (97, 35.5), (.8, 35.5)],
         "shops": [(.8, 35.5), (10.6, 35.5), (10.6, 95.1), (2.8, 95.1), (2.8, 111.7), (.8, 111.7)], "east": [(112, 10.2), (113.05, 10.2), (113.05, 25.3), (112, 25.3)],
         "south": [(46, 6.8), (46.2, 8.6), (47, 9.6), (48.3, 10.1), (50.3, 10.2), (103.6, 10.2), (103.6, 13.9), (107, 13.9), (107, 10.2), (113.05, 10.2), (113.05, 7.5), (49.1, 7.5), (49.1, 6.8)],
         "platform": [(87.65, 35.5), (97, 35.5), (97, 40.6), (94, 40.6), (94, 38.95), (87.65, 38.95)]}
GAPS = [(4.75, 8.35), (17.8, 22.7)]         # where the escalators and the stairs begin at the edge in the south
EDGES = [[(8.35, 6.8), (17.8, 6.8)], [(22.7, 6.8), (46, 6.8), (46.2, 8.6), (47, 9.6), (48.3, 10.1), (50.3, 10.2), (103.6, 10.2)], [(103.6, 13.9), (107, 13.9), (107, 10.2), (112, 10.2)],
         [(112, 10.2), (112, 25.3)], [(112, 25.3), (3, 25.3)], [(3, 25.3), (3, 6.8)], [(3, 6.8), (4.75, 6.8)], [(2.8, 95.2), (2.8, 111.7), (.8, 111.7)]]


def walkways(m, detail):
    shape = s.union_all([s.Polygon(ring) for ring in WALKS.values()])
    cover(m, FLOOR, shape, STREET)
    cover(m, WHITE, shape, SOFFIT, False)
    for part in s.get_parts(shape):
        c = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        for a, b in zip(c, c[1:]):
            Line(a, b).wall(m, WHITE, 0, np.linalg.norm(b - a), 0, SOFFIT, STREET, -1)
    for line in EDGES:
        rail(m, np.array(line), lambda p: STREET, detail)
    if not detail:
        return
    # White beams below the edges, on brackets, and dark and coloured panels along them.
    rng = np.random.default_rng(8)
    for line, hand in ((EDGES[4], -1), (EDGES[1][-2:], -1), (EDGES[3], 1), (EDGES[5], 1)):
        a, b = np.array(line[0], float), np.array(line[-1], float)
        w = Line(a, b)
        n = round(w.long / 3.8)
        for k in range(n + 1):
            t = np.clip(w.long * k / n, .1, w.long - .1)
            w.box(m, WHITE, t - .1, t + .1, *sorted((.35 * hand, 2.6 * hand)), SOFFIT - .4, SOFFIT, (1,))
            bar(m, WHITE, w.at(t, 2.2 * hand, SOFFIT - .3), w.at(t, .3 * hand, SOFFIT - 1.1), .14)
            w.box(m, WHITE, t - .1, t + .1, *sorted((-.12 * hand, .1 * hand)), SOFFIT - 1.1, STREET + 1.15, (0,))
        for k in range(n):
            if k % 2:
                continue
            t0, t1 = w.long * k / n + .3, w.long * (k + 1) / n - .3
            name = (DARK, BLUE, DARK, RED)[rng.integers(4)]
            w.box(m, name, t0, t1, *sorted((-.1 * hand, -.02 * hand)), STREET + .1, STREET + 1, ())
            if name == DARK:
                lights(m, w, -.12 * hand, STREET + .15, STREET + .95, t0 + .2, t1 - .2, -hand, k, 3)
    for u, v in [(u, 34.6) for u in np.arange(12, 96, 9.4)] + [(u, 9.6) for u in (60, 72, 84, 96)]:      # posts below the shops
        post(m, BLUE, (u, v), [(.28, HALL), (.28, HALL + 2.2)], 8), post(m, WHITE, (u, v), [(.24, HALL + 2.2), (.24, SOFFIT)], 8)
    for u in np.arange(6, 110, 4):          # lamps in the ceilings
        for v in (27, 32.5):
            Line((u, v), (u + 1, v)).flat(m, WHITE, -.5, .5, -.12, .12, SOFFIT - .02, DOWN)


# The shops at street level stand under curved glass roofs.
PODS = [("front", (2.95, 28.2), (26.8, 28.2), DARK, 11), ("front", (26.8, 28.2), (34.6, 28.2), WHITE, 12), ("front", (34.6, 28.2), (42.3, 28.2), DARK, 13), ("front", (42.3, 28.2), (50.1, 28.2), BLUE, 14),
        ("front", (50.1, 28.2), (57.8, 28.2), RED, 15), ("front", (57.8, 28.2), (81.1, 28.2), WHITE, 16), ("front", (81.1, 28.2), (88.9, 28.2), DARK, 17), ("front", (88.9, 28.2), (96.6, 28.2), BLUE, 18),
        ("side", (2.9, 80.6), (2.9, 35.5), DARK, 19), ("side", (2.9, 95), (2.9, 80.6), RED, 20)]


def pods(m, detail):
    # w runs so that the walkway lies on its right side, and the shop on its left.
    for kind, a, b, colour, seed in PODS:
        w = Line(a, b) if kind == "front" else Line(a, b)
        deep = 7.2 if kind == "front" else 7.6
        if w.n @ np.array((0, 1) if kind == "front" else (1, 0)) < 0:
            w = Line(b, a)
        top, crown = STREET + 2.7, STREET + 4.1
        if not detail:
            w.box(m, WHITE, 0, w.long, 0, deep, STREET, crown - .3, (0,))
            continue
        shop(m, Line(w.spot(w.long, .8), w.spot(0, .8)), STREET - .02, top, seed, colour)
        for t in (0, w.long):
            w.end(m, WHITE, t, .8, deep, STREET, top, 0)
        w.wall(m, WHITE, 0, w.long, deep, STREET, crown - .3, 0)
        turn = np.linspace(np.pi, np.pi / 2, 5)
        curve = [(3 + 3 * np.cos(x), top + (crown - top) * np.sin(x)) for x in turn] + [(deep, crown - .3)]
        n = max(1, round(w.long / 1.95))
        for (o0, z0), (o1, z1) in zip(curve, curve[1:]):
            for look in (1, -1):
                quad(m, CLEAR if o1 < 3.2 else STEEL, w.at(0, o0, z0), w.at(w.long, o0, z0), w.at(w.long, o1, z1), w.at(0, o1, z1), look * (UP * (o1 - o0) - w.left * (z1 - z0)))
            for k in range(n + 1):
                t = w.long * k / n
                bar(m, WHITE, w.at(t, o0, z0), w.at(t, o1, z1), .12 if k % 2 else .16)
        for o, z in curve[1:-1]:
            bar(m, WHITE, w.at(0, o, z), w.at(w.long, o, z), .12)


def terrace(m, detail):
    """The restaurant goes on to the north above platform 11, with windows to the trains."""
    w = Line((88.9, 35.4), (88.9, 97.8))
    w.box(m, WHITE, 0, w.long, -5, 0, STREET, STREET + 3.4, (0,))
    rail(m, np.array([(93.9, 40.55), (97, 40.55)]), lambda p: STREET, detail)
    rail(m, np.array([(87.68, 35.4), (87.68, 98.6), (94, 98.6)]), lambda p: STREET, detail)
    if detail:
        for k in range(12):
            t = 1 + 5.2 * k
            w.wall(m, DARK, t, t + 4.2, .02, STREET + .5, STREET + 2.6, 1)
            for x in (0, 1.4, 2.8, 4.2):
                w.box(m, WHITE, t + x - .05, t + x + .05, .02, .08, STREET + .5, STREET + 2.6, (0, 1, 2))


# The ways down. Each has its foot and its top in the plan.
BANK = (15.1, 20.9)                         # the two escalators down from Bishopsgate, at v, with two stairs between them
BANK_FOOT, BANK_TOP = 119.6, 139.7


def ways(m, detail):
    moving(m, (6.55, 15.4), (6.55, 6.8), 1.6, HALL + .02, STREET, detail)
    # The broad stair from the entrance ends on a landing, from which two more go down to the west and to the east.
    half = (HALL + STREET) / 2 + .05
    moving(m, (20.25, 10.6), (20.25, 6.8), 2.35, half, STREET, detail, True)
    land = Line((17.9, 11.5), (22.6, 11.5))
    land.box(m, FLOOR, 0, land.long, -.9, .95, half - .4, half, ())
    rail(m, np.array([land.spot(0, .95), land.spot(land.long, .95)]), lambda p: half, detail)
    moving(m, (13.6, 11.5), (17.9, 11.5), .9, HALL + .02, half, detail, True), moving(m, (26.9, 11.5), (22.6, 11.5), .9, HALL + .02, half, detail, True)
    land.box(m, WHITE, .3, land.long - .3, -.6, .7, HALL, half - .4, (0, 1))
    if detail:                              # machines for money in the block below the landing
        for t in (.6, 1.5, 2.4, 3.3):
            land.box(m, RED, t, t + .75, .7, .78, HALL + .3, HALL + 2.1), land.wall(m, WHITE, t + .15, t + .6, .8, HALL + 1.1, HALL + 1.6, 1)
    moving(m, (95.1, 12.05), (103.6, 12.05), 1.6, HALL + .02, STREET, detail)
    rail(m, np.array([(103.6, 10.2), (103.6, 10.4)]), lambda p: STREET, detail)
    # From Bishopsgate: a long slope of two escalators and two stairs, in a cutting with pale walls.
    top = LID((BANK_TOP, 18))
    for v, stair, wide in ((BANK[0], False, .7), (17, True, .95), (19, True, .95), (BANK[1], False, .7)):
        single(m, (BANK_FOOT, v), (BANK_TOP, v), wide, HALL + .02, top, detail, stair)
    if not detail:
        quad(m, FLOOR, *(p3(u, v, z) for u, v, z in ((BANK_FOOT - .05, 14.3, HALL + .01), (BANK_FOOT - .05, 21.7, HALL + .01), (BANK_TOP + .05, 21.7, top - .01), (BANK_TOP + .05, 14.3, top - .01))), UP)


def single(m, foot, top, half, z0, z1, detail, stair):
    """One lane of the long slope."""
    if not detail:
        return
    w = Line(foot, top)
    z = lambda t: z0 + (z1 - z0) * t / w.long
    if stair:                               # flights of steps with level places between them
        n = 28
        flat_ = (9, 18)
        run = (w.long - 2 * 1.6) / n
        t = 0
        for k in range(n):
            high = (z1 - z0) / n
            w.end(m, DARK, t, -half, half, z0 + high * k, z0 + high * (k + 1), -1)
            wide = run + (1.6 if k in flat_ else 0)
            w.flat(m, FLOOR, t, t + wide, -half, half, z0 + high * (k + 1))
            t += wide
    else:
        w.flat(m, DARK, 0, w.long, -half, half, (z0, z1))
        n = round(w.long / .6)
        for k in range(1, n):
            t = w.long * k / n
            w.flat(m, AMBER, t, t + .1, -half + .2, half - .2, (z(t) + .03, z(t + .1) + .03))
    for o in (-half - .05, half + .05):
        w.wall(m, STEEL, 0, w.long, o, (z0 - .3, z1 - .3), (z0 + .35, z1 + .35), 0)
        w.wall(m, CLEAR, 0, w.long, o, (z0 + .35, z1 + .35), (z0 + 1, z1 + 1), 0)
        bar(m, DARK if not stair else STEEL, w.at(-.6, o, z0 + 1), w.at(w.long + .4, o, z1 + 1), .12)


# The area where the ground is cut, along the street, with the height of the street above sea level at each corner. At the north end
# the ground stays as it is.
OPENS = [(0, 6.8, 14.8), (24.5, 6.8, 14.85), (49.1, 6.8, 14.8), (49.1, 7.5, 14.8), (113, 7.5, 14.95), (140.9, 7.5, 15.05), (140.9, 22.9, 15.01), (140.9, 38.4, 14.95), (149.4, 38.4, 14.65),
         (149.4, 55.6, 14.55), (149.4, 72.8, 14.39), (149.4, 90, 15.05), (149.4, 110, 14.46), (149.4, 130, 14.9), (149.4, 150, 15.7), (149.4, 170, 15.8), (149.4, 187.5, 15.27),
         (149.4, 205, 14.92), (149.4, 222.5, 15.3), (101.2, 222.5, 15.3), (101.2, 227.4, None), (0, 227.4, None), (0, 200, 13.9), (0, 185, 13.65), (0, 170, 13.4), (0, 150, 13.3),
         (0, 135, 13.5), (0, 118, 14.4), (0, 104, 14.65), (0, 86, 14.73), (0, 68, 14.73), (0, 50, 14.8), (0, 28.4, 14.62)]
STREET_EAST = [(v, z) for u, v, z in OPENS if u == 149.4]
OFFICES = 1.0                               # the ceiling below the offices, whose walls end at 14 m above sea level


def LID(p):
    """The height of the street above the rooms in the east. It runs in straight lines between the corners of the cut."""
    u, v = p
    first = [(7.5, 15.05), (22.9, 15.01), *([(38.4, 14.95)] if u < 141 else [])]
    return float(np.interp(v, *zip(*first, *(STREET_EAST if u >= 141 else STREET_EAST[1:])))) - 12.99


# Platforms 11 to 17 lie below the offices in Bishopsgate: the edges at the buffers and at the north end, and the tracks.
FAR_EAST, NORTH = 149.2, 222.3
EAST = [((87.7, 91.6), (87.7, 93.3)), ((100.3, 107.8), (100.7, 107.9)), ((116, 124), (116.4, 124.3)), ((131, 140.3), (132.7, 142))]
EAST_TRACKS = [(93.2, 94), (98.3, 99), (109.2, 110), (114.2, 114.2), (125.8, 126), (129.2, 130), (142.4, 144.4)]
CROSS = 38.4                                # the end of the hall, where the platforms begin


def east(m, detail):
    """The hall below the square in Bishopsgate, the platforms beyond it, and the street above them."""
    platform, bed = station.platform, station.bed
    # The hall. A solid block with the stairs from the street stands in it.
    floor_ = s.union_all([box_(115.45, 7.5, 140.7, 10.2), box_(115.45, 7.5, 119.6, 38), box_(115.45, 26, 140.7, 38), box_(140.6, 33.8, FAR_EAST, CROSS + .02), box_(87.65, 37.95, 140.7, CROSS + .02)])
    cover(m, FLOOR, floor_, HALL)
    # The street above it all, with a hole over the stairs. It reaches .2 m beyond the cut.
    hole = box_(126.5, 14.3, BANK_TOP, 21.7)
    ring = s.Polygon([(119.15, 7.3), (141.1, 7.3), (141.1, 38.2), (149.6, 38.2), *[(149.6, v) for v, z in STREET_EAST[1:-1]], (149.6, 222.7), (101.2, 222.7), (99, 130), (96.75, 48), (96.75, 40.45), (119.15, 40.45)])
    cover(m, STEEL, ring.difference(hole), lambda u, v: LID((u, v)))
    cover(m, FLOOR, box_(113.1, 7.3, 119.2, 11.05), STREET - .05)
    walls = s.Polygon([(115.45, 7.5), (140.7, 7.5), (140.7, 33.8), (FAR_EAST, 33.8), (FAR_EAST, NORTH), (101.2, NORTH), (101.2, station.LONG), (87.65, station.LONG), (87.65, 37.95), (115.45, 37.95)])
    block = box_(119.6, 10.2, 140.7, 26)
    below = box_(87.65, CROSS, FAR_EAST, station.LONG)
    cover(m, WHITE, walls.difference(block).difference(below), CEILING - .04, False)
    cover(m, WHITE, walls.intersection(below), OFFICES, False)
    for a, b in (((140.7, 7.5), (140.7, 10.2)), ((140.7, 26), (140.7, 33.8)), ((140.7, 33.8), (FAR_EAST, 33.8)), ((FAR_EAST, 33.8), (FAR_EAST, NORTH)), ((FAR_EAST, NORTH), (101.2, NORTH)),
                 ((101.2, NORTH), (101.2, station.LONG)), ((101.2, station.LONG - .4), (87.65, station.LONG - .4)), ((140.7, 10.2), (119.6, 10.2)), ((119.6, 26), (140.7, 26)), ((119.6, 10.2), (119.6, 14.3)),
                 ((119.6, 21.7), (119.6, 26)), ((113, 7.5), (140.7, 7.5))):
        w = Line(a, b)
        w.wall(m, WHITE, 0, w.long, 0, DEEP, CEILING, 1)
    Line((93.4, station.LONG - .2), (101.3, station.LONG - .2)).box(m, WHITE, 0, 7.9, -.2, .25, DEEP, 3.5)     # the end wall beside the tracks
    Line((87.66, 38.95), (87.66, station.LONG)).wall(m, WHITE, 0, station.LONG - 38.95, 0, DEEP, CEILING, -1)       # beside platform 11
    cover(m, FLOOR, box_(0, 5, .85, station.LONG), HALL - .02)                 # inside the west wall, where the ground is cut too
    # The cutting of the stairs.
    for v, h in ((14.3, 1), (21.7, -1)):
        w = Line((119.6, v), (BANK_TOP, v))
        w.wall(m, WHITE, 0, w.long, 0, DEEP, LID((130, 18)), h)
        w.wall(m, CLEAR if detail else STEEL, 6.9, w.long, 0, LID((130, 18)), LID((130, 18)) + 1.1, 0)
    quad(m, WHITE, p3(119.6, 14.3, CEILING), p3(126.5, 14.3, CEILING), p3(126.5, 21.7, CEILING), p3(119.6, 21.7, CEILING), DOWN)
    w = Line((126.5, 14.3), (126.5, 21.7))
    w.wall(m, WHITE, 0, w.long, 0, CEILING, LID((126.5, 18)), 0), w.wall(m, CLEAR if detail else STEEL, 0, w.long, 0, LID((126.5, 18)), LID((126.5, 18)) + 1.1, 0)
    # The platforms and the track beds.
    vs = np.linspace(CROSS, 218, 8 if detail else 2)
    edge = lambda k, side, v: float(np.interp(v, [CROSS, 218], [EAST[k][0][side], EAST[k][1][side]]))
    last = lambda u: station.LONG - .38 if u < 101 else NORTH
    for k in range(len(EAST)):
        for a, b in zip(vs, vs[1:]):
            q = [p3(edge(k, i, v), v, platform(v)) for v, i in ((a, 0), (a, 1), (b, 1), (b, 0))]
            quad(m, FLOOR, *q, UP)
            for i, h in ((0, -1), (1, 1)):
                quad(m, STEEL, *(p3(edge(k, i, v), v, z) for v, z in ((a, DEEP), (b, DEEP), (b, platform(b)), (a, platform(a)))), way((h, 0)))
                for d0, d1, name in ((0, .3, WHITE), (1.05, 1.2, AMBER)) if detail and (k, i) != (0, 0) else ():
                    quad(m, name, *(p3(edge(k, i, v) - h * d, v, platform(v) + .02) for v, d in ((a, d0), (b, d0), (b, d1), (a, d1))), UP)
        a, b = EAST[k][1]
        e = last(a)
        quad(m, FLOOR, p3(a, 218, platform(218)), p3(b, 218, platform(218)), p3(b, e, bed(e)), p3(a, e, bed(e)), UP)
        for u, h in ((a, -1), (b, 1)):      # the sides of the slope at the end
            quad(m, STEEL, p3(u, 218, bed(218) - .3), p3(u, e, bed(e) - .3), p3(u, e, bed(e)), p3(u, 218, platform(218)), way((h, 0)))
    gaps = [((q[0][1], q[1][1]), (r[0][0], r[1][0])) for q, r in zip(EAST, EAST[1:])] + [((140.3, 142), (FAR_EAST, FAR_EAST))]
    for (a0, a1), (b0, b1) in gaps:
        quad(m, DARK, p3(a0, CROSS, bed(CROSS)), p3(b0, CROSS, bed(CROSS)), p3(b1, 218, bed(218)), p3(a1, 218, bed(218)), UP)
        e = last(a1)
        quad(m, DARK, p3(a1, 218, bed(218)), p3(b1, 218, bed(218)), p3(b1, e, bed(e)), p3(a1, e, bed(e)), UP)
        quad(m, STEEL, p3(a0, CROSS, DEEP), p3(b0, CROSS, DEEP), p3(b0, CROSS, HALL), p3(a0, CROSS, HALL), way((0, 1)))
    if not detail:
        return
    for a, b in EAST_TRACKS:
        e = last(a)
        at = lambda v, a=a, b=b: a + (b - a) * (v - CROSS) / (218 - CROSS)
        for x in (-.72, .72):
            m.hexa(STEEL, [p3(at(v) + x + d, v, bed(v) + y) for y in (0, .15) for v, d in ((CROSS + 2, -.06), (CROSS + 2, .06), (e, .06), (e, -.06))], (0, 5))
        w = Line((a - 1.25, CROSS + 2), (a + 1.25, CROSS + 2))
        w.box(m, RED, 0, 2.5, -.15, .15, bed(CROSS) + .7, bed(CROSS) + 1.2)
        for t in (.4, 2.1):
            w.box(m, RED, t - .1, t + .1, -.1, .1, bed(CROSS), bed(CROSS) + .7, (0, 1))
        w = Line((at(e) - 1.9, e - .05), (at(e) + 1.9, e - .05))                 # the dark mouth of the tunnel
        w.wall(m, DARK, 0, w.long, -.02 if a > 101 else -.05, bed(e), 1.1, -1)
    for k, mids in enumerate(((89.4, 89.8), (104, 104.3), (120, 120.4), (135.6, 137.3))):
        for v in np.arange(48, 214, 9.14):
            u = np.interp(v, [CROSS, 218], mids)
            if k:
                post(m, BLUE, (u, v), [(.34, platform(v)), (.34, platform(v) + 1.3)], 8), post(m, WHITE, (u, v), [(.3, platform(v) + 1.3), (.3, CEILING)], 8)
            for h in (-1, 1) if k else (1,):
                Line((u + h * 1.9, v), (u + h * 1.9, v + 3)).flat(m, WHITE, 0, 3, -.12, .12, OFFICES - .03, DOWN)


# The gates, and the shops on the floor of the hall below the walkway.
KIOSKS = [(23.7, 28.2, 32), (38.6, 43.1, 32.1), (54.8, 63.8, 32.2), (73.4, 77.9, 32.3), (91.4, 101, 32.3)]
LINES = [(.9, 5.7, 31), (9.6, 23.5, 31), (28.4, 38.4, 31), (43.3, 54.6, 31), (64, 73.2, 31), (78.1, 87.8, 31)]
EAST_LINES = [(104, 112.4, 33.4), (118, 137, 35.8)]


def barriers(m, detail):
    level = lambda p: HALL
    for a, b, v in LINES + EAST_LINES:
        long = b - a
        if long > 10.5:                     # gates in the middle and a fence at each side
            c, half = (a + b) / 2, 4.6 if long < 16 else 7
            fence(m, (a, v), (c - half - .3, v), level, detail), fence(m, (c + half + .3, v), (b, v), level, detail)
            gates(m, (c - half, v), (c + half, v), level, detail)
        else:
            gates(m, (a + .3, v), (b - .3, v), level, detail)
    fence(m, (101.1, 33.4), (103.7, 33.4), level, detail), fence(m, (137.2, 35.8), (FAR_EAST, 35.8), level, detail)


def lower_shops(m, detail):
    z, top = HALL - .02, HALL + 3.4
    for k, (a, b, back) in enumerate(KIOSKS):
        w = Line((b, 30.4), (a, 30.4))      # the hall is on its left
        if not detail:
            Line((a, 29.6), (b, 29.6)).box(m, WHITE, 0, b - a, 0, back - 29.6, z, top, (0,))
            continue
        shop(m, w, z, top, 40 + k, (BLUE, RED, DARK, BLUE, DARK)[k])
        sides(m, WHITE, box_(a, 30.4, b, back), z, top)
        cover(m, WHITE, box_(a, 29.6, b, back), top)
    # The ticket office between platform 10 and the kiosks.
    if detail:
        shop(m, Line((91.2, 29.6), (88, 29.6)), z, top, 50, BLUE)
        sides(m, WHITE, box_(87.95, 29.6, 91.35, 38.3), z, SOFFIT)
    else:
        Line((87.95, 28.8), (91.35, 28.8)).box(m, WHITE, 0, 3.4, 0, 9.5, z, SOFFIT, (0, 1))
    # The row of shops along the south side, up to the end of the hall below Bishopsgate.
    us = [50.4, 58, 66.5, 75.5, 84, 92, 100.5, 111.4, 122, 133.4, 140.6]
    for k, (a, b) in enumerate(zip(us, us[1:])):
        w = Line((a, 7.55), (b, 7.55))
        if detail:
            shop(m, w, z, HALL + 3.6, 60 + k, (DARK, RED, BLUE, DARK, STEEL)[k % 5])
        else:
            w.box(m, WHITE, 0, w.long, 0, .8, z, HALL + 3.6, (0,))
    # The mouth of the arcade to Broadgate, which belongs to the building beside the station. Its glass doors are closed.
    w = Line((.86, 27), (.86, 13.7))
    w.wall(m, DARK, 0, w.long, 0, HALL, HALL + 3.9, 1)
    if detail:
        for k in range(8):
            t = w.long * k / 7
            w.box(m, WHITE, t - .06, t + .06, 0, .12, HALL, HALL + 3.9, (0,))
        for k in range(7):
            w.wall(m, CLEAR, w.long * k / 7 + .2, w.long * (k + 1) / 7 - .2, .06, HALL + .1, HALL + 2.9, 1)
        w.box(m, BLUE, 0, w.long, 0, .16, HALL + 3.1, HALL + 3.6)
        # Shops between the arcade and platform 1.
    w = Line((49, 6.86), (22.9, 6.86))      # the wall below the entrance in the south
    if detail:
        for a, b in ((1, 7), (8, 15), (16, 22)):
            q = Line(w.spot(b, .02), w.spot(a, .02))
            q.box(m, RED, 0, q.long, 0, .5, HALL, HALL + 2.3, (0,))
            for k in range(6):              # machines for tickets
                q.wall(m, WHITE, k * q.long / 6 + .15, (k + 1) * q.long / 6 - .15, .52, HALL + .9, HALL + 1.7, 1), q.wall(m, DARK, k * q.long / 6 + .25, (k + 1) * q.long / 6 - .25, .53, HALL + 1.2, HALL + 1.6, 1)
            q.box(m, WHITE, 0, q.long, .5, .56, HALL + 1.95, HALL + 2.15)


# The ways down to the Underground and the Elizabeth line, from OSM: the middle of the opening, the way in, and half the width.
TUBE = {"west": ((7.55, 27.8), (0, 1), 1.75), "east": ((101.95, 29.6 - 1.2), (-.06, 1), 1.75), "south": ((23.6, 6.95), (0, -1), 2.55)}
CLEAR_HEIGHT = 3.2


def underground(m, detail):
    """Plain closed gates, as high as the openings of the Underground model."""
    for name, (p, d, half) in TUBE.items():
        w = Line(p, np.add(p, d))           # t runs down
        z, deep = HALL, {"west": 3.6, "east": 4.6, "south": .1}[name]
        if name != "south":                 # walls round the stair
            for h in (-1, 1):
                w.box(m, WHITE, 0, deep, *sorted((h * half, h * (half + .18))), z, z + CLEAR_HEIGHT, (0,))
            w.end(m, WHITE, deep, -half - .18, half + .18, z, z + CLEAR_HEIGHT, 1)
            w.flat(m, WHITE, 0, deep, -half - .18, half + .18, z + CLEAR_HEIGHT + .4)
        w.box(m, BLUE, -.12, .1, -half - .2, half + .2, z + CLEAR_HEIGHT, z + CLEAR_HEIGHT + .4)
        w.end(m, DARK, .05, -half, half, z, z + CLEAR_HEIGHT, -1)
        if detail:
            for o in np.linspace(-half + .1, half - .1, 6):
                w.box(m, STEEL, -.06, .04, o - .05, o + .05, z, z + CLEAR_HEIGHT, (0, 1, 3))
            w.end(m, WHITE, -.14, -.8, .8, z + CLEAR_HEIGHT + .12, z + CLEAR_HEIGHT + .28, -1)


# What stands and hangs in the hall.
def furniture(m):
    z = HALL
    # The great departure board, which hangs from the roof above the middle of the hall.
    for h in (-1, 1):
        w = Line((53.5 - .35, 25), (53.5 - .35, 10)) if h < 0 else Line((53.5 + .35, 10), (53.5 + .35, 25))
        w.wall(m, WHITE, -.35, w.long + .35, -.02, 5.7, 10, -1), w.wall(m, DARK, 0, w.long, -.04, 6, 9.7, -1)
        w.wall(m, BLUE, .1, w.long - 3, -.05, 9, 9.6, -1), w.wall(m, WHITE, .6, 6.5, -.06, 9.18, 9.42, -1)
        for k in range(18):
            a = .15 + .815 * k
            lights(m, w, -.05, 6.25, 8.85, a, a + .72, -1, 900 + k + 20 * h, 11)
        w.wall(m, RED, 0, w.long * .45, -.05, 6.02, 6.16, -1), w.wall(m, BLUE, w.long * .45, w.long, -.05, 6.02, 6.16, -1)
    w = Line((53.5, 9.65), (53.5, 25.35))
    w.box(m, WHITE, 0, w.long, -.36, .36, 9.98, 10.05), w.box(m, WHITE, 0, w.long, -.36, .36, 5.65, 5.72)
    w.end(m, WHITE, 0, -.36, .36, 5.7, 10, -1), w.end(m, WHITE, w.long, -.36, .36, 5.7, 10, 1)
    for t in (2, 13.7):
        for o in (-.25, .25):
            bar(m, DARK, w.at(t, o, 10), w.at(t, o, 13.4), .1)
    # The desk for information.
    c = (38, 20)
    post(m, BLUE, c, [(2.3, z), (2.3, z + 1.05), (2.45, z + 1.1), (1.9, z + 1.12), (1.9, z + .4)], 12)
    post(m, WHITE, c, [(.7, z), (.7, z + 2.5)], 8), post(m, BLUE, c, [(2.4, z + 2.5), (2.4, z + 3.2)], 12)
    w = Line(c, np.add(c, (1, 0)))
    w.box(m, BLUE, -.8, .8, -.8, .8, z + 3.2, z + 4.5)
    for h in (-1, 1):
        w.wall(m, WHITE, -.15, .15, .82 * h, z + 3.5, z + 4.2, h), w.end(m, WHITE, .82 * h, -.15, .15, z + 3.5, z + 4.2, h)
    cover(m, BLUE, s.Point(c).buffer(2.4, quad_segs=3), z + 2.5, False), cover(m, STEEL, s.Point(c).buffer(2.4, quad_segs=3), z + 3.2)
    # Blue signs on two legs, slim screens, and benches.
    for u, v in ((31, 17), (66, 20), (92, 18)):
        w = Line((u, v - 1.3), (u, v + 1.3))
        for t in (0, 2.6):
            w.box(m, STEEL, t - .06, t + .06, -.06, .06, z, z + 3.4, (0,)), w.box(m, DARK, t - .2, t + .2, -.45, .45, z, z + .12, (0,))
        w.box(m, BLUE, .06, 2.54, -.07, .07, z + .9, z + 3.4)
        for h in (-1, 1):
            for k in range(8):
                w.wall(m, AMBER if k == 6 else WHITE, .55, 1.3 + .22 * (k * 5 % 4), .08 * h, z + 3 - .27 * k, z + 3.1 - .27 * k, h)
    for u, v in ((14, 21), (46, 13.5), (72, 13.5), (84, 21), (104, 20)):
        w = Line((u - .4, v), (u + .4, v))
        w.box(m, DARK, 0, .8, -.13, .13, z, z + 2, (0,))
        for h in (-1, 1):
            w.wall(m, (AMBER, BLUE, RED, WHITE)[int(u) % 4], .08, .72, .14 * h, z + .5, z + 1.85, h)
    for line in (bow(46, 20.5, 2.2, 90, 270), bow(60, 14, 2.2, -70, 70), [(76, 18), (80, 18)], [(76, 21), (80, 21)], [(98, 21), (102, 21)], [(24, 21), (28, 21)]):
        bench(m, line, z)
    # Numbers above the gates, and hanging signs below the walkway.
    for (a, b, v), text in zip(LINES + EAST_LINES, (("1",), ("2", "3"), ("4", "5"), ("6", "7"), ("8", "9"), ("10", "11"), ("12", "13"), ("14", "15", "16", "17"))):
        w = Line((a, v - 1.1), (b, v - 1.1))
        for k, digit in enumerate(text):
            t = w.long / 2 + (k - (len(text) - 1) / 2) * 1.7
            w.box(m, BLUE, t - .7, t + .7, -.08, .08, HALL + 3.35, HALL + 4.25)
            for h in (-1, 1):
                number(m, digit, .55, w.at(t, .09 * h, HALL + 3.8), w.ahead * -h, w.left * h)
    # On the platforms: a yellow line, numbers, screens and benches.
    for k, q in enumerate(station.PLATFORMS):
        for i, h in ((0, -1), (1, 1)):
            if (k, i) in ((0, 0), (len(station.PLATFORMS) - 1, 1)):
                continue
            u0, u1 = q[0][i] - h * 1.05, q[1][i] - h * 1.05
            v0, v1 = station.STOP, station.LAST
            quad(m, AMBER, *(p3(u, v, station.platform(v) + .025) for u, v in ((u0, v0), (u0 - h * .15, v0), (u1 - h * .15, v1), (u1, v1))), UP)
    lanes = [(4, 4.3, ("", "1")), (18.9, 20, ("2", "3")), (33.2, 34, ("4", "5")), (50.1, 50.1, ("6", "7")), (68.1, 68.7, ("8", "9")), (84.4, 85.4, ("10", "")), (104, 104.3, ("12", "13")), (120, 120.4, ("14", "15")), (135.6, 137.3, ("16", "17"))]
    for a, b, names in lanes:
        for v in (58, 108, 158):
            u = np.interp(v, [38, 221], (a, b)) + (.9 if a in (50.1,) else 0)
            y = station.platform(v)
            w = Line((u - 1.35, v), (u + 1.35, v))
            for t in (.3, 2.4):
                w.box(m, DARK, t - .06, t + .06, -.06, .06, y, y + 3.4, (0, 1))
            w.box(m, BLUE, 0, 2.7, -.1, .1, y + 2.6, y + 3.4)
            for k, text in enumerate(names):
                for h in (-1, 1):
                    if text:
                        number(m, text, .45, w.at(.42 + 1.86 * k, .115 * h, y + 3), w.ahead * -h, w.left * h)
            for h in (-1, 1):
                w.wall(m, DARK, .86, 1.84, .11 * h, y + 2.66, y + 3.34, h), lights(m, w, .12 * h, y + 2.66, y + 3.3, .9, 1.8, h, int(v + a), 4)
        for v in (75, 125, 175):
            u = np.interp(v, [38, 221], (a, b)) + (1.1 if a in (50.1,) else 0)
            y = station.platform(v)
            w = Line((u, v - 1.2), (u, v + 1.2))
            for h in (-1, 1):
                w.box(m, STEEL, 0, 2.4, *sorted((h * .1, h * .55)), y + .4, y + .47, (0,))
            w.box(m, STEEL, 0, 2.4, -.05, .05, y + .4, y + .88, (0,))
            for t in (.4, 2):
                w.box(m, DARK, t - .05, t + .05, -.38, .38, y, y + .4, (0, 1))


def forecourt(m, detail):
    """Stone piers with lamps, iron railings between them and white masts with discs, before the towers in Liverpool Street. The photos show
    them, their places are estimates. Two of the ways between the piers are open."""
    v, ground = -18.5, 1.2
    piers = (-1.5, 5.5, 12.5, 19.5, 26.5)
    for u in piers:
        w = Line((u, v), (u + 1, v))
        w.box(m, FLOOR, -.75, .75, -.75, .75, ground - 1.5, ground + 1, (0,)), w.box(m, FLOOR, -.6, .6, -.6, .6, ground + 1, ground + 3.6, (0,))
        if detail:
            w.box(m, FLOOR, -.75, .75, -.75, .75, ground + 3.1, ground + 3.35)
            post(m, DARK, (u, v), [(.08, ground + 3.6), (.08, ground + 4.3)], 6), post(m, WHITE, (u, v), [(.05, ground + 4.3), (.3, ground + 4.6), (.3, ground + 4.8), (.05, ground + 5.1)], 8)
    for a, b in ((piers[0], piers[1]), (piers[3], piers[4])):
        w = Line((a + .75, v), (b - .75, v))
        if not detail:
            w.wall(m, STEEL, 0, w.long, 0, ground - .5, ground + 2.4, 0)
            continue
        for z in (ground + .3, ground + 2.1):
            w.box(m, DARK, 0, w.long, -.04, .04, z, z + .1)
        for t in np.arange(.3, w.long, .52):
            w.box(m, DARK, t - .05, t + .05, -.05, .05, ground - .3, ground + 2.5, (0,))
    for u, y, high, r in ((2, -14.5, 7.6, 1.4), (-1.5, -10.5, 6.2, 1.1), (14.8, -13.5, 7.8, 1.5), (19.2, -10, 6.3, 1.1), (23, -13, 8, 1.5), (26, -9, 6.2, 1.1)):
        g = 1.6
        post(m, WHITE, (u, y), [(.17, g - 2), (.17, g + high)], 8 if detail else 4)
        if detail:                          # a broad disc on top, and a smaller one that lights it from below
            post(m, STEEL, (u, y), [(.1, g + high), (r, g + high + .22), (r, g + high + .3), (.01, g + high + .36)], 14)
            post(m, WHITE, (u, y), [(.17, g + high * .6), (.6, g + high * .6 + .15), (.17, g + high * .6 + .2)], 10)


def build(detail):
    m = Model(MATERIALS)
    forecourt(m, detail)
    walkways(m, detail)
    pods(m, detail)
    terrace(m, detail)
    ways(m, detail)
    east(m, detail)
    barriers(m, detail)
    lower_shops(m, detail)
    underground(m, detail)
    lift(m, (47.6, 5.4), (0, 1), .9, HALL, STREET, detail)
    if detail:
        furniture(m)
    station.turned_to_grid(m)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
