"""The north terrace of Trafalgar Square with its steps, walls and balustrades, the low walls along the two streets, and
the four plinths. The lines are those of OSM, the heights those of the survey.

The map draws the ground here as a slope that lies up to 1 m above the real paving, because it smooths the edge of the
terrace. So the terrace is 0.2 m and the two landings beside it 0.6 m higher than they are, and the wide steps start
1.5 m further south. Else the ground would cover them."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Model
from sculpt import ball, block, box, cover, cut, finish, lathe, limb, loft, melt, person, quads, stack, stand, statue

HERE = Path(__file__).parent
POINT = np.array([530000, 180480])
DEEP = -3
TERRACE, LANDING, RAIL = 3.09, 2.6, 4.25
# The wide steps: four flights, as the v of the first riser and the number of risers.
FLIGHTS, FOOT, TREAD, RISE = [(-2.8, 4), (.2, 5), (3.4, 4), (6.6, 3)], .52, .5, (TERRACE - .52) / 16
SIDE = 12.85
COLOURS = {"stone": (0x9a958b, 0, .85), "granite": (0x8b8882, 0, .9), "stone:plinth": (0x8b8882, 0, .9), "stone:paving": (0x827e78, 0, .95), "dark": (0x26282a, .1, .6),
           "glass": (0x8fa3a8, 0, .1), "bronze": (0x4d5254, .15, .5)}
# The street walls from south to north, as u, v and the height of the top, 0.7 m above the street.
WEST = [(-51.75, -50.3, 1), (-51.7, -38, 1.3), (-51.7, -27, 1.7), (-51.7, -16, 2.1), (-51.7, -4, 2.45), (-51.7, .7, 2.9), (-51.5, 1.9, 3),
        (-50.5, 4.4, 3.13), (-49.2, 6.3, 3.2), (-47.5, 7.8, 3.25), (-45.9, 8.8, 3.3), (-44.2, 9.5, 3.4), (-42.1, 9.8, 3.55), (-39.6, 9.9, 3.75)]
EAST = [(50.6, -50.7, 1), (51.1, -39, 1.25), (51.55, -28, 1.7), (52, -16.6, 2.05), (52.4, -5.3, 2.65), (52.7, .2, 3.1), (52.5, 1.4, 3.2),
        (52, 3.2, 3.3), (50.8, 5.5, 3.35), (49.2, 7.2, 3.35), (47.2, 8.4, 3.37), (45, 9.2, 3.45), (42.4, 9.4, 3.55), (40.2, 9.6, 3.75)]
# Where the map has thin bollards on the terrace. The real ones are of granite and thick, and stand around those. The
# last number is for one that stands around two.
BOLLARDS = [(-38.42, 9.96), (-36.87, 9.91), (-34.97, 9.97), (-33.93, 9.97), (-32.37, 9.92), (-30.89, 10), (-29.43, 9.98), (-27.88, 9.93),
            (-26.4, 10.01), (-24.94, 9.99), (-23.36, 10.04), (-21.91, 10.02), (-20.35, 9.97), (-18.87, 10.05), (-17.41, 10.03), (-15.86, 9.98),
            (-14.38, 10.06), (14.36, 9.79), (15.81, 9.77), (17.37, 9.72), (18.85, 9.8), (20.31, 9.78), (21.86, 9.73), (23.31, 9.71),
            (24.87, 9.66), (26.35, 9.74), (27.81, 9.72), (29.36, 9.67), (30.81, 9.65), (32.39, 9.7), (33.85, 9.68), (35.31, 9.66),
            (36.6, 9.64, 1.35), (38.31, 9.59)]


def treads():
    """The wide steps as (v of the riser, height before it, height after it)."""
    h, out = FOOT, []
    for v, count in FLIGHTS:
        for k in range(count):
            out.append((v + k * TREAD, h, h + RISE))
            h += RISE
    return out


def slope():
    """The smooth line up the wide steps: a ramp for each flight, and the landings between them."""
    h, line = FOOT, []
    for v, count in FLIGHTS:
        line += [(v - TREAD / 2, h), (v + (count - .5) * TREAD, h + count * RISE)]
        h += count * RISE
    return line


def cheeks(m, line, steps):
    """The sides of the wide steps where they stand out in front of the terrace wall."""
    for (a, h), (b, g) in zip(line, line[1:]):
        if a < 0:
            for q in (-1, 1):
                face = [(q * SIDE, DEEP, a), (q * SIDE, DEEP, b), (q * SIDE, h if steps else g, b), (q * SIDE, h, a)]
                quads(m, "granite", *([p] for p in face[::q]))


def flight(m, name, u0, u1, v0, count, low, high, tread, way=1):
    """Steps that go up from v0 along v. way = -1 goes up towards the south."""
    rise = (high - low) / count
    for k in range(count):
        a, b = v0 + way * k * tread, v0 + way * (k + 1) * tread
        h0, h1 = low + k * rise, low + (k + 1) * rise
        face = [(u0, h0 - .3 * (k == 0), a), (u1, h0 - .3 * (k == 0), a), (u1, h1, a), (u0, h1, a)][::way]
        quads(m, name, *([p] for p in face))
        cover(m, name, s.box(u0, min(a, b), u1, max(a, b)), h1)


def ramp(m, name, u0, u1, line):
    """A floor of straight slopes along v."""
    for (a, h), (b, g) in zip(line, line[1:]):
        quads(m, name, [(u0, h, a)], [(u1, h, a)], [(u1, g, b)], [(u0, g, b)])


def side_steps(m, plain):
    """From the square up to the two landings, and from there up to the terrace. The east side starts higher, because the
    ground of the map does."""
    low = {-1: (LANDING - 13 * .163, 13, .415), 1: (LANDING - 11 * .157, 11, .59)}
    for q in (-1, 1):
        a, b = sorted((q * 42.2, q * 51.5))
        h, count, tread = low[q]
        v = .6 - count * tread
        if plain:
            ramp(m, "granite", a, b, [(v - tread / 2, h), (.6 - tread / 2, LANDING)])
            ramp(m, "stone:paving", a, b, [(.6 - tread / 2, LANDING), (1.05, LANDING)])
        else:
            flight(m, "granite", a, b, v, count, h, LANDING, tread)
            ramp(m, "stone:paving", a, b, [(.6, LANDING), (1.05, LANDING)])
        curve = [(u, v) for u, v, _ in (WEST if q < 0 else EAST) if v > 1]
        shape = s.Polygon([(q * 51.5, 1), *curve, (q * 39.8, 9.8), (q * 39.8, 1)]).buffer(0)
        cover(m, "stone:paving", shape.difference(s.box(-41.9, -9, 41.9, 19)), LANDING)
        # Three risers up to the terrace.
        top = 9.7
        if plain:
            a, h, b, g = q * 42.2, LANDING, q * 40.4, TERRACE
            face = [(a, h, .6), (a, h, top), (b, g, top), (b, g, .6)]
            quads(m, "granite", *([p] for p in (face if q > 0 else face[::-1])))
            cover(m, "stone:paving", s.box(min(b, q * 39.2), .6, max(b, q * 39.2), top), TERRACE)
        else:
            for k in range(3):
                a, b = q * (41.9 - .6 * k), q * (41.3 - .6 * k if k < 2 else 39.2)
                h0, h1 = (LANDING + (TERRACE - LANDING) * j / 3 for j in (k, k + 1))
                face = [(a, h0, .6), (a, h0, top), (a, h1, top), (a, h1, .6)]
                quads(m, "granite", *([p] for p in (face if q > 0 else face[::-1])))
                cover(m, "granite" if k < 2 else "stone:paving", s.box(min(a, b), .6, max(a, b), top), h1)


def paving(m):
    """The terrace. Its north edge slopes down into the ground of the map, which is 2.99 to 3.03 high there."""
    head = FLIGHTS[-1][0] + (FLIGHTS[-1][1] - 1) * TREAD
    floor = s.union_all([s.box(-39.3, .1, -13, 11.2), s.box(13, .1, 39.3, 11.2), s.box(-13.1, head, 13.1, 11.2)])
    cover(m, "stone:paving", floor, TERRACE)
    edge, out = [(-39.3, 9.7), (-39.3, 11.2), (39.3, 11.2), (39.3, 9.7)], [(-41, 10.3, 2.8), (-41, 12.4, 2.83), (41, 12.4, 2.95), (41, 10.3, 2.9)]
    for (a, b), (c, d) in zip(zip(edge, out), zip(edge[1:], out[1:])):
        quads(m, "stone:paving", [(a[0], TERRACE, a[1])], [(c[0], TERRACE, c[1])], [(d[0], d[2], d[1])], [(b[0], b[2], b[1])])


def bent(m, name, line, width, low, high):
    """A wall along a line of u, v and the height of its top."""
    p = np.array(line, float)
    d = np.gradient(p[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.column_stack([d[:, 1], -d[:, 0]]) * width / 2
    right, left = p[:, :2] + n, p[:, :2] - n
    low = p[:, 2] + low if low > DEEP else np.full(len(p), DEEP)
    up = p[:, 2] + high
    at = lambda q, h: np.column_stack([q[:, 0], h, q[:, 1]])
    rl, rh, ll, lh = at(right, low), at(right, up), at(left, low), at(left, up)
    quads(m, name, rl[:-1], rl[1:], rh[1:], rh[:-1])
    quads(m, name, ll[1:], ll[:-1], lh[:-1], lh[1:])
    quads(m, name, rh[:-1], rh[1:], lh[1:], lh[:-1])
    quads(m, name, [ll[0]], [rl[0]], [rh[0]], [lh[0]])
    quads(m, name, [rl[-1]], [ll[-1]], [lh[-1]], [rh[-1]])


class Run:
    """The terrace wall from p to q, with the square to its right. x goes along it and out towards the square."""
    def __init__(self, m, p, q):
        self.m, self.p, self.q = m, np.array(p, float), np.array(q, float)
        self.long = np.linalg.norm(self.q - self.p)
        self.d = (self.q - self.p) / self.long
        self.n = np.array([self.d[1], -self.d[0]])

    def at(self, x, out):
        return self.p + self.d * x + self.n * out

    def sweep(self, name, a, b, rows):
        """A moulding from a to b, given from the bottom up as (out, height), with its two ends."""
        left, right = ([(*self.at(x, o)[:1], h, self.at(x, o)[1]) for o, h in rows] for x in (a, b))
        quads(self.m, name, left[:-1], right[:-1], right[1:], left[1:])

    def box(self, name, a, b, h0, h1, back, out, low=False):
        ring = [self.at(a, out), self.at(b, out), self.at(b, back), self.at(a, back)]
        loft(self.m, name, [[(u, h, v) for u, v in ring] for h in (h0, h1)], low=low, high=True)

    def draw(self, piers):
        """The wall with a smooth course, and a balustrade between the piers. piers has their middles."""
        self.sweep("stone", 0, self.long, [(.4, DEEP), (.4, .95), (.2, 1.25), (.2, 2.28), (.25, 2.3), (.25, 2.38), (.2, 2.4), (.2, 2.98), (.27, 3.02),
                                           (.36, 3.1), (.36, 3.18), (.22, 3.22)])
        self.box("stone", 0, self.long, 3.02, 3.38, -.22, .22)
        self.sweep("stone", 0, self.long, [(.22, 3.94), (.3, 4), (.3, 4.16), (.24, RAIL), (-.24, RAIL), (-.3, 4.16), (-.3, 4), (-.22, 3.94), (.22, 3.94)])
        for x in piers:
            self.box("stone", x - .48, x + .48, DEEP, RAIL + .06, -.32, .42)
        for a, b in zip(piers, piers[1:]):
            a, b = a + .48, b - .48
            bay = (b - a - 2 * .7) / 3
            for k in range(3):
                start = a + k * (bay + .7)
                if k:
                    self.box("stone", start - .7, start, 3.38, 3.95, -.2, .2)
                for j in range(6):
                    u, v = self.at(start + bay * (j + .5) / 6, 0)
                    lathe(self.m, "stone", u, v, [(.1, 3.38), (.1, 3.43), (.075, 3.45), (.13, 3.6), (.06, 3.8), (.1, 3.86), (.1, 3.95)], 6, high=False)

    def plain(self, piers):
        self.box("stone", 0, self.long, DEEP, 3.1, -.22, .2)
        self.box("stone", 0, self.long, 3.1, RAIL, -.22, .26)
        for x in piers:
            self.box("stone", x - .48, x + .48, DEEP, RAIL + .06, -.32, .42)


def runs(m):
    """The four walls of the terrace with the middles of their piers. The lamps of the map stand on the piers."""
    return [(Run(m, (-39.2, .1), (-13.1, .1)), [0, 8.4, 17.2, 26.1]), (Run(m, (13.1, 0), (39.7, 0)), [0, 9.2, 18.3, 26.6]),
            (Run(m, (-13.1, .1), (-13.1, 9.9)), [0, 9.8]), (Run(m, (13.1, 9.8), (13.1, 0)), [0, 9.8])]


def plinth(m, u, v, long, plain=False):
    """The high plinths at the ends of the terrace. Their top is 7 m above the square."""
    rows = [(1.42, 2.72, DEEP), (1.42, 2.72, 2.2), (1.4, 2.68, 2.3), (1.24, 2.5, 2.55), (1.2, 2.45, 2.62), (1.17, 2.4, 5.8), (1.22, 2.46, 5.88), (1.33, 2.58, 6),
            (1.33, 2.58, 6.15), (1.18, 2.42, 6.25), (1.15, 2.38, 6.9), (1.1, 2.33, 7)]
    if plain:
        rows = [rows[i] for i in (0, 1, 4, 5, 7, 8, 9, 11)]
    stack(m, "stone:plinth", u, v, [(a, b * long / 2.72, h) for a, b, h in rows])


def pedestal(m, name, u, v, cap):
    """The two smaller plinths in the south, 3.95 m high."""
    rows = [(1.33, DEEP), (1.33, .85), (1.3, .9), (.98, .95), (.98, 1.5), (.94, 1.56), (.82, 1.62), (.76, 1.7), (.7, 3.6)]
    rows += [(.74, 3.66), (.86, 3.74), (.86, 3.88), (.78, 3.95)] if cap else [(.7, 3.95)]
    stack(m, name, u, v, rows)


def havelock():
    """Bare-headed, a cloak over the left shoulder, the right hand on the hip, and a stump behind him."""
    cloak = melt(.05, limb((-.05, 1.42, -.2, .12), (-.12, 1, -.17, .17), (-.14, .45, -.15, .16), (-.12, .25, -.1, .12)),
                 limb((-.08, 1.35, -.15, .1), (-.16, 1.05, .05, .11), (-.05, .9, .24, .09)))
    return melt(.03, person([block((0, .85, 0), (.14, .16, .19), soft=.06)], cloak, limb((0, 1.4, .24, .08), (-.08, 1.13, .38, .065), (.06, 1.02, .22, .05)),
                            limb((0, 1.4, -.24, .08), (.03, 1.13, -.32, .065), (.14, .95, -.3, .055)), ball((.02, 1.69, 0), (.12, .09, .105))),
                limb((-.2, 0, .05, .13), (-.2, .55, .05, .11)), block((0, .02, 0), (.36, .05, .36)))


def napier():
    """In a long cloak, with a scroll in the left hand and the sword in the right."""
    cloak = melt(.06, limb((-.06, 1.4, 0, .22), (-.12, .9, 0, .24), (-.14, .3, 0, .24)), limb((-.03, 1.4, -.2, .12), (-.08, .8, -.24, .14), (-.1, .2, -.22, .13)))
    return melt(.03, person([], cloak, limb((0, 1.4, .24, .08), (.04, 1.14, .33, .065), (.16, .95, .3, .055)),
                            limb((0, 1.4, -.24, .08), (.06, 1.14, -.3, .07), (.24, 1.18, -.18, .055)), ball((.02, 1.68, 0), (.12, .1, .11))),
                limb((.18, 1, .3, .04), (.2, .06, .32, .035)), limb((.2, 1.1, -.24, .045), (.3, 1.28, -.12, .045)), block((0, .02, 0), (.36, .05, .36)))


def rider():
    """George IV on his horse, without a saddle. All four hooves are on the ground. In metres."""
    horse = melt(.16, limb((-.95, 2, 0, .56), (0, 1.95, 0, .5), (.8, 2.02, 0, .53)), limb((.9, 2.25, 0, .4), (1.35, 2.85, 0, .27), (1.55, 3.18, 0, .19)))
    head = melt(.05, limb((1.55, 3.2, 0, .19), (1.8, 2.95, 0, .16), (2.05, 2.68, 0, .11)), *(limb((1.48, 3.3, .1 * z, .06), (1.5, 3.5, .11 * z, .025)) for z in (1, -1)))
    mane = limb((1.42, 3.36, 0, .07), (1.12, 3.1, 0, .09), (.72, 2.62, 0, .08))
    legs = [melt(.05, limb((.85, 1.75, .25 * z, .26), (.88 + a, 1, .24 * z, .12), (.86 + a, .5, .24 * z, .085), (.86 + a, .16, .24 * z, .09)), ball((.9 + a, .09, .24 * z), (.15, .11, .12)))
            for z, a in ((1, .06), (-1, -.05))]
    legs += [melt(.05, limb((-1.1, 1.85, .28 * z, .34), (-1.0 + a, 1.3, .28 * z, .19), (-1.3 + a, .88, .26 * z, .12), (-1.22 + a, .5, .26 * z, .09), (-1.18 + a, .16, .26 * z, .09)),
                  ball((-1.13 + a, .09, .26 * z), (.15, .11, .12))) for z, a in ((1, -.1), (-1, .1))]
    tail = limb((-1.42, 2.3, 0, .14), (-1.75, 1.95, 0, .19), (-1.82, 1.4, 0, .2), (-1.74, .85, 0, .07))
    man = melt(.08, ball((-.05, 2.65, 0), (.32, .3, .36)), ball((0, 3.2, 0), (.27, .5, .36)), limb((0, 3.6, 0, .15), (.03, 3.85, 0, .11)), ball((.05, 4, 0), (.17, .21, .15)),
               ball((.02, 4.1, 0), (.19, .15, .17)), *(limb((.05, 2.65, .3 * z, .23), (.45, 2.2, .55 * z, .18), (.28, 1.55, .58 * z, .11), (.42, 1.4, .6 * z, .09)) for z in (1, -1)),
               limb((0, 3.5, .36, .14), (.12, 3.05, .5, .11), (.5, 2.95, .32, .09)), limb((0, 3.5, -.36, .14), (.1, 3.05, -.5, .11), (.48, 2.98, -.2, .09)))
    cloak = melt(.12, limb((-.15, 3.5, 0, .3), (-.42, 2.9, 0, .33), (-.6, 2.55, 0, .3)), limb((-.2, 3.4, .25, .18), (-.4, 2.6, .5, .15)), limb((-.2, 3.4, -.25, .18), (-.4, 2.6, -.5, .15)))
    return melt(.04, horse, head, mane, *legs, tail, man, cloak, block((-.15, .02, 0), (1.75, .06, .62)))


def bust():
    """An admiral from the waist up, 1 m high."""
    chest = cut(.02, melt(.08, ball((0, .3, 0), (.17, .34, .25)), limb((0, .46, -.24, .1), (.02, .48, 0, .12), (0, .46, .24, .1))), block((0, -.12, 0), (1, .22, 1)))
    return melt(.04, chest, block((0, .06, 0), (.12, .08, .15)), limb((0, .5, 0, .11), (.02, .68, 0, .08)), ball((.03, .81, 0), (.135, .17, .11)),
                ball((.16, .79, 0), (.035, .04, .025)), ball((-.01, .89, 0), (.135, .1, .115)))


def handrail(m, u):
    """A broad bronze rail that goes up in steps with the flights, on dark posts."""
    line = [(v - .25 + (.15 if k % 2 else 0), h + 1) for k, (v, h) in enumerate(slope())]
    rings = [[(u - .16, h, v), (u + .16, h, v), (u + .16, h + .1, v), (u - .16, h + .1, v)] for v, h in line]
    for a, b in zip(rings, rings[1:]):
        for i in range(4):
            j = (i + 1) % 4
            quads(m, "bronze", [a[i]], [a[j]], [b[j]], [b[i]])
    quads(m, "bronze", *([p] for p in rings[0]))
    quads(m, "bronze", *([p] for p in rings[-1][::-1]))
    for v, h in line:
        box(m, "dark", u - .06, u + .06, h - 1.4, h + .02, v - .06, v + .06)


def pavilion(m, u0, u1, v0, v1, plain):
    """The glass boxes over the stair and the lift to the cafe and the toilets below. The map draws them as houses."""
    top = TERRACE + 2.35
    if plain:
        box(m, "glass", u0, u1, TERRACE, top - .35, v0, v1)
        box(m, "dark", u0, u1, top - .35, top, v0, v1, low=True)
        return
    box(m, "glass", u0 + .05, u1 - .05, TERRACE, top - .3, v0 + .05, v1 - .05, high=False)
    box(m, "dark", u0, u1, TERRACE, TERRACE + .14, v0, v1)
    box(m, "dark", u0 - .03, u1 + .03, top - .3, top, v0 - .03, v1 + .03, low=True)
    for u in (u0 + .06, u1 - .06):
        for v in (v0 + .06, (v0 + v1) / 2, v1 - .06):
            box(m, "dark", u - .07, u + .07, TERRACE, top - .3, v - .07, v + .07, high=False)


PAVILIONS = [(-27.46, -25.56, 3.6, 7), (25.8, 27.7, 3.37, 6.77)]
GEORGE, FOURTH, NAPIER, HAVELOCK = (41.05, -2.4), (-40.6, -1.78), (-40.81, -50.27), (39.77, -50.86)


def full():
    m = Model(COLOURS)
    paving(m)
    ends = [v for v, _, _ in treads()][1:] + [None]
    for (v, h0, h1), end in zip(treads(), ends):
        quads(m, "granite", [(-SIDE, h0 - .3 * (h0 == FOOT), v)], [(SIDE, h0 - .3 * (h0 == FOOT), v)], [(SIDE, h1, v)], [(-SIDE, h1, v)])
        if end:
            # The landings between the flights are paved like the terrace.
            wide = end - v > TREAD + .01
            cover(m, "granite", s.box(-SIDE, v, SIDE, v + .3 if wide else end), h1)
            if wide:
                cover(m, "stone:paving", s.box(-SIDE, v + .3, SIDE, end), h1)
    cheeks(m, [(v, h1) for v, _, h1 in treads()], True)
    side_steps(m, False)
    for run, piers in runs(m):
        run.draw(piers)
    # The doors of the toilets and the cafe, dark in the wall under the pavilions. The ground of the map hides their lower half.
    for u in (-26.5, 26.75):
        box(m, "stone", u - 1.15, u + 1.15, .3, 2.75, -.36, 0)
        box(m, "dark", u - .95, u + .95, .3, 2.6, -.38, 0)
    # Three busts stand before the piers of the east wall.
    mould = statue(bust(), (-.3, -.05, -.45), (.3, 1.1, .45), .04, 420)
    for u in (13.6, 22.3, 31.4):
        stack(m, "stone", u, -.62, [(.56, .42, DEEP), (.56, .42, 1.3), (.5, .36, 1.4), (.5, .36, 2.5), (.54, .4, 2.55), (.54, .4, 2.68)])
        stand(m, "bronze", mould, u, 2.66, -.62, -90)
    for u in (-9, 9):
        handrail(m, u)
    for p in PAVILIONS:
        pavilion(m, *p, False)
    for line in (WEST, EAST):
        bent(m, "stone", line, .42, DEEP, -.2)
        bent(m, "stone", line, .56, -.2, 0)
    # At the south end of each street wall stands a round stone post under the old lamp of the map.
    for u, v in ((-51.8, -50.3), (50.6, -50.7)):
        lathe(m, "granite", u, v, [(.85, DEEP), (.85, .7), (.75, .8), (.75, 2.3), (.85, 2.4), (.85, 2.55), (.3, 2.8)], 14)
    for u, v, *wide in BOLLARDS:
        rows = [(.33, -.14), (.33, .16), (.27, .22), (.25, .85), (.31, .9), (.31, 1), (.2, 1.09), (.05, 1.13)]
        lathe(m, "granite", u, v, [(w * (wide or [1])[0], TERRACE + h) for w, h in rows], 9)
    plinth(m, *GEORGE, 2.76)
    plinth(m, *FOURTH, 2.4)
    stand(m, "bronze", statue(rider(), (-2.1, -.05, -.8), (2.25, 4.35, .8), .047, 5200), GEORGE[0], 7, GEORGE[1] - .1, -90, 1.03)
    pedestal(m, "stone:plinth", *NAPIER, False)
    pedestal(m, "stone", *HAVELOCK, True)
    stand(m, "bronze", statue(napier(), (-.5, -.04, -.5), (.5, 1.85, .5), .023, 2600), NAPIER[0], 3.93, NAPIER[1], -90, 1.85)
    stand(m, "bronze", statue(havelock(), (-.5, -.04, -.5), (.5, 1.85, .5), .023, 2600), HAVELOCK[0], 3.93, HAVELOCK[1], -90, 1.85)
    return m


def far():
    m = Model(COLOURS)
    paving(m)
    line = slope()
    ramp(m, "granite", -SIDE, SIDE, [*line, (FLIGHTS[-1][0] + (FLIGHTS[-1][1] - 1) * TREAD + .3, TERRACE)])
    cheeks(m, line, False)
    side_steps(m, True)
    for run, piers in runs(m):
        run.plain(piers)
    for u in (13.6, 22.3, 31.4):
        stack(m, "stone", u, -.62, [(.56, .42, DEEP), (.54, .4, 2.68)])
        stack(m, "bronze", u, -.62, [(.32, .18, 2.68), (.28, .16, 3.2), (.12, .12, 3.25), (.12, .12, 3.66)])
    for u in (-9, 9):
        for (a, h), (b, g) in zip(line, line[1:]):
            loft(m, "bronze", [[(u - .1, h + k, a), (u + .1, h + k, a), (u + .1, g + k, b), (u - .1, g + k, b)] for k in (-.1, 1.05)], high=True)
    for p in PAVILIONS:
        pavilion(m, *p, True)
    for wall in (WEST, EAST):
        bent(m, "stone", wall, .5, DEEP, 0)
    for u, v in ((-51.8, -50.3), (50.6, -50.7)):
        lathe(m, "granite", u, v, [(.8, DEEP), (.8, 2.55)], 8)
    plinth(m, *GEORGE, 2.76, True)
    plinth(m, *FOURTH, 2.4, True)
    stand(m, "bronze", statue(rider(), (-2.1, -.05, -.8), (2.25, 4.35, .8), .085, 420), GEORGE[0], 7, GEORGE[1] - .1, -90, 1.03)
    for name, (u, v), make in (("stone:plinth", NAPIER, napier), ("stone", HAVELOCK, havelock)):
        stack(m, name, u, v, [(1.33, DEEP), (1.33, .88), (.98, .95), (.98, 1.55), (.74, 1.65), (.74, 3.95)])
        stand(m, "bronze", statue(make(), (-.5, -.04, -.5), (.5, 1.85, .5), .05, 150), u, 3.93, v, -90, 1.85)
    return m


if __name__ == "__main__":
    finish(full(), POINT, HERE / "trafalgar-square.glb", {"bronze": 60})
    finish(far(), POINT, HERE / "trafalgar-square-far.glb")
