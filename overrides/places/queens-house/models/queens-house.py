"""The Queen's House, Greenwich, with its terrace, curved stair and two colonnades.
OSM relation/15327162 v5 and its parts, way/238208211 v11 and way/1031315329 v12.
The plan is in a frame along the south front: u runs east, v north. y = 0 is the ground beside the road under the house.
Heights of the fronts are proportions of photos 01 and 16, where the house is 35.2 m wide in OSM. The floors, the lawn and
the roofs have the heights of the 1 m LiDAR survey. The survey does not show the chimneys, but photos up to 2024 do."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

POINT, ORIGIN, ANGLE = (538718, 177689), (538718, 177689), 29.66
JOINT = "stucco:joint"
MATERIALS = {"stucco": (0xF1EFE9, 0, .85), JOINT: (0xC9C5BB, 0, .9), "stone": (0xC2BCAE, 0, .85), "glass": (0x3C474F, .5, .15),
             "sash": (0xF6F4EE, 0, .7), "lead": (0x9AA0A5, 0, .85), "door": (0xB5802F, 0, .6), "dark": (0x47433D, 0, .8)}
FAR = {**MATERIALS, "pane": (0x5A6266, 0, .6)}
DEEP, LAWN = -4, -2.02
ROAD, WALK = .3, .55                                    # floors of the road under the house, just over the mapped paving, and of the colonnades
LEADS = 12.85                                          # the flat roof
STRING, LOGGIA, HEAD, CORNICE, PARAPET, TOP = 5.45, 5.6, 11.0, 11.95, 12.45, 13.46
WEST, EAST, SOUTH, NORTH = -16.79, 18.41, -18.1, 17.6
C = (WEST + EAST) / 2
MID = -.45                                             # the line of the road through the house
PLAN = s.Polygon([(WEST, SOUTH), (EAST, SOUTH), (EAST, -5.33), (18.87, -5.33), (18.87, 5.08), (EAST, 5.08), (EAST, NORTH),
                  (WEST, NORTH), (WEST, 5.07), (-17.27, 5.07), (-17.27, -5.35), (WEST, -5.35)])
COURTS = [s.box(-9.85, -5.27, -3.78, 3.7), s.box(4.66, -5.1, 10.58, 3.87)]
GATE, GATE_TOP = 1.95, 4.0
SIDES = {"N": ((1, 0), (0, 1)), "S": ((1, 0), (0, -1)), "E": ((0, 1), (1, 0)), "W": ((0, 1), (-1, 0))}
# The corners of each colonnade, and how far its columns stand from the house. The mapped paths across it, 3.0 and 50.5 m
# from the house in the west and 2.0 and 48.1 m in the east, pass midway between two columns.
WINGS = [((-17.27, 5.07), (-72.09, 4.61), (-17.27, -5.35), (-71.98, -5.84), [.35, *(3.0 + (np.arange(22) - .5) * 2.375)]),
         ((18.87, 5.10), (71.82, 5.51), (18.87, -5.33), (71.86, -5.34), 2.0 + (np.arange(22) - .5) * 2.426)]
STEP = [2.2, 29.25]                                    # centre of each curved stair, from the middle of the landing
MIDDLE, LANDING = 1.03, 28.5
STACKS = [(-10.6 + C, -12.0, 17.5), (10.6 + C, -12.0, 17.5), (-10.2 + C, 11.8, 17.5), (10.2 + C, 11.8, 17.5),
          (-12.9 + C, .2, 16.2), (12.9 + C, .2, 16.2)]
turn = np.array([[np.cos(np.radians(ANGLE)), -np.sin(np.radians(ANGLE))], [np.sin(np.radians(ANGLE)), np.cos(np.radians(ANGLE))]])


class House(Model):
    def xy(self, p):
        return np.asarray(p, float) @ turn.T + np.subtract(ORIGIN, POINT)

    def p(self, u, v, h):
        e, n = self.xy((u, v))
        return np.array([e, h, -n])

    def front(self, u, v, side):
        """A facade frame with s = 0 at (u, v). s runs along +u or +v, d out of the building."""
        along, out = (np.array(q, float) for q in SIDES[side])
        q = np.array([u, v], float)
        return Front(self, self.xy(q), self.xy(q + along), self.xy(q - 5 * out))

    def deck(self, name, shape, h, down=False):
        for g in s.get_parts(shape):
            for t in s.get_parts(s.constrained_delaunay_triangles(g)):
                f = [self.p(*q, h) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                self.add(name, [f[::-1] if down else f])

    def extrude(self, name, shape, y0, y1, top=None, bottom=True, lid=True):
        """A solid with a flat top, including any holes in its plan."""
        for g in s.get_parts(shape):
            g = s.geometry.polygon.orient(g)
            for ring in (g.exterior, *g.interiors):
                c = np.array(ring.coords)
                for a, b in zip(c, c[1:]):
                    A, B, D, E = self.p(*a, y0), self.p(*b, y0), self.p(*b, y1), self.p(*a, y1)
                    self.add(name, [[A, B, D], [A, D, E]])
            if lid:
                self.deck(top or name, g, y1)
            if bottom:
                self.deck(name, g, y0, True)

    def sweep(self, name, ring, profile):
        """Run a moulding round the plan with mitred corners."""
        c = np.array(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
        d = np.roll(c, -1, 0) - c
        n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
        k = n + np.roll(n, 1, 0)
        k /= (k * n).sum(1)[:, None]
        for i in range(len(c)):
            j = (i + 1) % len(c)
            for a, b in zip(profile, profile[1:]):
                A, B, D, E = (self.p(*(c[x] + q[0] * k[x]), q[1]) for x, q in ((i, a), (j, a), (j, b), (i, b)))
                self.add(name, [[A, B, D], [A, D, E]])

    def hip(self, u0, v0, u1, v1, y0, y1, iu, iv, name="lead"):
        """A roof with four slopes and a flat top, set in by iu and iv."""
        low = [self.p(u, v, y0) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        high = [self.p(u, v, y1) for u, v in ((u0 + iu, v0 + iv), (u1 - iu, v0 + iv), (u1 - iu, v1 - iv), (u0 + iu, v1 - iv))]
        for i in range(4):
            j = (i + 1) % 4
            self.add(name, [[low[i], low[j], high[j]], [low[i], high[j], high[i]]])
        self.add(name, [[high[0], high[1], high[2]], [high[0], high[2], high[3]]])


def flat(w, name, x0, x1, y0, y1, d):
    w.box(name, x0, x1, y0, y1, d - .01, d, (0, 1, 3, 4, 5))


def pane(w, x, y0, y1, half, d=-.2, cols=3, rows=5):
    """A white sash window. The shape is returned, to be cut from the wall."""
    flat(w, "glass", x - half, x + half, y0, y1, d)
    f = .08
    for x0, x1, a, b in ((x - half, x - half + f, y0, y1), (x + half - f, x + half, y0, y1),
                         (x - half + f, x + half - f, y0, y0 + f), (x - half + f, x + half - f, y1 - f, y1)):
        flat(w, "sash", x0, x1, a, b, d + .06)
    for k in range(1, cols):
        c = x - half + 2 * half * k / cols
        flat(w, "sash", c - .022, c + .022, y0 + f, y1 - f, d + .04)
    for k in range(1, rows):
        y = y0 + (y1 - y0) * k / rows
        flat(w, "sash", x - half + f, x + half - f, y - .022, y + .022, d + .045)
    return s.box(x - half, y0, x + half, y1)


def keys(w, x, h, half=.62, front=0, top=STRING - .2):
    """The splayed stones over a ground floor window. The middle one stands out."""
    k = half / .62
    for a, b, c, e, d in ((-.2, .2, .28, -.28, .11), (.22, .62, 1.0, .3, .05), (-.62, -.22, -.3, -1.0, .05)):
        w.relief("stucco", s.Polygon([(x + a * k, h), (x + b * k, h), (x + c * k, top), (x + e * k, top)]), front, front + d)


def blocks(w, x0, x1, y0, holes, y1=STRING - .1, step=.45, d=.012):
    """The channels between the ground floor blocks, thin and pale as in photo 16."""
    clear = s.union_all([h.buffer(.06, join_style="mitre") for h in holes]) if holes else s.Polygon()
    rows = np.arange(y0, y1, step)
    lines = [s.box(x0, y - .018, x1, y + .018) for y in rows]
    for k, y in enumerate(rows):
        for x in np.arange(x0 + (.65 if k % 2 else 1.3), x1 - .2, 1.3):
            lines.append(s.box(x - .016, y + .018, x + .016, min(y + step - .018, y1)))
    for q in lines:
        for g in s.get_parts(q.difference(clear)):
            if g.area > .002:
                a, b, c, e = g.bounds
                if (c - a) * (e - b) < g.area * 1.01:
                    flat(w, JOINT, a, c, b, e, d)


def upper(w, x, balusters=False, d=0, half=.6, y0=7.0, y1=9.6):
    """A first floor window in a stone frame, with a flat hood and sometimes a row of balusters under the sill."""
    hole = pane(w, x, y0, y1, half, d - .2)
    w.surround("stone", hole, .24, d, d + .09, False)
    w.cornice("stone", x - half - .42, x + half + .42, y1 + .3, y1 + .58, .3, d)
    w.box("stone", x - half - .34, x + half + .34, y0 - .12, y0, d, d + .17, (4,))
    if balusters:
        flat(w, JOINT, x - half - .24, x + half + .24, 5.8, y0 - .12, d + .02)
        for q in (-1, 1):
            w.box("stone", *sorted((x + q * (half - .02), x + q * (half + .24))), 5.75, y0 - .12, d, d + .1, (4,))
        for k in range(6):
            w.lathe("stone", x + (k - 2.5) * .19, d + .05, [(.05, 5.8), (.075, 6.15), (.035, y0 - .12)], 4)
    return hole


def balustrade(w, x0, x1, d, piers, y0=PARAPET, y1=TOP, deep=.16, pitch=.5):
    """Stone balusters between piers."""
    t = y1 - y0
    for x in piers:
        w.box("stone", x - .3, x + .3, y0, y1 + .05, d - deep - .06, d + deep + .06, (0,))
    edges = [x0, *[q for x in sorted(piers) for q in (x - .3, x + .3)], x1]
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < .25:
            continue
        w.box("stone", a, b, y1 - .17, y1, d - deep, d + deep, (3, 5))
        w.box("stone", a, b, y0, y0 + .12, d - deep, d + deep, (0, 3, 5))
        n = max(1, round((b - a) / pitch))
        for k in range(n):
            w.lathe("stone", a + (k + .5) * (b - a) / n, d, [(.09, y0 + .12), (.13, y0 + .36 * t), (.06, y1 - .17)], 4)


def pipe(w, x):
    """A rainwater pipe with its head."""
    w.box("dark", x - .06, x + .06, 0, 10.7, .04, .16, (0, 4))
    w.box("dark", x - .16, x + .16, 10.7, 11.2, .02, .3)
    for y in (1.5, 3.5, 5.7, 7.7, 9.5):
        w.box("dark", x - .12, x + .12, y, y + .12, .02, .2, (4,))


def ionic(w, x, d, y0, y1, r):
    w.box("stone", x - 1.4 * r, x + 1.4 * r, y0, y0 + .18, d - 1.4 * r, d + 1.4 * r, (0,))
    w.lathe("stone", x, d, [(1.3 * r, y0 + .18), (1.3 * r, y0 + .3), (r, y0 + .42), (.97 * r, y0 + 2), (.84 * r, y1 - .42)], 12)
    w.box("stone", x - 1.35 * r, x + 1.35 * r, y1 - .13, y1, d - 1.2 * r, d + 1.2 * r, (1,))
    w.box("stone", x - 1.1 * r, x + 1.1 * r, y1 - .42, y1 - .12, d - .95 * r, d + .95 * r)
    for q in (-1, 1):
        curl = s.Point(x + q * 1.15 * r, y1 - .3).buffer(.52 * r, quad_segs=2)
        w.relief("stone", curl, d - 1.1 * r, d + 1.1 * r)


def south(m):
    w = m.front(C, SOUTH, "S")
    H, d = EAST - C, .14                               # the middle five bays stand slightly forward
    holes = []
    for x in (-14.4, -9.15, 9.15, 14.4):
        holes.append(pane(w, x, 1.15, 4.4, .62, rows=6))
        keys(w, x, 4.4)
        holes.append(upper(w, x, True))
        w.box("stucco", x - .75, x + .75, 1.03, 1.15, 0, .08, (4,))
    m1 = [pane(w, x, 1.15, 4.4, .6, d - .2, rows=6) for x in (-4.95, -2.55, 2.55, 4.95)]
    for x in (-4.95, -2.55, 0, 2.55, 4.95):
        keys(w, x, 4.4, .62 if x else .85, d)
    m1.append(s.box(-.87, .35, .87, 4.4))
    pane(w, 0, 3.1, 4.4, .87, d - .2, 4, 2)
    for q in (-1, 1):                                  # glazed double doors
        flat(w, "sash", *sorted((q * .02, q * .87)), .35, 1.25, d - .16)
        pane(w, q * .445, 1.25, 3.1, .425, d - .2, 2, 4)
    w.box("stone", -1.3, 1.3, DEEP, .35, -.3, .75, (0, 4))
    w.box("stone", -1.6, 1.6, DEEP, .18, -.3, 1.1, (0, 4))
    open_ = s.box(-6.45, LOGGIA - .1, 6.45, HEAD)
    w.relief("stucco", s.box(-H, DEEP, -6.75, CORNICE).difference(s.union_all(holes)), -.25, 0, "holes")
    w.relief("stucco", s.box(6.75, DEEP, H, CORNICE).difference(s.union_all(holes)), -.25, 0, "holes")
    w.relief("stucco", s.box(-6.75, DEEP, 6.75, CORNICE).difference(s.union_all([open_, *m1])), -.2, d, "holes")
    for q in (-1, 1):
        w.box("stucco", *sorted((q * 6.7, q * 6.75)), DEEP, CORNICE, -.1, d, (0, 1, 4))
        blocks(w, *sorted((q * 6.75, q * H)), .5, holes)
        pipe(w, q * 6.95)
    blocks(w, -6.7, 6.7, .5, m1, d=d + .012)
    w.box("stucco", -H, H, DEEP, .45, 0, d + .06, (0, 4))
    w.box("stone", -H, H, STRING - .1, STRING + .15, 0, .1, (4,))
    w.box("stone", -6.8, 6.8, STRING - .1, LOGGIA + .02, 0, d + .16, (4,))
    # The loggia: a deep porch behind six columns, with doors on three sides.
    back = -4.0
    m.deck("stone", s.box(C - 6.45, SOUTH - .1, C + 6.45, SOUTH + 4), LOGGIA)
    m.deck("stucco", s.box(C - 6.45, SOUTH - .1, C + 6.45, SOUTH + 4), HEAD, True)
    bays = [pane(w, x, 7.05, 9.6, .62, back - .15, 4, 5) for x in (-4.95, -2.6, 2.6, 4.95)]
    for b in bays:
        w.surround("stone", b, .2, back, back + .08)
    w.relief("stucco", s.box(-6.45, LOGGIA, 6.45, HEAD).difference(s.union_all(bays)), back - .2, back, "holes")
    door(w, 0, LOGGIA, back)
    for q, side in ((-1, "E"), (1, "W")):
        r = m.front(C + q * 6.45, SOUTH + 2, side)
        r.relief("stucco", s.box(-2.1, LOGGIA, 2, HEAD), 0, 0, "none")
        door(r, 0, LOGGIA, 0)
    for x in (-6.05, -3.75, -1.42, 1.42, 3.75, 6.05):
        ionic(w, x, -.28, LOGGIA, HEAD, .36)
    for a, b in zip((-6.05, -3.75, -1.42, 1.42, 3.75), (-3.75, -1.42, 1.42, 3.75, 6.05)):
        balustrade(w, a + .36, b - .36, -.28, [], LOGGIA + .1, 6.85, .11, .3)
    balustrade(w, -H + .1, H - .1, .02, [-H + .3, -14.4 + 2.1, -9.7, -6.5, -3.75, -1.42, 1.42, 3.75, 6.5, 9.7, 14.4 - 2.1, H - .3])


def door(w, x, y, d):
    """A tall door with a broken pediment on brackets."""
    flat(w, "door", x - .6, x + .6, y, y + 3.0, d + .03)
    flat(w, "dark", x - .02, x + .02, y, y + 3.0, d + .045)
    w.surround("stone", s.box(x - .6, y, x + .6, y + 3.0), .24, d, d + .14, False)
    w.box("stone", x - 1.15, x + 1.15, y + 3.5, y + 3.65, d, d + .42, (4,))
    for q in (-1, 1):
        w.relief("stone", s.Polygon([(x + q * 1.15, y + 3.65), (x + q * .3, y + 4.15), (x + q * .3, y + 3.97), (x + q * .85, y + 3.65)]), d, d + .4)
        w.box("stone", *sorted((x + q * .87, x + q * 1.05)), y + 2.8, y + 3.5, d, d + .3, (4,))
    w.bump("stone", x, y + 3.95, .24, d + .02, .25)


def north(m):
    w = m.front(C, NORTH, "N")
    H, d = EAST - C, .14
    holes, mids = [], []
    for x in (-14.3, -9.0, 9.0, 14.3):
        holes.append(pane(w, x, 1.15, 4.4, .62, rows=6))
        keys(w, x, 4.4)
        holes.append(upper(w, x))
    for x in (-4.25, 4.25):
        mids.append(pane(w, x, 1.15, 4.4, .8, d - .2, 4, 6))
        keys(w, x, 4.4, .8, d)
        mids.append(upper(w, x, d=d))
    mids.append(s.box(-.82, .32, .82, 4.4))
    pane(w, 0, .32, 4.4, .82, d - .2, 4, 6)
    keys(w, 0, 4.4, .82, d)
    arch = w.opening(0, .66, 6.95, 9.75, True, 10)      # the round-headed window in the middle
    w.window(arch, d - .2, 3, 5, .045, .08)
    w.relief("stone", w.opening(0, .92, 6.95, 10.01, True, 10).difference(arch), d, d + .1)
    w.box("stone", -1.0, 1.0, 6.83, 6.95, d, d + .2, (4,))
    for k in range(6):
        w.lathe("stone", (k - 2.5) * .22, d + .06, [(.06, 5.75), (.085, 6.15), (.04, 6.83)], 4)
    w.box("stone", -.55, .55, 10.3, 10.85, d, d + .06, (4,))
    mids.append(arch)
    for q in (-1, 1):
        w.relief("stucco", s.box(*sorted((q * 6.65, q * H))[:1], DEEP, sorted((q * 6.65, q * H))[1], CORNICE).difference(s.union_all(holes)), -.25, 0, "holes")
        blocks(w, *sorted((q * 6.65, q * H)), .5, holes)
        w.box("stucco", *sorted((q * 6.6, q * 6.65)), DEEP, CORNICE, -.1, d, (0, 1, 4))
        pipe(w, q * 6.85)
    w.relief("stucco", s.box(-6.65, DEEP, 6.65, CORNICE).difference(s.union_all(mids)), -.2, d, "holes")
    blocks(w, -6.6, 6.6, .5, mids, d=d + .012)
    w.box("stone", -H, H, STRING - .1, STRING + .15, 0, .1, (4,))
    w.box("stone", -6.7, 6.7, STRING - .1, STRING + .15, 0, d + .1, (4,))
    balustrade(w, -H + .1, H - .1, .02, [-H + .3, -11.9, -9.2, -6.5, -2.2, 2.2, 6.5, 9.2, 11.9, H - .3])


def side(m, u, bow, name):
    """The west and east sides. The middle part stands forward over the colonnade (photos 06, 15 and 18)."""
    w, b = m.front(u, 0, name), m.front(bow, 0, name)
    for v0, v1, xs in ((SOUTH, -5.34, (-15.2, -9.4)), (5.07, NORTH, (9.2, 14.9))):
        holes = []
        for x in xs:
            holes += [pane(w, x, 1.15, 4.4, .62, rows=6), upper(w, x)]
            keys(w, x, 4.4)
        w.relief("stucco", s.box(v0, DEEP, v1, CORNICE).difference(s.union_all(holes)), -.25, 0, "holes")
        blocks(w, v0, v1, .5, holes)
        w.box("stucco", v0, v1, DEEP, .45, 0, .08, (0, 4))
        w.box("stone", v0, v1, STRING - .1, STRING + .15, 0, .1, (4,))
        pipe(w, v1 - .3 if v0 == SOUTH else v0 + .3)
    gate = b.opening(MID, GATE, DEEP, GATE_TOP, True, 12)
    ups = [upper(b, x) for x in (-3.4, 0, 3.4)]
    b.relief("stucco", s.box(-5.35, DEEP, 5.07, CORNICE).difference(s.union_all([gate, *ups])), -.25, 0, "holes")
    b.relief("stucco", b.opening(MID, GATE + .3, 2, GATE_TOP + .3, True, 12).difference(gate), 0, .08)
    b.box("stone", -5.35, 5.07, STRING - .1, STRING + .15, 0, .1, (4,))
    blocks(b, -5.35, 5.07, .5, [gate, s.box(MID - GATE - .3, 0, MID + GATE + .3, GATE_TOP + .3)], 4.7)
    for v, face in ((-5.35, "S"), (5.07, "N")):        # the short returns
        r = m.front(min(u, bow), v, face)
        r.relief("stucco", s.box(0, DEEP, abs(u - bow), CORNICE), 0, 0, "none")
    # The parapet is a plain panelled wall here, not a balustrade.
    for f, v0, v1 in ((w, SOUTH, -5.35), (b, -5.35, 5.07), (w, 5.07, NORTH)):
        f.box("stucco", v0, v1, PARAPET, TOP - .12, -.3, .02, (0, 3, 5))
        f.box("stone", v0, v1, TOP - .12, TOP, -.34, .08)
        n = round((v1 - v0) / 2.6)
        for k in range(n + 1):
            x = v0 + .2 + (v1 - v0 - .4) * k / n
            f.box("stucco", x - .2, x + .2, PARAPET, TOP - .12, 0, .08, (0, 1, 4))


def chimney(m, u, v, y1):
    """A cluster of shafts with fluted sides and a spreading stone cap (photo 01)."""
    wide, deep = (1.15, .85) if y1 > 17 else (.8, .65)
    body = s.Polygon([(-wide, -deep * .55), (-wide * .72, -deep * .55), (-wide * .72, -deep), (wide * .72, -deep), (wide * .72, -deep * .55), (wide, -deep * .55),
                      (wide, deep * .55), (wide * .72, deep * .55), (wide * .72, deep), (-wide * .72, deep), (-wide * .72, deep * .55), (-wide, deep * .55)])
    at = lambda k: s.affinity.translate(s.affinity.scale(body, k, k, origin=(0, 0)), u, v)
    m.extrude("stucco", at(1), 12, y1 - .5, bottom=False)
    m.extrude("stone", at(1.14), y1 - .55, y1 - .38)
    c = np.array(s.geometry.polygon.orient(at(1.2)).exterior.coords)
    e = np.array(s.geometry.polygon.orient(at(.8)).exterior.coords)
    for a, b, p, q in zip(c, c[1:], e, e[1:]):
        A, B, D, E = m.p(*a, y1 - .38), m.p(*b, y1 - .38), m.p(*q, y1), m.p(*p, y1)
        m.add("stone", [[A, B, D], [A, D, E]])
    m.deck("stone", at(1.2), y1 - .38, True)
    m.deck("stone", at(.8), y1)
    for q, f in ((-1, "S"), (1, "N")):
        w = m.front(u, v + q * deep, f)
        for x in (-.45 * wide, .45 * wide):
            w.box("stucco", x - .1, x + .1, 12, y1 - .55, 0, .07, (0, 1, 4))


def roofs(m, plain=False):
    m.deck("lead", PLAN.difference(s.union_all(COURTS)), 12.3)
    m.extrude("lead", PLAN.buffer(-.8, join_style="mitre").difference(s.union_all(COURTS)), 12.3, LEADS, bottom=False)
    m.hip(C - 7.4, 4.6, C + 7.4, 17, LEADS, 14.65, 6.2, 4.0)
    m.hip(C - 5.2, -15.5, C + 5.2, -6.5, LEADS, 13.2, 4.2, 3.6)
    if plain:
        return
    for q in (-1, 1):
        for v0, v1 in ((-16.5, -6.5), (6.5, 16)):
            u = C + q * 14.2
            m.hip(u - 2, v0, u + 2, v1, LEADS, 13.05, 1.9, 1.9)
    for court in COURTS:                               # low walls round the two wells
        m.extrude("stucco", court.buffer(.35, join_style="mitre").difference(court), 12.2, LEADS + .3, "stone", False)


def inside(m):
    """The two open wells and the way under the house."""
    for court in COURTS:
        u0, v0, u1, v1 = court.bounds
        for u, v, f, half in ((u0, 0, "E", None), (u1, 0, "W", None), ((u0 + u1) / 2, v0, "N", 1), ((u0 + u1) / 2, v1, "S", 1)):
            w = m.front(u, v, f)
            if half:
                holes = [pane(w, x, *y, .55) for x in (-1.5, 1.5) for y in ((1.15, 4.2), (7.0, 9.6))]
                shape = s.box(-(u1 - u0) / 2, DEEP, (u1 - u0) / 2, LEADS)
            else:
                holes = [w.opening(MID, GATE, DEEP, GATE_TOP, True, 12), *[pane(w, x, 7.0, 9.6, .55) for x in (-2.6, 1.7)]]
                shape = s.box(v0, DEEP, v1, LEADS)
            w.relief("stucco", shape.difference(s.union_all(holes)), -.2, 0, "holes")
    for u0, u1 in ((-17.27, -9.85), (-3.78, 4.66), (10.58, 18.87)):
        w = m.front(u0, 0, "W")
        w.reveal("stucco", w.opening(MID, GATE, DEEP, GATE_TOP, True, 12), u0 - u1, 0)


def paving(m, far=False):
    """The floor of the road under the house, with three steps up to the colonnade at each end (photo 22)."""
    m.extrude("stone", s.box(-17.3, MID - GATE, 18.9, MID + GATE), DEEP, ROAD, bottom=False)
    for u, k in ((-17.27, 1), (18.87, -1)):
        for i in (1.5,) if far else (1, 2):
            m.extrude("stone", s.box(min(u, u + k * i * .32), MID - GATE, max(u, u + k * i * .32), MID + GATE), ROAD, WALK - (WALK - ROAD) * i / 3, bottom=False)
    for c in () if far else COURTS:
        m.extrude("stone", c.difference(s.box(-20, MID - GATE, 20, MID + GATE)), DEEP, ROAD, bottom=False)


def wing(m, ends, far=False):
    """One colonnade: pairs of Tuscan columns, a boarded ceiling, a low lead roof and steps down to the north."""
    h = WALK - .04                                     # heights below count from just under the floor
    n0, n1, s0, s1 = (np.array(p) for p in ends[:4])
    line = lambda a, b, t: a + (b - a) * t
    # Along the house first, t runs from the house to the far end.
    plan = lambda k0, k1: s.Polygon([line(s0, n0, k0), line(s1, n1, k0), line(s1, n1, k1), line(s0, n0, k1)])
    m.extrude("stone", plan(0, 1), DEEP, WALK, bottom=False)
    deep = np.linalg.norm(n0 - s0)
    for k in range(1, 7):                              # seven risers
        if not far:
            m.extrude("stone", plan(.99, 1 + k * .34 / deep), DEEP, WALK - k * .155, bottom=False)
            a, b = (line(e0, e1, 1 + (k - 1) * .34 / deep + .0015) for e0, e1 in ((s0, n0), (s1, n1)))
            a, b = (a, b) if a[0] > b[0] else (b, a)          # the shadow under each nosing
            y = WALK - (k - 1) * .155
            A, B, D, E = m.p(*a, y - .06), m.p(*b, y - .06), m.p(*b, y - .02), m.p(*a, y - .02)
            m.add("dark", [[A, B, D], [A, D, E]])
    if far:
        ramp = [m.p(*q, y) for q, y in ((n0, WALK), (n1, WALK), (line(s1, n1, 1 + 2.1 / deep), WALK - 1.09), (line(s0, n0, 1 + 2.1 / deep), WALK - 1.09))]
        low = [q * [1, 0, 1] + [0, DEEP, 0] for q in ramp]
        m.hexa("stone", low + ramp)
    r = .55 / deep
    m.extrude("stucco", plan(.02, .98), h + (4.15 if far else 4.55), h + 5.15, "lead")
    if not far:
        for a, b in ((.015, .015 + 2 * r), (.985 - 2 * r, .985)):   # the beams over each row
            m.extrude("stucco", plan(a, b), h + 4.12, h + 4.6)
        for a, b in ((-.012, .02), (.98, 1.012)):
            m.extrude("stucco", plan(a, b), h + 4.98, h + 5.15, "lead")
    q0, q1 = (line(s0, n0, .5), line(s1, n1, .5))
    A, B, D, E = (m.p(*q, h + 5.15) for q in (line(s0, n0, -.012), line(s1, n1, -.012), line(s1, n1, 1.012), line(s0, n0, 1.012)))
    R, T = m.p(*q0, h + 5.69), m.p(*q1, h + 5.69)
    for t in ([A, B, T], [A, T, R], [D, E, R], [D, R, T], [B, D, T], [E, A, R]):
        up = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
        out = (np.mean(t, 0) - (A + B + D + E) / 4) * [1, 0, 1] + [0, 9, 0]
        m.add("lead", [t if up @ out > 0 else t[::-1]])
    for a, b, k in ((s0, s1, .015 + r), (n0, n1, .985 - r)):
        for t in np.array(ends[4]) / np.linalg.norm(b - a):
            c = line(line(s0, n0, k), line(s1, n1, k), t)
            w = m.front(*c, "S")
            if far:
                w.box("stone", -.28, .28, h, h + 4.2, -.28, .28, (0, 1))
                continue
            w.box("stone", -.45, .45, h + .02, h + .16, -.45, .45, (0,))
            w.lathe("stone", 0, 0, [(.45, h + .16), (.335, h + .38), (.275, h + 3.78), (.4, h + 4.0)], 10)
            w.box("stone", -.42, .42, h + 4.0, h + 4.14, -.42, .42, (1,))
    if far:
        return
    for t in (.17, .5, .83):                           # hanging lanterns
        w = m.front(*line(line(s0, n0, .5), line(s1, n1, .5), t), "S")
        w.lathe("dark", 0, 0, [(.05, h + 3.72), (.05, h + 4.6)], 3)
        w.lathe("glass", 0, 0, [(.1, h + 3.1), (.17, h + 3.55)], 6)
        w.lathe("dark", 0, 0, [(.2, h + 3.55), (.08, h + 3.72), (.04, h + 3.8)], 6)


def arc(q, r, a):
    return MIDDLE + q * (STEP[0] + r * np.cos(a)), STEP[1] + r * np.sin(a)


def terrace(m, far=False):
    """The raised terrace to the north, its landing and the two curved flights (photos 12, 20, 25 and 45)."""
    front, floor = 25.9, .3
    body = s.box(WEST + .05, NORTH, EAST - .05, front)
    land = s.box(MIDDLE - 2.26, front - .1, MIDDLE + 2.26, LANDING)
    m.extrude("stucco", body, DEEP, floor, "stone", False)
    m.extrude("stucco", land, DEEP, floor, "stone", False)
    n = 5 if far else 14
    a = np.linspace(-np.pi / 2, np.radians(84), n + 1)
    drop = (floor - LAWN) / 14
    level = lambda t: floor - (floor - LAWN) * (t + np.pi / 2) / (a[-1] + np.pi / 2)
    for q in (-1, 1):
        for i in range(n):
            quad = [arc(q, r, t) for r, t in ((1.45, a[i]), (3.3, a[i]), (3.3, a[i + 1]), (1.45, a[i + 1]))]
            if far:
                h = [level(a[i]), level(a[i]), level(a[i + 1]), level(a[i + 1])]
                m.hexa("stone", [m.p(*p, DEEP) for p in quad] + [m.p(*p, y) for p, y in zip(quad, h)])
            else:
                m.extrude("stone", s.Polygon(quad), DEEP, floor - drop * (i + 1), bottom=False)
        for r, thick in ((1.45, .28), (3.3, .32)):       # sloping parapets on both sides of each flight
            k = (3 if r < 2 else 5) if far else (9 if r < 2 else 16)
            start = np.radians(-62) if r < 2 else -np.pi / 2
            t = np.linspace(start, a[-1], k + 1)
            thick = max(thick, .5) if far else thick
            def bar(name, i, lo, hi, w):
                q0 = [arc(q, r + z, x) for z, x in ((-w / 2, t[i]), (w / 2, t[i]), (w / 2, t[i + 1]), (-w / 2, t[i + 1]))]
                y = [level(t[i]), level(t[i]), level(t[i + 1]), level(t[i + 1])]
                m.hexa(name, [m.p(*p, DEEP if lo is None else z + lo) for p, z in zip(q0, y)] + [m.p(*p, z + hi) for p, z in zip(q0, y)])
            for i in range(k):
                if far:
                    bar("stone", i, None, 1.0, thick)
                    continue
                bar("stone", i, None, .16, thick)
                bar("stone", i, .84, 1.0, thick + .04)
                for f in (.25, .75):
                    x = t[i] + (t[i + 1] - t[i]) * f
                    w = m.front(*arc(q, r, x), "N")
                    y = level(x)
                    w.lathe("stone", 0, 0, [(.09, y + .1), (.125, y + .38), (.06, y + .87)], 4)
            if not far:
                for x in (t[0], t[-1]) if r < 2 else (t[len(t) // 2], t[-1]):
                    u, v = arc(q, r, x)
                    m.extrude("stone", s.box(u - .27, v - .27, u + .27, v + .27), DEEP, level(x) + 1.12, bottom=False)
    w = m.front(MIDDLE, LANDING, "N")
    f = m.front(MIDDLE, front, "N")
    if far:
        for x0, x1 in ((WEST - MIDDLE + .05, -2.26), (2.26, EAST - MIDDLE - .05)):
            f.box("stone", x0, x1, floor - .1, floor + 1, -.5, 0)
        w.box("stone", -2.26, 2.26, floor - .1, floor + 1, -.5, 0)
        w.box("dark", -.55, .55, LAWN, LAWN + 1.6, 0, .06, (0, 1, 3, 4, 5))
        for u, g in ((WEST + .05, "W"), (EAST - .05, "E")):
            m.front(u, 0, g).box("stone", NORTH + .1, front, floor - .1, floor + 1, -.5, 0)
        return
    left, right = WEST - MIDDLE + .3, EAST - MIDDLE - .3
    balustrade(f, left, -2.0, -.2, [left, -14.2, -10.6, -7.0, -3.9], floor, floor + 1, .13)
    balustrade(f, 2.0, right, -.2, [3.9, 7.0, 10.6, 14.2, right], floor, floor + 1, .13)
    f.box("stone", WEST - MIDDLE + .05, -2.26, floor - .28, floor, -.4, .08)
    f.box("stone", 2.26, EAST - MIDDLE - .05, floor - .28, floor, -.4, .08)
    for u, g in ((WEST + .05, "W"), (EAST - .05, "E")):
        r = m.front(u, 0, g)
        balustrade(r, NORTH + .1, front - .5, -.2, [21.7], floor, floor + 1, .13)
        r.box("stone", NORTH, front, floor - .28, floor, -.4, .08)
    # The landing over the undercroft door.
    balustrade(w, -2.26, 2.26, -.2, [-1.98, 1.98], floor, floor + 1, .13, .3)
    w.box("stone", -2.3, 2.3, floor - .28, floor, -.4, .08)
    hole = w.opening(0, .62, DEEP, LAWN + 1.72, True, 8)
    w.relief("dark", hole, .02, .02, "none")
    w.relief("stone", w.opening(0, .85, LAWN, LAWN + 1.93, True, 8).difference(hole), 0, .12)
    w.relief("stone", s.Polygon([(-.15, LAWN + 1.7), (.15, LAWN + 1.7), (.24, floor - .28), (-.24, floor - .28)]), 0, .2)
    for q in (-1, 1):
        w.box("stone", *sorted((q * 1.6, q * 2.28)), DEEP, floor - .28, 0, .1, (0, 1, 4))
    for u in (-10.5 + C, 10.5 + C):                     # two lamps on the terrace
        g = m.front(u - 4 * np.sign(u - C) * -1, front - .2, "N")
        g.lathe("dark", 0, 0, [(.05, floor + 1), (.04, floor + 2.2), (.16, floor + 2.3), (.22, floor + 2.8), (.03, floor + 3.05)], 5)


def full():
    m = House(MATERIALS)
    south(m)
    north(m)
    side(m, WEST, -17.27, "W")
    side(m, EAST, 18.87, "E")
    ring = list(PLAN.exterior.coords)[:-1]
    m.sweep("stone", ring, [(0, 11.35), (.1, 11.4), (.1, 11.5), (.18, 11.52), (.18, 11.68), (.42, 11.74), (.42, 11.84), (.5, CORNICE), (.12, 12.0), (.12, PARAPET), (-.35, PARAPET)])
    w = [m.front(C, SOUTH, "S"), m.front(C, NORTH, "N")]
    for f in w:                                         # small blocks under the cornice
        f.row("stone", -17.4, 17.4, .5, .25, 11.52, 11.68, .16, .3)
    inside(m)
    roofs(m)
    paving(m)
    for c in STACKS:
        chimney(m, *c)
    for ends in WINGS:
        wing(m, ends)
    terrace(m)
    return m


def far():
    m = House(FAR)
    courts = s.union_all(COURTS)
    porch = s.box(C - 6.45, SOUTH - 1, C + 6.45, SOUTH + 4)
    solid = PLAN.difference(courts)
    m.extrude("stucco", solid.difference(s.box(-20, MID - GATE, 20, MID + GATE)), DEEP, GATE_TOP, bottom=False, lid=False)
    m.extrude("stucco", solid, GATE_TOP, LOGGIA)
    m.extrude("stucco", solid.difference(porch), LOGGIA, HEAD, bottom=False, lid=False)
    m.extrude("stucco", solid, HEAD, 11.6, lid=False)
    grown = PLAN.buffer(.4, join_style="mitre").difference(courts)
    m.extrude("stone", grown, 11.6, CORNICE)
    rim = PLAN.difference(PLAN.buffer(-.5, join_style="mitre"))
    m.extrude("stone", rim, CORNICE, TOP)
    roofs(m, True)
    paving(m, True)
    for u, v, y in STACKS:
        a, b = (1.2, .9) if y > 17 else (.85, .7)
        m.extrude("stucco", s.box(u - a, v - b, u + a, v + b), 12, y, "stone", False)
    rows = ((1.15, 4.4), (7.0, 9.6))
    def quads(w, xs, rows, half=.6, d=.04, name="pane"):
        for x in xs:
            for y0, y1 in rows:
                flat(w, name, x - half, x + half, y0, y1, d)
    w = m.front(C, SOUTH, "S")
    quads(w, (-14.4, -9.15, 9.15, 14.4), rows)
    quads(w, (-4.95, -2.55, 0, 2.55, 4.95), rows[:1])
    quads(w, (-4.95, -2.6, 2.6, 4.95), rows[1:], .62, -3.95)
    quads(w, (0,), ((LOGGIA, 8.6),), .6, -3.95, "door")
    for f in (w, m.front(C, NORTH, "N")):
        flat(f, "stone", WEST - C, EAST - C, STRING - .1, STRING + .15, .05)
    for x in (-6.05, -3.75, -1.42, 1.42, 3.75, 6.05):
        w.box("stone", x - .33, x + .33, LOGGIA, HEAD, -.62, 0, (0, 1))
    w.box("stone", -6.45, 6.45, LOGGIA, 6.85, -.55, -.05, (0,))
    quads(m.front(C, NORTH, "N"), (-14.3, -9, -4.25, 0, 4.25, 9, 14.3), rows, .65)
    for u, bow, f in ((WEST, -17.27, "W"), (EAST, 18.87, "E")):
        quads(m.front(u, 0, f), (-15.2, -9.4, 9.2, 14.9), rows)
        quads(m.front(bow, 0, f), (-3.4, 0, 3.4), rows[1:])
    for ends in WINGS:
        wing(m, ends, True)
    terrace(m, True)
    return m


def save(m, path):
    """Drop empty triangles, then write the file."""
    for name, parts in m.tris.items():
        if parts:
            t = np.concatenate(parts)
            r = t.round(3)
            m.tris[name] = [t[np.linalg.norm(np.cross(r[:, 1] - r[:, 0], r[:, 2] - r[:, 0]), axis=1) > 1e-6]]
    m.save(path)


if __name__ == "__main__":
    here = Path(__file__)
    save(full(), here.with_name("queens-house.glb"))
    save(far(), here.with_name("queens-house-far.glb"))
