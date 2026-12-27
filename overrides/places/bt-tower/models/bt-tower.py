"""BT Tower: the bare concrete foot, the glass shaft, the open decks, the wide drum with its screen, and the mast.

The survey gives the place of the middle, the roof at 177 m and the width of 19.5 m of the drum. Photo 05, taken from far
away, gives all other widths and heights between them. Photo 09 gives the foot. The circle in OSM has a
diameter of 13 m, less than any part that people see, so the model does not follow it."""

from pathlib import Path

import numpy as np

from kit import Model

MATERIALS = {"glass": (0x79B3A6, .1, .15), "glass:dark": (0x38615C, .1, .15), "steel": (0xC9CAC4, .25, .45),
             "panel": (0x868C8D, .15, .55), "white": (0xE2E1D8, 0, .6), "concrete": (0xABA9A0, 0, .9),
             "dark": (0x2C3034, .3, .6), "screen": (0x43309C, .1, .35)}
MIDDLE = np.array([-2.7, 0, -2.0])         # from the survey, 2.7 m west and 2 m north of the entry
ROOF, SHAFT, GLAZED, FLOORS = 177, 109, 39.7, 15
STOREY = (SHAFT - 2 - GLAZED) / FLOORS     # 2 m of plain panels stand above the top windows
FACES = 18                                 # the shaft has 18 flat bays with two windows each
rng = np.random.default_rng(5)


def at(turn, r, h):
    """A point by its share of a full turn from the east, its radius and its height."""
    t = 2 * np.pi * turn
    return MIDDLE + [r * np.cos(t), h, -r * np.sin(t)]


def quad(m, name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def ring(m, name, low, high, n=48, start=0, end=1):
    """A band round the tower from one (radius, height) to the next. Upwards it faces out, outwards it faces down."""
    t = np.linspace(start, end, n + 1)
    for a, b in zip(t, t[1:]):
        p, q, r, s = at(a, *low), at(b, *low), at(b, *high), at(a, *high)
        tris = [f for f, radius in (([p, q, r], low[0]), ([p, r, s], high[0])) if radius > 1e-6]
        m.add(name, tris)


def turned(m, parts, n=48):
    """Bands in a row. Each is a material and the (radius, height) where it ends. The first is only a start."""
    for (_, low), (name, high) in zip(parts, parts[1:]):
        ring(m, name, low, high, n)


def post(m, name, turn, r0, r1, h0, h1, wide):
    """An upright bar on a round wall. wide is in metres."""
    half = wide / 2
    side = at(turn + .25, 1, 0) - MIDDLE
    c = [at(turn, r, h) for h in (h0, h1) for r in (r1, r0)]
    m.hexa(name, [c[0] - side * half, c[0] + side * half, c[1] + side * half, c[1] - side * half,
                  c[2] - side * half, c[2] + side * half, c[3] + side * half, c[3] - side * half], (0, 1, 4))


def bar(m, name, a, b, thick):
    """A square bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0])
    side *= thick / 2 / np.linalg.norm(side)
    up = np.cross(side, along)
    m.hexa(name, [a - side - up, a + side - up, a + side + up, a - side + up,
                  b - side - up, b + side - up, b + side + up, b - side + up], (0, 1))


# The profile from the foot to the roof. Both files use it, so their outlines are the same.
FOOT = [("", (5.3, -3)), ("concrete", (5.3, 33)), ("concrete", (8.1, 33)), ("white", (8.1, 38)), ("white", (7.5, 38)),
        ("dark", (7.5, GLAZED)), ("dark", (7.85, GLAZED))]
R = 7.85                                   # the corners of the shaft
DECKS = [(5.6, 7.0, 111.3), (5.6, 7.75, 116.7), (3.45, 6.95, 128), (3.45, 7.25, 133.6)]    # core below, edge, underside
RINGS = [123.4, 139.9]                     # the small rings between the decks
DRUM = [("", (3.45, 144.6)), ("concrete", (8.05, 144.6)), ("panel", (8.05, 146.3)), ("white", (8.05, 146.7)), ("dark", (6.6, 146.7)),
        ("dark", (6.6, 147.8)), ("dark", (8.3, 147.8)), ("panel", (8.35, 149.5)), ("glass:dark", (8.4, 151.3)), ("white", (8.45, 152.7)),
        ("glass", (8.5, 154.8)), ("dark", (8.5, 155.2)), ("dark", (9.75, 155.2)), ("white", (9.75, 157.1)), ("glass", (9.75, 159.6)),
        ("panel", (9.75, 161.3)), ("panel", (9.3, 161.3)), ("dark", (8.3, 161.3)), ("dark", (8.3, 163.3)), ("dark", (9.15, 163.3)),
        ("screen", (9.15, 167.9)), ("steel", (8.9, 167.9)), ("concrete", (3.2, 167.6))]
TOP = [("", (3.2, 167.6)), ("concrete", (3.2, 171.7)), ("concrete", (5.8, 171.7)), ("dark", (5.8, 172.65)), ("dark", (6.35, 172.65)),
       ("white", (6.35, ROOF)), ("white", (6.1, ROOF)), ("concrete", (0, ROOF))]


def shaft(m):
    """Fifteen floors of glass. Each bay is flat, so the edges run straight up."""
    for k in range(FACES):
        a, b = k / FACES, (k + 1) / FACES
        flat = lambda s, h, out=0: at(a, R + out, h) * (1 - s) + at(b, R + out, h) * s
        for j in range(FLOORS):
            z = GLAZED + STOREY * j
            sill, head = z + .1, z + 2.95
            for s0, s1 in ((.04, .485), (.515, .96)):
                name = "glass" if rng.random() < .5 else "glass:dark"
                quad(m, name, flat(s0, sill, -.12), flat(s1, sill, -.12), flat(s1, head, -.12), flat(s0, head, -.12))
            quad(m, "steel", flat(0, head, .02), flat(1, head, .02), flat(1, head + .22, .02), flat(0, head + .22, .02))
            quad(m, "dark", flat(0, head, -.12), flat(1, head, -.12), flat(1, head, .02), flat(0, head, .02))
            quad(m, "panel", flat(0, head + .22), flat(1, head + .22), flat(1, z + STOREY), flat(0, z + STOREY))
            quad(m, "steel", flat(0, z - .04, .03), flat(1, z - .04, .03), flat(1, z + .1, .03), flat(0, z + .1, .03))
            quad(m, "steel", flat(0, z + .1, .03), flat(1, z + .1, .03), flat(1, z + .1, -.12), flat(0, z + .1, -.12))
        z = GLAZED + STOREY * FLOORS
        quad(m, "panel", flat(0, z), flat(1, z), flat(1, SHAFT), flat(0, SHAFT))
        quad(m, "steel", flat(0, SHAFT - .14, .03), flat(1, SHAFT - .14, .03), flat(1, SHAFT, .03), flat(0, SHAFT, .03))
        # Two thin fins stand beside every edge, and one between the two windows.
        for s, wide, out in ((.022, .11, .14), (.978, .11, .14), (.5, .1, .07)):
            low, high = flat(s, GLAZED), flat(s, SHAFT)
            along = (flat(1, 0) - flat(0, 0)) / np.linalg.norm(flat(1, 0) - flat(0, 0)) * wide / 2
            way = np.array([along[2], 0, -along[0]])
            way = -way / np.linalg.norm(way)
            c = [p + q * along + d * way for p in (low, high) for q, d in ((-1, out), (1, out), (1, -.13), (-1, -.13))]
            m.hexa("steel", c, (0, 1, 4))
        m.add("concrete", [[flat(0, SHAFT, .03), flat(1, SHAFT, .03), MIDDLE + [0, SHAFT, 0]]])


def screens(m, r, h, count, tall=.95, start=0, end=1, gap=.1):
    """The row of white boxes along the edge of a deck, with a gap between two."""
    for k in range(count):
        a, b = (start + (end - start) * (k + q) / count for q in (gap, 1 - gap))
        c = [at(t, x, y) for y in (h, h + tall) for t, x in ((a, r), (b, r), (b, r - .22), (a, r - .22))]
        m.hexa("white", c, (0,))


def lattice(m, turn, r, h0, h1, wide=1.1, step=1.7):
    """A square ladder of dark steel that stands on a deck."""
    c = at(turn, r, 0)
    out, side = (c - MIDDLE) / r * wide / 2, (at(turn + .25, 1, 0) - MIDDLE) * wide / 2
    feet = [c - out - side, c + out - side, c + out + side, c - out + side]
    n = max(1, round((h1 - h0) / step))
    for i, p in enumerate(feet):
        bar(m, "dark", p + [0, h0, 0], p + [0, h1, 0], .14)
        q = feet[(i + 1) % 4]
        for j in range(n):
            a, b = h0 + (h1 - h0) * j / n, h0 + (h1 - h0) * (j + 1) / n
            bar(m, "dark", p + [0, a, 0], q + [0, b if j % 2 else a, 0], .1)
            bar(m, "dark", (p if j % 2 else q) + [0, a, 0], (q if j % 2 else p) + [0, b, 0], .1)


def decks(m):
    """The open floors. The dishes are gone. What is left is the core, the slabs, the white boxes and some steel."""
    ring(m, "concrete", (5.6, SHAFT), (5.6, DECKS[0][2]))
    tops = [h + .35 for _, _, h in DECKS]
    for number, (core, edge, h) in enumerate(DECKS):
        turned(m, [("", (core, h)), ("concrete", (edge, h)), ("panel", (edge, h + .35)), ("concrete", (5.6 if number < 1 else 3.45, h + .35))])
        screens(m, edge - .1, h + .5, 40)
    # The core between the decks, with the dark steel that is still bolted to it.
    ring(m, "dark", (5.6, tops[0]), (5.6, DECKS[1][2]))
    for k in range(24):
        post(m, "panel", k / 24, 5.58, 5.75, tops[0], DECKS[1][2], .16)
    for low, high in ((tops[1], DECKS[2][2]), (tops[2], DECKS[3][2]), (tops[3], 144.6)):
        ring(m, "concrete", (3.45, low), (3.45, high))
        for k in range(16):
            post(m, "dark", (k + .5) / 16, 3.44, 3.6, low, high, .15)
        for h in (low + .9, low + 1.4, high - 1.5, high - .9):
            ring(m, "dark", (3.62, h), (3.62, h + .16), 32)
            ring(m, "dark", (3.62, h + .16), (3.44, h + .16), 32)
            ring(m, "dark", (3.44, h), (3.62, h), 32)
    for h in RINGS:
        turned(m, [("", (3.45, h)), ("dark", (4.4, h)), ("panel", (4.4, h + .3)), ("concrete", (3.45, h + .3))])
        screens(m, 4.4, h + .4, 24, .85)
        # On the east side a platform stands out from the ring.
        front = [at(.0, 1, 0), at(.25, 1, 0)] - MIDDLE
        out, side = front
        plan = [out * 2 - side * 3.4, out * 5.2 - side * 3.6, out * 6.3 - side * 2.2, out * 6.3 + side * 2.2, out * 5.2 + side * 3.6, out * 2 + side * 3.4]
        plan = [p + MIDDLE for p in plan]
        m.prism("concrete", [(p[0], -p[2]) for p in plan], h - .25, h + .32)
        under = [p + [0, h - .25, 0] for p in plan]
        for p, q in zip(under[1:], under[2:]):
            m.add("concrete", [[q, p, under[0]]])
        for p, q in zip(plan[1:-1], plan[2:-1]):
            n = max(2, round(np.linalg.norm(q - p) / .9))
            for k in range(n):
                a, b = p + (q - p) * (k + .08) / n, p + (q - p) * (k + .92) / n
                back = -(np.cross([0, 1, 0], q - p) / np.linalg.norm(q - p)) * .2
                back = back if np.dot(back, out) < 0 else -back
                m.hexa("white", [x + [0, y, 0] for y in (h + .4, h + 1.25) for x in (a, b, b + back, a + back)], (0,))
    # Steel ladders between the decks, as photos 02 and 05 show them.
    for turn in (.06, .3, .56, .8):
        lattice(m, turn, 5.9, tops[1], DECKS[2][2], .9)
    for turn in (.02, .2, .45, .7, .88):
        lattice(m, turn, 6.3, tops[0], tops[0] + 3.2, .8, 1.6)
    for turn in (.12, .62):
        lattice(m, turn, 6, tops[2], tops[2] + 3.4, .9)
    for turn in (.1, .17, .4, .47, .6, .83, .92):
        post(m, "dark", turn, 6.5, 6.64, tops[3], tops[3] + 3.6, .14)
    for a, b in ((.1, .17), (.4, .47), (.83, .92)):
        for h in (1.8, 2.9):
            bar(m, "dark", at(a, 6.57, tops[3] + h), at(b, 6.57, tops[3] + h), .1)


def drum(m):
    turned(m, DRUM)
    turned(m, TOP)
    for k in range(48):
        t = k / 48
        post(m, "steel", t, 8.0, 8.12, 144.6, 146.7, .1)
        post(m, "steel", t, 8.3, 8.58, 147.8, 155.1, .1)
        post(m, "steel", t, 9.7, 9.85, 155.2, 161.3, .11)
        # The open frame above the drum, and the arms that carry the screen.
        post(m, "steel", t, 9.62, 9.78, 161.3, 162.5, .11)
        bar(m, "steel", at(t, 9.7, 162.5), at(t, 8.6, 163.3), .1)
    for r, h, high in ((8.16, 146.5, .2), (8.52, 149.45, .12), (8.55, 151.25, .12), (8.56, 152.0, .1), (8.58, 153.6, .1), (8.6, 152.65, .12),
                       (9.84, 157.05, .12), (9.84, 159.55, .14), (9.84, 161.2, .16), (9.84, 162.4, .16), (9.84, 155.15, .14), (6.42, 176.86, .14)):
        ring(m, "steel", (r, h), (r, h + high))
        ring(m, "steel", (r, h + high), (r - .2, h + high))
        ring(m, "steel", (r - .2, h), (r, h))
    ring(m, "dark", (9.6, 162.4), (9.6, 161.3))        # the inner side of the frame, seen from above
    # Joints of the panels on the round top.
    for k in range(32):
        post(m, "panel", k / 32, 6.33, 6.38, 172.65, 176.9, .1)
    for h in (174.05, 175.5):
        ring(m, "panel", (6.37, h), (6.37, h + .08))
    # Joints of the screen.
    for k in range(36):
        post(m, "dark", k / 36, 9.13, 9.17, 163.3, 167.9, .07)
    # Small aerials on the roof of the drum, behind the screen.
    screens(m, 4.8, 167.8, 26, 1.1)
    for k, t in enumerate((.03, .1, .19, .27, .4, .52, .61, .7, .82, .93)):
        post(m, "dark", t, 8.4, 8.54, 167.7, 169.6 + (k % 3) * 1.1, .14)
        if k % 2:
            c = at(t, 8.65, 169.2)
            m.hexa("white", [c + np.array(p) * .32 for p in ((-1, -1, 1), (1, -1, 1), (1, -1, -1), (-1, -1, -1), (-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1))])


def mast(m):
    """The steel tower on the roof: narrow legs that spread, then a straight part with two aerials to 189 m."""
    half = lambda h: np.interp(h, (ROOF, 180, 185), (1.1, 1.25, 1.75))
    corners = lambda h: [MIDDLE + [x * half(h), h, z * half(h)] for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    levels = [ROOF, 178.3, 179.6, 181, 182.3, 183.5, 184.8]
    for low, high in zip(levels, levels[1:]):
        a, b = corners(low), corners(high)
        for i in range(4):
            j = (i + 1) % 4
            bar(m, "steel", a[i], b[i], .2)
            bar(m, "steel", b[i], b[j], .14)
            bar(m, "steel", a[i], b[j], .12)
            bar(m, "steel", a[j], b[i], .12)
    for h in (182.3, 184.6):
        m.hexa("dark", [*(p * [1, 1, 1] for p in corners(h)), *(p + [0, .16, 0] for p in corners(h))])
    for x, z in ((-1, .4), (-.5, -1), (1, .6), (.3, 1), (1, -.7), (-1, -.6)):
        c = MIDDLE + [x * 2.1, 181.4, z * 2.1]
        bar(m, "steel", c * [1, 0, 1] + [0, 182, 0], MIDDLE + [x * 1.3, 182, z * 1.3], .12)
        bar(m, "white", c, c + [0, 1.6, 0], .28)
    bar(m, "steel", MIDDLE + [-1.6, 184.8, 1.6], MIDDLE + [-1.6, 188.6, 1.6], .16)
    bar(m, "steel", MIDDLE + [.2, 184.8, -.2], MIDDLE + [.2, 189, -.2], .16)


def full():
    m = Model(MATERIALS)
    turned(m, FOOT)
    for k in range(36):
        post(m, "steel", k / 36, 8.08, 8.13, 33, 38, .07)
    shaft(m)
    decks(m)
    drum(m)
    mast(m)
    return m


def simple():
    """The same shapes from afar. The floors of the shaft stay as bands."""
    m = Model(MATERIALS)
    for j in range(FLOORS):
        z = GLAZED + STOREY * j
        ring(m, "glass", (R * 1.01, z + .2), (R * 1.01, z + 2.75), 16)
        ring(m, "concrete", (R * 1.01, z + 2.75), (R * 1.01, z + STOREY + (2 if j == FLOORS - 1 else .2)), 16)
    parts = [*FOOT[:4], ("dark", (R, GLAZED + .2))]
    top = [("", (R, SHAFT)), ("concrete", (5.6, SHAFT))]
    for number, (core, edge, h) in enumerate(DECKS):
        top += [("dark" if number == 1 else "panel", (core, h)), ("concrete", (edge, h)), ("white", (edge, h + 1.4)),
                ("concrete", (5.6 if number < 1 else 3.45, h + 1.4))]
    top += [("panel", (3.45, 144.6)), ("concrete", (8.05, 144.6)), ("panel", (8.05, 146.7)), ("dark", (8.35, 147.8)), ("panel", (8.4, 151.3)), ("white", (8.45, 152.7)), ("glass", (8.5, 155.2)), ("dark", (9.8, 155.2)), ("white", (9.8, 157.1)),
            ("glass", (9.8, 159.6)), ("panel", (9.8, 161.6)), ("dark", (9.15, 163.3)), ("screen", (9.15, 167.9)), ("concrete", (3.2, 167.9)),
            ("concrete", (3.2, 171.7)), ("concrete", (6.35, 172.2)), ("white", (6.35, ROOF)), ("concrete", (0, ROOF))]
    # Twelve sides, a little wider, so that the outline is as wide as the round one.
    for row in (parts, top):
        turned(m, [(name, (r * 1.017, h)) for name, (r, h) in row], 12)
    for h in RINGS:
        turned(m, [("", (3.45, h)), ("dark", (4.5, h)), ("white", (4.5, h + 1.25)), ("panel", (3.45, h + 1.25))], 7)
    m.hexa("panel", [MIDDLE + [x * w, h, z * w] for h, w in ((ROOF, .8), (184.8, 1.4)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], (0,))
    for x, z, h in ((-1.6, 1.6, 188.6), (.2, -.2, 189)):
        bar(m, "steel", MIDDLE + [x, 184.8, z], MIDDLE + [x, h, z], .3)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
