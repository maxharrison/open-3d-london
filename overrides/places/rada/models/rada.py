"""The Royal Academy of Dramatic Art, which runs from Malet Street to Gower Street: a front of terracotta boards over a curved wall of green
glass, by Avery Associates from 2000, and the stone front of 1927 with the two figures over its door.

u goes along Malet Street from south-east to north-west, v goes through the building to Gower Street and z is above sea level, all in metres.
OSM gives the plan, the survey the roofs. Two photos of Malet Street, measured together with the plan, give that front. One photo gives the
door and the two lowest storeys on Gower Street. The storeys above them are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 26.47, 22.3
BRICK, STONE, GLASS, GREEN, BOARD, STEEL, SASH, ROOF = "brick", "stone", "glass", "panel", "board", "steel", "sash", "roof"
LOOKS = {BRICK: (0x8C5A48, 0, .9), STONE: (0xC3BBAB, 0, .85), GLASS: (0x3B464C, .1, .2), GREEN: (0xB2DAD4, 0, .35), BOARD: (0xD8925F, 0, .8),
         STEEL: (0x3C4149, .1, .6), SASH: (0xDCDAD3, 0, .7), ROOF: (0x6E7071, 0, .8)}
WIDE, DEEP = 15.7, 10.0                      # the high block on Malet Street
ROOFLINE, TOP = 50.2, 51.3
MID, RADIUS, HALF = (7.95, 15.0), 16.95, np.radians(27)   # the curve of the glass wall
DRUM, UNDER = 37.7, 30.2                     # its top and its lower edge
LEFT = lambda v: .021 * v                    # the party wall in the south-east


class Academy(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529766.91, 181986.8), (529757.5, 181999.39), LEVEL)
        self.near = near

    def arc(self, d=0, n=None, part=(0, 1)):
        """Places on the curve of the glass wall, from left to right. d is the way out from it."""
        t = -HALF + 2 * HALF * np.linspace(*part, (n or (20 if self.near else 6)) + 1)
        return [(MID[0] + (RADIUS + d) * np.sin(a), MID[1] - (RADIUS + d) * np.cos(a)) for a in t]


def boards(m):
    """The upper part of the front on Malet Street: five by eight fields of terracotta boards in a frame of dark steel."""
    w = m.front((0, 0), (WIDE, 0), (8, 5))
    w.relief(STEEL, s.box(.35, UNDER, WIDE - .3, TOP), 0, 0, "none")
    w.box(BRICK, 0, .4, FOOT, TOP - .2, -.5, .3, (0,))
    w.box(BRICK, WIDE - .33, WIDE, FOOT, TOP, -.5, .3, (0,))
    for k in range(5):
        a = .93 + k * 2.92
        for j in range(8):
            z = 49.75 - j * 1.53
            if not m.near:
                w.relief(BOARD, s.box(a, z - 1.25, a + 2.76, z), .04, .04, "none")
                continue
            w.box(BOARD, a, a + 2.76, z - 1.25, z, 0, .12)
            w.relief(STEEL, s.box(a + 1.36, z - 1.25, a + 1.4, z), .125, .125, "none")
            for q in (1, 2, 3):              # the joints of the boards
                w.relief(STEEL, s.box(a, z - q * .3125 - .012, a + 2.76, z - q * .3125 + .012), .125, .125, "none")
    if m.near:
        for k in range(1, 10):
            w.relief(ROOF, s.box(.93 + k * 1.46 - .02, 50.0, .93 + k * 1.46 + .02, TOP), .015, .015, "none")
        w.box(STEEL, WIDE - .62, WIDE - .45, FOOT, TOP, 0, .22, (0,))       # the rain pipe
        for z, d in ((TOP + .45, .5), (TOP + .8, .2)):                      # the rail on the roof
            w.box(ROOF, .2, WIDE - .2, z, z + .1, d - .1, d)
        for k in range(9):
            x = .4 + k * (WIDE - .8) / 8
            w.box(ROOF, x - .05, x + .05, TOP, TOP + .85, .1, .2, (0,))
            w.box(ROOF, x - .05, x + .05, TOP + .42, TOP + .52, .2, .5, (4,))
    m.box(BRICK, 0, .02, WIDE, DEEP, UNDER, TOP, (0, 1, 2))
    m.sweep(BRICK, [(WIDE, 0), (WIDE, DEEP), (0, DEEP), (0, 0)], [(0, FOOT), (0, UNDER)])
    m.flat(ROOF, s.box(0, 0, WIDE, DEEP), ROOFLINE if m.near else TOP)
    if m.near:
        ring = [(.3, .3), (.3, DEEP - .3), (WIDE - .3, DEEP - .3), (WIDE - .3, .3)]
        m.sweep(BRICK, ring, [(0, ROOFLINE), (0, TOP)], True)
        m.flat(STEEL, s.box(0, 0, WIDE, DEEP).difference(s.box(.3, .3, WIDE - .3, DEEP - .3)), TOP)


def drum(m):
    """The curved wall of green glass with two windows, dark louvres at both ends and a rail on top."""
    levels = (UNDER, 31.1, 33.35, 34.0, 35.5, 37.0, DRUM)
    for k in range(10):                      # ten equal fields along the curve
        path = m.arc(0, 2 if m.near else 1, (k / 10, (k + 1) / 10))
        def field(name, z0, z1, d=0):
            m.sweep(name, path if not d else m.arc(d, 2, (k / 10, (k + 1) / 10)), [(0, z0), (0, z1)])
        field(STEEL, 37.0, DRUM)
        if k in (0, 9):
            field(STEEL, UNDER, 33.35)
        elif k in (1, 2, 7, 8):
            field(GREEN, UNDER, 31.1)
            field(GLASS, 31.1, 33.35)
        else:
            field(GREEN, UNDER, 33.35)
        field(GREEN, 33.35, 37.0)
    m.flat(ROOF, s.Polygon([*m.arc(), (15.6, .02), (.3, .02)]), DRUM - .02)
    m.flat(STEEL, s.Polygon([*m.arc(), (15.6, 2.6), (.3, 2.6)]), UNDER, False)
    if not m.near:
        return
    long = 2 * HALF * RADIUS
    for z in (33.35, 34.0, 35.5):
        m.sweep(STEEL, m.arc(), [(0, z - .025), (.03, z - .025), (.03, z + .025), (0, z + .025)])
    m.sweep(STEEL, m.arc(0, 8, (.3, .7)), [(0, 31.65), (.03, 31.65), (.03, 31.7), (0, 31.7)])
    for part in ((.1, .3), (.7, .9)):
        m.sweep(STEEL, m.arc(0, 4, part), [(0, 31.05), (.04, 31.05), (.04, 31.15), (0, 31.15)])
    for part in ((0, .1), (.9, 1)):          # louvres
        for z in np.arange(30.5, 33.2, .3):
            m.sweep(ROOF, m.arc(0, 2, part), [(0, z), (.05, z + .02), (.05, z + .06), (0, z + .07)])
    m.sweep(SASH, m.arc(), [(0, UNDER - .02), (.08, UNDER - .02), (.08, UNDER + .08), (0, UNDER + .08)])
    for k in range(1, 10):                   # upright joints
        a = -HALF + 2 * HALF * k / 10
        p = np.array([MID[0] + RADIUS * np.sin(a), MID[1] - RADIUS * np.cos(a)])
        side = np.array([np.cos(a), np.sin(a)])
        w = m.front(p - side * .5, p + side * .5, MID)
        for z0, z1 in ((UNDER, 31.1), (33.35, 37.0)) if k in (2, 8) else ((UNDER, DRUM),):
            w.box(STEEL, .47, .53, z0, z1, 0, .035, (0, 1, 4))
    for d, z in ((.42, DRUM + .12), (.15, DRUM + .95)):    # the two rails
        m.sweep(SASH, m.arc(d, 20, (.02, .95)), [(0, z), (.1, z), (.1, z + .1), (0, z + .1), (0, z)], ends=False)
    for k in range(1, 10):
        for u, v in m.arc(.2, 1, (k / 10, k / 10 + .001))[:1]:
            m.box(STEEL, u - .05, v - .05, u + .05, v + .05, DRUM - .05, DRUM + 1.0, (0, 1))


def porch(m):
    """The entrance below the curved wall: a round column of green glass between two ways to the doors."""
    back = 2.6
    w = m.front((2.4, back), (13.5, back), (8, 6))
    w.relief(GLASS, s.box(0, FOOT, w.length, UNDER), 0, 0, "none")
    m.lathe(GREEN, 7.95, .15, [(1.62, FOOT), (1.62, UNDER)], 20 if m.near else 8)
    for q, u, e in ((1, 2.3, 3.3), (-1, 13.6, 12.6)):
        f = m.front(*(((u, -.1), (e, back)) if q < 0 else ((e, back), (u, -.1))), (u - q * 3, 1))
        f.relief(GREEN, s.box(0, FOOT, f.length, UNDER), 0, 0, "none")
        a, b = sorted((u, .35 if q > 0 else WIDE - .3))
        g = m.front((a, -.12), (b, -.12), (8, 5))
        g.relief(STEEL, s.box(0, FOOT, g.length, UNDER), 0, 0, "none")
        if m.near:
            for z in (27.6, 28.6, 29.5):
                g.relief(ROOF, s.box(.1, z, g.length - .1, z + .04), .015, .015, "none")
            f.relief(STEEL, s.box(f.length / 2 - .75, 27.7, f.length / 2 + .75, 29.5), .02, .02, "none")
            m.box(STEEL, u - .09, -.3, u + .09, -.12, FOOT, UNDER, (0, 1))
    if m.near:
        for x in (.9, 1.8, 2.7, 3.6, 7.5, 8.4, 9.3, 10.2):
            w.box(STEEL, x - .05, x + .05, FOOT, UNDER, 0, .1, (0, 1))
        w.box(STEEL, 0, w.length, 29.0, 29.12, 0, .1)
        for x in (2.25, 8.85):
            for q in (-.12, .12):
                w.box(SASH, x + q - .05, x + q + .05, 27.2, 28.9, .1, .2)
        for a in np.arange(20) * np.pi / 10:
            if a % (np.pi / 5) < .1:         # joints of the column
                p = np.array([7.95, .15]) + 1.62 * np.array([np.cos(a), np.sin(a)])
                m.box(STEEL, *(p - .03), *(p + .03), FOOT, UNDER, (0, 1))


def middle(m):
    """The theatre between the two streets under its curved roof, and the lower part beside it."""
    a, b = DEEP, 37.3
    profile = [(0, 43.3), (1.1, 44.9), (2.6, 46.1), (4.4, 46.8), (6.2, 47.1), (8.0, 46.8), (9.8, 46.0), (11.5, 44.8), (13.2, 42.6)]
    ring = s.geometry.polygon.orient(s.Polygon([(LEFT(a), a), (13.2, a), (13.2, b), (LEFT(b), b)]))
    m.sides(BRICK, ring, FOOT, 42.6)
    m.face(BRICK, [(LEFT(b), b, 42.6), (LEFT(a), a, 42.6), (LEFT(a), a, 43.3), (LEFT(b), b, 43.3)], (-1, 0, 0))
    profile = profile if m.near else profile[::2]
    for (u0, z0), (u1, z1) in zip(profile, profile[1:]):
        p = lambda u, v: u + LEFT(v) * (1 - u / 13.2)
        m.face(ROOF, [(p(u0, a), a, z0), (p(u1, a), a, z1), (p(u1, b), b, z1), (p(u0, b), b, z0)], (-(z1 - z0), 0, u1 - u0))
        if m.near:
            for v in np.arange(a + 2.2, b - 1, 2.7):      # the seams of the metal roof
                q = [(p(u0, v), v), (p(u1, v), v)]
                m.beam(ROOF, (q[0][0], z0 + .03, -v), (q[1][0], z1 + .03, -v), .1, .1, (0, 1, 0))
    side = s.geometry.polygon.orient(s.Polygon([(13.2, a), (15.94, a), (16.12, 19.33), (16.25, 26.4), (13.2, 26.4)]))
    m.block(BRICK, side, FOOT, 41.1, ROOF)
    w = m.front((16.25, 26.4), (13.2, 26.4), (14, 20))
    for z in (29, 32.5, 36.0, 39.0):
        w.relief(GLASS, s.box(.9, z, 2.1, z + 1.5), .03, .03, "none")
    w = m.front((13.2, 26.4), (13.2, b), (5, 30))
    for z in (28.5, 32, 35.5, 39):
        for c in (2.2, 5.4, 8.6) if m.near else (5.4,):
            h = .75 if m.near else 3.6
            w.relief(GLASS, s.box(c - h, z, c + h, z + 1.7), .03, .03, "none")


def gower(m):
    """The building on Gower Street with its stone front."""
    a, b = 37.3, 52.0
    eave, ridge = 48.0, 51.0
    ring = [(LEFT(a), a), (14.8, a), (14.8, 40.62), (16.58, 40.61), (16.82, 51.75), (1.08, 52.09)]
    w = m.front((16.82, 51.75), (1.08, 52.09), (8, 45))
    long = w.length
    for p, q in ((ring[0], ring[1]), (ring[1], ring[2]), (ring[2], ring[3]), (ring[3], ring[4]), (ring[5], ring[0])):
        m.sweep(BRICK, [p, q], [(0, FOOT), (0, eave - (0 if p[0] < 14.9 and q[0] < 14.9 else 1.0))])
    m.flat(ROOF, s.Polygon([(14.8, 40.62), (16.58, 40.61), (16.82, 51.75), (14.8, 51.8)]), 47.0)
    m.face(BRICK, [(14.8, 40.62, 47.0), (14.8, 51.8, 47.0), (14.8, 51.8, eave), (14.8, 40.62, eave)], (1, 0, 0))
    lo, hi = .9, 14.8
    for v0, v1, q in ((a, a + 4.2, -1), (51.85, 47.6, 1)):
        m.face(ROOF, [(lo, v0, eave), (hi, v0, eave), (hi, v1, ridge), (lo, v1, ridge)], (0, q, 1))
    m.flat(ROOF, s.box(lo, a + 4.2, hi, 47.6), ridge)
    for u, q in ((lo, -1), (hi, 1)):
        m.face(BRICK, [(u, a, eave), (u, 51.85, eave), (u, 47.6, ridge), (u, a + 4.2, ridge)], (q, 0, 0))
    m.block(ROOF, s.box(4, 41.6, 11.5, 45.2), ridge - .1, 52.2)
    w.relief(STONE, s.box(0, FOOT, long, 48.5), 0, 0, "none")
    m.box(STONE, 1.1, 51.55, 16.8, 51.74, 46.9, 48.5, (0, 3))
    c = long / 2
    pitch = 3.77
    floors = ((28.45, 30.7, 3, 4), (32.1, 33.75, 4, 3), (35.9, 37.7, 4, 3), (39.3, 41.0, 4, 3), (42.5, 44.0, 4, 3), (45.3, 46.5, 4, 2))
    for n, (z0, z1, cols, rows) in enumerate(floors):
        for q in (-1, 0, 1):
            x = c + q * pitch
            if q == 0 and n == 0:
                continue
            low = z0 - .25 * (q == 0 and n == 1)
            if not m.near:
                w.relief(GLASS, s.box(x - .77, low, x + .77, z1), .03, .03, "none")
                continue
            hole = s.box(x - .77, low, x + .77, z1)
            window(m, w, x, .77, low, z1, cols, rows)
            if q or n > 1:
                w.box(STONE, x - .92, x + .92, low - .12, low, 0, .14)
    if m.near:
        for z in (34.25, 38.4, 47.4):
            w.box(STONE, 0, long, z, z + (.05 if z < 47 else .3), 0, .05 if z < 47 else .3)
    door(m, w, c)
    # The railings on the pavement, with two square piers beside the way to the door.
    for q in (-1, 1):
        x0, x1 = sorted((c + q * 1.42, c + q * 2.35))
        w.box(STONE, x0, x1, FOOT, 28.35, .35, 1.25, (0,))
        if m.near:
            w.box(STONE, x0 - .03, x1 + .03, 28.15, 28.38, .32, 1.28)
        out = c + q * (long / 2 - .1)
        lo, hi = sorted((c + q * 2.35, out))
        if not m.near:
            w.box(STEEL, lo, hi, FOOT, 28.25, 0, 1.15, (0, 4))
            w.box(STEEL, x0, x1, FOOT, 28.25, 0, .4, (0, 4))
            continue
        w.box(STONE, lo, hi, FOOT, 26.85, .95, 1.2, (0,))
        for z in (26.95, 28.0):
            w.box(STEEL, lo, hi, z, z + .08, 1.03, 1.13)
        n = round((hi - lo) / .42)
        for k in range(n + 1):
            x = lo + .06 + k * (hi - lo - .12) / n
            w.box(STEEL, x - .05, x + .05, 26.8, 28.27, 1.03, 1.13, (0,))
        for x in (out, c + q * 1.9):         # back to the wall
            w.box(STEEL, x - .05, x + .05, FOOT, 26.95, 0, .95, (0, 1))
            w.box(STEEL, x - .05, x + .05, 28.0, 28.1, 0, .95, ())
            for d in (.2, .55, .9):
                w.box(STEEL, x - .05, x + .05, 26.9, 28.25, d - .05, d + .05, (0,))


def window(m, w, x, half, z0, z1, cols, rows):
    """A window with white bars in two halves."""
    w.relief(SASH, s.box(x - half, z0, x + half, z1), .015, .015, "none")
    e = np.linspace(x - half + .07, x + half - .07, cols + 1)
    f = np.linspace(z0 + .07, z1 - .07, rows + 1)
    for a, b in zip(e, e[1:]):
        for p, q in zip(f, f[1:]):
            w.relief(GLASS, s.box(a + .03, p + .03, b - .03, q - .03), .03, .03, "none")
    for q in (-1, 1):
        w.box(STONE, x + q * (half + .05) - .05, x + q * (half + .05) + .05, z0, z1 + .1, 0, .06, (0,))
    w.box(STONE, x - half - .1, x + half + .1, z1, z1 + .1, 0, .06)


def door(m, w, c):
    """The door, the slab over it without its letters, and a woman and a man in stone who hold masks."""
    w.relief(STEEL if m.near else GLASS, s.box(c - .88, FOOT, c + .88, 29.78), .02, .02, "none")
    if not m.near:
        w.box(STONE, c - 1.25, c + 1.25, 29.83, 31.33, 0, .3)
        for q in (-1, 1):
            w.box(STONE, c + q * 1.5 - .3, c + q * 1.5 + .3, 29.53, 32.13, 0, .4)
        return
    for q in (-1, 1):
        w.box(BOARD, c + q * .43 - .4, c + q * .43 + .4, 26.4, 29.4, .02, .07, (0,))
        for i in (0, 1, 2):
            for k in range(5):
                x = c + q * .43 - .3 + i * .21
                w.relief(GLASS, s.box(x, 27.0 + k * .46, x + .18, 27.4 + k * .46), .085, .085, "none")
        w.box(STONE, c + q * 1.42 - .5, c + q * 1.42 + .5, 29.51, 29.85, 0, .5)       # the brackets
        w.box(STONE, c + q * 1.32 - .4, c + q * 1.32 + .4, FOOT, 27.2, 0, .1, (0,))
        x = c + q * 1.5                      # the figure, with its arms up and a mask beside its head
        if q < 0:
            w.lathe(STONE, x, .2, [(.12, 29.83), (.13, 29.95)], 8)
            w.lathe(STONE, x, .2, [(.27, 29.95), (.25, 30.13), (.19, 30.73), (.15, 31.03), (.2, 31.28), (.17, 31.48), (.07, 31.58)], 8)
        else:
            for e in (-.1, .1):
                w.lathe(STONE, x + e, .2, [(.1, 29.83), (.08, 30.03), (.11, 30.33), (.12, 30.83)], 7)
            w.lathe(STONE, x, .2, [(.23, 30.78), (.19, 31.03), (.22, 31.28), (.18, 31.48), (.07, 31.58)], 8)
        w.lathe(STONE, x, .22, [(.07, 31.55), (.14, 31.65), (.15, 31.83), (.1, 31.99), (0, 32.05)], 8)
        w.lathe(STONE, x - q * .24, .24, [(.05, 31.58), (.13, 31.68), (.14, 31.88), (.05, 32.03)], 6)
        for e in (-.27, .22):
            f = [(x + e * .8, 31.38), (x + e * 1.25, 31.68), (x + e * .8, 31.98)]
            w.relief(STONE, s.LineString(f).buffer(.075, 2, cap_style="flat"), .1, .28)
        w.box(STONE, x - .3, x + .3, 29.85, 31.83, 0, .08)
    w.box(STONE, c - 1.22, c + 1.22, 29.83, 31.33, 0, .28)
    w.box(STONE, c - .95, c + .95, 31.33, 31.63, 0, .12)


HERE, POINT = Path(__file__).parent, (529742, 181977)
for near, end in ((True, ""), (False, "-far")):
    m = Academy(near)
    boards(m)
    drum(m)
    porch(m)
    middle(m)
    gower(m)
    m.finish(HERE / f"rada{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
