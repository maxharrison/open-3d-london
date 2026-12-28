"""Admiralty Arch. Both fronts are hollow curves: circles of 25.2 and 26 m, fitted to OSM within 0.4 m. Seen from its
middle, each has three arches, a block with a small arch, and a wing of six bays, on either side.

Heights are above the road under the arches, 7.5 m above sea level. The roofs come from the survey, the rest from the
photo that looks at the middle from The Mall."""

from pathlib import Path

import numpy as np
import shapely as s
from fronts import Arc, Straight, balusters, cover, face, finish, frame, moulding, segment, tunnel, window
from kit import Model
from shapely.affinity import scale

HERE = Path(__file__).parent
POINT = np.array([529966, 180303])
# The plan: x from the middle of the circle on The Mall to that on the square, y to the left.
ORIGIN, TURN = np.array([529945.86, 180287.78]), 39.75
# Where y = 0 of the file lies above sea level, as the build sets it.
LEVEL = 7.19
DEEP = -4.5
COLOURS = {"stone": (0xa9a395, 0, .85), "trim": (0xaea99c, 0, .85), "glass": (0x5b666b, 0, .1), "sash": (0xc9c8c2, 0, .6),
           "iron": (0x1c1e1f, .3, .5), "roof": (0x7d7f7e, 0, .8), "dark": (0x35332f, 0, .9), "stone:shade": (0x827d71, 0, .9)}
CORNICE, STRING, TOP, ATTIC = 13.3, 16, 18.5, 21.7


class Side:
    """The measures of a front: the ends of its middle bay, of its arches, of its block and of its wing, along s."""
    def __init__(self, centre, radius, angle, ends, block, left):
        self.centre, self.radius, self.angle, self.ends, self.block, self.left = centre, radius, angle, ends, block, left

    def front(self, m, step=1.3):
        return Arc(m, self.centre, self.radius, self.angle, step=step)


MALL = Side((0, 0), 25.2, -3.55, (3.83, 11.13, 17.1, 33.4), 1.1, 2)
SQUARE = Side((60.85, 0), 26.05, 185.35, (3.77, 10.73, 16.14, 32.2), .65, 3)
# The other sides, anticlockwise: from The Mall round the south to the square, and round the north back to The Mall.
# They start and end where the curved fronts do, so that no gap is left at the corners.
SOUTH = [(4.6, -24.78), (3.4, -31), (4, -31.6), (45.9, -51.9), (50.4, -50), (58.7, -30.6), (54.62, -25.3)]
NORTH = [(50.04, 23.7), (50.2, 25.2), (47.3, 28.4), (34.8, 41.3), (31, 45.7), (29.6, 45.1), (10.6, 30), (9, 29.9), (7.62, 24.02)]
COURT = [(38.9, -28.3), (43.1, -30.2), (44.6, -31.2), (45.3, -33), (45.1, -34.7), (43.6, -36.7), (41.3, -37.1), (35.9, -34.8), (36.6, -31.5), (37.6, -31)]
# Where the roof is higher behind the wings, from the parts in OSM and the survey.
HIGH = [([(17.8, -17.4), (22.8, -20.7), (26.2, -19.4), (34, -23), (34, -28.6), (32, -29.6), (33, -31.6), (38.6, -30.5), (38.6, -26), (35.8, -23.2), (37, -20.4), (41, -17.6)], 21.8),
        ([(20.6, 14.2), (24.4, 18), (25.2, 17.8), (28.2, 20), (31, 17.5), (39, 15)], 20.4)]
CHIMNEYS = [(34, -39.5, 1), (28.3, -34, 1), (47, -42, 1), (48.6, -35.5, 1), (50, -29, 1), (20, -24.2, 1), (36.5, 22.5, 1), (24.5, 23.5, 1), (28.5, 28.5, 1), (20.5, 30.5, 1), (26, 36, 1)]
# Low walls in front of the wings, with the height of the ground at each point.
LOW = [[(17, 15.4, -.5), (14, 18.7, -.5), (10.3, 21.3, -.4), (6.7, 22.6, -.3)], [(2.6, -23.1, -.7), (6.1, -22.2, -.6), (10.5, -20.2, -.5), (14.5, -17.6, -.3), (15.7, -15.5, -.1)],
       [(43.4, -14, 0), (43.8, -16.8, -.5), (46.4, -19, -.6), (49.8, -21.3, -.8), (53.9, -22.9, -.9), (55.8, -23.5, -.9)], [(51.2, 23.5, .7), (50.6, 21.9, .7), (47.2, 19.9, .5), (44.5, 17.6, .3), (42.9, 15.6, .3)]]


def arch(half, crown, n=12):
    """The outline of an arch round s = 0, from the left foot over the top to the right one."""
    t = np.linspace(np.pi, 0, n + 1)
    return np.array([(-half, DEEP), *zip(half * np.cos(t), crown - half + half * np.sin(t)), (half, DEEP)])


def openings(side, n=12):
    """The five passages of a front: middle, outline and depth."""
    a, b, c, _ = side.ends
    big, small = arch(2.85, 9.85, n), arch(1.05, 4.3, max(4, n // 2))
    return [(0, arch(2.95, 9.95, n), 0), (-(a + b) / 2, big, 0), ((a + b) / 2, big, 0), (-(b + c) / 2, small, side.block), ((b + c) / 2, small, side.block)]


def passages(m, n=12):
    """The vaults from one front to the other, and a floor in the two small ones."""
    one, two = MALL.front(m), SQUARE.front(m)
    # What lies to the left on The Mall lies to the right on the square.
    for (c, line, d), (e, other, f) in zip(openings(MALL, n), [openings(SQUARE, n)[k] for k in (0, 2, 1, 4, 3)]):
        near, far = one.map(line + [c, 0], d), two.map(other[::-1] + [e, 0], f)
        tunnel(m, "stone", near, far)
        if d:
            low = (-.28, .22) if c < 0 else (-.02, -.12)
            p = [near[0], near[-1], far[-1], far[0]]
            p = [(x, h, z) for (x, _, z), h in zip(p, (low[0], low[0], low[1], low[1]))]
            m.add("roof", [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])


def voussoirs(w, c, half, spring, out, count):
    """Raised blocks round an arch, every second one, with shade between them, and a keystone."""
    t = np.linspace(0, np.pi, 13)
    band = [(c + r * np.cos(a), spring + r * np.sin(a)) for r, way in ((half + .8, 1), (half, -1)) for a in t[::way]]
    w.relief("stone:shade", s.Polygon(band), .02, .02, "none")
    for k in range(count):
        a, b = np.pi * k / count, np.pi * (k + 1) / count
        if k % 2:
            continue
        r = half + .95
        ring = [(c + q * np.cos(t), spring + q * np.sin(t)) for q, t in ((half, a), (r, a), (r, b), (half, b))]
        w.relief("trim", s.Polygon(ring), 0, out)
    key = s.Polygon([(c - .3, spring + half - .15), (c + .3, spring + half - .15), (c + .45, spring + half + 1.15), (c - .45, spring + half + 1.15)])
    w.relief("trim", key, 0, out + .22)
    w.bump("trim", c, spring + half + .55, .35, out + .22, .16, 7)


def gates(m, w, two):
    """Gates of black iron, open against the walls of the three great arches, and a fixed grille with a crown above the
    middle one."""
    flat = lambda p: p[[0, 2]] * [1, -1]
    for (c, line, _), (e, other, _) in zip(openings(MALL)[:3], [openings(SQUARE)[k] for k in (0, 2, 1)]):
        inside = flat(w.at(c, 0, 0))
        for foot in (0, -1):
            # The wall of the passage runs from this foot to the opposite one on the other front.
            near, far = flat(w.at(line[foot][0] + c, 0, 0)), flat(two.at(other[-1 - foot][0] + e, 0, 0))
            way = (far - near) / np.linalg.norm(far - near)
            a, b = near + way * 3.4, near + way * 6
            leaf = Straight(m, a, b)
            if np.dot(leaf.out, inside - near) < 0:
                leaf = Straight(m, b, a)
            for h in (.15, 1.5, 3.2, 5.9):
                leaf.box("iron", 0, leaf.length, h, h + .14, .12, .24)
            for k in range(6):
                x = .06 + (leaf.length - .12) * k / 5
                leaf.box("iron", x - .05, x + .05, .15, 6.5 if k in (0, 5) else 6.2, .13, .23, (0,))
    # The grille above the gate stands in the middle of the arch.
    near, far = flat(w.at(0, 0, 0)), flat(two.at(0, 0, 0))
    middle, way = (near + far) / 2, (far - near) / np.linalg.norm(far - near)
    along = np.array([-way[1], way[0]])
    for q in (1, -1):
        g = Straight(m, middle - q * along * 2.9, middle + q * along * 2.9)
        ring = s.Point(2.9, 7).buffer(2.88, quad_segs=8).intersection(s.box(0, 7, 6, 11))
        bars = [ring.difference(ring.buffer(-.14)), s.box(0, 7, 5.8, 7.2)]
        bars += [s.LineString([(2.9, 7), (2.9 + 2.8 * np.cos(a), 7 + 2.8 * np.sin(a))]).buffer(.06) for a in np.pi * np.arange(1, 6) / 6]
        bars += [s.Point(2.9, 8.3).buffer(.75, quad_segs=3), s.box(2.45, 8.9, 3.35, 9.5)]
        g.relief("iron", s.union_all(bars).intersection(ring.buffer(.01)), .05, .05, "none")


def order(w, side):
    """The six great columns and what lies on them."""
    a, b, c, _ = side.ends
    for x, d in ((-a, 0), (a, 0), (-b - .55, side.block), (b + .55, side.block), (-c + .55, side.block), (c - .55, side.block)):
        near = w.local(x)
        near.box("trim", -.72, .72, DEEP, 2.05, d - .1, d + .85)
        near.box("trim", -.78, .78, 2.05, 2.3, d - .1, d + .92)
        near.column("trim", 0, 2.3, 11.4, .46, d + .3, "corinthian", sides=12)
        if abs(x) == a:
            # The cornice comes forward over the two columns in the middle.
            near.box("trim", -.62, .62, 11.4, 12.62, 0, .72)
            near.box("trim", -.75, .75, 12.62, CORNICE + .06, 0, 1.25)
            near.box("trim", -.7, .7, CORNICE + .06, 15.1, 0, .62)


ENTABLATURE = [(0, 11.4), (.1, 11.4), (.1, 11.85), (.16, 11.9), (.12, 11.95), (.12, 12.55), (.26, 12.68), (.3, 12.86), (.55, 12.94), (.55, 13.1), (.64, CORNICE), (0, CORNICE + .04)]
COURSE = [(0, 15.6), (.08, 15.62), (.14, 15.8), (.3, 15.86), (.3, STRING), (0, STRING + .03)]


def shift(profile, d):
    return [(x + d, h) for x, h in profile]


def wing(w, side, way, detail=True):
    """Six bays from the block outwards. way is -1 for the left wing."""
    c, end = side.ends[2:]
    bays, width = 6, (end - c) / 6
    rows = side.left if way < 0 else 3
    holes = []
    for k in range(bays):
        x = way * (c + (k + .5) * width)
        if rows == 2:
            tall = [segment(x, .6, 2.4, 5.75, .22), s.box(x - .6, 7.55, x + .6, 10.75)]
        else:
            tall = [s.box(x - .6, 2.4, x + .6, 4.7), segment(x, .6, 5.95, 8.2, .22), s.box(x - .6, 9.4, x + .6, 10.95)]
        tall.append(s.box(x - .5, 13.65, x + .5, 15.1))
        holes += tall
        if detail:
            for j, hole in enumerate(tall):
                high = hole.bounds[3] - hole.bounds[1]
                window(w, hole, rows=max(2, round(high / .75)))
                x0, y0, x1, y1 = hole.bounds
                if j < len(tall) - 1:
                    w.box("trim", x0 - .16, x1 + .16, y0 - .18, y0, 0, .16, (4,))
            hood = tall[0] if rows == 2 else tall[1]
            y = hood.bounds[3]
            outer = segment(x, .92, y - .15, y + .42, .3)
            w.relief("trim", outer.difference(segment(x, .74, y - .3, y + .2, .3)), 0, .24)
            if rows == 2:
                w.box("trim", x - .6, x + .6, 6.35, 7.2, 0, .06, (4,))
    a, b = sorted((way * c, way * end))
    if not detail:
        for hole in holes:
            w.relief("glass", hole.envelope, 0, .12, "none")
        holes = []
    face(w, "stone", a, b, DEEP, TOP - 2.5, holes)
    if detail:
        for k in range(bays + 1):
            x = way * (c + k * width + (.5 if k == 0 else -.5 if k == bays else 0))
            w.pilaster("trim", x - .5, x + .5, 2.15, 11.4, .22, order="corinthian")
            w.box("trim", x - .6, x + .6, DEEP, 2.15, 0, .3, (4,))
        w.sweep("trim", [(0, 1.7), (.16, 1.72), (.16, 2), (0, 2.1)], a, b, False)
    return a, b


def block(w, side, way, detail=True):
    """The projecting piece with the small arch, which goes up to the attic."""
    _, b, c, _ = side.ends
    d = side.block
    x0, x1 = sorted((way * b, way * c))
    x = (x0 + x1) / 2
    line = openings(side)[3][1]
    door = s.Polygon(line + [x, 0])
    holes = [segment(x, .55, 6, 8.1, .2), s.box(x - .5, 9.55, x + .5, 11), s.box(x - .5, 13.65, x + .5, 15.1)]
    face(w, "stone", x0, x1, DEEP, ATTIC - 1.1, [door, *holes] if detail else [door], d)
    w.relief("stone", s.box(x0, DEEP, x1, ATTIC - 1.1), -1.4, d, "all", False)
    if detail:
        near = w.local(x)
        moved = [s.transform(hole, lambda p: p - [x, 0]) for hole in holes]
        for hole in moved:
            out = Forward(near, d)
            window(out, hole, rows=3)
        out = Forward(near, d)
        frame(out, "trim", moved[0], .2, .1)
        frame(out, "trim", moved[1], .14, .07)
        out.relief("trim", segment(0, 1.65, 4.3, 5.35, .55).difference(segment(0, 1.35, 4, 4.95, .5)), 0, .4)
        for q in (-1, 1):
            out.box("trim", q * 1.42 - .2, q * 1.42 + .2, 3.7, 4.75, 0, .32)
        # Bands across the stone beside the small arch.
        for q in (-1, 1):
            p0, p1 = sorted((q * 1.2, q * (x1 - x0 - 2.4) / 2))
            if p1 - p0 > .3:
                out.relief("stone:shade", s.box(p0, .4, p1, 11.2), .02, .02, "none")
        for h in np.arange(.6, 10.8, .85):
            for q in (-1, 1):
                p0, p1 = sorted((q * 1.2, q * (x1 - x0 - 2.4) / 2))
                if p1 - p0 > .3:
                    out.box("trim", p0, p1, h, h + .62, 0, .09, (4,))
        shield = scale(s.Point(0, 18.35).buffer(1, quad_segs=4), .8, 1.25)
        out.relief("trim", shield.difference(scale(shield, .78, .82)), 0, .18)
        out.relief("trim", scale(shield, .78, .82), 0, .07, "none")
        out.bump("trim", 0, 19.75, .3, 0, .22, 6)
        out.bump("trim", 0, 18.4, .42, .05, .16, 7)
    else:
        for hole in holes:
            w.relief("glass", hole.envelope, d, d + .12, "none")
    return x0, x1


class Forward:
    """A front that starts further out than another."""
    def __init__(self, front, d):
        self.front, self.d, self.unit = front, d, 1

    def __getattr__(self, name):
        call, d = getattr(self.front, name), self.d
        if name == "relief":
            return lambda mat, shape, d0, d1, *more: call(mat, shape, d0 + d, d1 + d, *more)
        if name == "reveal":
            return lambda mat, shape, d0, d1=0: call(mat, shape, d0 + d, d1 + d)
        if name == "box":
            return lambda mat, s0, s1, h0, h1, d0, d1, skip=(): call(mat, s0, s1, h0, h1, d0 + d, d1 + d, skip)
        if name == "bump":
            return lambda mat, x, h, r, e, *more: call(mat, x, h, r, e + d, *more)
        return call


def front(m, side):
    """One of the two curved fronts, with all detail."""
    w = side.front(m)
    a, b, c, end = side.ends
    d = side.block
    # The three great arches under one entablature.
    holes = [s.Polygon(line + [x, 0]) for x, line, _ in openings(side)[:3]]
    high = [s.box(x + q - .5, 13.65, x + q + .5, 15.1) for x in (-(a + b) / 2, 0, (a + b) / 2) for q in (-2.35, 0, 2.35)]
    face(w, "stone", -b, b, DEEP, STRING, holes + high)
    for hole in high:
        window(w, hole, rows=3)
    for x, line, _ in openings(side)[:3]:
        half = line[:, 0].max()
        voussoirs(w, x, half, 9.9 - half, .2, 13)
    for x in (-b + .06, -a - .82, -a + .08, a - .82, a + .08, b - .76):
        w.relief("stone:shade", s.box(x, .2, x + .72, 6.9), .02, .02, "none")
        for h in np.arange(.3, 6.6, .85):
            w.box("trim", x, x + .72, h, h + .62, 0, .1, (4,))
    order(w, side)
    for way in (-1, 1):
        x0, x1 = wing(w, side, way)
        w.sweep("trim", ENTABLATURE, x0, x1, False)
        w.sweep("trim", COURSE, x0, x1, False)
        w.sweep("stone", [(0, STRING), (0, 16.9), (.06, 16.95)], x0, x1, False)
        balusters(w, "trim", x0, x1, 16.95, TOP, -.05)
        x0, x1 = block(w, side, way)
        w.sweep("trim", shift(ENTABLATURE, d), x0, x1)
        w.sweep("trim", shift(COURSE, d), x0 - .1, x1 + .1)
        w.sweep("trim", shift([(0, 20.1), (.1, 20.15), (.16, 20.4), (.5, 20.5), (.5, 20.75), (.6, 20.95), (.1, 21)], d), x0 - .15, x1 + .15)
        w.box("stone", x0, x1, ATTIC - 1.1, ATTIC, -1.4, d + .1)
        w.box("stone", x0 + 1, x1 - 1, ATTIC, ATTIC + .35, -1.2, d - .1)
    w.sweep("trim", ENTABLATURE, -b, b, False)
    w.sweep("trim", COURSE, -b, b, False)
    w.sweep("stone", [(0, STRING), (0, 16.9), (.06, 16.95)], -b, b, False)
    balusters(w, "trim", -b, b, 16.95, 18.3, -.05)
    # The attic stands back behind the balustrade. Its panel stays without the words that it carries.
    face(w, "stone", -b, b, STRING, ATTIC, d=-1.2)
    w.sweep("trim", shift([(0, 18.35), (.08, 18.4), (.08, 18.5), (0, 18.55)], -1.2), -b, b, False)
    w.sweep("trim", shift([(0, 20.35), (.1, 20.4), (.14, 20.6), (.42, 20.7), (.42, 20.9), (.5, 21.05), (.05, 21.1), (.05, ATTIC), (-.7, ATTIC)], -1.2), -b, b, False)
    w.sweep("stone", shift([(.02, ATTIC - .05), (.02, ATTIC + .25), (-.6, ATTIC + .25)], -1.2), -2.4, 2.4)
    return w


def plain_side(m, a, b, bays, low, detail=True, pediment=False):
    """A side with rows of windows and the same cornices. low adds windows in a basement."""
    w = Straight(m, a, b)
    width = w.length / bays
    rows = [(2.4, 4.7), (5.95, 8.2), (9.4, 10.95), (13.65, 15.1)] + ([(-1, 1.1)] if low else [])
    holes = [s.box((k + .5) * width - .55, h0, (k + .5) * width + .55, h1) for k in range(bays) for h0, h1 in rows]
    face(w, "stone", 0, w.length, DEEP, TOP - .15, holes if detail else [])
    for hole in holes:
        if detail:
            window(w, hole, rows=2)
            if 5 < hole.bounds[1] < 7:
                w.box("trim", hole.bounds[0] - .25, hole.bounds[2] + .25, hole.bounds[3] + .25, hole.bounds[3] + .45, 0, .28, (4,))
        else:
            w.relief("glass", hole, 0, .12, "none")
    if detail:
        for k in range(int(w.length / 2.4)):
            x = (k + .5) * w.length / int(w.length / 2.4)
            w.relief("dark", s.box(x - .75, 17.15, x + .75, 18.1), 0, .02, "none")
        # Bands at the corners.
        for h in np.arange(.4, 11, .85):
            for x0, x1 in ((0, .9), (w.length - .9, w.length)):
                w.box("trim", x0, x1, h, h + .6, 0, .05, (4,))
    if pediment:
        w.pediment("trim", -.2, w.length + .2, CORNICE + .05, 1.6, 0, .75, inner="stone")
    return w


def sides(m, detail=True):
    """All but the two fronts. The numbers are bays, guessed from the length."""
    for line, bays in ((SOUTH, (1, 0, 14, 1, 6, 1)), (NORTH, (0, 1, 5, 2, 0, 7, 0, 1))):
        for k, (a, b, n) in enumerate(zip(line, line[1:], bays)):
            low = line is SOUTH and k in (2, 3, 4)
            if n:
                plain_side(m, a, b, n, low, detail, pediment=detail and (line is SOUTH and k in (0, 5) or line is NORTH and k == 7))
            else:
                face(Straight(m, a, b), "stone", 0, np.hypot(*np.subtract(b, a)), DEEP, TOP - .15)
        if detail:
            # Flatter than on the fronts.
            moulding(m, "trim", line, [(d * .6, h) for d, h in ENTABLATURE])
            moulding(m, "trim", line, [(d * .6, h) for d, h in COURSE])
        else:
            moulding(m, "trim", line, [(0, 12.5), (.4, 13), (.4, CORNICE), (0, CORNICE + .04)])
        moulding(m, "trim", line, [(0, TOP - .3), (.12, TOP - .25), (.12, TOP), (-.4, TOP)])


def outline(m, step=1.3):
    """The plan of the whole house, with the hollow fronts."""
    ring = []
    for side, line in ((MALL, SOUTH), (SQUARE, NORTH)):
        w = side.front(m)
        end = side.ends[3]
        ring += [tuple(w.plan(x)) for x in np.linspace(-end, end, round(2 * end / step))] + line
    return s.Polygon(ring)


def middle(m, step=1.3, back=1.2):
    """The plan of the attic between the two fronts."""
    ring = []
    for side in (MALL, SQUARE):
        w, c = side.front(m), side.ends[2]
        ring += [tuple(w.plan(x, -back)) for x in np.linspace(-c, c, round(2 * c / step))]
    return s.Polygon(ring)


def roofs(m, detail=True):
    step = 1.3 if detail else 4
    whole, high = outline(m, step), middle(m, step)
    court = s.Polygon(COURT)
    cover(m, "roof", whole.difference(court), TOP - .15)
    cover(m, "roof", high, ATTIC - .3 if detail else ATTIC)
    for a, b in zip(s.get_coordinates(high.exterior), s.get_coordinates(high.exterior)[1:]):
        w = Straight(m, a, b)
        # Where the attic ends over the wings.
        if w.length > 1.5 * step + 1:
            face(w, "stone", 0, w.length, TOP - .2, ATTIC)
    ring = s.get_coordinates(s.geometry.polygon.orient(court, -1).exterior)
    moulding(m, "stone", ring, [(0, DEEP), (0, TOP - .15)])
    for shape, h in HIGH:
        p = s.geometry.polygon.orient(s.Polygon(shape))
        moulding(m, "stone", s.get_coordinates(p.exterior), [(0, TOP - .2), (0, h)])
        cover(m, "roof", p, h)
    if detail:
        for x, y, _ in CHIMNEYS:
            ring = [(x - .5, y - 1.1), (x + .5, y - 1.1), (x + .5, y + 1.1), (x - .5, y + 1.1)]
            moulding(m, "stone", ring, [(0, TOP - .2), (0, 20.1), (.1, 20.15), (.1, 20.35), (-.4, 20.4)], True)
    x, y = 30.6, -1.9
    mast = Straight(m, (x, y), (x + 1, y))
    mast.lathe("sash", 0, 0, [(.16, ATTIC - .4), (.14, 28), (.08, 36), (.02, 36.2)], 6 if detail else 4)


def low_walls(m, detail=True):
    for k, line in enumerate(LOW):
        for (x0, y0, a), (x1, y1, b) in zip(line, line[1:]):
            w = Straight(m, (x0, y0), (x1, y1))
            if np.dot(w.out, [30 - x0, -y0]) > 0:
                w = Straight(m, (x1, y1), (x0, y0))
            g = max(a, b)
            # The photos show balusters only on The Mall.
            if detail and k < 2:
                w.box("stone", 0, w.length, DEEP, g + .3, -.2, .2)
                balusters(w, "trim", 0, w.length, g + .3, g + 1.15, 0, .4, .6, 2.2)
            else:
                w.box("stone", 0, w.length, DEEP, g + 1.15, -.2, .2)


def full():
    m = Model(COLOURS)
    one, two = front(m, MALL), front(m, SQUARE)
    passages(m)
    gates(m, one, two)
    sides(m)
    roofs(m)
    low_walls(m)
    return m


def far():
    """The solid shape: the five passages are open."""
    m = Model(COLOURS)
    for side in (MALL, SQUARE):
        w = side.front(m, 4)
        a, b, c, end = side.ends
        holes = [s.Polygon(line + [x, 0]) for x, line, _ in openings(side, 6)[:3]]
        face(w, "stone", -b, b, DEEP, STRING + 2, holes)
        for x in (-(a + b) / 2, 0, (a + b) / 2):
            for q in (-2.35, 0, 2.35):
                w.relief("glass", s.box(x + q - .5, 13.65, x + q + .5, 15.1), 0, .12, "none")
        for x, d in ((-a, 0), (a, 0), (-b - .55, side.block), (b + .55, side.block), (-c + .55, side.block), (c - .55, side.block)):
            w.local(x).box("trim", -.5, .5, DEEP, 11.6, d - .1, d + .75, (0, 1))
        ledge = [(0, 11.6), (.6, 12.9), (.6, CORNICE), (0, CORNICE + .04)]
        for way in (-1, 1):
            x0, x1 = wing(w, side, way, False)
            w.sweep("trim", ledge, x0, x1, False)
            w.sweep("stone", [(0, STRING), (0, TOP), (-.4, TOP)], x0, x1, False)
            x0, x1 = far_block(w, side, way)
            w.sweep("trim", shift(ledge, side.block), x0, x1)
        w.sweep("trim", ledge, -b, b, False)
        w.sweep("trim", [(-.4, 18), (0, 18)][::-1], -b, b, False)
        face(w, "stone", -b, b, STRING, ATTIC, d=-1.2)
    passages(m, 6)
    sides(m, False)
    roofs(m, False)
    low_walls(m, False)
    return m


def far_block(w, side, way):
    _, b, c, _ = side.ends
    x0, x1 = sorted((way * b, way * c))
    x = (x0 + x1) / 2
    door = s.Polygon(openings(side, 6)[3][1] + [x, 0])
    face(w, "stone", x0, x1, DEEP, ATTIC + .2, [door], side.block)
    for a, b in ((x0, x0 + .01), (x1 - .01, x1)):
        w.box("stone", a, b, DEEP, ATTIC + .2, -1.4, side.block, (0, 1, 2, 4))
    w.box("roof", x0, x1, ATTIC, ATTIC + .2, -1.4, side.block, (0, 2, 3, 5))
    for h0, h1 in ((6, 8.1), (9.55, 11), (13.65, 15.1)):
        w.relief("glass", s.box(x - .55, h0, x + .55, h1), side.block, side.block + .12, "none")
    return x0, x1


if __name__ == "__main__":
    finish(full(), ORIGIN, TURN, POINT, 7.5 - LEVEL, HERE / "admiralty-arch.glb")
    finish(far(), ORIGIN, TURN, POINT, 7.5 - LEVEL, HERE / "admiralty-arch-far.glb")
