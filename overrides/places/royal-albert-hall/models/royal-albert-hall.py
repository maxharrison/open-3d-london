"""The Royal Albert Hall, by Francis Fowke and Henry Scott, 1871: an oval drum of red brick and pale terracotta with a frieze
of figures, a glazed dome and four porches. A second model has the memorial of the Great Exhibition and the steps south of it.

x runs along the short axis to the east, y along the long axis to the north, in metres from the middle of the oval, and heights
are metres above sea level. The oval, the porches and the canopy are those of OSM. The roofs, the dome and the memorial are
measured in the survey. Windows, bands and the frieze are measured in photos, with a camera that was fitted to the north
porch and to the oval. They agree to about .5 m. The bays of the four quarters are alike in the photos, so one is measured."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

FOLDER = Path(__file__).parent
ORIGIN = 526602, 179583                         # the point of the entry
MIDDLE, TURN = (526602.3, 179583.2), np.radians(8.3)        # the middle of the oval, and how far its long axis leans to the west
BRICK, STONE, TRIM, MOSAIC, METAL, WHITE, DARK, GLASS = "brick", "stone", "trim", "mosaic", "metal", "white", "dark", "glass"
COLOURS = {BRICK: (0x7c4d44, 0, .9), STONE: (0xa8967a, 0, .9), TRIM: (0x8f7c60, 0, .9), MOSAIC: (0x55474c, 0, .9),
           METAL: (0x7c8284, 0, .75), WHITE: (0xa2a6a3, 0, .8), DARK: (0x2a2c2e, 0, .7), GLASS: (0x2d383f, 0, .2)}
# From afar the storey with the arches melts into one colour.
MIX = "mix"
PAVING = "paving"
SIMPLE = {k: v for k, v in COLOURS.items() if k not in (TRIM, DARK)} | {MIX: (0x867a6b, 0, .9), DARK: COLOURS[DARK]}

HALF_X, HALF_Y = 36.78, 42.08                   # the oval of the drum in OSM
FOOT = 14                                       # the foot of all walls. The map's ground falls to 16.7 m in the south-west
STREET = 18.25                                  # the pavement in the survey
WALL = -.35                                     # the face of the brick, from the oval of OSM
# Heights on the drum.
STRING, SILL, FLOOR, ARCADE, HEAD, DECK, RAIL = 21.5, 22.6, 27.35, 28.9, 33.3, 34.7, 35.65
FRIEZE, OVER, TOP, ROOF = 38.8, 40.8, 42.7, 41.8
BAY, FIRST, BAYS = 4.15, 8.36, 11               # the bays of a quarter, and where the first begins on the oval
DOORS = 0, 4, 5                                 # bays with steps up to a door
UPPER = -7                                      # the upper drum, from the oval of OSM
RIBS = 30


class Hall(Model):
    """Counts along the axes of the oval and turns everything to the north when it saves."""
    def save(self, path, point=ORIGIN):
        c, d = np.cos(TURN), np.sin(TURN)
        shift = np.array([MIDDLE[0] - point[0], 0, point[1] - MIDDLE[1]])
        turn = np.array([[c, 0, -d], [0, 1, 0], [d, 0, c]])
        self.tris = {k: [t @ turn + shift for t in v] for k, v in self.tris.items()}
        # Parts that collapse to a line go.
        for k, v in self.tris.items():
            self.tris[k] = [t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-5] for t in v]
        super().save(path)

    def face(self, name, points, look):
        """A flat polygon of (x, y, height) that looks the given way."""
        p = np.array([(x, h, -y) for x, y, h in points], float)
        t = np.array([[p[0], p[i], p[i + 1]] for i in range(1, len(p) - 1)])
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0)
        self.add(name, t if np.dot(n, (look[0], look[2], -look[1])) > 0 else t[:, ::-1])

    def rings(self, name, low, high):
        """Quads between two rows of (x, y, height), which run anticlockwise seen from above, facing out."""
        a, b = (np.stack([r[:, 0], r[:, 2], -r[:, 1]], 1) for r in (np.asarray(low, float), np.asarray(high, float)))
        self.add(name, np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)]))


ANGLE = np.linspace(0, 2 * np.pi, 20001)
LENGTH = np.r_[0, np.cumsum(np.hypot(*np.diff([-HALF_X * np.sin(ANGLE), HALF_Y * np.cos(ANGLE)], axis=1)))]
ROUND = LENGTH[-1]


class Part(Front):
    def slab(self, name, s0, s1, h0, h1, d0, d1, skip=(0, 4)):
        """A box on the wall. Its underside and its back are left out."""
        self.box(name, s0, s1, h0, h1, d0, d1, skip)

    def flat(self, name, x0, x1, h0, h1, d):
        self.relief(name, s.box(x0, h0, x1, h1), d, d, "none")


class Curve(Part):
    """The wall of the drum. s runs anticlockwise from the north along the oval of OSM, h is a height, d is out from the wall."""
    def __init__(self, model, out=WALL):
        self.m, self.out_, self.unit, self.flip = model, out, 1, False

    def map(self, sh, d):
        sh = np.asarray(sh, float)
        t = np.interp(sh[..., 0] % ROUND, LENGTH, ANGLE)
        n = np.stack([-np.sin(t) / HALF_X, np.cos(t) / HALF_Y], -1)
        n /= np.linalg.norm(n, axis=-1)[..., None]
        p = np.stack([-HALF_X * np.sin(t), HALF_Y * np.cos(t)], -1) + n * (self.out_ + np.asarray(d, float))[..., None]
        return np.stack([p[..., 0], sh[..., 1], -p[..., 1]], -1)

    def at(self, a, h, d):
        return self.map([a, h], np.array(d))

    def wall(self, name, shape, d=0, pieces=2, sides="none", back=0):
        """A piece of wall, cut into strips so that it follows the curve."""
        a, z0, b, z1 = shape.bounds
        cuts = np.linspace(a, b, pieces + 1)
        for x, y in zip(cuts, cuts[1:]):
            self.relief(name, shape.intersection(s.box(x, z0, y, z1)), back, d, "none")
        if sides != "none":
            self.relief(name, shape, back, d, sides, False)

    def run(self, name, profile, s0, s1, step=4.15):
        """A moulding of (d, height) from the bottom up, along the curve."""
        n = max(1, round((s1 - s0) / step))
        a = np.linspace(s0, s1, n + 1)
        rows = [self.map(np.stack([a, np.full(n + 1, h)], 1), np.full(n + 1, d)) for d, h in profile]
        for low, high in zip(rows, rows[1:]):
            self.m.add(name, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))


class Face(Part):
    """A flat wall that looks along `out`. s counts from the point to the right, as seen from outside."""
    def __init__(self, model, point, out):
        p, o = np.asarray(point, float), np.asarray(out, float)
        super().__init__(model, p, p + (-o[1], o[0]), p - o)


def arch(c, half, h0, spring, steps=12):
    """The outline of an opening with a round head."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, h0), (c + half, h0), *zip(c + half * np.cos(t), spring + half * np.sin(t))])


def oval(c, h, a, b, n=12):
    t = np.arange(n) * 2 * np.pi / n
    return s.Polygon(list(zip(c + a * np.cos(t), h + b * np.sin(t))))


def quarters():
    """Where each quarter begins, and which way it counts. All begin at the north or the south porch."""
    half = ROUND / 2
    return {"NW": (0, 1), "SW": (half, -1), "SE": (half, 1), "NE": (ROUND, -1)}


def bays():
    """All bays of the drum: the quarter, the number, and the arc from its beginning to its end."""
    for name, (start, way) in quarters().items():
        for k in range(BAYS):
            a, b = start + way * (FIRST + k * BAY), start + way * (FIRST + (k + 1) * BAY)
            yield name, k, min(a, b), max(a, b)


# The map's ground before each door. In the south-west it lies 1.5 m too low, so that these keep the height of the survey.
GROUND = {"NW": (18.63, 18.37, 18.35), "SW": (18.56, 18.25, 18.25), "SE": (18.68, 18.61, 18.58), "NE": (18.7, 18.61, 18.61)}
RAMPS = "NW", "SE"                             # where a ramp leads up to a third door
RISE, DEEP, WIDE = .5, 1.15, 1.7                # the steps at a door: how high, how deep and how wide


def base(c, name, k, a, b, far):
    """The terracotta storey at the bottom, with steps, small windows and the canopy."""
    m, mid = c.m, (a + b) / 2
    wall = s.box(a, FOOT, b, STRING)
    if k in DOORS:
        g, half = GROUND[name][DOORS.index(k)], WIDE / 2
        hole = s.box(mid - half, g, mid + half, 21.05)
        c.wall(STONE, wall.difference(hole), .15, 1 if far else 2)
        edge = [(mid - half, g), (mid + half, g), (mid + half, 21.05), (mid - half, 21.05)]
        # The sides and the top of the recess, and the door at its back.
        for i, j in ((1, 2), (2, 3), (3, 0)):
            p, q = edge[i], edge[j]
            v = [c.at(*p, .15), c.at(*q, .15), c.at(*q, -DEEP), c.at(*p, -DEEP)]
            m.add(STONE, [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        c.relief(DARK, s.box(mid - half, g + RISE - .02, mid + half, 21.05), -DEEP, -DEEP, "none")
        if far:
            v = [c.at(mid - half, g, .15), c.at(mid + half, g, .15), c.at(mid + half, g + RISE, -DEEP), c.at(mid - half, g + RISE, -DEEP)]
            m.add(STONE, [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        else:
            for i in range(3):
                c.slab(TRIM, mid - half, mid + half, g - .3, g + RISE * (i + 1) / 3, -DEEP, .13 - .32 * i, (0, 3, 4, 5))
            for q in (half - .05,):
                strip(m, DARK, c.at(mid + q, g + .95, .3), c.at(mid + q, g + 1.4, -.9), .07, .07)
    else:
        window = s.box(mid - .5, 19.95, mid + .5, 20.75)
        if k == 6 and name in RAMPS:                            # the door at the top of the ramp
            window = s.box(mid - .75, GROUND[name][2] + RISE, mid + .75, 21.05)
        if far:
            c.wall(STONE, wall, .15, 1)
        else:
            c.wall(STONE, wall.difference(window), .15)
            c.reveal(STONE, window, -.15, .15)
            c.relief(GLASS if window.area < 1 else DARK, window, -.15, -.15, "none")
            if window.area < 1:
                c.flat(DARK, mid - .04, mid + .04, 19.95, 20.75, -.12)
    if far:
        return
    # The plinth and the panels stop at a door.
    parts = [(a, mid - WIDE / 2 - .1), (mid + WIDE / 2 + .1, b)] if k in DOORS else [(a, b)]
    for x, y in parts:
        c.run(STONE, [(.35, FOOT), (.35, 18.95), (.27, 19.05), (.27, 19.4), (.15, 19.45)], x, y)
        for q in (x, y) if k in DOORS else ():
            c.slab(STONE, q - .01, q + .01, FOOT, 19.4, .1, .27, (0, 1, 4))
    for q in (a + .75, b - .75):
        c.flat(TRIM, q - .48, q + .48, 19.75, 20.95, .17)
        c.relief(STONE, oval(q, 20.35, .32, .36, 8), .21, .21, "none")


def canopy(c, a, b, far):
    """The iron roof over the pavement. Its edge is that of OSM."""
    m, inner, outer = c.m, (.15, 21.75), (2.15, 21.2)
    if far:
        c.run(DARK, [(inner[0], 21.7), (outer[0], 21.15)][::-1], a, b, 5)
        c.run(DARK, [(inner[0], 21.6), (outer[0], 21.05)], a, b, 5)
        return
    c.run(DARK, [(inner[0], 21.6), (outer[0], 21.05), outer, inner], a, b)
    c.run(BRICK, [(outer[0] + .05, 21.07), (outer[0] + .05, 21.13)], a, b)
    n = round((b - a) / 2.07)
    for i in range(n):
        q = a + (b - a) * (i + .5) / n
        v = [c.at(q - .05, 21.21, 2.15), c.at(q + .05, 21.21, 2.15), c.at(q + .05, 21.77, .15), c.at(q - .05, 21.77, .15)]
        up = np.array([0, .05, 0])
        m.add(METAL, [[v[0] + up, v[1] + up, v[2] + up], [v[0] + up, v[2] + up, v[3] + up]])
    strip(m, WHITE, c.at(a, 20.1, .15), c.at(a, 21.05, 1.7), .1)


def pilaster(c, q, h0, h1, w, d):
    """A flat column with a base, a carved face and a capital."""
    c.slab(STONE, q - w / 2, q + w / 2, h0, h1, 0, d, (0, 1, 4))
    c.relief(TRIM, s.box(q - .3 * w, h0 + .55, q + .3 * w, h1 - .7), d + .02, d + .02, "none")
    c.slab(STONE, q - .6 * w, q + .6 * w, h0, h0 + .3, 0, d + .08)
    c.slab(TRIM, q - .6 * w, q + .6 * w, h1 - .5, h1, 0, d + .1, (1, 4))


def round_window(c, q, h0, spring, half=.7, ring=1.35, deep=.3):
    """The arched window of the upper storey between its shafts. Returns the hole."""
    hole = arch(q, half, h0, spring, 8)
    c.relief(GLASS, hole, -deep, -deep, "none")
    c.reveal(STONE, hole, -deep, .2)
    c.flat(DARK, q - .04, q + .04, h0, spring + half - .02, .05 - deep)
    c.flat(DARK, q - half, q + half, spring - .05, spring + .05, .04 - deep)
    outer = arch(q, ring, h0, spring, 8)
    c.relief(STONE, outer.difference(hole), 0, .2, "none")
    c.relief(STONE, outer, 0, .2, "all", False)
    for x in (-1, 1):                                           # the imposts, on which the arch stands
        a, b = sorted((q + x * half, q + x * (ring + .06)))
        c.slab(TRIM, a, b, spring - .15, spring + .05, 0, .3, (1, 4))
    c.slab(STONE, q - .16, q + .16, spring + half + .05, spring + ring + .2, 0, .32, (0, 1, 4))
    return hole


def square_window(c, q, h0, h1, half=.75, frame=.45, deep=.25):
    """A window in a broad carved frame with an urn on top. Returns the hole."""
    hole = s.box(q - half, h0, q + half, h1)
    c.relief(GLASS, hole, -deep, -deep, "none")
    c.reveal(STONE, hole, -deep, .16)
    c.relief(DARK, s.box(q - half, h1 - 1.05, q + half, h1 - .97), .04 - deep, .04 - deep, "none")
    outer = s.box(q - half - frame, h0 - .15, q + half + frame, h1 + frame)
    c.relief(STONE, outer.difference(hole), 0, .16, "none")
    c.relief(STONE, outer, 0, .16, "all", False)
    c.relief(STONE, s.Polygon([(q - .2, h1 + frame), (q + .2, h1 + frame), (q + .24, h1 + .85), (q, h1 + 1.15), (q - .24, h1 + .85)]), .15, .15, "none")
    return hole


CORNICE = [(.12, FLOOR), (.12, 27.95), (.3, 28.05), (.5, 28.25), (.5, 28.45), (.22, 28.52), (.22, ARCADE), (0, ARCADE)]


def balusters(c, a, b, h0, h1, d, pitch=.8):
    """A row of turned posts between two rails, simple enough not to flicker."""
    c.box(STONE, a, b, h0, h0 + .14, d - .14, d + .14, (0, 4))
    c.box(STONE, a, b, h1 - .16, h1, d - .17, d + .17)
    n = max(2, round((b - a) / pitch))
    for i in range(n):
        q, low, high = a + (b - a) * (i + .5) / n, h0 + .14, h1 - .16
        w0, w1 = .12, .08
        c.m.hexa(STONE, [c.at(q + i_ * w0, low, d + j * w0) for i_, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))] +
                 [c.at(q + i_ * w1, high, d + j * w1) for i_, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], (0, 1, 4))


# People on the frieze, as outlines in a box that is 1 high: standing, with a raised arm, seated, a pair, a horse, a tree and a wheel.
SHAPES = [
    [(-.13, 0), (.13, 0), (.17, .45), (.08, .8), (.07, .97), (-.07, .97), (-.08, .8), (-.17, .4)],
    [(-.17, 0), (.12, 0), (.1, .5), (.15, .7), (.36, .93), (.31, .97), (.07, .8), (.06, .95), (-.08, .95), (-.08, .8), (-.16, .7), (-.1, .45)],
    [(-.26, 0), (.26, 0), (.28, .4), (.06, .47), (.1, .7), (.04, .85), (-.1, .85), (-.15, .72), (-.2, .4)],
    [(-.28, 0), (.28, 0), (.27, .75), (.2, .93), (.1, .93), (.03, .74), (-.06, .78), (-.1, .97), (-.22, .97), (-.28, .75)],
    [(-.5, 0), (-.4, 0), (-.36, .34), (.12, .34), (.18, 0), (.29, 0), (.3, .5), (.46, .8), (.36, .9), (.18, .66), (-.42, .64), (-.52, .4)],
    [(-.04, 0), (.05, 0), (.05, .5), (.3, .62), (.24, .9), (0, 1), (-.26, .88), (-.3, .6), (-.05, .5)],
    [(-.3, .12), (-.12, 0), (.12, 0), (.3, .14), (.32, .42), (.14, .58), (-.12, .58), (-.32, .42)]]


def frieze(c):
    """Pale figures on dark mosaic, all round the building."""
    dice, q = np.random.default_rng(1871), 0
    while q < ROUND - .9:
        k = dice.choice(7, p=[.3, .2, .16, .16, .07, .05, .06])
        tall = 1.72 * dice.uniform(.92, 1.03)
        p = np.array(SHAPES[k]) * [tall * dice.choice((-1, 1)), tall]
        q += -p[:, 0].min() + .06
        c.relief(STONE, s.Polygon(p + [q, FRIEZE + .1]).buffer(0), .1, .1, "none")
        q += p[:, 0].max() + dice.uniform(.1, .4)


def drum(m, far=False):
    c = Curve(m)
    for name, k, a, b in bays():
        q = (a + b) / 2
        base(c, name, k, a, b, far)
        if far:
            continue
        hole = square_window(c, q, 22.75, 26)
        c.wall(BRICK, s.box(a, SILL, b, FLOOR).difference(hole))
        hole = round_window(c, q, ARCADE, 31.72)
        c.wall(BRICK, s.box(a, ARCADE, b, HEAD).difference(hole))
        for e in ((a, b) if (k == 0) == (quarters()[name][1] > 0) or k == 0 else (b if quarters()[name][1] > 0 else a,)):
            pilaster(c, e, ARCADE, HEAD, 1, .22)
            c.slab(STONE, e - .28, e + .28, 33.75, 34.32, .2, 1.15, (1, 4))
            c.slab(STONE, e - .38, e + .38, DECK, RAIL + .05, .98, 1.42, (0,))
            c.slab(STONE, e - .2, e + .2, RAIL + .05, RAIL + .32, 1.05, 1.35)
        balusters(c, a + .38, b - .38, DECK, RAIL, 1.2)
    # Mouldings of each quarter run from porch to porch.
    for start, way in quarters().values():
        # The drum goes on a little behind the porches, so that no gap shows.
        a, b = sorted((start + way * (FIRST - .9), start + way * (FIRST + BAYS * BAY + 1.1)))
        step = 6 if far else 2.1
        if far:
            c.run(STONE, [(.1, STRING), (.1, SILL)], a, b, step)
            c.run(BRICK, [(0, SILL), (0, FLOOR)], a, b, step)
            c.run(STONE, [(.15, FLOOR), (.4, 28.3), (.15, ARCADE)], a, b, step)
            c.run(MIX, [(.05, ARCADE), (.05, HEAD)], a, b, step)
            c.run(STONE, [(.2, HEAD), (1.4, 34.3), (1.4, RAIL), (0, DECK)], a, b, step)
        else:
            c.run(STONE, [(.15, STRING), (.3, 21.6), (.5, 21.85), (.5, 22.02), (.12, 22.12), (.12, SILL), (0, SILL)], a, b)
            c.run(STONE, CORNICE, a, b)
            c.run(STONE, [(0, HEAD), (.18, HEAD), (.18, 33.8), (.4, 34.3), (1.38, 34.36), (1.42, DECK), (0, DECK)], a, b)
            for x, y in ((a, a + .95), (b - 1.15, b)):          # the ends beside the porches
                c.run(STONE, [(.15, FOOT), (.15, STRING)], x, y)
                c.run(BRICK, [(0, SILL), (0, FLOOR)], x, y)
                c.run(BRICK, [(0, ARCADE), (0, HEAD)], x, y)
                balusters(c, x, y, DECK, RAIL, 1.2)
        if far:
            for x, y in ((a, a + .95), (b - 1.15, b)):
                c.run(STONE, [(.15, FOOT), (.15, STRING)], x, y, step)
        canopy(c, a, b, far)
    # Above the porches the drum is whole.
    step = 9.2 if far else 4.14
    if far:
        c.run(BRICK, [(0, DECK - .1), (0, 38.5)], 0, ROUND, step)
        c.run(MOSAIC, [(.05, 38.5), (.05, OVER)], 0, ROUND, step)
        c.run(STONE, [(.05, OVER), (.7, 42.2), (.5, TOP)], 0, ROUND, step)
        return
    doors = {start + way * (FIRST + (k + .5) * BAY) for start, way in quarters().values() for k in (0, 3, 6, 9)}
    edges = np.linspace(0, ROUND, 81)
    walls = s.box(0, DECK - .2, ROUND, 38.5)
    for q in doors:
        walls = walls.difference(s.box(q - .42, DECK, q + .42, 37.15))
        c.relief(GLASS, s.box(q - .42, DECK, q + .42, 37.15), -.2, -.2, "none")
        c.reveal(STONE, s.box(q - .42, DECK, q + .42, 37.15), -.2)
        c.relief(STONE, s.box(q - .72, DECK, q + .72, 37.55).difference(s.box(q - .42, DECK, q + .42, 37.15)), 0, .1)
        c.slab(STONE, q - .85, q + .85, 37.55, 37.8, 0, .25, (4,))
        c.flat(DARK, q - .04, q + .04, DECK, 37.15, -.17)
    for x, y in zip(edges, edges[1:]):
        c.relief(BRICK, walls.intersection(s.box(x, 30, y, 40)), 0, 0, "none")
    c.run(STONE, [(0, 38.5), (.14, 38.55), (.14, FRIEZE - .02), (.03, FRIEZE)], 0, ROUND, step)
    c.run(MOSAIC, [(.03, FRIEZE), (.03, OVER)], 0, ROUND, step)
    c.run(STONE, [(.03, OVER), (.16, OVER + .02), (.16, 41.4), (.72, 41.9), (.78, 42.2), (.45, 42.3), (.45, TOP), (0, TOP), (0, ROOF)], 0, ROUND, step)
    for i in range(80):                                        # the brackets below the cornice
        q = ROUND * i / 80
        c.slab(TRIM, q - .3, q + .3, 41.45, 41.75, .25, .55, (1, 4))
    frieze(c)


def spots(k, a, b):
    """Points on an oval at the ribs of the dome. The middle of a bay looks north, and another looks south."""
    n = 6000
    t = np.linspace(0, 2 * np.pi, n + 1)
    way = np.r_[0, np.cumsum(np.hypot(*np.diff([-24 * np.sin(t), 28 * np.cos(t)], axis=1)))]
    t = np.interp((np.asarray(k, float) + .5) / RIBS * way[-1], way, t, period=way[-1])
    return np.stack([-a * np.sin(t), b * np.cos(t)], -1), t


def ring(a, b, h, each=1):
    k = np.arange(RIBS * each + 1) / each
    p, _ = spots(np.where(k >= RIBS - .5, k - RIBS, k), a, b)
    return np.c_[p, np.full(len(p), float(h))]


# The dome from the foot to the lantern: half the axes and the height, from the survey.
PANELS = (28, 33.3, 48.05), (20.5, 23.75, 54.95)
VAULT = (20, 23.2, 55.75), (12.5, 14.4, 59.65), (4.7, 5.35, 61.4)
RIDGE = 1.0, .6, .1                       # how high the ridge in the middle of a bay stands over its sides


def strip(m, name, a, b, width, high=.12):
    """A bar on a roof from a to b: its top and its two sides."""
    side = np.cross(b - a, (0, 1, 0))
    side *= width / 2 / np.linalg.norm(side)
    up = np.array([0, high, 0])
    p, q = [a - side, a - side + up, a + side + up, a + side], [b - side, b - side + up, b + side + up, b + side]
    t = np.array([f for i in range(3) for f in ([p[i], p[i + 1], q[i + 1]], [p[i], q[i + 1], q[i]])])
    m.add(name, t if np.cross(t[2, 1] - t[2, 0], t[2, 2] - t[2, 0])[1] > 0 else t[:, ::-1])


def dome(m, far=False):
    c = Curve(m, UPPER)
    angle = spots(np.arange(RIBS), 1, 1)[1]
    where = np.interp(angle, ANGLE, LENGTH)
    if far:
        c.run(BRICK, [(0, ROOF - .1), (0, 47)], 0, ROUND, 9.2)
        c.run(STONE, [(.05, 47), (.6, 48.55), (-1.6, 48)], 0, ROUND, 9.2)
        Curve(m).run(METAL, [(.5, TOP), (UPPER - WALL - .2, ROOF)], 0, ROUND, 9.2)
        a, b = ring(*PANELS[0]), ring(*PANELS[1])
        m.rings(METAL, a, b)
        rows = [ring(x, y, h + r * .5) for (x, y, h), r in zip(VAULT, RIDGE)]
        m.rings(WHITE, b, rows[0])
        m.rings(GLASS, rows[0], rows[1])
        m.rings(GLASS, rows[1], rows[2])
        turn = np.linspace(0, 2 * np.pi, 13)
        rim = [np.c_[-x * np.sin(turn), y * np.cos(turn), np.full(13, h)] for x, y, h in ((4.8, 5.45, 61.2), (4.8, 5.45, 63.5), (.01, .01, 64.8))]
        m.rings(WHITE, rim[0], rim[1])
        m.rings(METAL, rim[1], rim[2])
        return
    c.run(BRICK, [(0, ROOF - .1), (0, 44.7)], 0, ROUND, 4.14)
    c.run(STONE, [(0, 44.7), (.16, 44.8), (0, 45.08)], 0, ROUND, 4.14)
    c.run(BRICK, [(0, 45.05), (0, 47)], 0, ROUND, 4.14)
    c.run(STONE, [(0, 47), (.12, 47.02), (.12, 47.5), (.6, 47.95), (.65, 48.3), (.45, 48.62), (0, 48.62), (0, 47.8)], 0, ROUND, 4.14)
    c.run(DARK, [(0, 47.8), (-2.2, 47.95)], 0, ROUND, 4.14)
    Curve(m).run(METAL, [(0, ROOF), (UPPER - WALL - .1, ROOF)], 0, ROUND, 4.14)
    for k in range(RIBS):
        q = where[k]
        c.slab(DARK, q - .09, q + .09, 42, 47.1, 0, .22, (0, 1, 4))         # a rain pipe below each rib
        e = np.interp(spots(k + .5, 1, 1)[1], ANGLE, LENGTH)
        blind = arch(e, 1.75, 42.2, 42.3, 6).difference(arch(e, 1.4, 42.2, 42.3, 6))
        c.relief(STONE, blind, .09, .09, "none")
        c.slab(STONE, e - .2, e + .2, 43.8, 44.72, 0, .22, (4,))
    a, b = ring(*PANELS[0]), ring(*PANELS[1])
    m.rings(METAL, a, b)
    top = ring(VAULT[0][0] + .35, VAULT[0][1] + .4, VAULT[0][2] - .1)
    m.rings(WHITE, b, top)
    v = lambda p: np.array([p[0], p[2], -p[1]])
    for k in range(RIBS):
        strip(m, WHITE, v(a[k]), v(b[k]), .32, .22)
        rows = []
        for (x, y, h), r in zip(VAULT, RIDGE):
            low, high = [[*spots(i % RIBS, x, y)[0], h] for i in (k, k + 1)], [*spots(k + .5, x, y)[0], h + r]
            rows.append([v(low[0]), v(high), v(low[1])])
        for p, q in zip(rows, rows[1:]):
            m.add(GLASS, [[p[0], p[1], q[1]], [p[0], q[1], q[0]], [p[1], p[2], q[2]], [p[1], q[2], q[1]]])
            for i, w in ((1, .16), (0, .22)):
                strip(m, WHITE, p[i], q[i], w)
        # The white gable at the lower end of the bay, a little in front of the glass.
        p = [v([*spots(i % RIBS, VAULT[0][0] + .3, VAULT[0][1] + .35)[0], h]) for i, h in ((k, 55.6), (k + 1, 55.6), (k + .5, 56.95))]
        mid = [v([*spots(i % RIBS, VAULT[0][0] - .5, VAULT[0][1] - .55)[0], h]) for i, h in ((k, 55.8), (k + 1, 55.8), (k + .5, 57.05))]
        m.add(WHITE, [[p[0], p[1], p[2]], [p[0], p[2], mid[2]], [p[0], mid[2], mid[0]], [p[2], p[1], mid[1]], [p[2], mid[1], mid[2]]])
    turn = np.linspace(0, 2 * np.pi, 25)
    rim = [np.c_[-x * np.sin(turn), y * np.cos(turn), np.full(25, h)] for x, y, h in
           ((4.75, 5.4, 61.2), (4.75, 5.4, 61.9), (4.6, 5.25, 61.95), (4.6, 5.25, 62.75), (5, 5.65, 62.9), (5, 5.65, 63.4), (.4, .4, 64.6), (.3, .3, 65.3), (.01, .01, 65.4))]
    for i, (p, q) in enumerate(zip(rim, rim[1:])):
        m.rings(METAL if i == 5 else WHITE, p, q)
    for i in range(24):
        x, y = -4.62 * np.sin(turn[i] + .13), 5.27 * np.cos(turn[i] + .13)
        f = Face(m, (x, y), np.array([x / 4.6, y / 5.25]) / np.hypot(x / 4.6, y / 5.25))
        f.flat(DARK, -.3, .3, 62.05, 62.65, .02)


# The four porches: the way they look, the middle of the front, its face, the end of its sides at the drum, and the gable.
PORCHES = {"N": ((0, 1), -.35, 49.55, 41.0, False), "S": ((0, -1), -.15, 50.4, 41.4, True),
           "E": ((1, 0), .15, 45.05, 35.6, True), "W": ((-1, 0), -.1, 45.55, 35.6, True)}
FRONT, FLANK = 3.35, 2.3                        # half the width of the arches in front and at the sides
SIDE, CORNER, JUT = 7.75, 4.4, .6               # half the width, where the corner blocks begin, and how far they stand out


def stand(name):
    """A function from (along the front to the right, out from the middle of the hall) to (x, y)."""
    out, mid, _, _, _ = PORCHES[name]
    o, right = np.array(out, float), np.array([-out[1], out[0]], float)
    shift = mid * np.abs(right)
    return lambda a, t: right * a + o * t + shift, o, right


def big_arch(f, c, half, spring, ring, deep=.9, gate=False):
    """The glazed arch of a porch, with a blank dark board across. Returns the hole."""
    hole = arch(c, half, FOOT + 3.5, spring, 12)
    f.relief(GLASS, hole, -deep, -deep, "none")
    f.reveal(STONE, hole, -deep)
    bars = [s.box(c - half, 21.75, c + half, 22.55), s.box(c - half, 18, c + half, 18.5)]
    bars += [s.box(q - .07, 18, q + .07, 30) for q in (c - half * .33, c + half * .33)]
    bars += [s.box(c - half * .33, 18, c + half * .33, 21.8)] if half > 3 else [s.box(c - half, 21, c + half, 21.1), s.box(c - .06, 18, c + .06, 21.8)]
    for i, bar in enumerate(bars):
        f.relief(DARK, bar.intersection(hole), .06 + .01 * i - deep, .06 + .01 * i - deep, "none")
    outer = arch(c, half + ring, SILL, spring, 12)
    f.relief(STONE, outer.difference(hole).intersection(s.box(c - 9, SILL, c + 9, 40)), 0, .22, "none")
    f.relief(STONE, outer, 0, .22, "all", False)
    f.reveal(STONE, hole.intersection(s.box(c - 9, SILL, c + 9, 40)), 0, .22)
    groove = arch(c, half + ring * .7, SILL, spring, 12).difference(arch(c, half + ring * .3, SILL, spring, 12))
    f.relief(TRIM, groove, .24, .24, "none")
    f.box(STONE, c - .3, c + .3, spring + half, spring + half + ring + .1, 0, .4, (4,))
    if gate:
        for h in (18.65, 19.3):
            f.box(DARK, c - half, c + half, h, h + .08, -.35, -.27)
        for q in np.linspace(c - half + .3, c + half - .3, 13):
            f.box(DARK, q - .04, q + .04, 18, 19.38, -.35, -.27, (0,))
    return hole


def panels(f, c, d):
    """Two roundels in frames and a carved strip between them, on the base of a corner block."""
    for q in (c - 1.05, c + 1.05):
        f.flat(TRIM, q - .5, q + .5, 19.75, 21.35, d + .03)
        f.relief(STONE, oval(q, 20.55, .33, .33, 10), d + .07, d + .07, "none")
    f.relief(TRIM, s.box(c - .25, 19.85, c + .25, 21.25), d + .03, d + .03, "none")


def niche(f, c, d):
    """A blind niche between two small columns below a pediment."""
    hole = arch(c, .5, 23.75, 25.6, 6)
    f.relief(STONE, s.box(c - 1.1, 22.7, c + 1.1, 26.65).difference(hole), d, d + .15)
    f.reveal(STONE, hole, d - .3, d + .15)
    f.relief(TRIM, hole, d - .3, d - .3, "none")
    for q in (c - .82, c + .82):
        f.box(STONE, q - .17, q + .17, 23.6, 26.2, d, d + .28, (4,))
    f.box(STONE, c - 1.15, c + 1.15, 23.35, 23.6, d, d + .32, (4,))
    f.box(STONE, c - 1.15, c + 1.15, 26.2, 26.6, d, d + .3, (4,))
    f.gable(STONE, c - 1.25, c + 1.25, 26.6, .6, d, d + .36)
    f.box(TRIM, c - .75, c + .75, 22.8, 23.25, d, d + .24, (4,))
    return hole


BASE = [(.45, FOOT), (.45, 19.1), (.3, 19.2), (.15, 19.55), (.15, 21.45), (.55, 21.85), (.55, 22.05), (.2, 22.15), (.2, SILL), (0, SILL)]
HEADING = [(.1, 33.9), (.1, 34.45), (.25, 34.55), (.55, 34.85), (.6, 35.1), (.2, 35.2), (0, 35.2)]


def side_arch(name):
    """How far from the middle of the hall the arch in the side of a porch lies."""
    _, _, front, back, _ = PORCHES[name]
    return (front - 1.7 + back) / 2 + .2


def ground_line(name, e=0):
    """The outline of half a porch from the middle of its front to the drum, e further out, with its corner block."""
    _, _, front, back, _ = PORCHES[name]
    j, w = JUT, SIDE + .5
    return [(0, front + e), (CORNER - e, front + e), (CORNER - e, front + j + e), (w + e, front + j + e), (w + e, front - 1.7 - e), (SIDE + e, front - 1.7 - e), (SIDE + e, back)]


def moulding(m, name, material, profile, gaps=False):
    """Run a moulding round a porch. gaps leaves the three arches free, and closes the ends there."""
    to, o, right = stand(name)
    middle = side_arch(name)
    def pieces(d):
        line = ground_line(name, d)
        if not gaps:
            return [line]
        return [[(FRONT, line[0][1]), *line[1:-1], (line[-1][0], middle + FLANK)], [(line[-1][0], middle - FLANK), line[-1]]]
    for x in (-1, 1):
        rows = [[np.array([(*to(x * a, t), h) for a, t in piece][::x]) for piece in pieces(d)] for d, h in profile]
        for low, high in zip(rows, rows[1:]):
            for p, q in zip(low, high):
                m.rings(material, p, q)
        if gaps:
            ends = [(lambda d, h: (*to(x * FRONT, PORCHES[name][2] + d), h), -x * right), (lambda d, h: (*to(x * (SIDE + d), middle + FLANK), h), -o),
                    (lambda d, h: (*to(x * (SIDE + d), middle - FLANK), h), o)]
            shape = s.Polygon([(0, FOOT), *profile]).buffer(0)
            for at, look in ends:
                for part in s.get_parts(s.constrained_delaunay_triangles(shape)):
                    m.face(material, [at(d, h) for d, h in list(part.exterior.coords)[:3]], (*look, 0))


def porch(m, name):
    to, o, right = stand(name)
    _, _, front, back, gabled = PORCHES[name]
    f = Face(m, to(0, front), o)
    # The arch of the front, 6.6 m wide.
    hole = big_arch(f, 0, FRONT, 22.95, .85, gate=name == "N")
    f.relief(BRICK, s.box(-CORNER, SILL, CORNER, FLOOR).difference(hole), 0, 0, "none")
    moulding(m, name, STONE, BASE, True)
    for x in (-1, 1):
        a, b = sorted((x * CORNER, x * (SIDE + .5)))
        c = (a + b) / 2
        block = s.box(a, SILL, b, FLOOR)
        f.relief(BRICK, block.difference(niche(f, c, JUT)), JUT, JUT, "none")
        for d0, d1 in ((0, JUT),):                              # the inner side of the corner block
            v = [f.at(x * CORNER, SILL, d0), f.at(x * CORNER, SILL, d1), f.at(x * CORNER, FLOOR, d1), f.at(x * CORNER, FLOOR, d0)]
            face = np.array([[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
            n = np.cross(face[0][1] - face[0][0], face[0][2] - face[0][0])
            m.add(BRICK, face if np.dot(n, f.at(0, 0, 0) - f.at(x, 0, 0)) > 0 else face[:, ::-1])
        panels(f, c, JUT + .15)
        # The upper storey of a corner block: brick between four flat columns.
        f.flat(BRICK, a, b, ARCADE, 33.9, JUT)
        for q in (4.72, 5.5, 7.05, 7.85):
            pilaster_at(f, x * q, JUT, .62)
        f.relief(STONE, s.box(min(x * 5.8, x * 6.75), 31.75, max(x * 5.8, x * 6.75), 32.05), JUT + .05, JUT + .05, "none")
        inner = [f.at(x * CORNER, ARCADE, 0), f.at(x * CORNER, ARCADE, JUT), f.at(x * CORNER, 33.9, JUT), f.at(x * CORNER, 33.9, 0)]
        face = np.array([[inner[0], inner[1], inner[2]], [inner[0], inner[2], inner[3]]])
        n = np.cross(face[0][1] - face[0][0], face[0][2] - face[0][0])
        m.add(STONE, face if np.dot(n, f.at(0, 0, 0) - f.at(x, 0, 0)) > 0 else face[:, ::-1])
    # The upper storey between them: three windows.
    lights = [(-3, .6), (0, 1.25), (3, .6)]
    holes = [s.box(q - w, ARCADE, q + w, 32.95) for q, w in lights]
    f.relief(STONE, s.box(-CORNER, ARCADE, CORNER, 33.9).difference(s.union_all(holes)), 0, 0, "none")
    for (q, w), h in zip(lights, holes):
        f.relief(GLASS, h, -.4, -.4, "none")
        f.reveal(STONE, h, -.4)
        bars = [s.box(q - w, 32.05, q + w, 32.12), s.box(q - w, ARCADE, q - w + .07, 32.95), s.box(q + w - .07, ARCADE, q + w, 32.95)]
        f.relief(DARK, s.union_all(bars + ([s.box(q - .06, ARCADE, q + .06, 32.95)] if w > 1 else [])), -.36, -.36, "none")
        balusters(f, q - w, q + w, ARCADE, 29.65, -.1, .42)
    for q in (-4.1, -1.85, 1.85, 4.1):
        pilaster_at(f, q, 0, .6)
    # The two sides, between the drum and the corner block.
    for x in (-1, 1):
        g = Face(m, to(x * SIDE, side_arch(name)), x * right)
        sign = x                                                # s of this face runs towards the drum if x is 1
        lo, hi = sorted((sign * ((front - 1.7 - back) / 2 + .2), -sign * ((front - 1.7 - back) / 2 - .2)))
        hole = big_arch(g, 0, FLANK, 22.95, .6)
        g.relief(BRICK, s.box(lo, SILL, hi, FLOOR).difference(hole), 0, 0, "none")
        g.relief(TRIM, s.box(-.45, 26.05, .45, FLOOR), 0, .12)
        if name == "S":
            window, eye = s.box(-.5, 29.1, .5, 31.4), oval(0, 32.75, .75, .42)
            g.relief(BRICK, s.box(lo, ARCADE, hi, 33.9).difference(s.union(window, eye)), 0, 0, "none")
            for h, w in ((window, .3), (eye, .28)):
                g.relief(GLASS, h, -.25, -.25, "none")
                g.reveal(STONE, h, -.25, .12)
                g.relief(STONE, h.buffer(w, join_style="mitre").difference(h), 0, .12)
        else:
            window = round_window(g, 0, ARCADE, 31.72)
            g.relief(BRICK, s.box(lo, ARCADE, hi, 33.9).difference(window), 0, 0, "none")
        for q in (-2.75, -1.9, 1.9, 2.75):
            if lo < q - .3 and q + .3 < hi:
                pilaster_at(g, q, 0, .55)
        # The side of the corner block.
        k = Face(m, to(x * (SIDE + .5), front + JUT), x * right)
        a, b = sorted((0, x * -(1.7 + JUT) * -1))
        k.flat(BRICK, a, b, SILL, FLOOR, 0)
        k.flat(BRICK, a, b, ARCADE, 33.9, 0)
        for q in (.4, 1.15, 1.9):
            pilaster_at(k, x * q, 0, .6)
        # Its narrow back.
        r = [to(x * SIDE, front - 1.7), to(x * (SIDE + .5), front - 1.7)]
        for h0, h1, mat in ((SILL, FLOOR, BRICK), (ARCADE, 33.9, STONE)):
            m.face(mat, [(*r[0], h0), (*r[1], h0), (*r[1], h1), (*r[0], h1)], (*-o, 0))
    moulding(m, name, STONE, CORNICE)
    moulding(m, name, STONE, HEADING)
    # Under the eaves small brackets.
    for i in range(14):
        q = -SIDE + (i + .5) * 2 * SIDE / 14
        d = JUT if abs(q) > CORNER else 0
        f.box(TRIM, q - .13, q + .13, 34.55, 34.8, d + .1, d + .42, (1, 4))
    top(m, name, f)


def pilaster_at(f, q, d, w):
    """A flat column of a porch, on a wall that stands d out."""
    h0, h1, e = ARCADE, 33.9, .17
    f.box(STONE, q - w / 2, q + w / 2, h0, h1, d, d + e, (0, 1, 4))
    f.relief(TRIM, s.box(q - .3 * w, h0 + .6, q + .3 * w, h1 - .75), d + e + .02, d + e + .02, "none")
    f.box(STONE, q - .6 * w, q + .6 * w, h0, h0 + .3, d, d + e + .07, (0, 4))
    f.box(TRIM, q - .62 * w, q + .62 * w, h1 - .5, h1, d, d + e + .1, (1, 4))


def top(m, name, f):
    """The roof of a porch: flat with a parapet in the north, elsewhere a gable with a round window."""
    to, o, right = stand(name)
    _, _, front, back, gabled = PORCHES[name]
    back -= 1.5
    if not gabled:
        m.face(METAL, [(*to(a, t), 34.8) for a, t in ((-SIDE, back), (SIDE, back), (SIDE, front), (-SIDE, front))], (0, 0, 1))
        for x in (-1, 1):
            a, b = sorted((x * CORNER, x * (SIDE + .4)))
            f.box(STONE, a, b, 35.15, 36.05, JUT - .55, JUT + .05, (0,))
            f.box(STONE, a - .06, b + .06, 35.9, 36.1, JUT - .6, JUT + .12, ())
            for q in (a + .9, b - .9):
                f.relief(TRIM, oval(q, 35.52, .45, .22, 8), JUT + .05, JUT + .12)
            side = Face(m, to(x * SIDE, front), x * right)
            for p, q in ((-.6, 1.9), (2.4, 4.6), (5.1, 7.6)):
                p, q = sorted((x * p, x * q))
                (side.box(STONE, p, q, 35.15, 35.95, -.35, 0, (0,)) if p * x < 0 or q * x < 0 or min(abs(p), abs(q)) < 1 else balusters(side, p, q, 35.15, 35.95, -.18))
            for q in (2.15, 4.85, 7.7):
                side.box(STONE, x * q - .28, x * q + .28, 35.15, 36, -.38, .02, (0,))
        for a, b in ((-3.6, -2.35), (-1.35, 1.35), (2.35, 3.6)):
            balusters(f, a, b, 35.15, 35.95, -.18, .42)
        for a, b in ((-CORNER, -3.6), (-2.35, -1.35), (1.35, 2.35), (3.6, CORNER)):
            f.box(STONE, a, b, 35.15, 36, -.38, .04, (0,))
        x, y = to(0, front - 2.4)                               # the flagpole
        m.beam(WHITE, (x, 34.8, -y), (x, 40.6, -y), .13, .13, (1, 0, 0))
        return
    # The gable: its front, the raised edge and the two slopes of the metal roof.
    wide, ridge, eave = SIDE + .55, 37.75, 35.2
    eye = oval(0, 36.35, .5, .5, 12)
    gable = s.Polygon([(-wide, eave), (wide, eave), (0, ridge)])
    f.relief(STONE, gable.buffer(-.1, join_style="mitre").difference(eye), JUT - .3, JUT - .3, "none")
    f.relief(GLASS, eye, JUT - .5, JUT - .5, "none")
    f.reveal(STONE, eye, JUT - .5, JUT - .2)
    f.relief(TRIM, oval(0, 36.35, .72, .72, 12).difference(eye), JUT - .3, JUT - .15)
    f.relief(STONE, gable.difference(gable.buffer(-.38, join_style="mitre")), JUT - .3, JUT + .35)
    up = np.array([0, .12, 0])
    for x in (-1, 1):
        p = [(*to(x * wide, front + JUT + .35), eave), (*to(0, front + JUT + .35), ridge), (*to(0, back), ridge), (*to(x * wide, back), eave)]
        m.face(METAL, [(a, b, h + .1) for a, b, h in p], (0, 0, 1))
        m.face(METAL, [(*to(x * wide, front + JUT + .35), eave), (*to(x * wide, front + JUT + .35), eave + .1), (*to(x * wide, back), eave + .1), (*to(x * wide, back), eave)], (*(x * right), 0))
        for t in np.arange(front - .8, back, -1.1):             # seams of the roof
            a, b = to(x * (wide - .02), t), to(0, t)
            strip(m, METAL, np.array([a[0], eave + .1, -a[1]]), np.array([b[0], ridge + .1, -b[1]]), .1, .08)
        a, b = sorted((x * (SIDE - .55), x * (SIDE + .55)))
        f.box(STONE, a, b, 35.2, 36.05, JUT - .8, JUT + .3, (0,))       # the block on the corner
        f.relief(TRIM, arch((a + b) / 2, .42, 35.3, 35.95, 6), JUT + .3, JUT + .38)


def far_porch(m, name):
    to, o, right = stand(name)
    _, _, front, back, gabled = PORCHES[name]
    t, back, w = front + JUT, back - 1, SIDE + .4
    def walls(mat, h0, h1, e):
        p = [to(-w - e, back), to(-w - e, t + e), to(w + e, t + e), to(w + e, back)]
        m.rings(mat, [(*q, h0) for q in p[::-1]][::-1], [(*q, h1) for q in p[::-1]][::-1])
    walls(STONE, FOOT, SILL, .2)
    walls(BRICK, SILL, FLOOR, 0)
    walls(STONE, FLOOR, ARCADE, .25)
    walls(MIX, ARCADE, 33.9, .1)
    walls(STONE, 33.9, 35.2 if gabled else 36, .3)
    f = Face(m, to(0, t), o)
    f.relief(GLASS, arch(0, 3.35, FOOT + 4, 22.95, 6), .25, .25, "none")
    for q, z in ((-3, .6), (0, 1.25), (3, .6)):
        f.flat(GLASS, q - z, q + z, 29.6, 32.95, .15)
    for x in (-1, 1):
        Face(m, to(x * w, (front - 1.7 + back + 1) / 2 + .2), x * right).relief(GLASS, arch(0, 2.3, FOOT + 4, 22.95, 4), .25, .25, "none")
    w += .3
    if gabled:
        m.face(STONE, [(*to(-w, t + .3), 35.2), (*to(w, t + .3), 35.2), (*to(0, t + .3), 37.85)], (*o, 0))
        for x in (-1, 1):
            m.face(METAL, [(*to(x * w, t + .3), 35.2), (*to(0, t + .3), 37.85), (*to(0, back - 1), 37.85), (*to(x * w, back - 1), 35.2)], (0, 0, 1))
    else:
        m.face(METAL, [(*to(a, b), 35.6) for a, b in ((-w, back), (w, back), (w, t + .3), (-w, t + .3))], (0, 0, 1))


def ramp(m, name, far):
    """The way up without steps, along the wall to a door. The photos show it in the north-west and the south-east."""
    c, (start, way) = Curve(m), quarters()[name]
    g = GROUND[name][2]
    at = lambda k: start + way * (FIRST + k * BAY)
    low, high = {"NW": 18.33, "SE": 18.48}[name], g + RISE
    ends = [(at(8), low + .02), (at(6.4), high), (at(5.9), high)]
    # Below the canopy, 1.35 m wide, between the plinth and a low wall.
    for (a, h), (b, k) in zip(ends, ends[1:]):
        n = 1 if far else 4
        q, z = np.linspace(a, b, n + 1), np.linspace(h, k, n + 1)
        inner, outer = c.map(np.stack([q, z], 1), np.full(n + 1, .1)), c.map(np.stack([q, z], 1), np.full(n + 1, 1.6))
        foot = c.map(np.stack([q, np.full(n + 1, FOOT + 1.5)], 1), np.full(n + 1, 1.6))
        for i in range(n):
            # In the simple file the railing is a thin wall.
            up = np.array([0, 1.0 if far else 0, 0])
            sides = [((inner[i], inner[i + 1], outer[i + 1], outer[i]), np.array([0, 1, 0])),
                     ((foot[i], foot[i + 1], outer[i + 1] + up, outer[i] + up), outer[i] - inner[i])]
            if far:
                sides.append(((outer[i], outer[i + 1], outer[i + 1] + up, outer[i] + up), inner[i] - outer[i]))
            for v, look in sides:
                t = np.array([[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
                n_ = np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0])
                m.add(STONE, t if np.dot(n_, look) > 0 else t[:, ::-1])
        if not far:
            for up in (.5, 1):
                m.beam(DARK, outer[0] + [0, up, 0], outer[-1] + [0, up, 0], .06, .06, (0, 1, 0))
            for i in range(n + 1):
                m.beam(DARK, outer[i], outer[i] + [0, 1.02, 0], .06, .06, outer[i] - inner[i])
    for q, z in ((ends[0][0], ends[0][1]), (ends[2][0], high + (1 if far else 0))):             # its two ends
        v = [c.at(q, FOOT + 1.5, .1), c.at(q, FOOT + 1.5, 1.6), c.at(q, z, 1.6), c.at(q, z, .1)]
        t = np.array([[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        look = c.at(ends[1][0], z, 1) - v[0]
        n_ = np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0])
        m.add(STONE, t if np.dot(n_, look) < 0 else t[:, ::-1])


def hall(far=False):
    m = Hall(SIMPLE if far else COLOURS)
    drum(m, far)
    dome(m, far)
    for name in PORCHES:
        (far_porch if far else porch)(m, name)
    for name in RAMPS:
        ramp(m, name, far)
    m.save(FOLDER / f"royal-albert-hall{'-far' if far else ''}.glb")


# South of the hall, in the same axes. The memorial of the Great Exhibition stands on the terrace, with steps on both sides.
POINT = 526612, 179514                          # the point of its entry
CENTRE = .2, -70.3                              # the middle of the memorial in the survey
# Two flights: from x to x, the y where they begin, the height there, the y and the height at the end, and the number of steps.
# They lie on the map's ground, which is less steep than the real steps.
FLIGHTS = (-9, 8.2, -71, 18.12, -76.9, 17.22, 7), (-1.2, 3.2, -100.4, 16.72, -110.5, 15.3, 9)


def shaft(m, name, x, y, rows, n=8, start=.5, wide=1):
    """An upright part with n sides: (radius, height) from the bottom up, and a flat top."""
    t = (np.arange(n + 1) + start) * 2 * np.pi / n
    p = [np.c_[x + a * np.cos(t), y + a * wide * np.sin(t), np.full(n + 1, h)] for a, h in rows]
    for low, high in zip(p, p[1:]):
        m.rings(name, low, high)
    m.face(name, p[-1][:-1], (0, 0, 1))


def bronze(m, x, y, h, tall, way=None):
    """A figure in a long robe. With a way in degrees it sits and looks there."""
    if way is None:
        shaft(m, DARK, x, y, [(.24, h), (.2, h + .3 * tall), (.27, h + .62 * tall), (.27, h + .78 * tall), (.1, h + .86 * tall)], 8, wide=.8)
        shaft(m, DARK, x, y, [(.1, h + .84 * tall), (.15, h + .92 * tall), (.08, h + tall)], 6)
        return
    a = np.radians(way)
    f = np.array([np.cos(a), np.sin(a)])
    shaft(m, DARK, *(np.array([x, y]) + f * .35), [(.5, h), (.5, h + .28 * tall), (.36, h + .4 * tall)], 8)
    shaft(m, DARK, x, y, [(.45, h), (.42, h + .4 * tall), (.36, h + .72 * tall), (.12, h + .82 * tall)], 8)
    shaft(m, DARK, x, y, [(.12, h + .8 * tall), (.17, h + .9 * tall), (.08, h + tall)], 6)


def exhibition(far=False):
    m = Hall({k: v for k, v in COLOURS.items() if k in (STONE, TRIM, BRICK, DARK)} | {PAVING: (0x85837c, 0, .9)})
    x, y = CENTRE
    q = 2 ** .5
    # Square courses, from the photo: a broad base, a block with panels, the seat of the figures and the pedestal.
    shaft(m, STONE, x, y, [(4.3 * q, 15), (4.3 * q, 20.4), (4.4 * q, 20.45), (4.4 * q, 20.65), (3.3 * q, 20.7)], 4)
    if far:
        shaft(m, STONE, x, y, [(3.2 * q, 20.7), (2.5 * q, 22.4), (1.7 * q, 22.4), (1.55 * q, 24.3), (1.25 * q, 24.3), (1.25 * q, 26.9), (1.8 * q, 27.2)], 4)
        shaft(m, STONE, x, y, [(1, 27.2), (.8, 28.6)], 6)
        shaft(m, DARK, x, y, [(.3, 28.6), (.12, 31)], 4)
        for k in range(4):
            a = np.pi / 4 + k * np.pi / 2
            shaft(m, DARK, x + 2.35 * np.cos(a), y + 2.35 * np.sin(a), [(.7, 22.4), (.2, 24.7)], 4, 0)
    else:
        shaft(m, STONE, x, y, [(3.2 * q, 20.7), (3.2 * q, 21.05), (2.9 * q, 21.2), (2.9 * q, 21.45), (2.6 * q, 21.5), (2.5 * q, 21.55), (2.5 * q, 22.25), (2.65 * q, 22.3), (2.65 * q, 22.45)], 4)
        shaft(m, STONE, x, y, [(1.75 * q, 22.45), (1.75 * q, 23.4), (1.65 * q, 23.5), (1.65 * q, 24.1), (1.8 * q, 24.15), (1.8 * q, 24.3)], 4)
        shaft(m, STONE, x, y, [(1.2 * q, 24.3), (1.2 * q, 26.8), (1.45 * q, 26.85), (1.8 * q, 27.1), (1.85 * q, 27.3)], 4)
        shaft(m, STONE, x, y, [(1.25, 27.3), (1.25, 27.5), (.95, 27.6), (.9, 28.3), (1.15, 28.4), (1.15, 28.6)], 12)
        for k in range(4):
            a, b = np.pi / 4 + k * np.pi / 2, k * np.pi / 2
            f, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            for z in (-.32, .32):                               # a pair of polished columns at each corner
                e = np.array(CENTRE) + f * 1.85 + side * z
                shaft(m, BRICK, *e, [(.15, 24.5), (.13, 26.45)], 8)
                shaft(m, DARK, *e, [(.2, 24.3), (.2, 24.5)], 8)
                shaft(m, DARK, *e, [(.13, 26.45), (.23, 26.85)], 8)
            shaft(m, STONE, *(np.array(CENTRE) + f * 2.6), [(.95, 22.45), (.95, 22.55)], 8)
            bronze(m, *(np.array(CENTRE) + f * 2.75), 22.5, 2.3, 45 + 90 * k)
            o = np.array([np.cos(b), np.sin(b)])                # a panel on each side of the block
            e = Face(m, np.array(CENTRE) + o * 2.5, o)
            e.flat(TRIM, -1.9, 1.9, 21.65, 22.15, .03)
            Face(m, np.array(CENTRE) + o * 4.3, o).flat(TRIM, -3.8, 3.8, 18.6, 20.1, .03)
        bronze(m, x, y, 28.6, 2.4)
    for x0, x1, y0, h0, y1, h1, count in FLIGHTS:
        run, foot = (y1 - y0) / count, 12.9 if h1 < 16 else 15
        if far:
            m.face(PAVING, [(x0, y0, h0), (x0, y1, h1), (x1, y1, h1), (x1, y0, h0)], (0, 0, 1))
            m.face(PAVING, [(x0, y1, foot), (x1, y1, foot), (x1, y1, h1), (x0, y1, h1)], (0, -1, 0))
            m.face(PAVING, [(x0, y0, foot), (x1, y0, foot), (x1, y0, h0), (x0, y0, h0)], (0, 1, 0))
            for e, w in ((x0, -1), (x1, 1)):
                m.face(PAVING, [(e, y0, foot), (e, y1, foot), (e, y1, h1), (e, y0, h0)], (w, 0, 0))
        else:
            for i in range(count):                              # each step reaches down to the foot
                a, b, h = y0 + run * i, y0 + run * (i + 1), h0 + (h1 - h0) * (i + .3) / count
                m.hexa(PAVING, [(u, z, -v) for z in (foot, h) for u, v in ((x0, a), (x1, a), (x1, b), (x0, b))], (0,))
                m.face(STONE, [(x0, b + .12, h + .01), (x0, b, h + .01), (x1, b, h + .01), (x1, b + .12, h + .01)], (0, 0, 1))
        # A low wall at each side, so that nobody steps off the edge.
        for e, w in ((x0, -.4), (x1, .4)):
            a, b = sorted((e, e + w))
            m.hexa(PAVING, [(u, z, -v) for v, z in ((y0, foot), (y1, foot)) for u in (a, b)][:2] + [(b, foot, -y1), (a, foot, -y1)] +
                   [(a, h0 + .95, -y0), (b, h0 + .95, -y0), (b, h1 + .95, -y1), (a, h1 + .95, -y1)], (0,))
    m.save(FOLDER / f"exhibition-memorial{'-far' if far else ''}.glb", POINT)


if __name__ == "__main__":
    for simple in (False, True):
        hall(simple)
        exhibition(simple)
