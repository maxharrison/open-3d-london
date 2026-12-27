"""Cromwell, Shakespeare and Lauderdale Tower. The three are one building: Shakespeare Tower is Cromwell Tower turned by
90 degrees, and Lauderdale Tower is its mirror image. The plan here is the mean of the three outlines of OSM (way/34038684,
way/34038683 and way/34038685), which lie within 4 cm of each other. The roofs of the 1 m survey are the same too, but
Shakespeare Tower stands 2.85 m higher.

The plan is a triangle. Each side is a long wall with five piers, and each corner is a row of balconies with curved fronts.
Heights here are above the paving at the foot, 18.15 m above the sea, or 21 m at Shakespeare Tower. The survey gives the
roofs and piers. Photos cromwell 00, 02 and 04 and lauderdale 00, fitted to the plan, give the piers along the walls, the
floors of 2.78 m and their number: 37 balconies at the sharp corner, 35 and 39 at the others. Photo shakespeare 05 gives
the foot. Guessed: the side walls of the foot, the rooms on the roof and what lies behind the balconies."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x3A444C, .4, .15), "concrete": (0x837D74, 0, .95), "concrete:dark": (0x5C564E, 0, .95),
             "ceiling": (0xB4ACA0, 0, .9), "timber": (0x3B2F29, 0, .7), "rail": (0x3F5A6B, .3, .5),
             "curtain": (0xA5A8A6, 0, .9), "concrete:stain": (0x6F6A61, 0, .95)}
# The outline, anticlockwise from the sharp corner A. x is east and y north, as Cromwell Tower stands.
A, B, C, D, E, F, G, H, I, J, K = map(np.array, (
    (-16.3, 17.3), (-13.11, 7.61), (-11.29, 6.98), (-2.41, -19.99), (5.05, -17.53), (4.51, -15.9), (5.15, -15.69),
    (7.4, -16.47), (15.56, 7.08), (7.61, 9.83), (7.36, 9.11)))
# Turn, mirror, shift to the origin of the entry, and height of the paving above the level that the map gives the model.
TOWERS = {"cromwell-tower": (0, False, (0, 0), .92), "shakespeare-tower": (-90.15, False, (-.05, .6), 4.69),
          "lauderdale-tower": (.66, True, (.02, .25), -.03)}
FLOOR, FIRST, SOFFIT = 2.78, 11.1, 10.55       # One floor, the underside of the first balcony, and of the tower
RIM = 1.65                                     # From the underside of a curved front to its top
BACK, DEEP = 1.5, 2.4                          # From the outline to the rooms: at the long walls, and at the corners
FIN = .45
WIDE = 1.55                                    # A pier

joint = lambda n: FIRST + FLOOR * (n - 1)


def unit(v):
    return v / np.linalg.norm(v)


class Side:
    """A straight wall from a to b. at(s, d, h) is s along it, d into the building and h up."""
    def __init__(self, a, b):
        self.a, self.length, self.along = a, np.linalg.norm(b - a), unit(b - a)
        self.inward = np.array([-self.along[1], self.along[0]])

    def flat(self, s_, d):
        return self.a + self.along * s_ + self.inward * d

    def at(self, s_, d, h):
        return np.array([*self.flat(s_, d), h])


def cross(p, u, q, v):
    """Where the line through p along u meets the line through q along v."""
    return p + u * np.linalg.solve(np.array([u, -v]).T, q - p)[0]


class Tower(Model):
    """Points are (x, y, height above the paving) in the plan of Cromwell Tower until place() moves them."""
    def face(self, name, points, way):
        """A flat face with corners in order round it, turned so that it looks along way."""
        p = np.asarray(points, float)
        n = np.cross(p[1] - p[0], p[2] - p[0])
        p = p if n @ np.asarray(way, float) >= 0 else p[::-1]
        self.add(name, [[p[0], p[k], p[k + 1]] for k in range(1, len(p) - 1)])

    def panel(self, name, side, s0, s1, h0, h1, d=0):
        """An upright rectangle along a side, seen from outside."""
        self.face(name, [side.at(s0, d, h0), side.at(s1, d, h0), side.at(s1, d, h1), side.at(s0, d, h1)], [*-side.inward, 0])

    def shelf(self, name, side, s0, s1, d0, d1, h, down=False):
        self.face(name, [side.at(s0, d0, h), side.at(s1, d0, h), side.at(s1, d1, h), side.at(s0, d1, h)], [0, 0, -1 if down else 1])

    def wall(self, name, points, h0, h1, close=False):
        """Upright faces along a line that runs anticlockwise round the building."""
        p = list(points) + ([points[0]] if close else [])
        for a, b in zip(p, p[1:]):
            self.face(name, [[*a, h0], [*b, h0], [*b, h1], [*a, h1]], [b[1] - a[1], a[0] - b[0], 0])

    def lid(self, name, shape, h, down=False):
        for part in s.get_parts(shape):
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                self.face(name, [[*q, h] for q in list(t.exterior.coords)[:3]], [0, 0, -1 if down else 1])

    def block(self, name, shape, h0, h1):
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .05:
                part = s.geometry.polygon.orient(part.simplify(.01))
                self.wall(name, list(part.exterior.coords)[:-1], h0, h1, True)
                self.lid(name, part, h1)

    def place(self, turn, mirror, shift, base):
        """Move everything to its place on the map: x east, y up, z south."""
        t = np.radians(turn)
        spin = np.array([[np.cos(t), np.sin(t)], [-np.sin(t), np.cos(t)]])
        for parts in self.tris.values():
            for k, part in enumerate(parts):
                xy = part[..., :2] @ spin + shift
                parts[k] = np.stack([-xy[..., 0] if mirror else xy[..., 0], part[..., 2] + base, -xy[..., 1]], -1)[:, ::-1 if mirror else 1]


NORTH, EAST, WEST = Side(K, A), Side(H, I), Side(C, D)
SHARP, SOUTH, CORNER = Side(A, B), Side(D, E), Side(I, J)
# A long wall: the start of its first pier, the distance to the next, the tops of the first four piers and of the last, and
# for each bay its number of balconies and the top of the wall above them.
WALLS = [(NORTH, .35, 4.92, 121, 118.3, [(37, 117.3), (37, 119), (36, 117), (36, 114)], [2, 3, 4, 5]),
         (EAST, .5, 5.1, 122.6, 119.9, [(38, 117.4), (37, 115), (37, 114.8), (35, 119.6)], [3, 4, 5]),
         (WEST, 6.2, 4.95, 114.4, 114.4, [(34, 110), (33, 111), (32, 113), (33, 110)], [2, 3, 4])]
# A corner: its side, the wall that its first end lies in, the depth from there to the last pier, and its balconies.
CORNERS = [(SHARP, NORTH, 2.6, 37, 1.1), (SOUTH, WEST, .85, 35, 0), (CORNER, EAST, 2.4, 39, .1)]


def rooms():
    """The outline of the rooms behind the balconies."""
    line = lambda side, d: (side.flat(0, d), side.along)
    step_b, step_e, step_j = (B, SHARP.inward), (E, unit(F - E)), (J, unit(K - J))
    notch = E + unit(F - E) * 3.3
    return np.array([cross(*line(NORTH, BACK), *line(SHARP, DEEP)), cross(*line(SHARP, DEEP), *step_b), cross(*step_b, *line(WEST, BACK)),
                     cross(*line(WEST, BACK), *line(SOUTH, DEEP)), cross(*line(SOUTH, DEEP), *step_e), notch,
                     cross(notch, SOUTH.along, *line(EAST, BACK)), cross(*line(EAST, BACK), *line(CORNER, DEEP)),
                     cross(*line(CORNER, DEEP), *step_j), cross(*step_j, *line(NORTH, BACK))])


ROOMS = rooms()


def section(side, s0):
    """A pier from above: the front has cut corners."""
    return [side.flat(*q) for q in ((s0, 1.25), (s0, .32), (s0 + .28, 0), (s0 + WIDE - .28, 0), (s0 + WIDE, .32), (s0 + WIDE, 1.25))]


def pier(m, side, s0, top, holes, bottom, far):
    ring = section(side, s0)
    if far:
        ring = [side.flat(*q) for q in ((s0, 1.25), (s0, 0), (s0 + WIDE, 0), (s0 + WIDE, 1.25))]
        m.wall("concrete", ring, bottom, top)
        m.wall("concrete", [ring[-1], ring[0]], 104, top)
        m.lid("concrete", s.Polygon(ring), top)
        return
    solid = top - 8 if holes else top
    m.wall("concrete", ring[:3], SOFFIT, top)
    m.wall("concrete", ring[3:], SOFFIT, top)
    m.panel("concrete", side, s0 + .28, s0 + WIDE - .28, SOFFIT, solid)
    m.wall("concrete", [ring[-1], ring[0]], 104, solid)
    m.lid("concrete", s.Polygon(ring), top)
    if holes:                                  # Oval holes go through the top of some piers
        mid, turn = s0 + WIDE / 2, np.arange(8) * np.pi / 4 + np.pi / 8
        ovals = [np.stack([mid + .27 * np.cos(turn), top - z + .5 * np.sin(turn)], -1) for z in (3.7, 6.3)]
        for d, a, b, way in ((0, s0 + .28, s0 + WIDE - .28, -1), (1.25, s0, s0 + WIDE, 1)):
            plate = s.Polygon([(a, solid), (b, solid), (b, top), (a, top)], ovals)
            for t in s.get_parts(s.constrained_delaunay_triangles(plate)):
                m.face("concrete", [side.at(q[0], d, q[1]) for q in list(t.exterior.coords)[:3]], [*side.inward * way, 0])
        for oval in ovals:
            for p, q in zip(oval, np.roll(oval, -1, 0)):
                inner = [*side.along * (mid - (p + q)[0] / 2), oval[:, 1].mean() - (p + q)[1] / 2]
                m.face("concrete:dark", [side.at(p[0], 0, p[1]), side.at(q[0], 0, q[1]), side.at(q[0], 1.25, q[1]), side.at(p[0], 1.25, p[1])], inner)
    for n in range(1, 45):                     # The joint between two storeys
        if joint(n) < solid:
            for a, b in zip(ring[1:4], ring[2:5]):
                out = np.array([b[1] - a[1], a[0] - b[0]]) / np.linalg.norm(b - a) * .012
                m.wall("concrete:dark", [a + out, b + out], joint(n) - .05, joint(n) + .05)
    # The pier turns into a round column.
    mid, turn = side.flat(s0 + WIDE / 2, .72), np.arange(10) * np.pi / 5
    rays = np.stack([np.cos(turn), np.sin(turn)], -1)
    edge = s.Polygon(ring).exterior
    head = [np.asarray(edge.intersection(s.LineString([mid, mid + 3 * r])).coords)[0] for r in rays]
    foot = mid + rays * .66
    for k in range(10):
        j = (k + 1) % 10
        way = [*(rays[k] + rays[j]), 0]
        m.face("concrete", [[*foot[k], SOFFIT - 1.3], [*foot[j], SOFFIT - 1.3], [*head[j], SOFFIT - .2], [*head[k], SOFFIT - .2]], way)
        m.face("concrete", [[*head[k], SOFFIT - .2], [*head[j], SOFFIT - .2], [*head[j], SOFFIT], [*head[k], SOFFIT]], way)
        m.face("concrete", [[*foot[k], bottom], [*foot[j], bottom], [*foot[j], SOFFIT - 1.3], [*foot[k], SOFFIT - 1.3]], way)


def bay(m, side, a, b, floors, top, rng):
    """Balconies between two piers, and the plain wall above them."""
    last = joint(floors + 1)
    m.panel("glass", side, a, b, SOFFIT, last, BACK - .06)
    for f in (0, .36, .68, 1):                 # The window frames run past all floors
        c = a + .08 + (b - a - .16) * f
        m.panel("timber", side, c - .08, c + .08, FIRST, last, BACK - .16)
    mid = (a + b) / 2
    m.panel("rail", side, mid - .06, mid + .06, FIRST, last, .6)
    for way, q in ((-1, mid - .06), (1, mid + .06)):
        m.face("rail", [side.at(q, .6, FIRST), side.at(q, .72, FIRST), side.at(q, .72, last), side.at(q, .6, last)], [*side.along * way, 0])
    for n in range(1, floors + 1):
        h = joint(n)
        m.panel("concrete", side, a, b, h, h + .74, .3)
        m.shelf("concrete", side, a, b, .3, .52, h + .74)
        m.shelf("concrete:dark", side, a, b, .52, BACK, h + .3)
        m.shelf("ceiling", side, a, b, .3, BACK, h, True)
        m.panel("rail", side, a, b, h + 1.08, h + 1.18, .5)
        m.shelf("rail", side, a, b, .5, .6, h + 1.18)
        for q0, q1 in ((.02, .34), (.38, .66), (.7, .98)):
            if rng.random() < .3:
                m.panel("curtain", side, a + (b - a) * q0, a + (b - a) * q1, h + .3, h + FLOOR, BACK - .11)
    m.shelf("ceiling", side, a, b, .3, BACK, last, True)
    m.panel("concrete", side, a, b, last, top, .3)
    m.shelf("concrete", side, a, b, .3, .6, top)
    m.face("concrete", [side.at(a, .6, last), side.at(b, .6, last), side.at(b, .6, top), side.at(a, .6, top)], [*side.inward, 0])
    m.panel("concrete:dark", side, a, b, SOFFIT, FIRST, .45)


def front(m, side, end, reach, floors, rng, far):
    """The curved balconies of a corner. They start in the wall end, where a cut shows their shape, and stop at a fin."""
    # Depth and height of the front, from its top to its underside. The lower part is stained by the rain.
    shape = [(0, RIM), (.06, 1.1), (.22, .58), (.52, .18), (.95, 0)] if not far else [(0, RIM), (.12, .8), (.8, 0)]
    slant = side.along @ -end.along            # How far the start moves when the end is not square
    slant = slant / np.sqrt(1 - slant**2)
    stop = side.length - FIN
    start = lambda d: .05 + d * slant
    strip = lambda name, p, q, h, way: m.face(name, [side.at(start(p[0]), p[0], h + p[1]), side.at(stop, p[0], h + p[1]),
                                                     side.at(stop, q[0], h + q[1]), side.at(start(q[0]), q[0], h + q[1])], way)
    out, up = np.array([*-side.inward, 0]), np.array([0, 0, 1])
    pane = stop - 2.3
    for n in range(1, floors + 1):
        h = joint(n)
        for k, (p, q) in enumerate(zip(shape, shape[1:])):
            strip(("concrete", "concrete", "concrete:stain", "concrete:dark")[k if not far else 2 * k], p, q, h, out - up * .3)
        strip("ceiling" if not far else "concrete:dark", shape[-1], (DEEP, 0), h, -up)
        edge = [(.22, RIM), (.42, 1.15), (.95, .78), (max(reach, .96), .74)]
        cut = shape + [(edge[-1][0], 0)] + edge[::-1] if not far else shape + ([(reach, 0), (reach, .74)] if reach > 1 else [])
        for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(cut).buffer(0))):
            m.face("concrete", [side.at(start(d), d, h + z) for d, z in list(t.exterior.coords)[:3]], [*-end.inward, 0])
        if far:
            if n == floors:
                strip("concrete", (0, RIM), (DEEP, RIM), h, up)
            continue
        s0 = start(.2)                         # Rain has drawn dark teeth on the front, longest beside the fin and near the ground
        while s0 < stop - .3 and n < 31:
            s1 = min(stop, s0 + rng.uniform(.2, .6))
            high = min(1, rng.uniform(.1, .75) + .4 * s0 / stop)
            d, z = .22 - .16 * high - .015, .58 + .52 * high
            m.face("concrete:stain", [side.at(s0, .205, h + .58), side.at(s1, .205, h + .58), side.at((s0 + s1) / 2, d, h + z)], out)
            s0 = s1
        strip("concrete", shape[0], edge[0], h, up)
        strip("concrete", edge[0], (.42, .3), h, up - out)
        strip("concrete:dark", (.42, .3), (DEEP, .3), h, up)
        if reach > 1:                          # The low part of the cut is a wall 0.2 m thick, with a rail
            for name, low, high, thick in (("concrete", .76, .76, .2), ("rail", 1.1, 1.2, .1)):
                p, q = side.flat(start(.8), .8), side.flat(start(reach), reach)
                if high > low:
                    m.face(name, [[*p, h + low], [*q, h + low], [*q, h + high], [*p, h + high]], [*-end.inward, 0])
                m.face(name, [[*p, h + high], [*q, h + high], [*(q + end.inward * thick), h + high], [*(p + end.inward * thick), h + high]], up)
        if n < floors:                         # A room comes forward beside the fin
            m.panel("timber", side, pane, stop, h + .3, h + FLOOR, .8)
            m.panel("curtain" if rng.random() < .25 else "glass", side, pane + .14, stop - .1, h + .9, h + FLOOR - .14, .77)
            m.face("timber", [side.at(pane, .8, h + .3), side.at(pane, DEEP, h + .3), side.at(pane, DEEP, h + FLOOR), side.at(pane, .8, h + FLOOR)],
                   [*-side.along, 0])
            if rng.random() < .3:
                m.panel("curtain", side, start(DEEP) + 1.8, pane - .2, h + .3, h + FLOOR, DEEP - .11)
    if not far:
        room = pane - start(DEEP)
        for f in (.3, .5, .7, .9):
            c = start(DEEP) + room * f
            m.panel("timber", side, c - .08, c + .08, FIRST, joint(floors), DEEP - .16)


def fin(m, side, top, deep, bottom, far):
    """The thin upright wall at the end of the curved fronts. Its lowest eight storeys are thicker."""
    a, b = side.length - FIN, side.length
    ring = [side.flat(a, deep), side.flat(a, 0), side.flat(b, 0), side.flat(b, deep)]
    m.block("concrete", s.Polygon(ring), bottom, top)
    if far:
        return
    m.block("concrete", s.Polygon([side.flat(b - .1, .06), side.flat(b + .2, .06), side.flat(b + .2, 1), side.flat(b - .1, 1)]), bottom, joint(9))
    for n in range(1, 45):
        if joint(n) < top:
            m.panel("concrete:dark", side, a, b, joint(n) - .05, joint(n) + .05, -.012)


def wide_bay(m, far):
    """The broad balconies between the fin at B and the first pier of the west wall. They have glass fronts."""
    a, b, floors = -1.17, 6.2, 36     # The fin stands before the start of the wall
    m.panel("glass", WEST, a, b, SOFFIT, joint(floors), BACK - .06)
    for n in range(1, floors + 1):
        h = joint(n)
        m.panel("concrete", WEST, a, b, h, h + .36, .1)
        if far:
            continue
        m.shelf("ceiling", WEST, a, b, .1, BACK, h, True)
        m.shelf("concrete:dark", WEST, a, b, .1, BACK, h + .36)
        m.panel("glass", WEST, a, b, h + .42, h + 1.2, .3)
        m.panel("rail", WEST, a, b, h + 1.2, h + 1.3, .28)
        m.shelf("rail", WEST, a, b, .28, .38, h + 1.3)
    if not far:
        for c in np.linspace(a + .1, b - .1, 9):
            m.panel("timber", WEST, c - .07, c + .07, FIRST, joint(floors), BACK - .12)


def notch(m, bottom, far):
    """The bent balconies of the stairs, in the gap between the fin at E and the first pier of the east wall."""
    e, h = unit(F - E), unit(G - H)
    q = [E + e * .7, (F + G) / 2 + (E - F) * .1, H + h * .45]
    back = [q[2] + h * 2.6, q[0] + e * 2.4]
    inside = np.append(-(e + h), 0)
    if far:
        m.wall("concrete:dark", [E + e * 1.2, H + h * 1.2], bottom, 119)
        for n in range(1, 41):
            m.wall("concrete", [E + e * .7, H + h * .45], joint(n), joint(n) + .7)
        return
    m.wall("concrete", [ROOMS[4], ROOMS[5]], bottom, 119.85)
    m.wall("concrete", [ROOMS[5], ROOMS[6]], bottom, 119.85)
    for n in range(1, 41):
        z = joint(n)
        m.wall("concrete", q, z - .02, z + .34)
        m.lid("ceiling", s.Polygon(q + back), z - .02, True)
        m.lid("concrete:dark", s.Polygon(q + back), z + .34)
        inner = [p - inside[:2] * -.06 for p in q]
        m.wall("glass", inner, z + .42, z + 1.3)
        m.wall("rail", inner, z + 1.3, z + 1.4)


def foot(m, bottom, far):
    """The walls behind the columns: tall glass, a concrete band and a second storey of glass and concrete."""
    if far:
        m.wall("glass", ROOMS, 5.95, SOFFIT, True)
        m.wall("concrete", ROOMS, bottom, 5.95, True)
        for a, b in zip(ROOMS, np.roll(ROOMS, -1, 0)):
            if np.linalg.norm(b - a) > 3:
                m.panel("glass", Side(a, b), .3, np.linalg.norm(b - a) - .3, .4, 5.05, -.1)
        m.lid("concrete:dark", s.Polygon([A, B, C, D, E, F, G, H, I, J, K]).buffer(-.3), SOFFIT, True)
        return
    m.wall("concrete", ROOMS, bottom, .4, True)
    m.lid("ceiling", s.Polygon([A, B, C, D, E, F, G, H, I, J, K]).buffer(-.45, join_style="mitre"), SOFFIT, True)
    for k, (a, b) in enumerate(zip(ROOMS, np.roll(ROOMS, -1, 0))):
        side = Side(a, b)
        long = side.length
        if k in (4, 5) or long < 3:            # The stairs and the steps in the plan are plain concrete
            m.wall("concrete", [a, b], .4, SOFFIT)
            continue
        solid = min(3.2, long * .3)            # The start of each wall is concrete too
        m.panel("concrete", side, 0, solid, .4, SOFFIT)
        m.panel("glass", side, solid, long, .4, SOFFIT)
        m.panel("concrete", side, 0, long, 5.05, 5.95, -.22)
        m.shelf("concrete", side, 0, long, -.22, 0, 5.95)
        m.shelf("concrete:dark", side, 0, long, -.22, 0, 5.05, True)
        count = max(2, round((long - solid) / 1.7))
        for c in np.linspace(solid + .07, long - .07, count + 1):
            for low, high in ((.4, 5.05), (5.95, SOFFIT)):
                m.panel("rail", side, c - .07, c + .07, low, high, -.05)
        for h in (.47, 3.1, 8.2):
            m.panel("rail", side, solid, long, h - .07, h + .07, -.04)
    side = Side(ROOMS[-1], ROOMS[0])           # The doors, in the north wall
    for c in (8.3, 9.4, 10.5):
        m.panel("rail", side, c - .09, c + .09, .4, 3.1, -.08)


def roofs(m, far):
    """The survey gives the height of every part. Their borders follow its steps."""
    body = s.Polygon(ROOMS).buffer(0)
    band = lambda side, d0, d1, s0=-30, s1=60: s.Polygon([side.flat(s0, d0), side.flat(s1, d0), side.flat(s1, d1), side.flat(s0, d1)])
    core = s.Polygon([(.3, 5.2), (4, 5.4), (7.9, 2.6), (5.9, -2.6), (3.2, -3.4), (2, -6.3), (.3, -5), (-3.2, -2.3), (-4.3, 1.2), (-1.5, 3.6)])
    parts = [(core, 124), (band(EAST, 0, 6.2), 119.85), (band(SOUTH, 0, 3.4), 104.6), (band(SOUTH, 3.4, 9.2, 2.1), 109.3),
             (band(SHARP, 0, 5.6), 111.9), (band(WEST, 0, 5.6), 111.9), (band(WEST, 0, 11).intersection(s.box(-20, -30, 20, 1.5)), 111.9),
             (body, 117.6)]
    taken = s.Polygon()
    for shape, h in parts:
        part = (shape if h > 120 else shape.intersection(body)).difference(taken)
        part = s.union_all([p for p in s.get_parts(part.buffer(-.02).buffer(.02, join_style="mitre")) if p.area > .5])
        taken = taken.union(part.buffer(.01))
        m.block("concrete", part.simplify(.05), 100 if h > 120 else 104, h)
    if far:
        m.panel("glass", EAST, 2.1, 17, 115.6, 117.8, BACK - .08)
        return
    m.block("concrete", core.buffer(.25, join_style="mitre"), 123.7, 124.2)
    m.panel("glass", EAST, 2.1, 17, 115.6, 117.8, BACK - .08)         # A set back storey
    for c in np.arange(2.5, 17, 1.6):
        m.panel("timber", EAST, c - .08, c + .08, 115.6, 117.8, BACK - .14)
    m.panel("glass", SOUTH, 4.2, 6.4, 106.6, 108.4, 3.3)             # A window above the south corner
    # A lift room and hatches.
    m.block("concrete", s.box(-.8, -1.4, 2.6, 1.8), 124.1, 125.4)
    m.block("concrete", s.box(9.2, -4, 11, -1), 119.8, 120.9)
    m.block("concrete", s.box(-5, 7.6, -2.6, 9.6), 117.5, 118.7)
    m.block("concrete", band(WEST, 2.6, 4.2, 12, 15), 111.8, 112.9)
    rim = core.buffer(.1, join_style="mitre")                          # The railing round the top
    p = np.asarray(s.geometry.polygon.orient(rim).exterior.coords)
    for a, b in zip(p, p[1:]):
        for h in (124.75, 125.2):
            m.wall("rail", [a, b], h, h + .1)
            m.wall("rail", [b, a], h, h + .1)
        x = a + unit(b - a) * .06
        m.wall("rail", [x - .06, x + [.06, -.06], x + .06, x + [-.06, .06]], 124.2, 125.3, True)


def build(name, far):
    turn, mirror, shift, base = TOWERS[name]
    # From afar one darker colour stands for the windows, their frames and the shade on the balconies.
    m, rng, bottom = Tower(MATERIALS | ({"glass": (0x2A3036, .3, .25)} if far else {})), np.random.default_rng(len(name)), -base - 4
    for side, first, pitch, top, last, bays, holes in WALLS:
        starts = [first + pitch * k for k in range(5)]
        for k, s0 in enumerate(starts):
            pier(m, side, s0, last if k == 4 else top, k + 1 in holes, bottom, far)
        if far:                                # One band for each floor runs behind all piers
            a, b = starts[0] + .1, starts[4] + WIDE - .1
            low = min(floors for floors, _ in bays)
            for n in range(1, low + 1):
                m.panel("concrete", side, a, b, joint(n), joint(n) + .74, .3)
            for (floors, high), q in zip(bays, starts):
                m.panel("glass", side, q + WIDE, q + pitch, SOFFIT, joint(floors + 1), BACK - .1)
                for n in range(low + 1, floors + 1):
                    m.panel("concrete", side, q + WIDE, q + pitch, joint(n), joint(n) + .74, .3)
                m.block("concrete", s.Polygon([side.flat(q + WIDE, .3), side.flat(q + pitch, .3), side.flat(q + pitch, .8), side.flat(q + WIDE, .8)]),
                        joint(floors + 1), high)
            continue
        for (floors, high), q in zip(bays, starts):
            bay(m, side, q + WIDE, q + pitch, floors, high, rng)
    for side, end, reach, floors, above in CORNERS:
        front(m, side, end, reach, floors, rng, far)
        fin(m, side, joint(floors) + RIM + above, 3.4 if side is SHARP else 2.6, bottom, far)
    if far:
        m.wall("glass", ROOMS, SOFFIT, 104, True)
        for side, _, _, floors, _ in CORNERS:  # The deep part of the balconies is dark
            m.panel("concrete:dark", side, .3, side.length * .6, SOFFIT, joint(floors), DEEP - .1)
            m.panel("glass", side, side.length * .6, side.length - FIN, SOFFIT, joint(floors), DEEP - .1)
    else:                                      # The rooms behind the corners, and the gaps beside the fins
        ends = lambda side: (2.1 if side is SHARP else .3, side.length - FIN)
        for side, end, reach, floors, _ in CORNERS:
            m.panel("glass", side, *ends(side), SOFFIT, joint(floors), DEEP - .06)
        m.wall("concrete:dark", [ROOMS[8], ROOMS[9]], SOFFIT, joint(39))
        m.panel("concrete:dark", NORTH, -.3, .5, SOFFIT, 117.5, .9)
    wide_bay(m, far)
    notch(m, bottom, far)
    foot(m, bottom, far)
    roofs(m, far)
    m.place(turn, mirror, shift, base)
    return m


for name in TOWERS:
    for far in (False, True):
        build(name, far).save(Path(__file__).with_name(f"{name}{'-far' if far else ''}.glb"))
