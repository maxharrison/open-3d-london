"""The inside of King's Cross station: the shops and the balcony of the western concourse, the escalators, the lines of ticket
gates, the departure boards, the way to the pub, the footbridge over the platforms and what stands on them. kings-cross.py has
the roofs, the walls, the floors and the tracks, and explains the axes u and v. Heights start at 15.81 m above the sea.

OSM gives the outline of every shop, the escalators, the gates, the footbridge and its stairs. The photos give their looks and
the heights. What is guessed: the places of benches, signs, boards and lamps, and the goods in the shops."""

import importlib
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

station = importlib.import_module("kings-cross")
p3, quad, UP, DOWN, HALL, PLATFORM, CENTRE, BASE = (getattr(station, name) for name in ("p3", "quad", "UP", "DOWN", "HALL", "PLATFORM", "CENTRE", "BASE"))

FLOOR, STEEL, DARK, CLEAR, AMBER, BLUE, WHITE, TIMBER = "floor", "steel", "dark", "clear", "amber", "blue", "white", "timber"
MATERIALS = {FLOOR: (0x7C7974, 0, .8), STEEL: (0x8F9294, .1, .55), DARK: (0x303337, 0, .75), CLEAR: (0xA9BABC, 0, .1), AMBER: (0xD59A2E, 0, .6),
             BLUE: (0x2A3054, 0, .7), WHITE: (0xDDDCD6, 0, .6), TIMBER: (0x8C6E50, 0, .8)}
UPPER, DECK = 5.6, 6.7                      # the floors of the balcony and of the footbridge


def way(d, z=0):
    return p3(d[0], d[1], 0) + z * UP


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
    station.cover(m, name, shape, z, up)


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


# The shops of the concourse. The outlines come from OSM. In each, the hall is where no other shop stands.
LOWER = {"Nero": [(-61.4, 2.5), (-59.3, -1.9), (-64, -5.6), (-67.3, -2.1)], "food 1": [(-57.3, -4.4), (-53.7, -4.2), (-53.7, -9.7), (-57.2, -9.6)],
         "food 2": [(-60.5, -9.4), (-53.7, -9.7), (-54.2, -14.2), (-60.7, -13.3)],
         "news": [(-62.7, -13), (-60.7, -13.3), (-54.2, -14.2), (-57.5, -30.9), (-61.6, -29.4), (-69, -25.7)],
         "sweets": [(-61.6, -29.4), (-57.5, -30.9), (-58.4, -36.2), (-63.9, -34.4)], "soap": [(-63.9, -34.4), (-58.4, -36.2), (-59.6, -40.6), (-66, -39.2)],
         "books": [(-69, -25.7), (-61.6, -29.4), (-63.9, -34.4), (-66, -39.2), (-73.8, -35)],
         "chemist": [(-79.9, -18), (-69, -25.7), (-73.8, -35), (-84.4, -26.7)],
         "sandwiches": [(-83.6, -39.3), (-62.3, -49.9), (-63.1, -53.9), (-77.1, -62.4), (-76.3, -51.2), (-85, -50.1)],
         "clothes": [(-65.9, -65), (-57.2, -60.6), (-56.8, -67.8), (-62.8, -70.9), (-65.7, -72.4), (-69.1, -74.2), (-72.1, -68.7)],
         "food 3": [(-65.7, -72.4), (-62.4, -79.6), (-59.1, -86.8), (-66.9, -90.9), (-77.1, -78.3)],
         "jewels": [(-62.8, -70.9), (-56.8, -67.8), (-55.7, -75.8), (-61, -78.9), (-62.4, -79.6), (-65.7, -72.4)],
         "coffee": [(-55.7, -75.8), (-54.6, -84.6), (-57.7, -85.9), (-61, -78.9)]}
ABOVE = {"coffee": [(-72.9, -70.6), (-64.7, -78.2), (-70.4, -80.3), (-78.4, -83.3), (-79.5, -81.5), (-82.5, -74.9)],
         "bakery": [(-79.9, -18), (-76.3, -12.1), (-68.8, -18.7), (-72.8, -27.6), (-83.2, -23.8)],
         "noodles": [(-59.8, -3.9), (-61.6, -11.5), (-66.5, -15.4), (-70.3, -11.5)],
         "rooms": [(-64.7, -78.2), (-63.2, -80.6), (-62.5, -83.9), (-63.8, -88.6), (-65.6, -90), (-73.8, -89.8), (-78.4, -83.3)],
         "grill": [(-78.5, -38), (-70.5, -38), (-69.8, -47), (-70.6, -57), (-79.5, -60), (-84, -48)]}
COLOURS = [DARK, BLUE, TIMBER, DARK, AMBER, STEEL]
# The front edge of the balcony, from the north to the south. The way along it in OSM runs in the middle between this edge and
# the shops above.
EDGE = [(-55.4, 1.4), (-52.9, -4), (-52.7, -10), (-53, -14.5), (-55, -24), (-56.4, -31), (-57.3, -36.2), (-58.5, -41), (-60.2, -46), (-61, -50), (-60.8, -54),
        (-58.3, -58), (-56.2, -61.5), (-55.6, -68), (-54.5, -76), (-53.8, -81), (-54.4, -86), (-57.4, -89.4)]
RISE = {"north": ((-59, -.8), (-59.2, -9.2)), "south": ((-59.8, -88.6), (-61.6, -79.6))}        # foot and top of the escalators
WALK = [(-57.2, .4), (-49, 5), (-36.1, 9.1), (-28.3, 11.4), (-26.2, 12.1)]                     # from the balcony to the footbridge
disc = lambda r: s.Point(CENTRE).buffer(r, quad_segs=24)


def openings():
    """The holes in the balcony above the escalators."""
    return s.union_all([s.LineString([a, b]).buffer(1.55, cap_style="flat") for a, b in RISE.values()])


def inside_glass(detail):
    """The room inside the glass wall. In the simple file the wall has long straight pieces."""
    if detail:
        return disc(65.48)
    a, b = station.edge(65.6, 1), station.edge(65.6, 0)
    marks = sorted({a, b, *station.HOTEL, *(q for door in station.DOORS for q in door), *np.arange(np.ceil(a), b, 18)})
    return s.Polygon([tuple(CENTRE + 65.6 * np.array([np.cos(np.radians(q)), np.sin(np.radians(q))])) for q in marks]).buffer(-.12, join_style="mitre")


def balcony_shape():
    edge = s.LineString(EDGE)
    line = np.array([edge.interpolate(q, normalized=True).coords[0] for q in np.linspace(0, 1, 60)])
    for _ in range(3):                      # a smooth bend, as in the photos
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    return line


FRONT = balcony_shape()


def shops(m, detail):
    hole = openings()
    for shapes, z, top, reach in ((LOWER, HALL - .02, 4.5, 64.6), (ABOVE, UPPER - .02, 7.75, 60.8)):
        clean = {name: s.Polygon(ring).buffer(0).intersection(disc(reach)).difference(hole.buffer(.25)).difference(s.box(-66.6, -41.5, -65.5, -37.7)) for name, ring in shapes.items()}
        every = s.union_all(list(clean.values())).buffer(.03)
        if not detail:
            sides(m, WHITE, every.simplify(.3), z, top)
            if shapes is ABOVE:
                cover(m, DARK, every.simplify(.3), top)
            continue
        cover(m, DARK, every, top) if shapes is ABOVE else None
        for n, (name, shape) in enumerate(clean.items()):
            others = s.union_all([q for other, q in clean.items() if other != name]).buffer(.15)
            for part in s.get_parts(shape):
                if part.geom_type != "Polygon" or part.area < 3:
                    continue
                ring = np.asarray(s.geometry.polygon.orient(part, -1).simplify(.05).exterior.coords)
                for a, b in zip(ring, ring[1:]):        # the hall is on the left
                    w = Line(a, b)
                    if w.long < .3 or others.contains(s.Point(w.spot(w.long / 2, .1))):
                        continue
                    outside = np.linalg.norm(w.spot(w.long / 2) - CENTRE) > reach - 2.5
                    if w.long < 2.4 or outside or name == "rooms":
                        w.wall(m, WHITE, 0, w.long, 0, z, top, 1)
                    else:
                        shop(m, Line(w.spot(0, -.8), w.spot(w.long, -.8)), z, top, n * 7 + len(m.tris[WHITE]) % 5, COLOURS[(n + (shapes is ABOVE)) % 6])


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


# The balcony and the way to the footbridge.
def walk_height(p):
    """The way to the footbridge is level below the edge of the great roof, and climbs through the old offices."""
    return float(np.interp(p[0], [-57, -28, -26, -12], [UPPER, UPPER + .15, UPPER + .2, DECK]))


def balcony(m, detail):
    front = FRONT if detail else np.asarray(s.LineString(FRONT).simplify(.35).coords)
    floor_ = s.Polygon([*front, *(tuple(CENTRE + 67 * np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])) for a in np.arange(222, 122, -4 if detail else -16))]).buffer(0)
    path = s.LineString(WALK[:-1]).buffer(1.6, cap_style="flat", join_style="mitre")
    joint = [(-27.87, 9.89), (-26.28, 10.75)], [(-28.75, 12.91), (-26.28, 13.45)]             # to the hole in the wall
    path = path.union(s.Polygon([*joint[0], *joint[1][::-1]]).buffer(.01))
    room = inside_glass(detail)
    whole = floor_.intersection(room).difference(openings())
    whole = max(s.get_parts(whole), key=lambda q: q.area)
    link = path.difference(whole.buffer(-.02))
    link = max(s.get_parts(link), key=lambda q: q.area)
    cover(m, FLOOR, whole, UPPER)
    cover(m, FLOOR, link, lambda u, v: walk_height((u, v)))
    low = 4.55
    cover(m, WHITE if detail else STEEL, whole, low, False)
    cover(m, STEEL, link, lambda u, v: walk_height((u, v)) - .45, False)
    walls = s.LineString(front).buffer(.3).union(link.buffer(.05))
    glass = room.exterior.buffer(.12)
    for part in s.get_parts(whole.exterior.difference(walls).difference(glass)):       # the ends, which reach the glass wall
        if part.length > .3:
            rail(m, np.asarray(part.simplify(.05).coords), lambda p: UPPER, detail)
    for part in s.get_parts(whole.exterior.difference(walls)):          # the edges without the round front
        c = np.asarray(part.coords)
        for a, b in zip(c, c[1:]):
            if np.linalg.norm(b - a) > .05:
                Line(a, b).wall(m, STEEL, 0, np.linalg.norm(b - a), 0, low, UPPER, 0)
    # A broad pale tube runs along the front.
    turn = np.linspace(-np.pi / 2, np.pi / 2, 6) if detail else np.array([-np.pi / 2, 0, np.pi / 2])
    d = np.gradient(front, axis=0)
    out = -np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    rows = [[p3(*(p + n * .5 * np.cos(a)), (low + UPPER) / 2 + .55 * np.sin(a)) for p, n in zip(front, out)] for a in turn]
    for r0, r1, a in zip(rows, rows[1:], (turn[1:] + turn[:-1]) / 2):
        for k in range(len(front) - 1):
            quad(m, STEEL, r0[k], r0[k + 1], r1[k + 1], r1[k], way(out[k] * np.cos(a), np.sin(a)))
    # The glass rail on top, and those round the escalators and along the way.
    rails = [front]
    for (foot, top) in RISE.values():
        w = Line(foot, top)
        rails += [np.array([w.spot(0, h * 1.62), w.spot(w.long, h * 1.62)]) for h in (-1, 1)] + [np.array([w.spot(0, -1.62), w.spot(0, 1.62)])]
    side = [np.asarray(s.LineString(WALK[:-1]).offset_curve(h * 1.55, join_style="mitre").coords) for h in (1, -1)]
    side = [np.array([p for p in s.LineString(q).difference(whole.buffer(.05)).segmentize(4).coords]) if s.LineString(q).difference(whole.buffer(.05)).geom_type == "LineString" else q for q in side]
    rails += side + [np.array(q) for q in joint]
    for n, line in enumerate(rails):
        if not detail:
            line = np.asarray(s.LineString(line).simplify(.3).coords)
        rail(m, line, (lambda p: UPPER) if n < 7 else walk_height, detail)
    if not detail:
        return
    # Lamps in the ceiling below the balcony, and the dark fascia above the upper shops.
    for t in np.linspace(.03, .97, 26):
        p = np.array(s.LineString(front).interpolate(t, normalized=True).coords[0])
        q = p + (p - np.array([-31, p[1]])) / np.linalg.norm(p - np.array([-31, p[1]])) * 1.1
        w = Line(q, q + (1, 0))
        w.flat(m, WHITE, -.14, .14, -.14, .14, low - .02, DOWN)
    crown = s.union_all([s.Polygon(ring).buffer(1.6) for ring in ABOVE.values()]).intersection(disc(60.8)).difference(openings().buffer(1)).simplify(.12)
    cover(m, STEEL, crown, 8.02), cover(m, DARK, crown, 7.72, False), sides(m, STEEL, crown, 7.72, 8.02)
    rng = np.random.default_rng(4)
    for u, v in [(-60.6 - 2.6 * k, w) for k in range(3) for w in (-19, -22.5, -26, -30, -34)] + [(-63.5 - 2.7 * k, w) for k in range(2) for w in (-40, -44, -52, -56, -60)] + [
            (-58.8 - 2.6 * k, w) for k in range(3) for w in (-65, -68.5)]:
        p = (u + rng.uniform(-.3, .3), v + rng.uniform(-.4, .4))
        if whole.buffer(-1.5).contains(s.Point(p)) and all(s.Polygon(r).distance(s.Point(p)) > 1 for r in ABOVE.values()):
            table(m, p, UPPER, rng.uniform(0, 90))
    for p in ((-45, 6.5), (-34.5, 10.2)):   # posts below the way
        post(m, STEEL, p, [(.16, HALL), (.16, UPPER - .4)], 6)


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


# The footbridge. Each platform has its middle, where the escalators come down, and half their width.
DOWNS = [(-5.6, 1.25), (8.85, 1.15), (22.7, 1.1), (37.2, 1.25), (52.9, 1.1)]
SOUTH_EDGE, NORTH_EDGE = 10.75, 13.45       # the two sides of the footbridge
LANDING = 23.2                              # the v of the foot of the escalators


def footbridge(m, detail):
    w = Line((-26.3, SOUTH_EDGE), (54.45, SOUTH_EDGE))
    wide = NORTH_EDGE - SOUTH_EDGE
    first = 14.6                            # up to here it runs through the offices
    t = lambda u: u + 26.3
    w.flat(m, FLOOR, 0, first, 0, wide, (UPPER + .19, DECK)), w.flat(m, FLOOR, first - .02, w.long, 0, wide, DECK)
    south, north, foot, head = station.BRIDGE
    for o, h, v in ((0, 1, south), (wide, -1, north)):
        w.wall(m, WHITE, 0, t(-10.2), o, foot - 1, head, h)
        for u in (-26.35, -10.25):          # the frame of the hole
            Line((u, v), (u, SOUTH_EDGE + o)).wall(m, STEEL, 0, abs(SOUTH_EDGE + o - v), 0, foot - .1, head + .05, 0)
    if detail:
        w.flat(m, WHITE, 0, t(-10.2), 0, wide, head - .02, DOWN)
    # Over the platforms: a steel floor, and glass sides that open at the escalators and the lifts.
    a = t(-10.3)
    w.flat(m, STEEL, a, w.long, 0, wide, DECK - .5, DOWN)
    gaps = {0: [(u - .75, u + .75) for u, _ in DOWNS[:-1]] + [(DOWNS[-1][0] - 1.1, DOWNS[-1][0] + 1.1)], wide: [(u - half, u + half) for u, half in DOWNS]}
    for o, spans in gaps.items():
        hand = -1 if o == 0 else 1
        w.wall(m, STEEL, a, w.long, o, DECK - .5, DECK + .02, hand)
        ends = [a, *[t(q) for span in spans for q in span], w.long]
        for t0, t1 in zip(ends[::2], ends[1::2]):
            if t1 - t0 < .1:
                continue
            rail(m, np.array([w.spot(t0, o), w.spot(t1, o)]), lambda p: DECK, detail, 1.25)
    w.end(m, STEEL, w.long, 0, wide, DECK - .5, DECK + 1.25, 0)
    if detail:                              # two dark girders below, and posts on the platforms
        for o in (.15, wide - .15):
            w.box(m, DARK, a, w.long, o - .14, o + .14, DECK - .95, DECK - .5)
    for u, half in DOWNS:
        z = station.platform(u, 14)
        moving(m, (u, LANDING), (u, NORTH_EDGE), half, station.platform(u, LANDING) + .02, DECK, detail)
        for o in (.4, wide - .4):
            for h in (-1, 1) if detail else ():
                w.box(m, DARK, t(u) + h * (half + .25) - .12, t(u) + h * (half + .25) + .12, o - .12, o + .12, z, DECK - .5, (0, 1))
    for u, _ in DOWNS[:-1]:
        lift(m, (u, SOUTH_EDGE - 1.05), (0, 1), 1, station.platform(u, 9.5), DECK, detail)
    # The long stair to platforms 0 and 1.
    u, half = DOWNS[-1]
    moving(m, (u, 1.6), (u, SOUTH_EDGE), half, station.platform(u, 1.6) + .02, DECK, detail, True)


# The gates.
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


sub = station.sub
hall = lambda p: float(np.interp(p[1], [-108, station.BUFFERS - 6], [HALL, PLATFORM]))
slope = lambda p: float(np.interp((np.asarray(p) - station.WEST_FOOT) @ station.ALONG, [8, 21], [HALL, PLATFORM]))


def barriers(m, detail):
    level = lambda p: HALL
    # Two lines in the ways to platforms 0 to 8.
    for a, b in station.GATES:
        gates(m, (-18.6, a + .5), (-18.6, b - .5), level, detail, False)
        if detail:                          # a blue sign on rods
            w = Line((-19.4, a + .8), (-19.4, b - .8))
            w.box(m, BLUE, 0, w.long, -.08, .08, 4.3, 5.1)
            for t in (.9, w.long - .9):
                w.box(m, STEEL, t - .05, t + .05, -.05, .05, 5.1, 6.2, (0, 1))
            for h in (-1, 1):
                w.wall(m, WHITE, 1.2, w.long - 1.6, .095 * h, 4.62, 4.8, h)
                number(m, "0", .36, w.at(w.long - .95 if h < 0 else .65, .1 * h, 4.7), w.ahead * -h, w.left * h)
                number(m, "8", .36, w.at(w.long - .45 if h < 0 else .25 - .05, .1 * h, 4.7), w.ahead * -h, w.left * h)
    # The line behind the doors to the square. The foot of the clock tower stands in its middle.
    v = -117.35
    for start, stop, doors in ((-9.2, 18, (-3.1, 4.8, 12.7)), (25.3, 52.5, (30.7, 38.6, 46.5))):
        ends = [start, *[q for u in doors for q in (u - 2.7, u + 2.7)], stop]
        for a, b in zip(ends[::2], ends[1::2]):
            if b - a > .15:
                fence(m, (a, v), (b, v), level, detail)
        for u in doors:
            gates(m, (u - 2.4, v), (u + 2.4, v), level, detail, False)
    # The long line to platforms 9 to 11.
    spots = [.9, 9.6, 10.6, 19.7]
    for a, b in zip(spots[::2], spots[1::2]):
        gates(m, sub(a, 17), sub(b, 17), slope, detail)
    fence(m, sub(9.6, 17), sub(10.6, 17), slope, detail)


# The ways down to the Underground, from the notes of its model: the middle of the opening, the way in, and what is around it.
TUBE = {"hall": ((-34.123, -19.786), (.0142, -.9999)), "shops": ((-66.445, -39.646), (.9999, .0142)), "road": ((-80.050, -11.136), (.8084, -.5886))}
TUBE_FLOOR = 17 - 15.81


def underground(m, detail):
    """Plain closed gates, 2.8 m wide and 2.6 m high."""
    for name, (p, d) in TUBE.items():
        w = Line(p, np.add(p, d))           # t runs into the Tube
        z, deep = TUBE_FLOOR, {"hall": .4, "shops": .6, "road": 2.6}[name]
        for h in (-1, 1):
            w.box(m, STEEL, 0, deep, *sorted((h * 1.4, h * 1.62)), z - .8, z + 2.6, (0,))
        w.box(m, BLUE, 0, deep, -1.62, 1.62, z + 2.6, z + 3.05)
        w.box(m, DARK, .06, .16, -1.4, 1.4, z - .8, z + 2.6, (0, 1))
        if name != "hall":
            w.end(m, STEEL, deep, -1.62, 1.62, z - .8, z + 2.6, 1)
        if detail:
            for o in np.linspace(-1.15, 1.15, 5):
                w.box(m, STEEL, 0, .06, o - .05, o + .05, z, z + 2.6, (0, 1, 3))
            w.end(m, WHITE, -.02, -.7, .7, z + 2.75, z + 2.9, -1)
        if name == "hall":                  # a railing round the hole behind it, which is drawn as a dark field with steps
            ring = [w.spot(.4, -1.55), w.spot(9.6, -1.55), w.spot(9.6, 1.55), w.spot(.4, 1.55)]
            rail(m, np.array(ring), lambda q: HALL, detail)
            if detail:
                w.flat(m, DARK, .2, 9.5, -1.5, 1.5, HALL + .02)
                for k in range(1, 20):
                    w.flat(m, STEEL, .2 + .46 * k, .28 + .46 * k, -1.35, 1.35, HALL + .035)


# The way to the pub.
def pub(m, detail):
    """A broad stair climbs to the door of the old parcels office."""
    foot, top, half = (-31.2, 28.3), (-31, 32.6), 2.1
    z0, z1 = slope(foot) + .01, 4.45
    moving(m, foot, top, half, z0, z1, detail, True)
    w = Line(top, (-30.95, 35.02))
    w.flat(m, FLOOR, -.02, w.long, -4, 3.4, z1), w.flat(m, WHITE, 0, w.long, -4, 3.4, z1 - .35, DOWN)
    w.end(m, STEEL, 0, -4, -half, z1 - .35, z1, -1), w.end(m, STEEL, 0, half, 3.4, z1 - .35, z1, -1)
    for a, b in ((-4, -half), (half, 3.4)):
        rail(m, np.array([w.spot(0, a), w.spot(0, b)]), lambda p: z1, detail)
    for o in (-4, 3.4):
        rail(m, np.array([w.spot(0, o), w.spot(w.long, o)]), lambda p: z1, detail)
        w.wall(m, STEEL, 0, w.long, o, z1 - .35, z1, 0)
    if detail:
        w.box(m, DARK, 1.65, 1.75, -1.3, 1.3, z1, z1 + 2.5)
        for o in (-.65, .65):
            w.end(m, CLEAR, 1.63, o - .45, o + .45, z1 + .9, z1 + 2.2, -1)


# What stands in the concourse.
def bench(m, points, z):
    """A bench of timber along a bent line, with seats on both sides of its back."""
    line = s.LineString(points)
    back, seat = line.buffer(.16, quad_segs=3), line.buffer(.72, quad_segs=4)
    cover(m, TIMBER, seat.difference(back), z + .44), sides(m, TIMBER, seat, z + .1, z + .44), sides(m, DARK, line.buffer(.55, quad_segs=2), z, z + .1)
    cover(m, TIMBER, back, z + .85), sides(m, TIMBER, back, z + .44, z + .85)


def bow(u, v, r, a0, a1):
    """Points on a piece of a circle, from one angle to another."""
    return [(u + r * np.cos(np.radians(a)), v + r * np.sin(np.radians(a))) for a in np.linspace(a0, a1, 7)]


def big_board(m, v0, v1):
    """The long departure board on the old offices: dark panels with rows of light, a screen at one end and a ledge below."""
    w = Line((-28, v1), (-28, v0))          # the hall is on its right
    w.box(m, DARK, 0, w.long, 0, .5, 5.6, 8.1)
    w.box(m, STEEL, -.3, w.long + .3, -.35, 1.65, 5.25, 5.6)
    w.box(m, STEEL, -.1, w.long + .1, .5, 1.6, 8.1, 8.25)
    n = round((w.long - 3.4) / 1.6)
    wide = (w.long - 3.4) / n
    for k in range(n):
        a = .1 + wide * k
        w.wall(m, WHITE, a + .12, a + wide * .6, -.02, 7.78, 7.9, -1)
        lights(m, w, -.02, 5.75, 7.65, a + .02, a + wide - .06, -1, 300 + k + int(v0), 9)
        w.wall(m, STEEL, a + wide - .05, a + wide - .01, -.015, 5.65, 8.05, -1)
    w.wall(m, BLUE, w.long - 3.1, w.long - .15, -.02, 5.8, 7.9, -1)
    w.wall(m, AMBER, w.long - 2.8, w.long - 1.7, -.03, 6.2, 7.4, -1)


def concourse(m, detail):
    z = HALL
    # The round desk for information, with its tall sign.
    c = (-42.5, -10.5)
    post(m, STEEL, c, [(2.1, z), (2.1, z + .85), (2.3, z + 1), (1.7, z + 1.02), (1.7, z + .5)] if detail else [(2.2, z), (2.2, z + 1.1), (.01, z + 1.12)], 12 if detail else 6)
    w = Line(c, np.add(c, (0, 1)))
    if not detail:
        return
    w.box(m, WHITE, -.6, .6, -.6, .6, z, z + 2.3, (0,)), w.box(m, BLUE, -.75, .75, -.75, .75, z + 2.3, z + 3.7)
    for h in (-1, 1):
        w.wall(m, DARK, -.45, .45, .62 * h, z + 1.2, z + 2, h), w.end(m, DARK, .62 * h, -.45, .45, z + 1.2, z + 2, h)
        w.wall(m, WHITE, -.15, .15, .77 * h, z + 2.6, z + 3.4, h), w.end(m, WHITE, .77 * h, -.15, .15, z + 2.6, z + 3.4, h)
    for v0, v1 in ((-29.6, -13), (-84, -67.5)):
        big_board(m, v0, v1)
    # Tall dark signs with a blue head and a map.
    for u, v in ((-47.5, -22), (-47.5, -70), (-43, -92), (-46, -4), (-48, -48)):
        w = Line((u - .55, v), (u + .55, v))
        w.box(m, DARK, 0, w.long, -.16, .16, z, z + 3.1, (0,))
        for h in (-1, 1):
            w.wall(m, BLUE, .02, w.long - .02, .17 * h, z + 1.9, z + 3.05, h)
            w.wall(m, (AMBER, WHITE)[int(abs(v)) % 2], .15, w.long - .15, .17 * h, z + .7, z + 1.75, h)
            for k in range(3):
                w.wall(m, WHITE, .15, .75 + .1 * k, .18 * h, z + 2.7 - .25 * k, z + 2.78 - .25 * k, h)
    for line in (bow(-38.5, -28, 2, 90, 270), bow(-42.5, -32, 2, -80, 80), bow(-34, -36.5, 1.8, 20, 160), bow(-34.5, -73, 2, 100, 260), bow(-34.5, -79, 2, 100, 260),
                 bow(-38.5, -76, 2, -70, 70), bow(-49, -36, 2, 120, 240), bow(-50, -66, 2, 100, 250), [(-33.5, -88.8), (-33.5, -91.8)]):
        bench(m, line, z)
    # Blue machines for tickets beside the railing of the Underground, and in front of the ticket hall.
    for u, v, d in [(-37.2, -21.5 - 1.15 * k, (0, 1)) for k in range(5)] + [(-31.4, -34 - 1.15 * k, (0, 1)) for k in range(4)]:
        w = Line((u, v), np.add((u, v), d))
        w.box(m, BLUE, -.45, .45, -.35, .35, z, z + 1.95, (0,))
        for h in (-1, 1):
            w.wall(m, WHITE, -.3, .3, .36 * h, z + 1.05, z + 1.55, h)
    # The arches of the old offices, which kings-cross.py has as windows, are doors and lit shops. A blue or dark board hangs in each.
    f = station.FACE
    south = [(f, -85 + 5.27 * k) for k in range(4)]
    north = [(f, -28.27 + 5.47 * k) for k in range(7)]
    for k, (u, v) in enumerate([(-30.5, -62.8 + 5.617 * k) for k in range(6)] + south + north):
        w = Line((u, v + 1.1), (u, v - 1.1))
        rng = np.random.default_rng(700 + k)
        hall_ = k < 6
        for h, a, b in ((-1, .02, 1.05), (-1, 1.15, 2.18)):
            w.wall(m, WHITE, a, b, -.09, z, z + 2.35, h)
            w.wall(m, (DARK, STEEL)[k % 2] if hall_ else (TIMBER, DARK, AMBER)[rng.integers(3)], a + .1, b - .1, -.1, z, z + (2.2 if hall_ else .9), h)
            if not hall_:
                for y in (1.2, 1.75):
                    w.wall(m, (AMBER, BLUE, TIMBER, STEEL)[rng.integers(4)], a + .1, b - rng.uniform(.1, .5), -.1, z + y, z + y + .35, h)
        w.box(m, BLUE if hall_ or k % 2 else DARK, -.05, w.long + .05, -.2, -.05, z + 2.35, z + 2.85, (4,))
        w.wall(m, WHITE, .35, w.long - .55, -.21, z + 2.52, z + 2.68, -1)
        w.box(m, DARK, 1.04, 1.16, -.14, -.05, z, z + 2.35, (0, 1, 4))
    # The end of a trolley that sticks in the wall of the offices, with two cases on it.
    w = Line((f, 19.2), (f - 1, 19.2))
    w.box(m, DARK, 0, .95, -.32, .32, z + .3, z + .36)
    for o in (-.32, .32):
        bar(m, STEEL, w.at(0, o, z + .95), w.at(.95, o, z + .8), .1), bar(m, STEEL, w.at(.9, o, z), w.at(.95, o, z + .8), .1)
    w.box(m, TIMBER, 0, .7, -.28, .28, z + .36, z + .75), w.box(m, AMBER, 0, .55, -.25, .2, z + .75, z + 1.05)
    w.box(m, BLUE, 0, .06, -.35, .35, z + 2.2, z + 2.5)


def square(m, detail):
    """The open square before the front: three tall steel masts and benches of stone. The photos show them, their places are estimates."""
    for u, ground in ((-13, 1.37), (18.4, 1.23), (49.7, .96)):
        post(m, STEEL, (u, -139), [(.24, BASE), (.24, ground + 13), (.18, ground + 23)] if detail else [(.24, BASE), (.24, ground + 23)], 8 if detail else 4)
    for u, v, turn, ground in ((36.5, -147.5, 38, 1.1), (45, -139.5, 38, 1), (-20, -147, 90, 1.5), (-20, -158, 90, 1.37)):
        t = np.radians(turn)
        w = Line((u, v), (u + np.cos(t), v + np.sin(t)))
        w.box(m, DARK, -3, 3, -.7, .7, BASE, ground + .4, (0,))


# The platforms.
def platforms(m):
    height = station.platform
    # The yellow line along the edges.
    stops = [station.BUFFERS, 20, station.LAST_V - .4]
    for u0, u1 in station.BEDS:
        for u, h in ((u0, -1), (u1, 1)):
            if not -10 < u < 54:
                continue
            a, b = sorted((u + h * 1.05, u + h * 1.2))
            for v0, v1 in zip(stops, stops[1:]):
                quad(m, AMBER, *(p3(x, y, height(u + h, y) + .025) for x, y in ((a, v0), (b, v0), (b, v1), (a, v1))), UP)
    for o, h in ((4.2, -1), (8, 1), (12.2, -1), (16, 1)):
        a, b = o + h * 1.05, o + h * 1.2
        quad(m, AMBER, *(p3(*sub(x, y), PLATFORM + .03) for x, y in ((a, 34), (b, 34), (b, station.LAST), (a, station.LAST))), UP)
    # Tall dark boards with the numbers at the heads of the platforms, in dark frames.
    heads = [(-6.5, "8", 1), (8.85, "7", -1), (8.85, "6", 1), (22.7, "5", -1), (22.7, "4", 1), (37.2, "3", -1), (37.2, "2", 1), (51.6, "1", -1), (53.4, "0", 1)]
    v = station.BUFFERS - .8
    for u, text, h in heads:
        c = u + h * (1.55 if text not in "801" else .45)
        w = Line((c - .5, v), (c + .5, v))  # the hall is on its right
        z = height(c, v)
        w.box(m, DARK, 0, 1, -.14, .14, z, z + 3.3, (0,))
        for k in (-1, 1):
            w.wall(m, BLUE, .03, .97, .15 * k, z + 2.35, z + 3.25, k)
            number(m, text, .62, w.at(.5, .165 * k, z + 2.8), w.ahead * -k, w.left * k)
            lights(m, w, .155 * k, z + .9, z + 2.25, .05, .95, k, 500 + int(text), 7)
    # Railings before the ends of the tracks, and pale lines on the buffers.
    for u0, u1 in station.BEDS:
        fence(m, (u0 + .1, station.BUFFERS - .15), (u1 - .1, station.BUFFERS - .15), lambda p: PLATFORM, True)
    # Signs across the platforms, benches, lamps and grey boxes.
    lanes = [(-6.5, ("", "8")), (8.85, ("7", "6")), (22.7, ("5", "4")), (37.2, ("3", "2")), (51.8, ("1", "0"))]
    for u, names in lanes:
        for v in (-45, 45, 95):
            z = height(u, v)
            w = Line((u - 1.6, v), (u + 1.6, v))
            for t in (.35, 2.85):
                w.box(m, DARK, t - .07, t + .07, -.07, .07, z, z + 3.6, (0, 1))
            w.box(m, BLUE, 0, 3.2, -.1, .1, z + 2.75, z + 3.6)
            for k, text in enumerate(names):
                for h in (-1, 1):
                    if text:
                        number(m, text, .5, w.at(.45 + 2.3 * k, .115 * h, z + 3.17), w.ahead * -h, w.left * h)
            for h in (-1, 1):
                w.wall(m, DARK, .9, 2.3, .11 * h, z + 2.82, z + 3.53, h)
                lights(m, w, .12 * h, z + 2.82, z + 3.5, .95, 2.25, h, int(abs(v)) + int(u), 4)
        for v in (-60, -30, 60, 85):
            z = height(u, v)
            w = Line((u, v - 1.3), (u, v + 1.3))
            for h in (-1, 1):
                w.box(m, STEEL, 0, 2.6, *sorted((h * .1, h * .58)), z + .4, z + .47, (0,))
            w.box(m, STEEL, 0, 2.6, -.05, .05, z + .4, z + .88, (0,))
            for t in (.4, 2.2):
                w.box(m, DARK, t - .05, t + .05, -.4, .4, z, z + .4, (0, 1))
        for v in (-15, 73):
            z = height(u, v)
            Line((u, v), (u, v + 2)).box(m, STEEL, 0, 2, -.45, .45, z, z + 1.9, (0,))
    # The suburban platforms.
    for o, names in ((2.2, ("11",)), (10.1, ("10",)), (18.4, ("9",))):
        for a in (27, 60, 90):
            w = Line(sub(o - .9, a), sub(o + .9, a))
            z = PLATFORM
            w.box(m, DARK, .83, .97, -.07, .07, z, z + 2.6, (0, 1))
            w.box(m, BLUE, 0, 1.8, -.1, .1, z + 2.6, z + 3.4)
            for k, text in enumerate(names):
                for h in (-1, 1):
                    number(m, text, .48, w.at(.9 if len(names) == 1 else .45 + .95 * k, .115 * h, z + 3), w.ahead * -h, w.left * h)
        for a in (40, 72, 104):
            w = Line(sub(o, a), sub(o, a + 2.4))
            w.box(m, STEEL, 0, 2.4, -.25, .25, PLATFORM + .4, PLATFORM + .47)
            for t in (.4, 2):
                w.box(m, DARK, t - .05, t + .05, -.2, .2, PLATFORM, PLATFORM + .4, (0, 1))


# The map draws platform 0 itself. These are its heights along v.
ZERO = [(-106, 1.68), (-93, 1.74), (-69, 1.86), (-45, 2), (-21, 2.14), (3, 2.25), (15, 2.27), (39, 2.22), (51, 2.14), (63, 2.03), (75, 1.88), (87, 1.7), (99, 1.5), (111, 1.28),
        (123, 1.07), (131, .92)]


def base(m, detail):
    """What closes the floors: platform 0 with the way to it, the ends of the platforms in the north, and sheets below the floors, so that
    nobody gets in between them and the ground."""
    zero = lambda v: float(np.interp(v, *zip(*ZERO))) + .04
    edge = lambda v: float(np.interp(v, [-105, 113, 131], [61.05, 61.35, 60.9]))
    near = lambda v: station.platform(51, v) if v > station.BUFFERS - 6 else hall((0, v))
    stops = [-106, -98, -90, station.BUFFERS, *[v for v, _ in ZERO if v > station.BUFFERS + 3]]
    for a, b in zip(stops, stops[1:]):      # from the floor of the shed through the arches, and over the platform of the map
        quad(m, FLOOR, p3(54.6, a, near(a)), p3(55.4, a, zero(a)), p3(55.4, b, zero(b)), p3(54.6, b, near(b)), UP)
        quad(m, FLOOR, p3(55.4, a, zero(a)), p3(edge(a), a, zero(a)), p3(edge(b), b, zero(b)), p3(55.4, b, zero(b)), UP)
        quad(m, STEEL, *(p3(edge(v), v, zero(v) + z) for v, z in ((a, -1.2), (b, -1.2), (b, 0), (a, 0))), way((1, 0)))
        for d0, d1, name in ((0, .35, WHITE), (1.05, 1.2, AMBER)) if detail else ():
            quad(m, name, *(p3(edge(v) - d, v, zero(v) + .02) for v, d in ((a, d0), (b, d0), (b, d1), (a, d1))), UP)
    end = station.LAST_V
    for v in (-106, 131):
        quad(m, FLOOR, p3(54.6, v, BASE), p3(edge(v), v, BASE), p3(edge(v), v, zero(v)), p3(54.6, v, zero(v)), way((0, np.sign(v))))
    z = station.platform(-6, end)
    quad(m, FLOOR, p3(-10.42, 133.3, BASE), p3(-10.42, end + .1, BASE), p3(-10.42, end + .1, z), p3(-10.42, 133.3, z), way((-1, 0)))
    z = station.platform(51, end)
    quad(m, FLOOR, p3(54.72, 130.8, BASE), p3(54.72, end + .1, BASE), p3(54.72, end + .1, z), p3(54.72, 130.8, z), way((1, 0)))
    # A step halfway between the suburban platforms and those of the map, which lie .5 m lower.
    last = station.LAST
    for a, b, z in ((.5, 4.2, PLATFORM), (8, 12.2, PLATFORM), (16, station.WIDTH + .1, PLATFORM), (4.2, 8, 1.15), (12.2, 16, 1.15)):
        w = Line(sub(a, last - .05), sub(b, last - .05))
        w.box(m, FLOOR, 0, w.long, 0, .75, BASE, z - .26, (0, 2))
    # The floor beside the stair to the pub, up to the walls.
    cover(m, FLOOR, s.Polygon([(-38, 30), (-26.35, 30), (-26.35, 35), (-36, 34.6)]), lambda u, v: min(slope((u, v)), PLATFORM) + .004)
    if detail:
        return
    # The sheets below the floors.
    less = .06
    edges = [-10.4, *[u for pair in station.BEDS for u in pair], 54.7]
    cover(m, FLOOR, s.box(-10.4, -120.4, 54.7, -108), HALL - less, False)
    quad(m, FLOOR, *(p3(u, v, hall((0, v)) - less) for u, v in ((-10.4, -108), (54.7, -108), (54.7, station.BUFFERS), (-10.4, station.BUFFERS))), DOWN)
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        f = station.bed if k % 2 else station.platform
        for v0, v1 in ((station.BUFFERS, 77), (77, end)):
            c = (a + b) / 2
            quad(m, FLOOR, *(p3(u, v, f(c, v) - less) for u, v in ((a, v0), (b, v0), (b, v1), (a, v1))), DOWN)
    cover(m, FLOOR, s.Point(CENTRE).buffer(65.6, quad_segs=6).intersection(s.box(-99, -120, station.FACE, 60)), HALL - less, False)
    for a, b in ((.5, 4.2), (4.2, 8), (8, 12.2), (12.2, 16), (16, station.WIDTH)):
        z = PLATFORM if a not in (4.2, 12.2) else 1.15
        quad(m, FLOOR, *(p3(*sub(o, q), z - less) for o, q in ((a, 21), (b, 21), (b, last), (a, last))), DOWN)


def build(detail):
    m = Model(MATERIALS)
    base(m, detail)
    shops(m, detail)
    balcony(m, detail)
    for name, (foot, top) in RISE.items():
        moving(m, foot, top, 1.5, HALL + .01, UPPER, detail)
    lift(m, (-63.6, -85.6), (0, 1), .95, HALL, UPPER, detail)
    footbridge(m, detail)
    barriers(m, detail)
    underground(m, detail)
    pub(m, detail)
    concourse(m, detail)
    square(m, detail)
    if detail:
        platforms(m)
    for parts in m.tris.values():
        for t in parts:
            t[..., 1] += station.LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
