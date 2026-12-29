"""The Palm House in Kew Gardens, by Decimus Burton and Richard Turner, a curved house of iron and glass.

OSM way/4803632 v20, EA 1 m LiDAR and the photos in models.geojson. x runs across the house to the east and y along it to the
north, from its middle. z is above sea level. All in metres.
The plan is from OSM and the heights and curves of the roofs are from the survey. The places of the ribs, the lanterns, the
porches and the ladders come from eight photos whose cameras were fitted to both. The real glazing bars stand 0.23 m apart.
Here they are wider and 0.54 m apart, so that they do not flicker from afar. The plants inside are made up."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

HERE = Path(__file__).resolve().parent
LEVEL = 6.5                                 # the terrace, where the map puts y = 0
MIDDLE = np.array([-.008, .161])            # the middle of the house, east and north of E518654 N176948
TURN = np.radians(20.28)                    # the way of x
DEPTH = LEVEL - 2                           # the foot of all walls

BAY = 3.81                                  # from rib to rib
FOOT = 7.2                                  # the top of the low stone base, where the glass begins
SIDE, WING = 15.6, 8.0                      # half the width of the middle and of the wings at the foot
HALF, STRAIGHT = 21.3, 47.95                # half the length of the middle, and where the round ends begin
CLERE, CLERE_TOP = 14.8, 16.85              # the upright windows between the two roofs of the middle
WALL, WALL_LONG = 7.9, 13.4                 # half the width and the length of these windows
LANTERN = 2.3, 8.25, 23.65, 24.65, 25.5     # the lantern on top: half its width and length, foot, eaves and top
RIDGE = 2.1, 14.8, 15.65, 16.37             # the lantern of the wings: half its width, foot, eaves and top
PORCH = 1.9, 12.85, 16.55                   # the porches in the middle: half the width, where the arch begins, and the front

MATERIALS = {
    "white": (0xB9B8AF, 0, .7),             # ribs and frames
    "bars": (0x85867B, 0, .8),
    "stone": (0x8D8778, 0, .95),
    "clear": (0x9DA298, 0, .1),
    "lining": (0xB0B6AB, 0, 1),             # the old glass of the far side
    "leaf": (0x485640, 0, 1),
    "leaf:pale": (0x617153, 0, 1),
    "steel": (0xA3A6A4, .2, .6),            # the ladders
}


class House(Model):
    """Takes x, y and z along the house, and turns them into the axes of the map."""
    def add(self, name, tris):
        t = np.asarray(tris, float).reshape(-1, 3, 3)
        c, n = np.cos(TURN), np.sin(TURN)
        e, u = MIDDLE[0] + t[..., 0] * c - t[..., 1] * n, MIDDLE[1] + t[..., 0] * n + t[..., 1] * c
        super().add(name, np.stack([e, t[..., 2] - LEVEL, -u], -1))


def quads(m, name, a, b, look):
    """The faces between two lines with as many points. look is a way or a list of ways that the faces look."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    look = np.broadcast_to(np.asarray(look, float), (len(a), 3))[:-1]
    keep = np.linalg.norm(n, axis=1) > 1e-6
    back = (n * np.concatenate([look, look])).sum(1) < 0
    t[back] = t[back][:, ::-1]
    m.add(name, t[keep])
    if name == "clear":                     # Old glass between many bars is far from clear, so it has two layers.
        m.add(name, t[keep])
        if m.lined:                         # The far side, seen from inside. No photo shows the sky through the house.
            m.add("lining", t[keep][:, ::-1])


def box(m, name, x0, x1, y0, y1, z0, z1, skip=(0,)):
    m.hexa(name, [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], skip)


def rod(m, name, a, b, wide, deep, out):
    m.beam(name, a, b, wide, deep, out)


class Arc:
    """The curve of a roof from its foot to its top: how far out it is at a height. bend is the radius."""
    def __init__(self, x0, z0, x1, z1, bend):
        a, b = np.array([x0, z0]), np.array([x1, z1])
        d = b - a
        size = np.linalg.norm(d)
        self.c = (a + b) / 2 - np.array([d[1], -d[0]]) / size * np.sqrt(bend ** 2 - size ** 2 / 4)
        self.r, self.z0, self.z1 = bend, z0, z1
        self.ends = [np.arctan2(*(p - self.c)[::-1]) for p in (a, b)]

    def __call__(self, z):
        return self.c[0] + np.sqrt(np.maximum(self.r ** 2 - (np.asarray(z, float) - self.c[1]) ** 2, 0))

    def levels(self, n):
        return self.c[1] + self.r * np.sin(np.linspace(*self.ends, n + 1))

    def height(self, x):
        return self.c[1] + np.sqrt(np.maximum(self.r ** 2 - (np.asarray(x, float) - self.c[0]) ** 2, 0))

    def way(self, z):
        """Out and up, square to the curve."""
        return np.stack([self(z) - self.c[0], np.asarray(z, float) - self.c[1]], -1) / self.r


WINGS = Arc(WING, FOOT, RIDGE[0], RIDGE[1], 12)
LOW = Arc(SIDE, FOOT, WALL, CLERE, 10.3)
LOW_LONG = Arc(HALF, FOOT, WALL_LONG, CLERE, 10.3)
HIGH = Arc(WALL, CLERE_TOP, LANTERN[0], LANTERN[2], 9.4)
HIGH_LONG = Arc(WALL_LONG, CLERE_TOP, LANTERN[1], LANTERN[2], 9.4)


def reach(levels, low, high):
    """The heights of a bar that begins and ends between two levels."""
    z = levels[(levels > low + .05) & (levels < high - .05)]
    return np.r_[low, z, high]


def bar(m, name, p, side, look, wide, out=0., lift=.03):
    """A bar on the glass along the points p. side is the way across it. out is how far a rib stands up."""
    p, look = np.asarray(p, float), np.broadcast_to(np.asarray(look, float), np.shape(p))
    side = np.broadcast_to(np.asarray(side, float), p.shape) * wide / 2
    top = p + look * (lift + out)
    quads(m, name, top - side, top + side, look)
    if out:
        for q in (-1, 1):
            quads(m, name, top + q * side, p + q * side - look * .05, q * side)


class Roof:
    """One curved side of a roof. place(s, z) gives a point and way(s, z) the way it looks. s runs along the foot."""
    def __init__(self, m, levels, place, way, along):
        self.m, self.levels, self.place, self.way, self.along = m, levels, place, way, along

    def glass(self, left, right):
        """left and right give s at each height."""
        z = self.levels
        quads(self.m, "clear", self.place(left(z), z), self.place(right(z), z), self.way(z))

    def bar(self, name, q, low, high, wide, out=0., every=1):
        z = reach(self.levels[::every], low, high)
        if high - low > .15:
            bar(self.m, name, self.place(np.full(len(z), q), z), self.along, self.way(z), wide, out)

    def rail(self, name, z, s0, s1, wide=.1, out=0.):
        a = np.array([[s0], [s1]])[:, 0]
        way = self.way(np.array([z, z]))
        p = self.place(a, np.array([z, z]))
        up = np.cross(way[0], self.along)
        bar(self.m, name, p, up / np.linalg.norm(up), way, wide, out, .035)


def flat_side(m, levels, axis, sign, arc):
    """A roof over a straight wall. axis 0 looks to the east or west, and 1 to the north or south."""
    unit = np.eye(3)

    def place(q, z):
        p = np.zeros((len(z), 3))
        p[:, axis], p[:, 1 - axis], p[:, 2] = sign * arc(z), q, z
        return p

    def way(z):
        w = arc.way(z)
        return w[:, :1] * sign * unit[axis] + w[:, 1:] * unit[2]
    return Roof(m, levels, place, way, unit[1 - axis])


def line(m, name, x, y, z, way, wide, out):
    """A rib along a hip or a valley."""
    p = np.stack([x, y, z], -1)
    ahead = np.gradient(p, axis=0)
    side = np.cross(ahead, way)
    bar(m, name, p, side / np.linalg.norm(side, axis=1)[:, None], np.asarray(way) / np.linalg.norm(way), wide, out)


def between(ribs, n, top):
    """The places of the thin bars between ribs, up to a last one."""
    edges = [*ribs, top]
    return [a + (b - a) * k / max(1, round((b - a) / BAY * n)) for a, b in zip(edges, edges[1:]) for k in range(1, max(1, round((b - a) / BAY * n)))]


def lower(m, steps, thin, rib):
    """The low roof of the middle and the two wings."""
    z = WINGS.levels(steps)
    z[0], z[-1] = FOOT, CLERE
    full = bool(thin)
    # The long sides of the middle. The bars stop at the hips, and the middle bay is open for the porch.
    ribs = [BAY / 2 + BAY * k for k in range(5)]
    for sign in (-1, 1):
        r = flat_side(m, z, 0, sign, LOW)
        for q in (-1, 1):
            r.glass(lambda h: np.full(len(h), q * PORCH[0]), lambda h: q * LOW_LONG(h))
            for k in ribs:
                r.bar("white", q * k, FOOT, min(CLERE, LOW_LONG.height(k)) if k > WALL_LONG else CLERE, *rib)
            for k in between(ribs, thin, HALF) if full else ():
                r.bar("bars", q * k, FOOT, LOW_LONG.height(k) if k > WALL_LONG else CLERE, .1)
            if full:
                r.rail("white", 9.8, q * PORCH[0], q * float(LOW_LONG(9.8)))
    # Its ends, on both sides of the wings.
    ribs = [BAY, SIDE - BAY]
    for sign in (-1, 1):
        r = flat_side(m, z, 1, sign, LOW_LONG)
        for q in (-1, 1):
            r.glass(lambda h: q * WINGS(h), lambda h: q * LOW(h))
            for k in ribs + (between([RIDGE[0], BAY, SIDE - BAY], thin, SIDE) if full else []):
                low = float(WINGS.height(k)) if k < WING else FOOT
                high = float(LOW.height(k)) if k > WALL else CLERE
                r.bar(*(("white", q * k, low, high, *rib) if k in ribs else ("bars", q * k, low, high, .1)))
            if full:
                r.rail("white", 9.8, q * float(WINGS(9.8)), q * float(LOW(9.8)))
            line(m, "white", q * LOW(z), sign * LOW_LONG(z), z, (q * .5, sign * .5, .4), rib[0] * 1.2, rib[1])
            line(m, "white", q * WINGS(z), sign * LOW_LONG(z), z, (q * .5, sign * .5, .4), rib[0] * 1.2, rib[1])
    # The wings.
    ribs = [STRAIGHT - BAY * k for k in range(8, -1, -1)]
    for sign in (-1, 1):
        for q in (-1, 1):
            r = flat_side(m, z, 0, q, WINGS)
            r.glass(lambda h: sign * LOW_LONG(h), lambda h: np.full(len(h), sign * STRAIGHT))
            for k in ribs:
                r.bar("white", sign * k, float(LOW_LONG.height(k)) if k < HALF else FOOT, CLERE, *rib)
            for k in between(ribs, thin, STRAIGHT) if full else ():
                r.bar("bars", sign * k, float(LOW_LONG.height(k)) if k < HALF else FOOT, CLERE, .1)
            if full:
                r.rail("white", 9.8, sign * float(LOW_LONG(9.8)), sign * STRAIGHT)
                r.rail("steel", 14.15, sign * float(LOW_LONG(14.15)), sign * STRAIGHT, .12, .08)
        # The round end. Two wide bays on each side of the porch.
        turns = np.radians([0, 41, 82, 98, 139, 180])
        fine = np.concatenate([np.linspace(a, b, max(2, round(np.degrees(b - a) / (8 if full else 21)) + 1))[:-1] for a, b in zip(turns, turns[1:])] + [[np.pi]])

        def spot(t, h):
            return np.stack([WINGS(h) * np.cos(t), sign * (STRAIGHT + WINGS(h) * np.sin(t)), h], -1)

        def way(t, h):
            w = WINGS.way(h)
            return np.stack([w[:, 0] * np.cos(t), sign * w[:, 0] * np.sin(t), w[:, 1]], -1)
        for a, b in zip(fine, fine[1:]):
            quads(m, "clear", spot(a, z), spot(b, z), way((a + b) / 2, z))
        for t in turns[1:-1]:
            bar(m, "white", spot(t, z), (-np.sin(t), sign * np.cos(t), 0), way(t, z), *rib)
        if full:
            for a, b in zip(turns, turns[1:]):
                n = max(2, round(np.degrees(b - a) / 4.1))
                for k in range(1, n):
                    # Every second bar stops halfway up, because the bars meet there.
                    t, h = a + (b - a) * k / n, z[:len(z) - 3] if k % 2 else z
                    bar(m, "bars", spot(t, h), (-np.sin(t), sign * np.cos(t), 0), way(t, h), .1)
            h = np.array([9.72, 9.88])
            for a, b in zip(fine, fine[1:]):
                look = way((a + b) / 2, h) * .04
                quads(m, "white", spot(a, h) + look, spot(b, h) + look, look)


def upper(m, steps, thin, rib):
    """The high roof of the middle, on its upright windows."""
    z = HIGH.levels(steps)
    z[0], z[-1] = CLERE_TOP, LANTERN[2]
    long, short = [BAY / 2 + BAY * k for k in range(3)], [0, WALL / 2]
    for sign in (-1, 1):
        for axis, arc, other, half, ribs in ((0, HIGH, HIGH_LONG, WALL_LONG, long), (1, HIGH_LONG, HIGH, WALL, short)):
            r = flat_side(m, z, axis, sign, arc)
            r.glass(lambda h: -other(h), lambda h: other(h))
            top = LANTERN[1 - axis]
            for q in (-1, 1):
                for k in ribs:
                    if k or q > 0:
                        r.bar("white", q * k, CLERE_TOP, float(other.height(k)) if k > top else LANTERN[2], *rib)
                for k in between(([0] if axis == 0 else []) + ribs, thin, half) if thin else ():
                    r.bar("bars", q * k, CLERE_TOP, float(other.height(k)) if k > top else LANTERN[2], .1)
            if thin:
                r.rail("white", 19.4, -float(other(19.4)), float(other(19.4)))
                r.rail("white", 23., -float(other(23.)), float(other(23.)), .12, .1)
        for q in (-1, 1):
            line(m, "white", q * HIGH(z), sign * HIGH_LONG(z), z, (q * .5, sign * .5, .4), rib[0] * 1.2, rib[1])


def upright(m, a, b, z0, z1, posts, thin, wide=.16, name="white"):
    """A row of upright windows between two points, with the outside on the right. posts has their places, and thin the
    number of lights between two of them."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    size = np.linalg.norm(b - a)
    way = (b - a) / size
    out = np.array([way[1], -way[0], 0])
    p = lambda q, z: np.array([*(a + way * q), z])
    quads(m, "clear", [p(0, z0), p(size, z0)], [p(0, z1), p(size, z1)], out)
    side = np.array([*way, 0])
    for q in posts:
        bar(m, name, [p(q, z0), p(q, z1)], side, out, wide, .08 if m.full else 0)
    for q0, q1 in zip(posts, posts[1:]):
        for k in range(1, thin):
            q = q0 + (q1 - q0) * k / thin
            bar(m, name, [p(q, z0), p(q, z1)], side, out, .09)


def ring(m, name, points, z0, z1, d0, d1):
    """A band round a closed line, anticlockwise from above, that stands out by d1 from a line moved by d0."""
    line_ = s.Polygon(points)
    inner, outer = (np.asarray(s.geometry.polygon.orient(line_.buffer(d, join_style="mitre")).exterior.coords) for d in (d0, d1))
    ways = np.diff(outer, axis=0)
    look = np.stack([ways[:, 1], -ways[:, 0], 0 * ways[:, 0]], -1)
    at = lambda c, z: np.c_[c, np.full(len(c), z)]
    for k in range(len(ways)):
        quads(m, name, at(outer[k:k + 2], z0), at(outer[k:k + 2], z1), look[k])
    if m.full:
        for k in range(len(ways)):
            quads(m, name, at(inner[k:k + 2], z1), at(outer[k:k + 2], z1), (0, 0, 1))
            quads(m, name, at(inner[k:k + 2], z0), at(outer[k:k + 2], z0), (0, 0, -1))


def lanterns(m, full):
    """The upright windows of the middle and the lanterns."""
    x, y = WALL, WALL_LONG
    corners = [(x, -y), (x, y), (-x, y), (-x, -y)]
    long = [0, *(y + k * BAY for k in (-2.5, -1.5, -.5, .5, 1.5, 2.5)), 2 * y]
    for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        upright(m, a, b, CLERE, CLERE_TOP, long if k % 2 == 0 else [0, x / 2, x, 1.5 * x, 2 * x], 4 if full else 1)
    ring(m, "white", corners, CLERE_TOP - .2, CLERE_TOP + .05, -.1, .2)
    if full:
        ring(m, "white", corners, CLERE - .05, CLERE + .15, -.05, .1)
    x, y, z0, z1, z2 = LANTERN
    corners = [(x, -y), (x, y), (-x, y), (-x, -y)]
    long = [0, *(y + k * BAY for k in (-1.5, -.5, .5, 1.5)), 2 * y]
    for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        upright(m, a, b, z0, z1, long if k % 2 == 0 else [0, x * 2 / 3, x * 4 / 3, 2 * x], (4 if k % 2 == 0 else 2) if full else 1)
    ring(m, "white", corners, z1 - .08, z1 + .08, -.05, .12)
    if full:
        ring(m, "white", corners, z0 - .05, z0 + .12, -.05, .1)
    # Its round roof, with ends that curve down.
    t = np.linspace(0, np.pi / 2, 5 if full else 3)
    ex, ey, ez = (x + .1) * np.cos(t), y + .1 - 1.3 * (1 - np.cos(t)), z1 + .05 + (z2 - z1 - .05) * np.sin(t)
    for q in (-1, 1):
        look = np.stack([q * np.cos(t + .15), 0 * t, np.sin(t + .15)], -1)
        quads(m, "clear", np.stack([q * ex, -ey, ez], -1), np.stack([q * ex, ey, ez], -1), look)
        look = np.stack([0 * t, q * np.cos(t + .15), np.sin(t + .15)], -1)
        quads(m, "clear", np.stack([-ex, q * ey, ez], -1), np.stack([ex, q * ey, ez], -1), look)
        if full:
            for k in np.arange(-y + .6, y, .95):
                p = np.stack([q * ex, 0 * t + k, ez], -1)[: 5 if abs(k) < y - 1.3 else 2]
                bar(m, "bars", p, (0, 1, 0), np.stack([q * np.cos(t), 0 * t, np.sin(t)], -1)[:len(p)], .1)
            for g in (-1, 1):
                line(m, "white", g * ex[:-1], q * ey[:-1], ez[:-1], (g * .5, q * .5, .6), .12, .06)
    if full:
        rod(m, "white", (0, -y + 1.2, z2 + .03), (0, y - 1.2, z2 + .03), .14, .1, (0, 0, 1))
    m.lined = full
    # The lanterns of the wings end in a half circle.
    x, z0, z1, z2 = RIDGE
    for sign in (-1, 1):
        start, posts = WALL_LONG, [STRAIGHT - BAY * k for k in range(9, -1, -1)]
        for q in (-1, 1):
            a, b = (q * x, sign * start), (q * x, sign * STRAIGHT)
            places = [0, *(p - start for p in posts[::1 if full else 3])]
            if q * sign < 0:
                a, b, places = b, a, [STRAIGHT - start - p for p in places[::-1]]
            upright(m, a, b, z0, z1, places, 4 if full else 1)
        n = 6 if full else 3
        u = np.linspace(0, np.pi, n + 1)
        c = [(x * np.cos(k), sign * (STRAIGHT + x * np.sin(k))) for k in (u if sign > 0 else u[::-1])]
        for a, b in zip(c, c[1:]):
            upright(m, a, b, z0, z1, [0], 1)
        t = np.linspace(0, np.pi / 2, 5 if full else 3)
        r, h = (x + .12) * np.cos(t), z1 + (z2 - z1) * np.sin(t)
        for q in (-1, 1):
            look = np.stack([q * np.cos(t + .15), 0 * t, np.sin(t + .15)], -1)
            quads(m, "clear", np.stack([q * r, 0 * r + sign * start, h], -1), np.stack([q * r, 0 * r + sign * STRAIGHT, h], -1), look)
            bar(m, "white", [(q * (x + .1), sign * start, z1), (q * (x + .1), sign * STRAIGHT, z1)], (0, 0, 1), (q, 0, 0), .14)
            if full:
                bar(m, "white", [(q * (x + .02), sign * start, z0 + .05), (q * (x + .02), sign * STRAIGHT, z0 + .05)], (0, 0, 1), (q, 0, 0), .14)
                for k in np.arange(start + .5, STRAIGHT, .95):
                    bar(m, "bars", np.stack([q * r, 0 * r + sign * k, h], -1), (0, 1, 0), np.stack([q * np.cos(t), 0 * t, np.sin(t)], -1), .1)
        for a, b in zip(u, u[1:]):
            p = lambda k, g=0.: np.stack([(r + g) * np.cos(k), sign * (STRAIGHT + (r + g) * np.sin(k)), h], -1)
            mid = (a + b) / 2
            quads(m, "clear", p(a), p(b), np.stack([np.cos(t + .15) * np.cos(mid), sign * np.cos(t + .15) * np.sin(mid), np.sin(t + .15)], -1))
            quads(m, "white", [p(a, .03)[0] - (0, 0, .07), p(b, .03)[0] - (0, 0, .07)], [p(a, .03)[0] + (0, 0, .07), p(b, .03)[0] + (0, 0, .07)], (np.cos(mid), sign * np.sin(mid), 0))
            if full:
                bar(m, "bars", p(a), (-np.sin(a), sign * np.cos(a), 0), np.stack([np.cos(t) * np.cos(a), sign * np.cos(t) * np.sin(a), np.sin(t)], -1), .1)


def base(m, full):
    """The low stone wall below the glass, down into the ground."""
    n = 6 if full else 4
    t = np.concatenate([np.linspace(0, 82, n), np.linspace(98, 180, n)])
    end = lambda sign: [(WING * np.cos(np.radians(k)), sign * (STRAIGHT + WING * np.sin(np.radians(k)))) for k in t]
    plan = [(WING, HALF), *end(1), (-WING, HALF), (-SIDE, HALF), (-SIDE, -HALF), (-WING, -HALF), *end(-1)[::-1], (WING, -HALF), (SIDE, -HALF), (SIDE, HALF)]
    p = np.asarray(s.geometry.polygon.orient(s.Polygon(plan).buffer(.05, join_style="mitre")).exterior.coords)
    for a, b in zip(p, p[1:]):
        look = (b[1] - a[1], a[0] - b[0], 0)
        quads(m, "stone", [(*a, DEPTH), (*b, DEPTH)], [(*a, FOOT - .12), (*b, FOOT - .12)], look)
        quads(m, "white", [(*a, FOOT - .12), (*b, FOOT - .12)], [(*a, FOOT + .02), (*b, FOOT + .02)], look)
    # The floor. It lies above the ground of the map and cannot be reached.
    for r in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(p))):
        c = np.asarray(s.geometry.polygon.orient(r).exterior.coords)[:3]
        m.add("leaf", [(*q, LEVEL + .3) for q in c])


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


def porch(m, sign, full):
    """The tall porch with a round head in the middle of a long side."""
    half, z, front = PORCH
    f = Face(m, (sign * front, -sign * half), (sign * front, sign * half))
    steps = 12 if full else 6
    head = lambda r, foot: f.opening(half, r, foot, z + r, True, steps)
    body = head(half, DEPTH)
    if not full:
        hole = f.opening(half, 1.57, LEVEL + .9, z + 1.57, True, steps)
        f.relief("white", body.difference(hole), -.3, 0, "none")
        f.relief("clear", hole, 0, 0, "none")
        f.box("white", half - 1.57, half + 1.57, 12.72, 13.05, -.1, .03, (0, 1, 3, 4, 5))
    else:
        f.relief("white", body.difference(head(1.57, LEVEL + .02)), -.35, .06)
        f.relief("white", head(1.72, LEVEL + .02).difference(head(1.57, LEVEL + .02)), .06, -.02, "none")
        door = head(1.57, LEVEL - .1)
        holes = [s.box(half + c - .335, a, half + c + .335, b).buffer(-.1).buffer(.1, quad_segs=2)
                 for c in (-1.16, -.387, .387, 1.16) for a, b in ((11.03, 12.69), (9.27, 10.95), (7.51, 9.19))]
        # The fan above the doors.
        c = s.Point(half, 13.1)
        fan = head(1.5, 13.1).intersection(s.box(0, 13.1, 9, 99))
        spokes = s.union_all([s.LineString([(half + .7 * np.cos(t), 13.1 + .7 * np.sin(t)), (half + 1.6 * np.cos(t), 13.1 + 1.6 * np.sin(t))]).buffer(.03, cap_style="flat")
                              for t in np.linspace(0, np.pi, 8)[1:-1]])
        circle = c.buffer(.78, quad_segs=5).difference(c.buffer(.71, quad_segs=5))
        holes.append(fan.difference(s.union_all([spokes, circle])))
        leaf = door.difference(s.union_all(holes))
        f.relief("white", leaf, -.25, -.18, "holes")
        f.relief("clear", door.intersection(s.box(0, 7.4, 9, 99)), -.24, -.24, "none")
        for q in (-1.16, -.387, .387, 1.16):
            f.box("white", half + q - .27, half + q + .27, 6.72, 7.32, -.18, -.14, (4,))
        f.box("white", half - 1.57, half + 1.57, 12.78, 13.05, -.2, -.05, (4,))
        for q in (0, 2 * half):
            f.box("white", q - .12, q + .12, z - .12, z + .06, -.4, .14, (4,))
    # Its sides, from the front to the curved roof, and its round top.
    levels = WINGS.levels(8 if full else 3)
    levels = np.r_[FOOT, levels[(levels > FOOT + .1) & (levels < z - .3)], z]
    for q in (-1, 1):
        x0 = sign * LOW(levels)
        edge = np.stack([x0, 0 * x0 + q * half, levels], -1)
        lead = edge.copy()
        lead[:, 0] = sign * front
        quads(m, "clear", edge, lead, (0, q, 0))
        quads(m, "stone", [(sign * (SIDE - .1), q * half, DEPTH), (sign * front, q * half, DEPTH)], [(sign * (SIDE - .1), q * half, FOOT), (sign * front, q * half, FOOT)], (0, q, 0))
        bar(m, "white", [(sign * float(LOW(z)), q * half, z), (sign * front, q * half, z)], (0, 0, 1), (0, q, 0), .3, .05 if full else 0)
        if full:
            for x in np.arange(front - .6, LOW(z), -.6):
                low = FOOT if x > SIDE else float(LOW.height(x))
                bar(m, "white", [(sign * x, q * half, low), (sign * x, q * half, z)], (1, 0, 0), (0, q, 0), .09)
    t = np.linspace(0, np.pi, 13 if full else 7)
    top = z + half * np.sin(t)
    a = np.stack([sign * LOW(np.minimum(top, CLERE)), half * np.cos(t), top], -1)
    b = np.stack([0 * t + sign * front, half * np.cos(t), top], -1)
    mid = t + (t[1] - t[0]) / 2
    quads(m, "clear", a, b, np.stack([0 * t, np.cos(mid), np.sin(mid)], -1))
    if full:
        for x in np.arange(front - .6, WALL + .5, -.6):
            keep = LOW(np.minimum(top, CLERE)) < x
            if keep.sum() > 1:
                p = np.stack([0 * t + sign * x, half * np.cos(t), top], -1)[keep]
                bar(m, "bars", p, (1, 0, 0), np.stack([0 * t, np.cos(t), np.sin(t)], -1)[keep], .09)


def end_porch(m, sign, full):
    """The small porch at a round end."""
    half, front, z, top = 1.2, 57.45 if sign > 0 else 56.9, 8.95, 9.2
    f = Face(m, (sign * half, sign * front), (-sign * half, sign * front))
    body = s.Polygon([(0, DEPTH), (2 * half, DEPTH), (2 * half, z), (half, top), (0, z)])
    holes = [s.box(x, a, x + .84, b) for x in (.28, 1.28) for a, b in (((7.5, 8.75),) if not full else ((7.3, 8.1), (8.2, 8.75)))]
    f.relief("white", body.difference(s.union_all(holes)), -.08, 0, "holes" if full else "none")
    f.relief("clear", s.union_all(holes), -.05 if full else 0, -.05 if full else 0, "none")
    levels = np.array([FOOT, 8, z])
    for q in (-1, 1):
        inner = sign * (STRAIGHT + np.sqrt(WINGS(levels) ** 2 - half ** 2))
        a = np.stack([0 * levels + q * half, inner, levels], -1)
        b = a.copy()
        b[:, 1] = sign * front
        quads(m, "clear", a, b, (q, 0, 0))
        back = sign * (STRAIGHT + WING - .3)
        quads(m, "white", [(q * half, back, DEPTH), (q * half, sign * front, DEPTH)], [(q * half, back, FOOT), (q * half, sign * front, FOOT)], (q, 0, 0))
        bar(m, "white", [a[-1] - (0, 0, .07), b[-1] - (0, 0, .07)], (0, 0, 1), (q, 0, 0), .16)
        if full:
            for y in np.linspace(STRAIGHT + WING + .1, front, 4):
                bar(m, "white", [(q * half, sign * y, FOOT), (q * half, sign * y, z)], (0, 1, 0), (q, 0, 0), .09)
        roof = sign * (STRAIGHT + float(WINGS(top)) - .1)
        quads(m, "white", [(q * half * 1.05, roof, z), (q * half * 1.05, sign * (front + .06), z)], [(0, roof, top + .02), (0, sign * (front + .06), top + .02)], (0, 0, 1))


def brackets(m):
    """The curved iron brackets that hold the upright windows of the middle."""
    t = np.linspace(0, np.pi / 2, 6)
    for x, y, way in [*((q * WALL, k * BAY, (q, 0)) for q in (-1, 1) for k in (-2.5, -1.5, -.5, .5, 1.5, 2.5)),
                      *((q * WALL / 2, g * WALL_LONG, (0, g)) for q in (-1, 1) for g in (-1, 1)),
                      *((q * WALL, g * WALL_LONG, w) for q in (-1, 1) for g in (-1, 1) for w in ((q, 0), (0, g)))]:
        way = np.array(way)
        out, h = .16 + 1.2 * (1 - np.cos(t)), 16.55 - 1.72 * np.sin(t)
        p = np.c_[np.array([x, y]) + out[:, None] * way, h]
        look = np.c_[np.sin(t)[:, None] * 0 + np.cos(t)[:, None] * way, np.sin(t)]
        side = np.array([-way[1], way[0], 0])
        for g in (1, -1):
            bar(m, "white", p, side, g * look, .12, 0, .07)
        for g in (-1, 1):
            quads(m, "white", p - .07 * look + g * .06 * side, p + .07 * look + g * .06 * side, g * side)
        c = np.array([x, y]) + .42 * way
        n = s.Point(0, 0).buffer(.22, quad_segs=2)
        for g in (-1, 1):
            e = np.asarray(s.geometry.polygon.orient(n).exterior.coords)[:-1]
            pts = np.c_[c + e[:, :1] * way, 15.12 + e[:, 1]] + g * .05 * side
            fan = [[pts[0], pts[k], pts[k + 1]] for k in range(1, len(pts) - 1)]
            nrm = np.cross(np.subtract(fan[0][1], fan[0][0]), np.subtract(fan[0][2], fan[0][0]))
            m.add("white", [r if nrm @ (g * side) > 0 else r[::-1] for r in fan])


def ladders(m):
    """Four curved ladders for the cleaners, one on each side of the high roof, with hoops over the lantern."""
    z = np.linspace(CLERE_TOP + .1, 23.8, 9)
    for axis, sign, at, arc in ((0, 1, 4.6, HIGH), (0, -1, 4.6, HIGH), (1, 1, -1.9, HIGH_LONG), (1, -1, -1.9, HIGH_LONG)):
        r = flat_side(m, z, axis, sign, arc)
        look, unit = r.way(z), np.eye(3)[1 - axis]
        for q in (-.28, .28):
            p = r.place(np.full(len(z), at + q), z) + look * .4
            for g in (-1, 1):
                bar(m, "steel", p, unit, g * look, .08, 0, .05)
                quads(m, "steel", p - .05 * look + g * .04 * unit, p + .05 * look + g * .04 * unit, g * unit)
        rungs = np.linspace(z[0], z[-1], 15)
        way = r.way(rungs)
        p = r.place(np.full(15, at), rungs) + way * .4
        for a, w in zip(p, way):
            up = np.cross(w, unit)
            quads(m, "steel", [a - .28 * unit - up * .05, a + .28 * unit - up * .05], [a - .28 * unit + up * .05, a + .28 * unit + up * .05], w)
        # The carriage at its foot.
        c = r.place(np.array([at]), z[:1])[0]
        size = np.where(np.arange(3) == 1 - axis, .6, .25)
        c = c + look[0] * .45
        box(m, "steel", c[0] - size[0], c[0] + size[0], c[1] - size[1], c[1] + size[1], c[2] - .1, c[2] + .2, ())
    t = np.linspace(.35, np.pi - .35, 9)
    for y in (4.3, 4.9):
        p = np.stack([2.9 * np.cos(t), 0 * t + y, 24.6 + 1.9 * np.sin(t)], -1)
        look = np.stack([np.cos(t), 0 * t, np.sin(t)], -1)
        for g in (-1, 1):
            bar(m, "steel", p, (0, 1, 0), g * look, .08, 0, .04)
            quads(m, "steel", p - .04 * look + (0, g * .04, 0), p + .04 * look + (0, g * .04, 0), (0, g, 0))


def plants(m, full):
    """Simple dark plants, so that the house does not look empty."""
    dice = np.random.default_rng(4)

    def under(x, y):
        """The height of the low roof at a place."""
        x, y = abs(x), abs(y)
        middle = min(LOW.height(max(x, WALL)), LOW_LONG.height(max(y, WALL_LONG))) if x < SIDE and y < HALF else 0
        r = np.hypot(x, max(0, y - STRAIGHT))
        wing = WINGS.height(max(r, RIDGE[0])) if r < WING else 0
        return max(middle, wing)

    def bush(x, y, r, z1, name):
        z1 = min(z1, under(abs(x) + .5 * r, abs(y) + .5 * r) - .5)
        n = 6
        u = np.arange(n + 1) * 2 * np.pi / n + dice.random() * 6
        wob = 1 + .25 * (dice.random(n) - .5)
        wob = np.r_[wob, wob[:1]]
        z0 = LEVEL + .3
        rows = [(1., z0), (.98, z0 + (z1 - z0) * .6), (.6, z0 + (z1 - z0) * .9)]
        c = [np.stack([x + r * k * wob * np.cos(u), y + r * k * wob * np.sin(u), 0 * u + h], -1) for k, h in rows]
        mid = u + np.pi / n
        for a, b, up in zip(c, c[1:], (0, .8)):
            quads(m, name, a, b, np.stack([np.cos(mid), np.sin(mid), 0 * u + up], -1))
        quads(m, name, c[-1], np.tile([x, y, z1], (n + 1, 1)), (0, 0, 1))

    def palm(x, y, z1, r):
        rod(m, "leaf:pale", (x, y, LEVEL), (x, y, z1 - .3), .3, .3, (1, 0, 0))
        n = 9
        for k in range(n):
            t = 2 * np.pi * k / n + x
            w, side = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0])
            c = np.array([x, y, z1])
            p = [c, c + w * r * .55 + (0, 0, .35 * r), c + w * r + (0, 0, -.25 * r)]
            wide = [.08, .3 * r / 2, .03]
            for g in (-1, 1):
                quads(m, "leaf:pale", [a - side * d for a, d in zip(p, wide)], [a + side * d for a, d in zip(p, wide)], (0, 0, g))
    if not full:
        # From afar the plants are a few long hedges.
        def hedge(x0, x1, y0, y1, z1, lean=2.2):
            c = [(x, y, z) for z, d in ((LEVEL + .3, 0), (z1 - 3.2, .1), (z1, lean)) for x, y in ((x0 + d, y0 + d), (x1 - d, y0 + d), (x1 - d, y1 - d), (x0 + d, y1 - d))]
            m.hexa("leaf", c[:8], (0, 1))
            m.hexa("leaf", c[4:], (0,))
        for sign in (-1, 1):
            hedge(-5.8, 5.8, *sorted((sign * (HALF - 6), sign * (STRAIGHT + 2))), 13.5)
            hedge(*sorted((sign * 2, sign * 13.4)), -19, 19, 13.4, 2.4)
            hedge(*sorted((sign * 2, sign * 9)), -14.4, 14.4, 14.6, 1.4)
        return
    names = lambda: "leaf:pale" if dice.random() < .35 else "leaf"
    for sign in (-1, 1):
        for y in np.arange(HALF - 4, STRAIGHT + 3, 3.4):
            for x in (-4.4, 4.4):
                bush(x + .5 * dice.random() - .25, sign * y, 1.9, 10.6 + 1.6 * dice.random(), names())
            bush(dice.random() - .5, sign * (y + 1.7), 2., 12. + 1.7 * dice.random(), names())
    for x in (-11.6, -5.2, 5.2, 11.6):
        for y in np.arange(-17, 18, 3.4):
            if abs(x) < 10 or abs(y) > 2.5:
                bush(x + dice.random() - .5, y, 2.3, (11.4 if abs(x) > 10 else 13.6) + 1.6 * dice.random(), names())
    for x, y in ((-3, -9), (3.5, -6), (-3.5, -2), (3, 2.5), (-3, 6), (3.2, 9)):
        palm(x, y, 17.4 + 2.2 * dice.random(), 2.8)


def make(full):
    m = House(MATERIALS)
    m.full, m.lined = full, full
    base(m, full)
    if full:
        lower(m, 8, 7, (.18, .12))
        upper(m, 8, 7, (.18, .12))
        brackets(m)
        ladders(m)
    else:
        lower(m, 3, 0, (.3, 0))
        m.lined = True
        upper(m, 4, 0, (.3, 0))
    lanterns(m, full)
    m.lined = False
    for sign in (-1, 1):
        porch(m, sign, full)
        end_porch(m, sign, full)
    plants(m, full)
    m.save(HERE / f"kew-palm-house{'' if full else '-far'}.glb")


make(True)
make(False)
