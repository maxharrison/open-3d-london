"""The Albert Memorial, by George Gilbert Scott, 1872: a gilded statue below a canopy with four gables and a tall spire, on a
podium with a frieze of white figures, inside railings with a group for a continent at each corner.

x runs to the east and y to the north along the axes of the memorial, in metres from the middle of its square, and heights are
metres above sea level. The podium, the corner pedestals, the railings and the steps are those of OSM. The steps and the
platforms are measured in the survey. The canopy and the spire are measured in the photo of the north face, with a camera that
was fitted to the podium. They agree to about .3 m, and the top of the cross comes out at 73.1 m, which is 53 m above the foot
of the steps. The canopy stands .3 m west of the middle of the square, in the photo as in the survey.

The map's ground cannot be cut, and it is up to .4 m higher than the real steps, so the steps lie on it."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model
from sculpt import add_normals, ball, block, limb, melt, person, statue

FOLDER = Path(__file__).parent
ORIGIN = 526579, 179738                         # the point of the entry
MIDDLE, TURN = (526578.8, 179738.4), np.radians(8.3)        # the middle of the square, and how far north leans to the west
STEPS, MARBLE, PINK, DARK, GOLD, GILT, STONE, RED = "steps", "marble", "pink", "dark", "gold", "gilt", "stone", "red"
COLOURS = {STEPS: (0x86837b, 0, .9), MARBLE: (0xbdbcb7, 0, .75), PINK: (0x846d65, 0, .7), DARK: (0x3f3b37, 0, .65),
           GOLD: (0xa98a48, .2, .5), GILT: (0xb58c3a, .35, .4), STONE: (0xa39a87, 0, .85), RED: (0x60433c, 0, .7)}
RAIL = "rail"                                   # from afar the gilded railings melt into one colour
SIMPLE = {k: v for k, v in COLOURS.items() if k not in (RED, GILT)} | {RAIL: (0x6b5a42, 0, .7)}
# Edges sharper than this stay sharp on parts that look round.
SOFT = {MARBLE: 85, GILT: 70}

FOOT = 17.9                                     # the foot of everything. The lowest ground is 20 m, south of the steps
AXIS = -.3                                      # the middle of the canopy and of the podium
SQUARE = 20.3                                   # half the width of the railings
PLATFORM, PODIUM = 27.36, 30.6
# The arms of the podium, as a quarter of its outline.
TIP, SIDE, BAY = (5.72, 7.33), (7.33, 5.72), (4.72, 3.1)


class Memorial(Model):
    """Counts along the axes of the memorial and turns everything to the north when it saves."""
    def save(self, path):
        c, d = np.cos(TURN), np.sin(TURN)
        turn = np.array([[c, 0, -d], [0, 1, 0], [d, 0, c]])
        shift = np.array([MIDDLE[0] - ORIGIN[0], 0, ORIGIN[1] - MIDDLE[1]])
        for k, v in self.tris.items():
            v = [t @ turn + shift for t in v]
            # Parts that collapse to a line go.
            self.tris[k] = [t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6] for t in v]
        super().save(path)
        if GILT in self.tris:
            add_normals(path, SOFT)

    def flat(self, name, points, look):
        """A flat polygon of (x, y, height) without dents, that looks the given way."""
        p = np.array([(x, h, -y) for x, y, h in points], float)
        t = np.array([[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0)
        self.add(name, t if np.dot(n, (look[0], look[2], -look[1])) > 0 else t[:, ::-1])

    def loft(self, name, rings, high=False, closed=True):
        """Join rows of (x, y, height), from the bottom up. Each goes anticlockwise seen from above."""
        r = [np.array([(x, h, -y) for x, y, h in ring], float) for ring in rings]
        for a, b in zip(r, r[1:]):
            c, d = (np.roll(q, -1, 0) for q in (a, b))
            t = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])
            self.add(name, t if closed else np.delete(t, [len(a) - 1, 2 * len(a) - 1], 0))
        if high:
            top = r[-1]
            self.add(name, [[top[0], top[i], top[i + 1]] for i in range(1, len(top) - 1)])

    def stack(self, name, x, y, rows, high=True, turn=0):
        """Square courses round a middle: (half width, height) or (half in x, half in y, height)."""
        c, d = np.cos(turn), np.sin(turn)
        rings = []
        for row in rows:
            a, b, h = row if len(row) == 3 else (row[0], row[0], row[1])
            rings.append([(x + u * c - v * d, y + u * d + v * c, h) for u, v in ((-a, -b), (a, -b), (a, b), (-a, b))])
        self.loft(name, rings, high)

    def lathe(self, name, x, y, rows, n=8, high=True, start=.5):
        """Turn (radius, height) about an upright axis."""
        t = (np.arange(n) + start) * 2 * np.pi / n
        self.loft(name, [[(x + r * np.cos(a), y + r * np.sin(a), h) for a in t] for r, h in rows], high)

    def stand(self, name, tris, x, y, h, way, size=1, mirror=False):
        """Put a statue in its place. way is where it looks, in degrees anticlockwise from the east."""
        a = np.radians(way)
        p, q, r = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
        r = -r if mirror else r
        t = np.stack([x + p * np.cos(a) + r * np.sin(a), h + q, -(y + p * np.sin(a) - r * np.cos(a))], -1)
        self.add(name, t[:, ::-1] if mirror else t)


class Face(Front):
    """A flat wall that looks along `out`. s counts from the point to the right, as seen from outside."""
    def __init__(self, model, point, out):
        p, o = np.asarray(point, float), np.asarray(out, float)
        super().__init__(model, p, p + (-o[1], o[0]), p - o)

    def soffit(self, name, shape, d0, d1):
        """The sides of an arch, without the level line at its foot."""
        low = shape.bounds[1] + .01
        c = np.asarray(shape.exterior.coords)
        c = c[::-1] if shape.exterior.is_ccw else c
        for a, b in zip(c, c[1:]):
            if max(a[1], b[1]) > low:
                p, q, r, t = self.at(*a, d0), self.at(*b, d0), self.at(*b, d1), self.at(*a, d1)
                f = np.array([[p, q, r], [p, r, t]])
                self.m.add(name, f[:, ::-1] if self.flip else f)

    def plate(self, name, shape, d):
        self.relief(name, shape, d, d, "none")


def spots(a, b=None):
    """A point in each of the four corners, and the way from the middle to it in degrees."""
    b = a if b is None else b
    return [(AXIS + p * a, q * b, w) for p, q, w in ((1, 1, 45), (-1, 1, 135), (-1, -1, 225), (1, -1, 315))]


SIDES = [((0, 1), 90), ((-1, 0), 180), ((0, -1), 270), ((1, 0), 0)]


# The statues. All are about life size and are made larger when they are placed.
def robe(low=.22, high=.17, lean=0):
    return limb((lean, .1, 0, low), (0, .95, 0, high))


def arm(side, elbow, hand):
    z = .21 * side
    return limb((0, 1.4, z, .07), (*elbow, .06), (*hand, .045))


def standing(kind=0):
    """A robed figure, with arms in one of a few positions."""
    poses = [((.05, 1.12, -.3), (.26, 1.2, -.08), (.02, 1.1, .3), (.2, .98, .2)), ((.1, 1.15, -.33), (.3, 1.42, -.3), (.0, 1.1, .3), (.1, .85, .27)),
             ((.1, 1.12, -.28), (.27, 1.25, .02), (.1, 1.1, .28), (.27, 1.15, .02)), ((.05, 1.3, -.42), (.1, 1.55, -.5), (.05, 1.12, .3), (.24, 1, .1))]
    a, b, c, d = poses[kind % 4]
    return person([robe(.24 - .02 * (kind % 3)), arm(-1, a, b), arm(1, c, d)])


def seated(kind=0, seat=.5):
    """A robed figure on a low seat, about 1.35 m high."""
    k = kind % 3
    hands = [((.2, .85, -.3), (.42, .72, -.12)), ((.15, .9, -.35), (.4, 1.05, -.3)), ((.1, .8, -.33), (.1, .55, -.4))][k]
    move = lambda y: y - .9 + seat + .05
    return melt(.06, ball((0, seat, 0), (.24, .2, .27)), ball((.02, move(1.25), 0), (.17, .3, .23)), ball((0, move(1.42), 0), (.12, .1, .24)),
                limb((0, move(1.42), 0, .1), (.03, move(1.53), 0, .07)), ball((.05, move(1.64), 0), (.12, .14, .1)),
                limb((.02, seat, .12, .14), (.48, seat + .03, .14, .11), (.5, .06, .14, .09)), limb((.02, seat, -.12, .14), (.46, seat + .05, -.12, .11), (.4, .06, -.12, .09)),
                limb((.25, seat - .1, 0, .16), (.42, .15, 0, .17)), block((-.05, seat / 2 - .05, 0), (.24, seat / 2 - .02, .27)),
                limb((0, move(1.38), -.21, .07), (hands[0][0], hands[0][1], hands[0][2], .06), (*hands[1], .05)),
                limb((0, move(1.38), .21, .07), (.15, seat + .4, .3, .06), (.38, seat + .2, .16, .05)))


def moved(lump, x=0, y=0, z=0, turn=0, size=1):
    """A lump in another place, turned about its upright axis by degrees."""
    a = np.radians(turn)
    c, d = np.cos(a), np.sin(a)

    def far(p):
        q = (p - (x, y, z)) / size
        return lump(np.stack([q[..., 0] * c + q[..., 2] * d, q[..., 1], -q[..., 0] * d + q[..., 2] * c], -1)) * size
    return far


def beast(kind):
    """The animal of a continent, lying or standing: bull, elephant, camel and bison. It looks along x."""
    legs = [limb((x, .55, z, .13), (x + .02, .05, z, .09)) for x in (-.55, .5) for z in (-.22, .22)]
    if kind == "bull":
        return melt(.1, ball((0, .85, 0), (.85, .38, .36)), ball((.55, .95, 0), (.42, .42, .34)), limb((.75, 1.1, 0, .25), (1.1, 1.2, 0, .17), (1.32, 1.02, 0, .11)),
                    limb((1.08, 1.3, -.1, .05), (1.12, 1.42, -.3, .03)), limb((1.08, 1.3, .1, .05), (1.12, 1.42, .3, .03)), *legs)
    if kind == "elephant":
        return melt(.12, ball((0, .75, 0), (.95, .62, .55)), ball((.85, 1.05, 0), (.42, .45, .38)), ball((.72, 1.05, .42), (.25, .4, .08)), ball((.72, 1.05, -.42), (.25, .4, .08)),
                    limb((1.15, .95, 0, .17), (1.38, .5, 0, .12), (1.3, .15, .1, .08)), limb((1.15, .8, -.18, .05), (1.4, .72, -.24, .03)), limb((1.15, .8, .18, .05), (1.4, .72, .24, .03)),
                    limb((.6, .3, -.42, .2), (1.1, .15, -.42, .16)), limb((.6, .3, .42, .2), (1.1, .15, .42, .16)))
    if kind == "camel":
        return melt(.1, ball((0, .7, 0), (.95, .42, .4)), ball((-.05, 1.1, 0), (.4, .35, .24)), limb((.75, .7, 0, .25), (1.15, .75, 0, .17), (1.25, 1.35, 0, .12)),
                    limb((1.22, 1.42, 0, .13), (1.55, 1.36, 0, .09)), limb((.6, .3, -.3, .16), (1, .14, -.3, .1)), limb((.6, .3, .3, .16), (1, .14, .3, .1)), limb((-.6, .3, -.3, .2), (-.1, .14, -.36, .12)),
                    limb((-.6, .3, .3, .2), (-.1, .14, .36, .12)))
    return melt(.12, ball((-.25, .8, 0), (.75, .38, .34)), ball((.4, 1.02, 0), (.55, .55, .42)), ball((.95, .85, 0), (.32, .36, .27)), ball((1, .55, 0), (.18, .3, .16)),
                limb((.95, 1.08, -.2, .06), (1, 1.25, -.36, .03)), limb((.95, 1.08, .2, .06), (1, 1.25, .36, .03)), *legs)


def continent(kind, wanted, step=.062):
    """A group of white marble: a figure on an animal, with four more around it. It fits in 3.4 by 3.4 m and is 2.9 m high."""
    seat = {"bull": 1.05, "elephant": 1.25, "camel": 1.25, "bison": 1.1}[kind]
    animal = moved(beast(kind), -.15, .12, 0, 0, 1.12)
    rider = moved(seated(1, .25), -.15, seat, .05, 90, 1.12)
    around = [moved(standing(1), .75, .12, 1.12, 70, 1.12), moved(seated(0), -.95, .12, 1.05, 110, 1.15), moved(standing(2), -1.2, .12, -.75, 200, 1.12),
              moved(seated(2), .55, .12, -1.15, -80, 1.15)]
    ground = block((0, .02, 0), (1.62, .14, 1.62), soft=.06)
    return statue(melt(.07, animal, rider, *around, ground), (-1.75, -.1, -1.75), (1.85, 3.1, 1.75), step, wanted, lambda v: 1 + 3 * (v[:, 1] > 1.2))


def craft(kind, wanted, step=.05):
    """One of the four groups on the podium: a tall figure and three lower ones. It looks along x, out from the corner."""
    lumps = [moved(standing(kind), -.45, .1, -.1, 0, 1.38), moved(seated(kind), .1, .1, .62, 35, 1.2), moved(seated(kind + 1), .35, .1, -.55, -25, 1.12),
             moved(seated(kind + 2, .3), .62, .1, .12, 5, .95), block((0, .02, 0), (1, .1, 1.05), soft=.04)]
    return statue(melt(.05, *lumps), (-1.1, -.1, -1.15), (1.35, 2.7, 1.2), step, wanted, lambda v: 1 + 2 * (v[:, 1] > 1))


def prince(wanted, step=.03):
    """Prince Albert on his chair, in a long cloak, with a book on his knee."""
    body = melt(.05, ball((0, .55, 0), (.26, .2, .28)), ball((.03, .92, 0), (.18, .3, .23)), ball((.02, 1.1, 0), (.13, .11, .27)), limb((.04, 1.12, 0, .1), (.08, 1.22, 0, .075)),
                ball((.11, 1.33, 0), (.12, .145, .105)), limb((.05, .55, .15, .13), (.52, .62, .17, .1), (.62, .08, .17, .075)), limb((.05, .55, -.15, .13), (.5, .6, -.15, .1), (.42, .08, -.18, .075)),
                ball((.72, .05, .17), (.14, .05, .06)), ball((.52, .05, -.18), (.14, .05, .06)),
                limb((.02, 1.08, -.25, .08), (.12, .82, -.36, .07), (.42, .74, -.2, .055)), limb((.02, 1.08, .25, .08), (.14, .8, .36, .07), (.42, .76, .16, .055)), block((.47, .76, .05), (.1, .03, .13)))
    cloak = melt(.08, limb((-.08, 1.08, -.18, .12), (-.12, .6, -.33, .15), (.05, .15, -.4, .16)), limb((-.08, 1.08, .18, .12), (-.12, .6, .33, .13), (0, .15, .38, .13)), limb((-.14, 1, 0, .16), (-.2, .5, 0, .2)))
    chair = block((-.14, .3, 0), (.26, .28, .34), soft=.03)
    return statue(melt(.05, body, cloak, chair), (-.55, -.05, -.65), (1, 1.6, .65), step, wanted, lambda v: 1 + 4 * (v[:, 1] > 1.1))


def carved(dice, sits=False):
    """A person of the frieze: the front half of a robe, shoulders and a head, plain enough to stand there 130 times."""
    sway, turn, bend = dice.uniform(-.05, .05), dice.uniform(-.04, .04), dice.uniform(-.03, .05)
    rows = [(0, .24, .17, 0), (.45, .19, .15, sway), (.95, .18, .16, sway), (1.2, .23, .18 + bend, 0), (1.4, .22, .13, 0), (1.47, .08, .08, turn),
            (1.55, .1, .13, turn), (1.66, .105, .135, turn), (1.76, .05, .06, turn)]
    if sits:                                                    # with the knees forward and the head lower
        rows = [(0, .25, .3, 0), (.42, .25, .36, sway), (.6, .2, .2, sway), (.9, .23, .17 + bend, 0), (1.06, .22, .13, 0), (1.13, .08, .08, turn),
                (1.21, .1, .13, turn), (1.32, .105, .135, turn), (1.42, .05, .06, turn)]
    a = np.linspace(-np.pi / 2, np.pi / 2, 4)
    # A knee, a fold or an arm pushes some of the points out.
    ring = np.array([[(d * np.cos(q) + (dice.uniform(0, .07) if 0 < k < 4 and 0 < i < 3 else 0), y, w * np.sin(q) + z) for i, q in enumerate(a)] for k, (y, w, d, z) in enumerate(rows)])
    p, q = ring[:-1], ring[1:]
    f = np.concatenate([np.stack([p[:, 1:], p[:, :-1], q[:, :-1]], 2).reshape(-1, 3, 3), np.stack([p[:, 1:], q[:, :-1], q[:, 1:]], 2).reshape(-1, 3, 3)])
    return f


def angel(wanted):
    wings = [limb((-.1, 1.35, .12 * q, .07), (-.22, 1.7, .3 * q, .06), (-.2, .95, .34 * q, .05)) for q in (-1, 1)]
    return statue(melt(.05, standing(1), *wings), (-.45, -.02, -.65), (.55, 1.9, .65), .045, wanted)


# The ground: the steps on all sides of the podium, and those to the south.
def treads(far):
    """The two flights inside the railings, as (half the width, height) from the outside."""
    outer, inner = (20.1, 23.5, 16.2, 25.45, 13), (14.6, 25.45, 10, 27.2, 12)
    rows = [(20.1, FOOT)]
    for r0, h0, r1, h1, n in (outer, inner):
        if far:
            rows += [(r0, h0), (r1, h1)]
            continue
        for i in range(n):
            r, q = r0 + (r1 - r0) * i / n, r0 + (r1 - r0) * (i + 1) / n
            h = h0 + (h1 - h0) * (i + 1) / n
            rows += [(r, h), (q, h)]
    return rows + ([(9.5, PLATFORM)] if far else [(9.6, 27.2), (9.6, PLATFORM)])


# The steps to the south: where each begins, and its height. They follow the map's ground, with a landing in the middle.
SOUTH = [(-30, 22.36), (-30.6, 22.2), (-31.35, 22.03), (-32.1, 21.87), (-32.75, 21.7), (-33.4, 21.54), (-34.05, 21.37), (-35.5, 21.2), (-35.85, 21.04),
         (-36.2, 20.88), (-36.9, 20.71), (-37.8, 20.55), (-39.3, 20.42)]
RAMP = [(-30, 22.38), (-34.05, 21.47), (-35.4, 21.42), (-37.8, 20.62), (-40.2, 20.42)]
END, WEST, EAST = -40.2, -30.32, 30.05


def ground(m, far):
    rings = []
    for r, h in treads(far):
        c = AXIS * np.clip((20.1 - r) / 6, 0, 1)
        rings.append([(c + a * r, b * r, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    m.loft(STEPS, rings, True)
    if far:
        for (a, h), (b, k) in zip(RAMP, RAMP[1:]):
            m.flat(STEPS, [(WEST, a, h), (EAST, a, h), (EAST, b, k), (WEST, b, k)], (0, 0, 1))
        last, first = RAMP[-1][1], RAMP[0][1]
    else:
        for (a, h), (b, k) in zip(SOUTH, [*SOUTH[1:], (END, None)]):
            m.flat(STEPS, [(WEST, a, h), (EAST, a, h), (EAST, b, h), (WEST, b, h)], (0, 0, 1))
            if k:
                m.flat(STEPS, [(WEST, b, h), (EAST, b, h), (EAST, b, k), (WEST, b, k)], (0, -1, 0))
                m.flat(STONE, [(WEST, b, h + .01), (EAST, b, h + .01), (EAST, b + .07, h + .01), (WEST, b + .07, h + .01)], (0, 0, 1))
        last, first = SOUTH[-1][1], SOUTH[0][1]
    m.flat(STEPS, [(WEST, END, FOOT), (EAST, END, FOOT), (EAST, END, last), (WEST, END, last)], (0, -1, 0))
    m.flat(STEPS, [(WEST, -30, FOOT), (EAST, -30, FOOT), (EAST, -30, first), (WEST, -30, first)], (0, 1, 0))
    # The two blocks at the ends of these steps, of OSM.
    for a, b in ((-32.2, WEST), (EAST, 32)):
        for y0, y1, h in ((-30.22, -33.4, 23.0), (-33.4, -39.6, 21.85)):
            c, d = (a + b) / 2, (y0 + y1) / 2
            half, deep = (b - a) / 2, (y0 - y1) / 2
            m.stack(STEPS, c, d, [(half, deep, FOOT), (half, deep, h)] if far else [(half, deep, FOOT), (half, deep, h - .3), (half - .06, deep - .06, h - .25), (half - .06, deep - .06, h)])


def outline(out=0):
    """The outline of the podium, moved out, anticlockwise."""
    corners = np.array([BAY[::-1], TIP, SIDE, BAY])[::-1]                 # from the east round to the north
    p = np.concatenate([corners @ np.array([[c, d], [-d, c]]) for c, d in ((1, 0), (0, 1), (-1, 0), (0, -1))])
    ahead = np.roll(p, -1, 0) - p
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    b = np.roll(n, 1, 0)
    return p + out * (n + b) / (1 + (n * b).sum(1))[:, None] + (AXIS, 0)


def podium(m, far, folk):
    def run(name, rows, high=False):
        m.loft(name, [[(*p, h) for p in outline(d)] for d, h in rows])
        if high:
            ring = s.Polygon(outline(rows[-1][0]))
            for t in s.get_parts(s.constrained_delaunay_triangles(ring)):
                m.flat(name, [(*p, rows[-1][1]) for p in list(t.exterior.coords)[:3]], (0, 0, 1))
    if far:
        run(PINK, [(.45, PLATFORM - .1), (.2, 28.25)])
        run(MARBLE, [(.12, 28.25), (.12, 30)])
        run(PINK, [(.3, 30), (.3, PODIUM)], True)
        return
    run(PINK, [(.55, PLATFORM - .1), (.55, 27.72), (.32, 27.8), (.32, 28.15), (.2, 28.27), (0, 28.27)])
    run(MARBLE, [(0, 28.27), (0, 30.02)])
    run(PINK, [(0, 30.02), (.2, 30.08), (.34, 30.28), (.34, PODIUM)], True)
    # The frieze: poets, painters, architects and sculptors, shoulder to shoulder.
    p, dice = outline(0), np.random.default_rng(1872)
    for a, b in zip(p, np.roll(p, -1, 0)):
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        way = np.degrees(np.arctan2(-along[0], along[1]))
        n = max(2, round(length / .5))
        for i in range(n):
            q = a + along * length * (i + .5 + dice.uniform(-.2, .2)) / n
            m.stand(MARBLE, folk[dice.integers(len(folk))], *q, 28.27, way + dice.uniform(-28, 28), dice.uniform(.86, 1.0), bool(dice.integers(2)))


def pointed(half, h0, spring, rise, steps=7):
    """The outline of an opening with a pointed arch."""
    r = (rise ** 2 + half ** 2) / (2 * half)
    t = np.linspace(0, np.arcsin(rise / r), steps + 1)
    right = [(half - r + r * np.cos(a), spring + r * np.sin(a)) for a in t]
    return s.Polygon([(-half, h0), (half, h0), *right, *[(-x, h) for x, h in right[:-1]][::-1]])


SPRING, EAVE, WALL = 38.6, 44.6, 3.95
CLUSTER = 3.1                                   # the middle of a cluster of columns
OPEN = 2.75                                     # half the width of an arch
RIDGE = 50.2


def columns(m, far, people):
    for x, y, way in spots(CLUSTER):
        o = np.array([np.cos(np.radians(way)), np.sin(np.radians(way))])
        if far:
            m.stack(DARK, x, y, [(1.1, PODIUM), (.95, 32)], False)
            m.stack(PINK, x, y, [(.75, 32), (.75, 37.7)], False)
            m.stack(STONE, x, y, [(.75, 37.7), (1, SPRING)], False)
            m.stack(DARK, *(np.array([x, y]) + o * 1.4), [(.3, 34.2), (.12, 37)], True)
            continue
        m.stack(PINK, x, y, [(1.2, PODIUM), (1.2, 31), (1.08, 31.1), (1.08, 31.3)])
        m.stack(DARK, x, y, [(1, 31.3), (1, 31.75), (.9, 31.95), (.9, 32)])
        for a, b in ((.48, .48), (-.48, .48), (-.48, -.48), (.48, -.48)):
            m.lathe(PINK, x + a, y + b, [(.31, 32), (.29, 37.75)], 8, False)
        for a, b in ((.62, 0), (0, .62), (-.62, 0), (0, -.62)):
            m.lathe(DARK, x + a, y + b, [(.17, 32), (.17, 37.75)], 6, False)
        m.lathe(GOLD, x, y, [(.75, 34.15), (.95, 34.2), (.95, 34.38), (.75, 34.43)], 8, False)
        m.lathe(STONE, x, y, [(.78, 37.7), (.86, 37.8), (.84, 38), (1.1, 38.35)], 8, False)
        m.lathe(GOLD, x, y, [(1.1, 38.35), (1.14, 38.4)], 8, False)
        m.stack(STONE, x, y, [(.98, 38.38), (1.02, SPRING)])
        # A figure of bronze for a science, on a bracket at the outer corner, and another above it in front of a niche.
        p = np.array([x, y]) + o * 1.42
        m.lathe(PINK, *p, [(.2, 31.3), (.19, 33.75)], 6, False)
        m.lathe(DARK, *p, [(.19, 33.75), (.45, 34.2), (.45, 34.36)], 8)
        m.stand(DARK, people[int(way) // 90 % 2], *p, 34.36, way, 1.42)
        p = np.array([x, y]) + o * 1.25
        m.lathe(STONE, *p, [(.1, 37.9), (.42, 38.6), (.42, 38.8)], 6)
        m.stand(DARK, people[(int(way) // 90 + 1) % 2], *p, 38.8, way, 1.5)
        m.lathe(STONE, *p, [(.44, 41.7), (.44, 42.2), (.12, 43.7), (.02, 43.8)], 6)
        end = np.array([x, y]) + o * 1.15
        a, b = (np.array([q[0], h, -q[1]]) for q, h in ((end, 44.1), (end + o * 1.75, 44.25)))      # a gargoyle
        m.beam(DARK, a, b, .28, .32, (0, 1, 0))


def canopy(m, far):
    arch = pointed(OPEN, SPRING, SPRING, 3.75, 3 if far else 8)
    for o, way in SIDES:
        o = np.array(o, float)
        f = Face(m, np.array([AXIS, 0]) + o * WALL, o)
        wall = s.box(-WALL, SPRING, WALL, EAVE).difference(arch)
        slope = (RIDGE - EAVE) / 4.3
        gable = s.Polygon([(-4.3, EAVE), (4.3, EAVE), (0, RIDGE)])
        if far:
            f.plate(STONE, wall, 0)
            f.soffit(STONE, arch, -1.2, 0)
            f.plate(GOLD, gable.buffer(-.75, join_style="mitre"), .32)
            f.plate(STONE, gable.difference(gable.buffer(-.75, join_style="mitre")), .32)
            back = Face(m, np.array([AXIS, 0]) + o * (WALL - 1.2), -o)
            back.plate(DARK, s.box(-2.8, SPRING, 2.8, 43).difference(arch), 0)
        else:
            f.plate(STONE, wall, 0)
            f.soffit(STONE, arch, -1.2, 0)
            # Rings round the arch: gilded outside, carved stone inside.
            one, two = pointed(3.35, SPRING, SPRING, 4.4), pointed(3.05, SPRING, SPRING, 4.08)
            f.relief(GOLD, one.difference(two), 0, .1)
            f.relief(STONE, two.difference(arch), 0, .05, "none")
            # Mosaics beside the arch, in a frame.
            field = s.box(-3.55, SPRING + .35, 3.55, 43.15).difference(pointed(3.42, SPRING, SPRING, 4.5))
            f.plate(GOLD, field, .02)
            f.plate(STONE, field.buffer(-.09, join_style="mitre"), .03)
            f.plate(RED, field.buffer(-.24, join_style="mitre"), .04)
            f.box(GOLD, -3.5, 3.5, 43.3, 43.62, 0, .04, (4,))
            for q in (-3.75, 3.75):
                f.box(GOLD, q - .1, q + .1, SPRING, 43.7, 0, .06, (0, 4))
            f.sweep(STONE, [(0, 43.8), (.12, 43.85), (.16, 44.1), (.42, 44.35)], -4.1, 4.1)
            f.sweep(DARK, [(.42, 44.35), (.48, 44.4), (.48, EAVE), (0, EAVE)], -4.4, 4.4)
            # The cusps inside the arch are cut out of a thin wall.
            lobes = [(2.35, 38.6), (2.3, 39.15), (2, 39.65), (1.6, 39.95), (1.12, 40.05), (1.32, 40.4), (1.18, 40.9), (.65, 41.3)]
            open_ = s.Polygon([*lobes, (0, 41.6), *[(-x, h) for x, h in lobes[::-1]]])
            cusps = arch.difference(open_)
            f.relief(STONE, cusps, -.75, -.6)
            back = Face(m, np.array([AXIS, 0]) + o * (WALL - .75), -o)
            back.plate(STONE, cusps, 0)
            back = Face(m, np.array([AXIS, 0]) + o * (WALL - 1.2), -o)
            back.plate(DARK, s.box(-2.8, SPRING, 2.8, 43).difference(arch), 0)
            # The gable: a dark edge, carved teeth, and a gold mosaic with a seated figure.
            a, b = (gable.buffer(-q, join_style="mitre") for q in (.5, 1))
            f.plate(DARK, gable.difference(a), .34)
            f.relief(STONE, a.difference(b), .12, .24, "holes")
            f.plate(GOLD, b, .12)
            f.plate(RED, s.Polygon([(-.95, 45.65), (.95, 45.65), (.7, 46.5), (.32, 46.75), (.38, 47.2), (.16, 47.35), (.15, 47.65), (-.15, 47.65), (-.16, 47.35), (-.38, 47.2), (-.32, 46.75), (-.7, 46.5)]), .14)
            n = 11
            for x in (-1, 1):                                   # the gilded crest on the slopes
                for i in range(n):
                    q0, q1 = 4.4 * (1 - i / n), 4.4 * (1 - (i + 1) / n)
                    h = lambda q: RIDGE - q * slope
                    p, r = (f.at(x * q, h(q), .4) for q in (q0, q1))
                    e, g = (f.at(x * q, h(q), .1) for q in (q0, q1))
                    mid = f.at(x * ((q0 + q1) / 2 + .2), h((q0 + q1) / 2) + .52, .25)
                    for t in ((p, r, mid), (r, g, mid), (g, e, mid), (e, p, mid)):
                        t = np.array(t)
                        inside = f.at(x * (q0 + q1) / 2, h((q0 + q1) / 2) - .3, .25)
                        good = np.dot(np.cross(t[1] - t[0], t[2] - t[0]), t.mean(0) - inside) > 0
                        m.add(GOLD, [t if good else t[::-1]])
            tip = np.array([AXIS, 0]) + o * (WALL + .25)
            m.lathe(GOLD, *tip, [(.16, 50.1), (.12, 50.7), (.34, 51), (.4, 51.3), (.2, 51.6), (.08, 52.2)], 6)
        # The roof behind the gable runs to the middle, where the four meet.
        right = np.array([-o[1], o[0]])
        c = np.array([AXIS, 0])
        for x in (-1, 1):
            m.flat(DARK, [(*(c + o * (WALL + .33) + right * x * 4.3), EAVE), (*(c + o * (WALL + .33)), RIDGE), (*c, RIDGE), (*(c + (o + right * x) * 4.3), EAVE)], (*(right * x), 1))
    m.flat(DARK, [(AXIS + a, b, 42.7 if not far else 42.9) for a, b in ((-2.8, -2.8), (2.8, -2.8), (2.8, 2.8), (-2.8, 2.8))], (0, 0, -1))


def pinnacles(m, far):
    for x, y, way in spots(3.4):
        if far:
            m.stack(STONE, x, y, [(.42, 45), (.42, 49.2), (.3, 50.6), (.04, 55)], False)
            continue
        m.stack(STONE, x, y, [(.46, 44.6), (.46, 46.6), (.36, 46.65), (.36, 48.7), (.52, 48.8), (.52, 49.1)])
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            m.lathe(PINK, x + .38 * a, y + .38 * b, [(.09, 46.6), (.09, 48.75)], 5, False)
            m.lathe(STONE, x + .42 * a, y + .42 * b, [(.12, 49.1), (.1, 49.7), (.01, 50.6)], 4, False, 0)
        for o, _ in SIDES:                                      # small gables at the foot of the spire
            o = np.array(o, float)
            f = Face(m, np.array([x, y]) + o * .5, o)
            f.plate(STONE, s.Polygon([(-.42, 49.1), (.42, 49.1), (0, 50.75)]), 0)
            f.plate(DARK, s.Polygon([(-.16, 49.2), (.16, 49.2), (.16, 49.6), (0, 49.9), (-.16, 49.6)]), .02)
            for q in (-1, 1):
                p = [f.at(q * .42, 49.1, 0), f.at(0, 50.75, 0), f.at(0, 50.75, -.5), f.at(q * .42, 49.1, -.5)]
                t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
                n = np.cross(t[0, 1] - t[0, 0], t[0, 2] - t[0, 0])
                m.add(STONE, t if n[1] > 0 else t[:, ::-1])
        m.lathe(STONE, x, y, [(.4, 49.6), (.08, 54.2), (.07, 54.4), (.2, 54.55), (.22, 54.75), (.05, 55.05), (.02, 55.3)], 8, False)


def spire(m, far, people, angels):
    x, y = AXIS, 0
    if far:
        m.stack(DARK, x, y, [(1.5, 47.5), (1.4, 55.1)], False)
        m.stack(GOLD, x, y, [(1.65, 55.1), (1.65, 55.6), (1.3, 55.7), (1.2, 58.6)])
        m.stack(DARK, x, y, [(1.2, 58.6), (.75, 61.5), (.75, 63)])
        m.stack(GOLD, x, y, [(.75, 63), (.45, 65.7), (.5, 66), (.2, 68.6), (.45, 69.2), (.1, 69.8)])
        m.stack(GOLD, x, y, [(.12, 69.8), (.12, 73.1)])
        m.stack(GOLD, x, y, [(.95, .12, 72.05), (.95, .12, 72.3)])
        return
    m.stack(DARK, x, y, [(1.5, 47.5), (1.5, 52.6), (1.36, 52.7), (1.36, 54.9)], False)
    for o, _ in SIDES:                                          # enamelled panels in gold frames
        f = Face(m, np.array([x, y]) + np.array(o) * 1.36, o)
        f.relief(GOLD, s.box(-.62, 52.9, .62, 54.6).difference(s.box(-.5, 53.02, .5, 54.48)), 0, .06, "none")
        f.plate(RED, s.box(-.36, 53.2, .36, 54.3), .03)
        f.plate(GOLD, s.box(-1.1, 50.75, 1.1, 52.35).difference(s.box(-.95, 50.9, .95, 52.2)), .16)
        f.plate(GOLD, s.Polygon([(-.6, 51.55), (0, 51), (.6, 51.55), (0, 52.1)]), .16)
        Face(m, np.array([x, y]) + np.array(o) * .74, o).plate(GOLD, s.box(-.55, 61.3, .55, 62.5).difference(s.box(-.4, 61.45, .4, 62.35)), .06)
    for u, v, way in spots(1.42):
        m.lathe(GOLD, u, v, [(.14, 50), (.12, 54.95)], 6, False)
        m.stack(DARK, *(np.array([x, y]) + (np.array([u, v]) - (x, y)) * 1.35), [(.3, 47.5), (.3, 52.3), (.36, 52.4), (.36, 52.55)])
        m.stand(GILT, people[2], *(np.array([x, y]) + (np.array([u, v]) - (x, y)) * 1.35), 52.55, way, .95)
    m.stack(GOLD, x, y, [(1.36, 54.9), (1.5, 55), (1.72, 55.35), (1.72, 55.6)])
    # The open storey with gilded figures of the virtues.
    m.stack(DARK, x, y, [(.5, 55.6), (.5, 61)], False)
    for u, v, way in spots(.98):
        m.stack(DARK, u, v, [(.17, 55.6), (.17, 58.9)], False)
        m.stack(GOLD, u, v, [(.23, 58.6), (.27, 58.9)])
        m.lathe(DARK, u + np.cos(np.radians(way)) * .28, v + np.sin(np.radians(way)) * .28, [(.13, 58.9), (.13, 60.8), (.01, 62.6)], 5, False)
        c = np.array([x, y]) + (np.array([u, v]) - (x, y)) * 1.42
        m.stand(GILT, people[int(way) // 90 % 2], *c, 55.6, way, 1.52)
    for o, way in SIDES:
        o = np.array(o, float)
        m.stand(GILT, people[2], *(np.array([x, y]) + o * .92), 55.6, way, 1.62)
        f = Face(m, np.array([x, y]) + o * 1.18, o)
        gable = s.Polygon([(-1.18, 58.9), (1.18, 58.9), (0, 61.3)])
        hole = pointed(.5, 58.9, 58.95, .75, 4)
        f.plate(DARK, gable.buffer(-.13, join_style="mitre").difference(hole), 0)
        f.plate(GOLD, gable.difference(gable.buffer(-.13, join_style="mitre")).difference(hole), .02)
        for q in (-1, 1):
            p = [(*(np.array([x, y]) + o * 1.18 + np.array([-o[1], o[0]]) * q * 1.18), 58.9), (*(np.array([x, y]) + o * 1.18), 61.3), (x, y, 61.3),
                 (*(np.array([x, y]) + (o + np.array([-o[1], o[0]]) * q) * 1.18), 58.9)]
            m.flat(DARK, p, (*(np.array([-o[1], o[0]]) * q), 1))
    m.stack(DARK, x, y, [(.78, 60.2), (.7, 62.6)], False)
    m.stack(GOLD, x, y, [(.7, 62.6), (.95, 62.85), (.95, 63.05)])
    # Two rings of angels, the orb and the cross.
    m.stack(DARK, x, y, [(.4, 63.05), (.36, 65.4)], False)
    m.stack(DARK, x, y, [(.5, 65.4), (.66, 65.65), (.66, 65.85), (.26, 65.9), (.2, 68.3)])
    for h, r, size, start in ((63.05, .72, 1.28, 45), (65.85, .46, 1.24, 0)):
        for k in range(4):
            a = start + 90 * k
            m.stand(GILT, angels, x + r * np.cos(np.radians(a)), y + r * np.sin(np.radians(a)), h, a, size)
    m.lathe(GOLD, x, y, [(.2, 68.2), (.3, 68.6), (.2, 68.75), (.46, 69), (.5, 69.3), (.3, 69.65), (.12, 69.8)], 8)
    m.stack(GOLD, x, y, [(.13, 69.8), (.11, 73.1)])
    m.stack(GOLD, x, y, [(.85, .1, 72.05), (.85, .1, 72.28)])
    for a, h in ((-.85, 72.165), (.85, 72.165), (0, 72.95)):
        m.stack(GOLD, x + a, y, [(.2, .13, h - .2), (.2, .13, h + .2)])


def throne(m, far, albert):
    x, y = AXIS, 0
    if far:
        m.stack(PINK, x, y, [(1.6, PODIUM), (1.35, 32.3), (1.35, 34)])
    else:
        m.stack(PINK, x, y, [(1.62, PODIUM), (1.62, 31.1), (1.5, 31.2), (1.5, 31.6), (1.36, 31.9), (1.36, 32.35)])
        m.stack(STONE, x, y, [(1.3, 32.35), (1.3, 33.45)])
        m.stack(PINK, x, y, [(1.34, 33.45), (1.42, 33.6), (1.42, 34)])
        for o, _ in SIDES:
            f = Face(m, np.array([x, y]) + np.array(o) * 1.3, o)
            f.plate(GOLD, s.box(-.5, 32.5, .5, 33.3), .02)
            for q in (-.88, .88):
                f.plate(RED, s.Polygon([(q - .3, 32.9), (q, 32.6), (q + .3, 32.9), (q, 33.2)]), .02)
    m.stack(GOLD, x, y - .05, [(1.2, 34), (1.2, 34.18), (1.05, 34.2), (1.05, 34.36)])
    m.stand(GOLD if far else GILT, albert, x, y + .35, 34.36, 270, 2.4)


CONTINENTS = [("camel", 18.3, 18.36, 45), ("bison", -18.32, 18.33, 135), ("bull", -18.28, -18.2, 200), ("elephant", 18.35, -18.18, 340)]


def corners(m, far, groups):
    """The four pedestals of OSM at the corners of the railings, with the groups for Africa, America, Europe and Asia."""
    for (kind, x, y, way), group in zip(CONTINENTS, groups):
        if far:
            m.stack(STEPS, x, y, [(2, FOOT), (1.85, 25.4)])
        else:
            m.stack(STEPS, x, y, [(2.02, FOOT), (2.02, 23.35), (1.88, 23.45), (1.88, 23.75), (1.76, 23.8), (1.76, 24.75), (1.95, 24.95), (1.95, 25.15), (1.75, 25.2), (1.75, 25.3)])
            for o, _ in SIDES:
                Face(m, np.array([x, y]) + np.array(o) * 1.76, o).plate(PINK, s.box(-1.35, 23.92, 1.35, 24.65), .03)
        m.stand(MARBLE, group, x, y, 25.35, way)


def railings(m, far):
    """The gilded railings between the pedestals. All gates are shut in the photos."""
    # The map's ground is highest in the west, so the foot of the railings is not the same on all sides.
    for (a, b, line, axis, sign, low) in ((-16.3, 16.36, 20.35, 0, 1, 23.25), (-16.3, 16.36, -20.18, 0, -1, 23.25), (-16.2, 16.15, 20.32, 1, 1, 23.15), (-16.2, 16.15, -20.3, 1, -1, 23.45)):
        high = low + 1.65
        at = (lambda q, d: (q, line + sign * d)) if axis == 0 else (lambda q, d: (line + sign * d, q))
        length, mid = b - a, (a + b) / 2
        out = np.array([0, sign] if axis == 0 else [sign, 0], float)
        half = lambda w, d: (w, d) if axis == 0 else (d, w)
        if far:
            m.stack(STEPS, *at(mid, 0), [(*half(length / 2, .25), FOOT), (*half(length / 2, .25), low)])
            m.stack(RAIL, *at(mid, 0), [(*half(length / 2, .06), low), (*half(length / 2, .06), high)])
            continue
        m.stack(STEPS, *at(mid, 0), [(*half(length / 2, .3), FOOT), (*half(length / 2, .3), low - .12), (*half(length / 2, .22), low - .1), (*half(length / 2, .22), low)])
        for h, t, name in ((low + .06, .08, GOLD), (low + .98, .08, GOLD), (high - .3, .1, GOLD)):
            m.stack(name, *at(mid, 0), [(*half(length / 2, .05), h), (*half(length / 2, .05), h + t)])
        front, back = Face(m, at(mid, .02), out), Face(m, at(mid, -.02), -out)
        bays, cells = 10, 6
        step = length / bays
        for i in range(bays + 1):                               # a maroon post with a gilded knob
            p = at(a + step * i, 0) if 0 < i < bays else at(a + .14 if i == 0 else b - .14, 0)
            m.lathe(RED, *p, [(.15, low), (.09, low + .2), (.09, high)], 6, False)
            m.lathe(GOLD, *p, [(.09, high - .02), (.17, high + .08), (.16, high + .2), (.03, high + .42)], 6, False)
        for i in range(bays):
            gate = i in (1, 4, 5, 8)
            for f in (front, back):
                x0 = -length / 2 + step * i
                if f is back:
                    x0 = length / 2 - step * (i + 1)
                w = step / cells
                for k in range(cells):
                    c = x0 + w * (k + .5)
                    if k:                                       # a bar that ends in a spike
                        q = x0 + w * k
                        f.plate(GOLD, s.Polygon([(q - .045, low), (q + .045, low), (q + .045, high - .02), (q, high + .26), (q - .045, high - .02)]), .02)
                    # A scroll in each opening, as a lozenge with a hole, above it a smaller leaf.
                    big = s.Polygon([(c - .22, low + .56), (c, low + .17), (c + .22, low + .56), (c, low + .95)])
                    f.plate(RED if k % 3 == 1 else GOLD, big.difference(big.buffer(-.075, join_style="mitre")), 0)
                    f.plate(GOLD, s.Polygon([(c - .12, high - .2), (c + .12, high - .2), (c, high + .12)]), .01)
                if gate:
                    for x, y in ((0, 1), (1, 0)):
                        p, q = (x0, low + .1 + .85 * x), (x0 + step, low + .1 + .85 * y)
                        f.plate(RED, s.LineString([p, q]).buffer(.05, cap_style="flat"), .035)


def make(far=False):
    m = Memorial(SIMPLE if far else COLOURS)
    ground(m, far)
    low, high = (-.4, -.02, -.65), (.55, 1.85, .65)
    dice = np.random.default_rng(3)
    folk = [] if far else [carved(dice, k % 4 == 3) for k in range(16)]
    podium(m, far, folk)
    people = [] if far else [statue(standing(k), low, high, .04, n) for k, n in ((0, 210), (1, 210), (2, 110))]
    columns(m, far, people)
    canopy(m, far)
    pinnacles(m, far)
    spire(m, far, people, None if far else angel(110))
    throne(m, far, prince(*(110, .11) if far else (2000,)))
    for k, (x, y, way) in enumerate(spots(5.75)):
        m.stand(MARBLE, craft(k, *(44, .22) if far else (950,)), x, y, PODIUM, way)
        if not far:
            m.stack(MARBLE, x, y, [(1.08, PODIUM), (1.08, PODIUM + .1)], True, np.radians(45))
    corners(m, far, [continent(kind, *(80, .27) if far else (1900,)) for kind, *_ in CONTINENTS])
    railings(m, far)
    m.save(FOLDER / f"albert-memorial{'-far' if far else ''}.glb")


if __name__ == "__main__":
    make()
    make(True)
