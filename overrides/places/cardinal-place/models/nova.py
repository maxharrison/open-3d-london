"""Nova South and Nova North, the two office blocks of 2017 with sharp prisms and red glass. This script writes both models.

Each block is two prisms side by side. The 1 m survey gives the edges of their roofs and shows that each roof is one tilted
plane, with an error below 1 m. OSM ways 451259201 and 451259202 have the same shape but lie up to 4 m off, so the walls follow
the survey. The photos give the rest: the red wall with its white diamonds, the red wedges at the corners, the bent white ribs,
the walls of white shingles, and the slanting struts at the foot. x runs to the east and y to the north, in metres."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import cover, frame, p3, poly, quad, tube

MATERIALS = {"glass": (0x86A39C, 0, .08), "glass:red": (0xA82233, 0, .08), "glass:pale": (0xB4C6C2, 0, .08), "dark": (0x2A2F31, .1, .6),
             "white": (0xC3C5C4, 0, .5), "shade": (0x6F7675, 0, .6), "strut": (0x7C8183, .2, .5), "roof": (0x565C5E, .1, .7)}
BASE, FOOT, FLOOR = -3, 8.2, 3.9                            # Below the ground, the top of the open foot, and a floor
DEEP, SHOP, FLUSH = 1.3, .5, .02                            # How far the glass at the ground stands behind the wall above


class Face:
    """A wall between a line on the ground and the edge of the roof above it. The two can differ, so a wall can twist a little.
    x runs along it in metres and z up. Seen from outside, it goes from left to right."""
    def __init__(self, m, a, b, roof, top=None):
        self.m, self.a, self.b, self.roof = m, np.array(a, float), np.array(b, float), roof
        self.c, self.d = (np.array(p, float) for p in top or (a, b))
        self.length = np.linalg.norm(self.b - self.a)
        self.out = np.array([(self.b - self.a)[1], (self.a - self.b)[0]]) / self.length

    def top(self, x):
        t = x / self.length
        return self.roof(self.c + (self.d - self.c) * t)

    def at(self, x, z, d=0):
        t, k = x / self.length, max(z, 0) / self.top(x)
        low, high = self.a + (self.b - self.a) * t, self.c + (self.d - self.c) * t
        return p3(low + (high - low) * k + self.out * d, z)

    def quad(self, name, p, q, r, t, d=0):
        """Four corners as (x, z), all at one depth."""
        quad(self.m, name, *(self.at(*c, d) for c in (p, q, r, t)), p3(self.out, 0) - p3((0, 0), 0))

    def fill(self, name, z0, z1=None, x0=0, x1=None, d=0, step=9):
        """The wall itself, from z0 up to z1 or to the roof. z0 can depend on x."""
        x1 = self.length if x1 is None else x1
        low = z0 if callable(z0) else lambda x: z0
        cuts = np.linspace(x0, x1, max(2, int(np.ceil((x1 - x0) / step)) + 1))
        for p, q in zip(cuts, cuts[1:]):
            h, j = (self.top(p), self.top(q)) if z1 is None else (z1, z1)
            self.quad(name, (p, low(p)), (q, low(q)), (q, j), (p, h), d)

    def shape(self, name, shape, d):
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .02:
                ring = [np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3] for t in s.get_parts(s.constrained_delaunay_triangles(part))]
                self.m.add(name, [[self.at(*p, d) for p in t] for t in ring])

    def outline(self, low=0):
        low = low if callable(low) else lambda x, low=low: low
        xs = np.linspace(0, self.length, 8)
        return s.Polygon([*((x, low(x)) for x in xs), *((x, self.top(x)) for x in xs[::-1])]).buffer(0)

    def bar(self, name, p, q, width, d0, d1):
        """A bar on the wall from p to q, with its two long sides."""
        half = width / 2
        self.quad(name, (p[0] - half, p[1]), (p[0] + half, p[1]), (q[0] + half, q[1]), (q[0] - half, q[1]), d1)
        along = p3((self.b - self.a) / self.length, 0) - p3((0, 0), 0)
        for sign in (-1, 1):
            quad(self.m, name, *(self.at(c[0] + sign * half, c[1], d) for c, d in ((p, d0), (p, d1), (q, d1), (q, d0))), along * sign)


def levels(low, high):
    return [z for z in np.arange(FOOT, high, FLOOR) if z > low]


def ribs(f, far, rng, d=0):
    """Green glass behind white ribs that bend a little at every floor."""
    f.fill("glass", FOOT, d=d)
    count = round(f.length / 2)
    xs = [f.length * (k + .5) / count for k in range(count)]
    if far:
        for x in xs:
            f.quad("white", (x - .22, FOOT), (x + .22, FOOT), (x + .22, f.top(x)), (x - .22, f.top(x)), .15)
        return
    for z in levels(FOOT, max(f.top(0), f.top(f.length))):
        # The band of each floor, as far as the roof is above it.
        reach = [x for x in np.linspace(0, f.length, 41) if f.top(x) > z + 1]
        if len(reach) > 1:
            for h, wide in ((z, .16), (z + 1, .1)):
                f.quad("dark", (reach[0], h), (reach[-1], h), (reach[-1], h + wide), (reach[0], h + wide), .04)
            for x in xs:
                if rng.random() < .18 and f.top(x) > z + FLOOR and x + 1.85 < f.length:
                    f.quad("glass:pale", (x + .15, z + rng.choice([1.2, 2])), (x + 1.85, z + rng.choice([1.2, 2])), (x + 1.85, z + FLOOR - .1), (x + .15, z + FLOOR - .1), .02)
    for n, x in enumerate(xs):
        bend = lambda k: .2 * np.sin(1.9 * k + .55 * n)
        nodes = [FOOT, *[z for z in np.arange(FOOT + FLOOR, f.top(x), FLOOR)], f.top(x) + .5]
        for k, (z0, z1) in enumerate(zip(nodes, nodes[1:])):
            f.bar("white", (x + bend(k), z0), (x + bend(k + 1), z1), .2, 0, .5)


def shingles(f, far, rng, low=FOOT):
    """White metal shingles with dark slits between them. The slits lean to and fro from floor to floor."""
    f.fill("white", low)
    pitch = 1.55
    count = round(f.length / pitch)
    if far:
        for z in np.arange(low, max(f.top(0), f.top(f.length)), 2 * FLOOR):
            for k in range(0, count, 2):
                x = (k + 1) * f.length / count
                top = min(z + 2 * FLOOR, f.top(x) - .5)
                if top > z + 1:
                    f.quad("shade", (x - .3, z), (x + .3, z), (x + .8, top), (x + .2, top), .08)
        return
    for r, z in enumerate(np.arange(low, max(f.top(0), f.top(f.length)), FLOOR)):
        for k in range(count):
            x = (k + .5 + .25 * (r % 2)) * f.length / count
            lean = .45 * np.sin(2.2 * r + .8 * k)
            top = min(z + FLOOR * 1.02, f.top(x) - .4)
            if top < z + 1 or x + 1.1 > f.length:
                continue
            wide = rng.choice([.25, .4, .55])
            f.quad("dark", (x, z), (x + wide, z), (x + wide * .6 + lean, top), (x + lean, top), .03)
            # The edge of the shingle beside it stands out and catches the light.
            f.bar("white", (x + wide + .12, z), (x + wide * .6 + lean + .12, top), .16, 0, .22)


def red(f, far, low, diamonds=True):
    """Red glass, one pane for every floor, under a net of white diamonds."""
    f.fill("glass:red", low)
    start = low if callable(low) else lambda x: low
    high = max(f.top(0), f.top(f.length))
    if not far:
        for z in np.arange(FLOOR, high, FLOOR):
            for h, wide in ((z, .12), (z + 1, .1)):
                reach = [x for x in np.linspace(0, f.length, 61) if start(x) < h - .2 and f.top(x) > h + .3]
                if len(reach) > 1:
                    f.quad("dark", (reach[0], h), (reach[-1], h), (reach[-1], h + wide), (reach[0], h + wide), .04)
        for x in np.arange(1.5, f.length, 1.5):
            f.quad("dark", (x - .05, start(x)), (x + .05, start(x)), (x + .05, f.top(x)), (x - .05, f.top(x)), .04)
    face = f.outline(low)
    if diamonds:
        wide, tall = 10.4, 15.6
        for k in range(-9, 16):
            for sign in (-1, 1):
                x = f.length - wide * .35 + k * wide - (0 if sign > 0 else 6 * wide)
                line = s.LineString([(x, 0), (x + sign * wide / tall * 100, 100)]).buffer(.24, cap_style="flat")
                f.shape("white", line.intersection(face), .16)
    # The white frame round it.
    f.shape("white", face.difference(face.buffer(-.4, join_style="mitre")) if not far else face.difference(face.buffer(-.6, join_style="mitre")), .18)


def ground(m, faces):
    """The walls at the ground, as one closed ring, so that nobody gets in at a corner. faces lists each wall of the outline in
    turn with its depth behind the wall above. Glass that is set back runs on to the next wall, or a short wall joins the two."""
    along = lambda f: (f.b - f.a) / f.length
    ends = [[f.a - f.out * d, f.b - f.out * d] for f, d in faces]
    for i, (f, _) in enumerate(faces):
        j = (i + 1) % len(faces)
        g, turn = faces[j][0], np.cross([*along(f), 0], [*along(faces[j][0]), 0])[2]
        if abs(turn) > .3:
            step = ends[j][0] - ends[i][1]
            ends[i][1] = ends[j][0] = ends[i][1] + along(f) * np.cross([*step, 0], [*along(g), 0])[2] / turn
        elif np.linalg.norm(ends[j][0] - ends[i][1]) > .01:
            upright(m, "glass", ends[i][1], ends[j][0], BASE, FOOT)
    for (f, d), (a, b) in zip(faces, ends):
        if d < .1:
            upright(m, "glass:red", a, b, BASE, FOOT)
        else:
            Face(m, a, b, f.roof).fill("glass", BASE, FOOT)


def upright(m, name, a, b, z0, z1):
    """A wall that is seen from both sides."""
    n = p3((b[1] - a[1], a[0] - b[0]), 0) - p3((0, 0), 0)
    for out in (n, -n):
        quad(m, name, p3(a, z0), p3(b, z0), p3(b, z1), p3(a, z1), out)


def foot(f, far, struts=True, d=-DEEP):
    """The open foot: bars on the dark glass of ground(), and slanting struts in front of it."""
    inside = Face(f.m, f.a + f.out * d, f.b + f.out * d, f.roof)
    f.quad("strut", (0, FOOT - .4), (f.length, FOOT - .4), (f.length, FOOT), (0, FOOT), .02)
    if far:
        return
    for h, wide in ((.35, .3), (3.6, .25), (5.8, .1)):
        inside.quad("dark", (0, h - wide), (f.length, h - wide), (f.length, h), (0, h), .06)
    for x in np.arange(1.5, f.length, 1.5):
        inside.quad("dark", (x - .05, 0), (x + .05, 0), (x + .05, FOOT), (x - .05, FOOT), .05)
    count = round(f.length / 6.75)
    for k in range(count):
        c = f.length * (k + .5) / count
        if struts:
            for sign in (-1, 1):
                tube(f.m, "strut", f.at(c, FOOT - .2, -.3), f.at(c + sign * 2.2, -1, -.3) - [0, .6, 0], .42, 6)
                tube(f.m, "white", f.at(c + sign * 1.1, FOOT, -.25), f.at(c + sign * 1.1, 3.2, -.3), .16, 4)
        # A door below every second strut.
        if k % 2:
            for x in (-1.1, 0, 1.1):
                inside.bar("white", (c + x, 0), (c + x, 2.6), .1, 0, .2)
            inside.quad("white", (c - 1.2, 2.5), (c + 1.2, 2.5), (c + 1.2, 2.65), (c - 1.2, 2.65), .21)
            inside.quad("glass:pale", (c - 1.1, 0), (c + 1.1, 0), (c + 1.1, 2.5), (c - 1.1, 2.5), .1)


def wedge(m, far, corner, left, right, roof):
    """A red wedge at a corner: a point on the ground, and wide at the roof."""
    top = [(p, roof(np.array(p, float))) for p in (left, right)]
    base = np.array(corner, float)
    q = [p3(base, 0), *(p3(*p) for p in top)]
    out = p3(base - (np.array(left, float) + right) / 2, 0) - p3((0, 0), 0)
    face = np.array([q[0], q[1], q[2]])
    if np.dot(np.cross(face[1] - face[0], face[2] - face[0]), out) < 0:
        face = face[::-1]
    m.add("glass:red", face)
    lift = out / np.linalg.norm(out)
    for sign, p in ((1, q[1]), (-1, q[2])):
        inward = (q[2] - q[1]) / np.linalg.norm(q[2] - q[1]) * sign * .55
        quad(m, "white", q[0] + lift * .1, p + lift * .1, p + inward + lift * .1, q[0] + lift * .1 + inward * .1, lift)
    quad(m, "white", q[1] + lift * .1, q[2] + lift * .1, q[2] + lift * .1 - [0, .6, 0], q[1] + lift * .1 - [0, .6, 0], lift)
    if not far:
        for z in np.arange(FLOOR, min(h for _, h in top), FLOOR):
            a, b = (q[0] + (p - q[0]) * z / p[1] + lift * .05 for p in q[1:])
            quad(m, "dark", a, b, b + [0, .12, 0], a + [0, .12, 0], lift)


def top(m, far, plan, roof, step=1.6, name="roof", turn=0):
    """A roof in one plane. White slats lie on it, in line with the front."""
    cover(m, name, plan, roof)
    if far:
        step *= 1.5
    x0, y0, x1, y1 = plan.bounds
    for y in np.arange(y0 - 12, y1 + 12, step):
        strip = poly([(x0 - 9, y + turn * (x0 - 9)), (x1 + 9, y + turn * (x1 + 9)), (x1 + 9, y + turn * (x1 + 9) + step * .42), (x0 - 9, y + turn * (x0 - 9) + step * .42)])
        cover(m, "white", strip.intersection(plan.buffer(-.4)), lambda p: roof(p) + .3)
    edge = plan.difference(plan.buffer(-.5, join_style="mitre"))
    cover(m, "white", edge, lambda p: roof(p) + .35)


def south(far):
    """Nova South. The low prism in the west falls to the south-east, the high one in the east rises to its point in the south."""
    frame(0, 0, 0)
    m, rng = Model(MATERIALS), np.random.default_rng(5)
    low = lambda p: float(-.1905 * p[0] + .4353 * p[1] + 45.8)
    high = lambda p: float(.1435 * p[0] - .2538 * p[1] + 71.3)
    corner, peak, east, tip, heel = (-36.6, -24.6), (-16.5, 28.8), (38, 27.2), (24.2, -34.6), (28.9, -26.8)
    west_cut, south_cut = (-34.7, -19.6), (-31.4, -24.9)    # Where the red wedge meets the roof
    split = np.array([-14.4, 28.7])
    notch = (19.4, -27.1)                                   # The south front ends here, beside the high prism
    # The low prism.
    front = Face(m, corner, notch, low, (south_cut, notch))
    west = Face(m, peak, corner, low, (peak, west_cut))
    for f in (front, west):
        ribs(f, far, rng)
        foot(f, far)
    wedge(m, far, corner, west_cut, south_cut, low)
    # The high prism. Its red wall stands on the low roof, and on the ground near the point.
    wall = Face(m, split, tip, high)
    reach = lambda x: wall.a + (wall.b - wall.a) * x / wall.length
    red(wall, far, lambda x: max(0, low(reach(x)) - .6) if reach(x)[1] > -27 else 0)
    side = Face(m, heel, east, high, (tip, east))
    shingles(side, far, rng, 5)
    foot5(side, far)
    strip = Face(m, tip, heel, lambda p: high(np.array(tip)), (tip, (tip[0] + .2, tip[1])))
    red(strip, far, 0, diamonds=False)
    back = Face(m, east, split, high)
    shingles(back, far, rng)
    foot(back, far)
    small = Face(m, split, peak, low)
    shingles(small, far, rng)
    foot(small, far, False)
    # The red wall meets the ground from the line of the south front on.
    red_foot = Face(m, tip + (split - tip) * (notch[1] - tip[1]) / (split[1] - tip[1]), tip, high)
    ground(m, [(front, DEEP), (red_foot, FLUSH), (strip, FLUSH), (side, SHOP), (back, DEEP), (small, DEEP), (west, DEEP)])
    top(m, far, poly([west_cut, south_cut, notch, split, peak]), low, turn=-.045)
    top(m, far, poly([tip, east, split]), high, turn=-.045)
    cover(m, "strut", poly([corner, notch, tip, heel, east, peak]), FOOT, False)
    # The machine that cleans the windows, in its pit near the highest corner of the low roof.
    c = np.array([-13.5, 12])
    if not far:
        pit = poly([c + (-3, -5), c + (3, -7), c + (0, 5), c + (-3, 5)])
        cover(m, "dark", pit, lambda p: low(p) + .4)
        for a, b in (((-2, -4), (1, 3)), ((0, -5), (2, 0)), ((-2, 2), (1, -3))):
            tube(m, "shade", p3(c + a, low(c + a) + 1.6), p3(c + b, low(c + b) + 2.4), .8, 4)
    return m


def foot5(f, far):
    """The foot below the shingles in the east: shop windows up to the first floor."""
    f.quad("strut", (0, 4.6), (f.length, 4.6), (f.length, 5.1), (0, 5.1), .1)
    if not far:
        for x in np.arange(1, f.length, 2.2):
            f.bar("strut", (x, 0), (x, 4.7), .14, -.5, 0)
        f.quad("dark", (0, 0), (f.length, 0), (f.length, .35), (0, .35), -.42)


def north(far):
    """Nova North. The high prism lies in the west and rises to the south-east. The roof in the east is flat."""
    frame(0, 0, 0)
    m, rng = Model(MATERIALS), np.random.default_rng(6)
    high = lambda p: float(.194 * p[0] - .2393 * p[1] + 57.2)
    flat = lambda p: 48.9
    corner, point, end, east, head = (-31.6, -24.6), (18.2, -25.3), (24.2, -25.6), (32.3, 22.4), (-10.8, 31.2)
    west_cut, north_cut = (-13.9, 23), (-1, 29.6)
    front = Face(m, corner, point, high)
    ribs(front, far, rng)
    foot(front, far)
    west = Face(m, head, corner, lambda p: high(p) if p[1] < 23.1 else high(np.array(west_cut)), (west_cut, corner))
    shingles(west, far, rng)
    foot(west, far)
    # The red wall looks north-east over the flat roof, and the red front beside the point comes down to the ground.
    wall = Face(m, point, west_cut, high)
    red(wall, far, 48.3)
    strip = Face(m, point, end, flat)
    red(strip, far, 0)
    side = Face(m, end, east, flat)
    shingles(side, far, rng, 5)
    foot5(side, far)
    back = Face(m, east, head, flat, (east, north_cut))
    ribs(back, far, rng)
    foot(back, far)
    ground(m, [(front, DEEP), (strip, FLUSH), (side, SHOP), (back, DEEP), (west, DEEP)])
    wedge(m, far, head, north_cut, west_cut, lambda p: 48.9)
    top(m, far, poly([corner, point, west_cut]), high, turn=-.015)
    level = poly([point, end, east, north_cut, west_cut])
    cover(m, "roof", level, 48.9)
    cover(m, "white", level.difference(level.buffer(-.6, join_style="mitre")), 49.3)
    # The machines along the east side of the flat roof, from the survey.
    for x, y, a, b, h in ((17.8, 2, 3.4, 22, 52.8), (15.5, -4, 3, 8, 53.2)):
        shape = poly([(x - a / 2, y - b / 2), (x + a / 2, y - b / 2), (x + a / 2 + 1.5, y + b / 2), (x - a / 2 + 1.5, y + b / 2)])
        for p, q in zip(np.asarray(shape.exterior.coords), np.asarray(shape.exterior.coords)[1:]):
            n = np.array([q[1] - p[1], p[0] - q[0]]) * (-1 if not shape.exterior.is_ccw else 1)
            quad(m, "shade", p3(p, 48.9), p3(q, 48.9), p3(q, h), p3(p, h), p3(n, 0) - p3((0, 0), 0))
        cover(m, "shade", shape, h)
    cover(m, "strut", poly([corner, end, east, head]), FOOT, False)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    for name, make in (("nova-south", south), ("nova-north", north)):
        make(False).save(here / f"{name}.glb")
        make(True).save(here / f"{name}-far.glb")
