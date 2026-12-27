"""The Leadenhall Building: a glass wedge that leans back from the street, seven storeys above an open space.

u runs east from the west side, v north from the foot of the glass, in metres. OSM way/309413981 and its parts give the
plan, the steps under the building and the heights of the north core. The 1 m survey gives the roofs at 220 and 196 m and the
rim at 224 m. Photos 07, 08 and 09 were straightened with the plan. They give the storeys of 4 m, the bands every 28 m, the
bars, the ladders of steel and the core. Every sixth of the front, 8.1 m, has a node. On the sides the nodes are 10.5 m apart."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x86AFC8, 0, .08), "glass:core": (0x567684, 0, .08), "steel": (0xA9ADB1, .15, .5),
             "dark": (0x30383F, .1, .6), "yellow": (0xC48A24, 0, .6), "red": (0xCF4A2B, 0, .6),
             "blue": (0x3D7CA6, 0, .3), "steel:inside": (0x7790A0, 0, .4)}
WIDE, DEEP, NORTH = 48.58, 37.23, 45.37     # The width, the back of the glass and the back of the steel ladders
TOP, ROOF, DECK, LEVEL, STOREY = 224, 220, 196, 28, 4
SIXTH, BAY = WIDE / 6, 10.49
LEAN = DEEP / (TOP - LEVEL)                 # The front leans back 5.3 m in every 28 m
WEST = np.array([-23.52, -28.31])           # The south-west corner of the glass, from the origin
EAST = np.array([.99952, .0311])
UPNORTH = np.array([-.0311, .99952])
BASE = -3.5
SIDE = lambda k: DEEP - BAY * k             # The nodes on the sides, from the ladder to the south
DEEP_IN = -6                                # Where the frame of a side begins


def at(u, v):
    return WEST + EAST * u + UPNORTH * v


def ring(u0, v0, u1, v1):
    return [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]


def lean(z):
    return (z - LEVEL) * LEAN


class Slope(Front):
    """The leaning front. h is the height above the ground, d the way out."""
    def __init__(self, m, back=0):
        super().__init__(m, at(0, -back), at(WIDE, -back), at(0, 9))
        self.north = np.array([UPNORTH[0], 0, -UPNORTH[1]])

    def at(self, s_, h, d):
        return super().at(s_, h, d) + self.north * lean(h)

    def map(self, sh, d):
        p = super().map(sh, d)
        return p + self.north * lean(p[..., 1:2])


def flat(f, name, a, b, lo, hi, d):
    f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def bar(p, q, wide):
    """The outline of a bar from p to q."""
    return s.LineString([p, q]).buffer(wide / 2, cap_style="flat")


def side(m, east):
    """One of the two sides. Its s runs north from v = -6. The second value turns s into v."""
    u, inside = (WIDE, WIDE - 5) if east else (0, 5)
    return Front(m, at(u, DEEP_IN), at(u, NORTH), at(inside, 10))


def glass(m, far):
    """The skin of the wedge: glass, the steel behind it, storeys, bars and the dark bands."""
    slope = Slope(m)
    levels = range(LEVEL, TOP, LEVEL)
    for number, f in enumerate([slope, side(m, 0), side(m, 1)]):
        whole = s.box(0, LEVEL, WIDE, TOP) if number == 0 else s.Polygon(
            [(-DEEP_IN, LEVEL), (DEEP - DEEP_IN, LEVEL), (DEEP - DEEP_IN, TOP)])
        f.relief("glass", whole, 0, 0, "none")
        braces = []
        for k, z in enumerate(levels):
            if number == 0:
                # Large diamonds. The nodes move by a sixth from one level to the next.
                for n in range(6):
                    up = (n + k) % 2
                    braces.append(((n * SIXTH, z + LEVEL * (1 - up)), ((n + 1) * SIXTH, z + LEVEL * up)))
            else:
                for n in range(4):
                    v = SIDE(n + 1) - DEEP_IN
                    braces.append(((v, z), (v + BAY, z + LEVEL)))
        posts = [] if number == 0 else [((SIDE(n) - DEEP_IN, LEVEL), (SIDE(n) - DEEP_IN, TOP)) for n in (1, 2, 3)]
        inner = whole.buffer(-.15, join_style="mitre")
        for p, q in braces + posts:
            shape = bar(p, q, .8 if number == 0 else .95).intersection(inner)
            f.relief("steel:inside", shape, .06, .06, "none")
        x0, x1 = whole.bounds[0], whole.bounds[2]
        reach = lambda z: x0 if number == 0 else x0 + lean(z)
        if not far:
            for z in range(LEVEL + STOREY, TOP, STOREY):
                if z % LEVEL:
                    # The edge of a floor, with a glass joint below it.
                    flat(f, "steel:inside", reach(z) + .3, x1 - .3, z + .15, z + .38, .09)
                    flat(f, "dark", reach(z), x1, z - .05, z + .06, .12)
            count = 30 if number == 0 else 25
            for n in range(1, count):
                x = x0 + (x1 - x0) * n / count
                top = TOP if number == 0 else LEVEL + (x - x0) / LEAN
                thick = .1 if number == 0 and n % 5 == 0 else .05
                flat(f, "dark", x - thick, x + thick, LEVEL, top, .13)
        for z in range(LEVEL * 2, TOP, LEVEL):
            if far:
                flat(f, "dark", reach(z), x1, z - .7, z + .7, .15)
            else:
                f.box("dark", reach(z) - (.2 if number == 0 else 0), x1 + (.2 if number == 0 else 0), z - .7, z + .6, 0, .25, (3, 5) if number else ())
    if not far:
        # Bright edges where the front meets the sides.
        for u in (.0, WIDE):
            a, b = slope.at(u, LEVEL, .02), slope.at(u, TOP, .02)
            m.beam("steel", a, b, .3, .3, slope.normal)


def base(m, far):
    """The open space of seven storeys: the ring beam, the legs and the floors that step down to the north."""
    # The lowest floors of offices. OSM has their edges and undersides.
    for u0, v0, u1, v1, z0, z1, name in ((.6, .5, WIDE - .6, DEEP, 26.2, 28, "steel"), (3.9, 4.2, WIDE - 4.6, DEEP, 24.5, 26.2, "glass:core"),
                                         (3.9, 12, WIDE - 4.6, DEEP, 20.5, 24.5, "glass:core"), (3.9, 18.5, WIDE - 4.6, DEEP, 16.5, 20.5, "glass:core"),
                                         (3.9, 28.9, WIDE - 4.6, DEEP, 8.6, 16.5, "glass:core")):
        plan = [at(*p) for p in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        slab(m, name, plan, z0, z1)
        if not far and name != "steel":
            for a, b, inside in zip(plan, plan[1:] + plan[:1], (1, 1, 0, 1)):
                if not inside:
                    continue
                f = Front(m, a, b, at(WIDE / 2, 33))
                f.box("steel", -.2, f.length + .2, z0 - .35, z0 + .25, -.4, .3)
                for x in np.arange(1.5, f.length, 1.5):
                    flat(f, "dark", x - .05, x + .05, z0 + .25, z1 - .1, .03)
                if z1 - z0 > 5:
                    flat(f, "steel", 0, f.length, z0 + 3.9, z0 + 4.3, .04)
    faces = [Slope(m, -1.0), side(m, 0), side(m, 1)]
    for number, f in enumerate(faces):
        x0, x1 = (0, WIDE) if number == 0 else (-DEEP_IN - .1, DEEP - DEEP_IN)
        if number:
            f.box("dark", x0, x1, 27.3, 28.1, -1, .28)
            f.box("steel", x0, x1, 26.4, 27.3, -1, .2)
        if number == 0:
            legs = [((n * SIXTH, 0), ((n + 1) * SIXTH, LEVEL)) if n % 2 == 0 else ((n * SIXTH, LEVEL), ((n + 1) * SIXTH, 0)) for n in range(6)]
        else:
            legs = [((SIDE(n + 1) - DEEP_IN, 0), (SIDE(n) - DEEP_IN, LEVEL)) for n in range(4)]
            legs += [((SIDE(n) - DEEP_IN, 0), (SIDE(n) - DEEP_IN, LEVEL)) for n in (1, 2, 3)]
        for (a, z0), (b, z1) in legs:
            # Each leg goes on into the ground on its own line.
            if z0 > z1:
                (a, z0), (b, z1) = (b, z1), (a, z0)
            foot = a + (b - a) * BASE / LEVEL
            head = a + (b - a) * 26.8 / LEVEL
            half = .5
            corners = [f.at(foot - half, BASE, 0), f.at(foot + half, BASE, 0), f.at(foot + half, BASE, -.8), f.at(foot - half, BASE, -.8),
                 f.at(head - half, 26.8, 0), f.at(head + half, 26.8, 0), f.at(head + half, 26.8, -.8), f.at(head - half, 26.8, -.8)]
            m.hexa("steel", corners, (0, 1))
            if not far:
                # The dark joints between the lengths of steel.
                for z in (9.3, 18.6, 25.6):
                    x = a + (b - a) * z / LEVEL
                    flat(f, "dark", x - half, x + half, z, z + .12, .03)
    front = Slope(m)
    front.box("dark", -.25, WIDE + .25, 27.3, 28.1, -1, .28)
    front.box("steel", -.25, WIDE + .25, 26.4, 27.3, -1, .2)
    if not far:
        for f, x0, x1, step in ((front, 0, WIDE, SIXTH / 2), (faces[1], 6, DEEP + 6, BAY / 4), (faces[2], 6, DEEP + 6, BAY / 4)):
            for x in np.arange(x0 + step, x1 - 1, step):
                f.box("dark", x - .5, x + .5, 26.65, 27.05, .2, .32, (3, 5))
        for u in (0, WIDE):
            # A thin tie from the corner of the glass down to the first leg.
            m.beam("steel", front.at(u, 27, -.1), front.at(u, 1, -.1), .22, .22, front.normal)
        stairs(m)


def slab(m, name, plan, z0, z1):
    """A block whose underside shows."""
    m.prism(name, plan, z0, z1)
    c = [np.array([p[0], z0, -p[1]]) for p in plan]
    m.add("dark", [[c[2], c[1], c[0]], [c[3], c[2], c[0]]])


def stairs(m):
    """The two long escalators to the hall on the second floor, and the bridge at their top. Guessed from photo 08."""
    for u in (33.5, 37):
        for d in (-.95, .8):
            p, q, z, y = at(u + d, 5), at(u + d, 20.5), .1, 9.1
            m.hexa("steel", [[p[0], z - .7, -p[1]], [p[0] + .15, z - .7, -p[1]], [p[0] + .15, z + 1, -p[1]], [p[0], z + 1, -p[1]],
                             [q[0], y - .7, -q[1]], [q[0] + .15, y - .7, -q[1]], [q[0] + .15, y + 1, -q[1]], [q[0], y + 1, -q[1]]])
        a, b, w = at(u, 5), at(u, 20.5), .8
        m.hexa("dark", [[a[0] - w, -.4, -a[1]], [a[0] + w, -.4, -a[1]], [a[0] + w, .1, -a[1]], [a[0] - w, .1, -a[1]],
                        [b[0] - w, 8.6, -b[1]], [b[0] + w, 8.6, -b[1]], [b[0] + w, 9.1, -b[1]], [b[0] - w, 9.1, -b[1]]])
    slab(m, "steel", ring(32, 20.5, 38.6, 29), 8.6, 9.1)
    for u in (32, 38.5):
        slab(m, "steel", ring(u, 20.5, u + .12, 29), 9.1, 10.1)


def canopy(m, far):
    """The glass roof over the pavement. It narrows from 9 m in the east to nothing in the west, as in photo 08."""
    z = 27.2
    tip = lambda u: -.3 - 9 * max(0, (u - 4) / (WIDE - 4))
    a, b, c = at(4, -.3), at(WIDE, -.3), at(WIDE, tip(WIDE))
    up = np.array([[c[0], z + .1, -c[1]], [b[0], z + .1, -b[1]], [a[0], z + .1, -a[1]]])
    m.add("glass", [up]), m.add("dark" if far else "glass", [up[::-1] - [0, .1, 0]])
    if far:
        return
    for u in np.linspace(9, WIDE - .2, 16):
        p, q = at(u, 0), at(u, tip(u))
        m.beam("steel", [p[0], z - .35, -p[1]], [q[0], z - .35, -q[1]], .35, .6, [0, 1, 0])
    m.beam("steel", [a[0], z - .2, -a[1]], [c[0], z - .2, -c[1]], .3, .5, [0, 1, 0])


def ladder(f, x0, x1, low, far, simple=0, last=TOP):
    """A tower of steel: two posts, and between them an A of steel on every storey in front of dark louvres.
    Below the height simple the bars are flat."""
    f.relief("dark", s.box(x0, low, x1, last), -.5, -.5, "none")
    south, north = .9, 1.3
    for a, b in ((x0, x0 + south), (x1 - north, x1)):
        f.box("steel", a, b, low, last, -.6, .15, (0, 1, 3))
    a, b = x0 + south + .2, x1 - north - .2
    middle = (a + b) / 2
    for z in range(0, TOP, STOREY):
        if z < low - 1:
            continue
        shapes = [s.box(a, z + .1, b, z + .55), bar((a + .25, z + .5), (middle, z + 3.75), .5), bar((b - .25, z + .5), (middle, z + 3.75), .5)]
        if far:
            for shape in shapes:
                f.relief("steel", shape, 0, 0, "none")
        elif z < simple:
            f.relief("steel", s.union_all(shapes), -.1, -.1, "none")
        else:
            f.relief("steel", s.union_all(shapes).simplify(.02), -.45, 0, "all")
    for z in range(LEVEL, TOP, LEVEL):
        if far:
            flat(f, "steel", x0, x1, z - .6, z + .3, .16)
        else:
            f.box("steel", x0 + south, x1 - north, z - .75, z + .1, -.5, .05, (3, 5))
            for c, w in ((x0 + south / 2, south), (x1 - north / 2, north)):
                f.box("steel", c - w / 2 - .1, c + w / 2 + .1, z - 2.6, z + 1.2, .1, .3)
                flat(f, "dark", c - w / 2 + .15, c + w / 2 - .15, z - .8, z - .5, .33)


def tower(m, far):
    """The steel behind the glass: ladders at both ends, louvres between them, and the machines on the roof."""
    for east in (0, 1):
        ladder(side(m, east), DEEP - DEEP_IN, NORTH - DEEP_IN, BASE, far)
    back = Front(m, at(0, NORTH), at(WIDE, NORTH), at(9, 9))
    flat(back, "dark", 0, WIDE, BASE, ROOF - 3, -.55)
    if far:
        flat(back, "steel", 0, .9, BASE, TOP, 0), flat(back, "steel", WIDE - .9, WIDE, BASE, TOP, 0)
        for x in (SIXTH, 5 * SIXTH):
            flat(back, "steel", x - .5, x + .5, DECK, TOP, 0)
        for x in (.9, 5 * SIXTH + .5):
            for z in range(168, TOP, STOREY):
                for p, q in (((x, z), (x + 6.6, z)), ((x, z), (x + 3.3, z + 3.7)), ((x + 6.6, z), (x + 3.3, z + 3.7))):
                    back.relief("steel", bar(p, q, .5), 0, 0, "none")
        flat(back, "glass:core", SIXTH, 5 * SIXTH, DECK, DECK + 12, -.5)
    else:
        flat(back, "glass:core", SIXTH, 5 * SIXTH, DECK, DECK + 12, -.52)
        for x0, x1 in ((0, SIXTH), (5 * SIXTH, WIDE)):
            ladder(back, x0, x1, BASE, False, 168)
        # Pipes and louvres between the frames, above the roof of the core.
        for k in range(5, 8):
            flat(back, "steel", SIXTH + .5, 5 * SIXTH - .5, DECK + 1 + 2.6 * k, DECK + 1.25 + 2.6 * k, -.5)
    # The diamonds go round the back too. Only one row shows, above the core.
    for n in (2, 4):
        for a, b in ((n - 1, n), (n + 1, n), (n, n)):
            shape = bar((a * SIXTH, DECK), (b * SIXTH, TOP - .8), .9 if a != b else .7)
            back.relief("steel", shape, -.5, .02, "none" if far else "all")
    # A floor under the ladder strip, so that no gap shows from below, and the wall of the lobby behind the open space.
    slab(m, "dark", ring(.4, DEEP, WIDE - .4, NORTH - .8), 8.6, ROOF - 3)
    slab(m, "dark", ring(.6, DEEP - 1, WIDE - .6, NORTH - .8), ROOF - 3, ROOF)
    for u in (.9, 5.1 * SIXTH):
        m.prism("dark", ring(u, DEEP + .5, u + SIXTH - 1.5, NORTH - .55), BASE, 8.6)
    # The rim, open in the middle.
    wide = 1.3
    for r in (ring(0, DEEP - .4, WIDE, DEEP + .8), ring(0, NORTH - wide, WIDE, NORTH + .02),
              ring(0, DEEP + .8, wide, NORTH - wide), ring(WIDE - wide, DEEP + .8, WIDE, NORTH - wide)):
        slab(m, "steel", r, TOP - 1.2, TOP + .3)
    if far:
        return
    # The cleaning cranes, the box between them and four chimneys, from photo 12.
    for r, z in ((ring(21, 39, 26, 42), 3.4), (ring(16.5, 39.3, 19.5, 41.3), 2.2), (ring(28, 39.3, 31, 41.3), 2.4)):
        m.prism("steel", r, ROOF, ROOF + z)
    for u0, u1 in ((6, 17), (30, 42)):
        p, q = at(u0, 40.3), at(u1, 40.3)
        m.beam("blue", [p[0], ROOF + 2.4, -p[1]], [q[0], ROOF + 2.4, -q[1]], .8, .8, [0, 1, 0])
    f = Front(m, at(0, 39), at(WIDE, 39), at(9, 45))
    for x in (2.6, 4, 5.4, 6.8):
        f.lathe("steel", x, 0, [(.45, ROOF), (.45, ROOF + 3.6), (.01, ROOF + 3.6)], 8)


def lifts(m, plan, low, top, far, skip=(), vents=(), seed=1, roof="dark"):
    """A glass shaft of the north core. skip lists the sides that do not show."""
    m.prism("glass:core", [at(*p) for p in plan], low, top, roof)
    c = np.mean(plan, axis=0)
    rng = np.random.default_rng(seed)
    for k, (p, q) in enumerate(zip(plan, plan[1:] + plan[:1])):
        if k in skip:
            continue
        f = Front(m, at(*p), at(*q), at(*c))
        w = f.length
        count = max(1, round(w / 2.8))
        z0 = np.ceil(low / STOREY) * STOREY
        if far:
            for z in np.arange(z0 + 8, top - 4, 16) if w > 9 else ():
                flat(f, "yellow", 0, w, z, z + .4, .1)
            for x in (.15, w - .15):
                flat(f, "yellow", x - .15, x + .15, low, top, .1)
            continue
        # The yellow frame stands behind the glass.
        for z in np.arange(z0, top - 1, STOREY):
            flat(f, "yellow", .1, w - .1, z + .7, z + .95, .04)
            flat(f, "dark", 0, w, z - .07, z + .07, .1)
        for n in range(count + 1):
            x = w * n / count
            flat(f, "dark", max(0, x - .06), min(w, x + .06), low, top, .12)
            if n % 3 == 0:
                x = min(max(x, .3), w - .3)
                flat(f, "yellow", x - .14, x + .14, low, top, .06)
        # The lifts with their orange frames stand at any height.
        for n in range(count):
            if w > 8 and rng.random() < .75:
                for z in rng.uniform(low + 12, top - 14, max(1, int((top - low) / 70))):
                    a, b = w * n / count + .45, w * (n + 1) / count - .45
                    f.relief("red", s.box(a, z, b, z + 5.4).difference(s.box(a + .3, z + .35, b - .3, z + 5.05)), .15, .15, "none")
        for a, b, z in vents:
            if k == 2:
                for n in range(count):
                    x = w * (n + .5) / count
                    if a <= x <= b:
                        f.relief("dark", s.LineString([(x, z + .9), (x, z + 3.1)]).buffer(.42, quad_segs=2), 0, .3, "all")


def core(m, far):
    """The north core: three stacks of lifts of different heights, and the link to the tower. Photo 09."""
    # The link and the main block. Its roof is a terrace.
    lifts(m, [(16.6, NORTH - .3), (32.9, NORTH - .3), (32.9, 48.6), (16.6, 48.6)], BASE, DECK, far, (0, 2), seed=2, roof="steel")
    lifts(m, [(2.9, 48.6), (29.9, 48.6), (29.9, 55), (2.9, 55)], 4.4, DECK, far, (), ((0, 99, 187), (0, 99, 180)), 3, "steel")
    # The panels on the north side: blue below, pale above.
    f = Front(m, at(29.9, 55), at(2.9, 55), at(15, 50))
    for z in range(68, DECK - 2, STOREY):
        flat(f, "blue" if z < 94 else "steel:inside", .3, 13.5, z + 1.2, z + 3.6, .16) if not far else None
    if far:
        flat(f, "blue", .3, 13.5, 66, 94, .16), flat(f, "steel:inside", .3, 13.5, 96, DECK - 2, .16)
    lifts(m, [(2.9, 55), (19, 55), (19, 57.8), (2.9, 57.8)], 4.4, 121, far, (0,), ((6, 99, 116), (6, 99, 108), (6, 99, 9)), 4)
    lifts(m, [(19, 55), (29.9, 55), (29.9, 57.8), (19, 57.8)], 3.2, 65, far, (0, 1, 3), ((0, 99, 61), (0, 99, 53), (0, 99, 9)), 5)
    # The eastern stack has two shafts with a gap between them.
    lifts(m, [(29.9, 48.6), (45.8, 48.6), (45.8, 52.4), (29.9, 52.4)], 4.4, 203, far, (), (), 6)
    lifts(m, [(29.9, 53.8), (45.8, 53.8), (45.8, 57.8), (29.9, 57.8)], 4.4, 204, far, (), ((3, 99, 199), (3, 99, 191), (3, 99, 9)), 7)
    slab(m, "dark", ring(30.2, 52.4, 45.5, 53.8), 4.4, DECK)
    # Legs and yellow beams under the shafts, and the dark lobby set back between them.
    m.prism("dark", ring(5, 49.5, 44, 55.3), BASE, 4.4)
    for r, z in ((ring(2.9, 48.6, 19, 57.8), 4.38), (ring(29.9, 48.6, 45.8, 57.8), 4.38), (ring(19, 55, 29.9, 57.8), 3.18)):
        c = [np.array([p[0], z, -p[1]]) for p in map(np.asarray, r)]
        m.add("dark", [[c[2], c[1], c[0]], [c[3], c[2], c[0]]])
    for u in (3.1, 8.2, 13.3, 18.6, 30.1, 35.2, 40.3, 45.2):
        m.prism("yellow", ring(u, 57.1, u + .5, 57.6), BASE, 4.4)
        if not far:
            m.beam("yellow", *([p[0], 4.15, -p[1]] for p in (at(u + .25, 55.3), at(u + .25, 57.75))), .35, .5, [0, 1, 0])
    if far:
        return
    # Glass doors and walls of the lobby, between the legs.
    f = Front(m, at(5, 55.3), at(44, 55.3), at(20, 50))
    flat(f, "glass", .3, 38.7, .2, 3, .05), flat(f, "dark", 0, 39, 2.3, 2.45, .12)
    for x in np.arange(.3, 39, 1.6):
        flat(f, "dark", x - .06, x + .06, 0, 3.1, .12)
    for u0, u1 in ((3, 18.9), (30, 45.7)):
        m.beam("yellow", *([p[0], 4.1, -p[1]] for p in (at(u0, 57.6), at(u1, 57.6))), .4, .6, [0, 1, 0])
    # The terrace: a rail, hatches and the frames in the glass roofs of the eastern shafts.
    for a, b in (((2.9, 55), (29.9, 55)), ((2.9, 48.6), (2.9, 55))):
        f = Front(m, at(*a), at(*b), at(15, 51))
        f.box("dark", 0, f.length, DECK + 1, DECK + 1.1, -.4, -.3)
        for x in np.arange(.2, f.length, 2.4):
            f.box("dark", x, x + .1, DECK, DECK + 1, -.4, -.3, (0, 1))
    for r, z in ((ring(7, 50, 9.5, 52), 1), (ring(24, 50, 26.5, 53.5), 1.2)):
        m.prism("dark", r, DECK, DECK + z)
    for v0, v1, z in ((48.6, 52.4, 203), (53.8, 57.8, 204)):
        for u in np.linspace(30.2, 45.4, 6):
            m.prism("yellow", ring(u, v0 + .1, u + .25, v1 - .1), z - .1, z + .1)


def build(far):
    m = Model(MATERIALS)
    glass(m, far), base(m, far), canopy(m, far), tower(m, far), core(m, far)
    return m


here = Path(__file__)
build(False).save(here.with_suffix(".glb"))
build(True).save(here.with_name(here.stem + "-far.glb"))
