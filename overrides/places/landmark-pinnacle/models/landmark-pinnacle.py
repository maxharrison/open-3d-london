"""Landmark Pinnacle on the Isle of Dogs: a very slim slab of glass with a pale metal line at every floor.

The plan is the rectangle of OSM. The survey gives the main roof, the top of the glass screen round it and the block of
machines in the middle. The photos give the floors, the two higher floors, the slots in the short ends and the foot.
The photos show no balconies: the glass is flat, and some panes stand open."""

from pathlib import Path

import numpy as np

from kit import Model, Wall

GLASS, DEEP, PALE = "glass", "glass:deep", "glass:pale"
BAND, FRAME, BRONZE, DARK, ROOF = "band", "frame", "bronze", "dark", "roof"
FAR = "glass:far"
MATERIALS = {GLASS: (0x84A8CA, .4, .1), DEEP: (0x5F88B0, .4, .1), PALE: (0xAEC8DA, .35, .12), BAND: (0xBAB8B2, .3, .5),
             FRAME: (0x535B63, .3, .5), BRONZE: (0x756E66, .3, .6), DARK: (0x23272B, .2, .5), ROOF: (0x85888A, 0, .9)}
SW, SE, NE, NW = map(np.array, ((-13.23, -24.17), (11.31, -25.55), (14.06, 23.28), (-10.48, 24.65)))
MIDDLE = (SW + SE + NE + NW) / 4
FOOT, BASE, TOP, SCREEN = -3, 8.5, 226.5, 234.2     # the bronze foot, the main roof and the top of the glass screen
HIGH, BELOW, BETWEEN, ABOVE = 4.3, 23, 28, 18       # the two high floors, and the floors around them (photo 02)
STEP = (TOP - BASE - 2 * HIGH) / (BELOW + BETWEEN + ABOVE)
LEVELS = np.cumsum([BASE] + [STEP] * BELOW + [HIGH] + [STEP] * BETWEEN + [HIGH] + [STEP] * ABOVE)
SPECIAL = BELOW, BELOW + 1 + BETWEEN                # the numbers of the high floors
PANES = 36                                          # along a long side
SLOTS = (.3, .37), (.63, .7)                        # in the short ends, as shares of their width


def sides(m):
    """The west and the east side, then the north and the south end."""
    return [Wall(m, a, b, MIDDLE) for a, b in ((NW, SW), (SE, NE), (NE, NW), (SW, SE))]


def local(u, v):
    """A point on the roof: u to the east and v to the north from the middle, along the walls."""
    east, north = (SE - SW) / np.linalg.norm(SE - SW), (NE - SE) / np.linalg.norm(NE - SE)
    return MIDDLE + u * east + v * north


def plates(m, u0, u1, v0, v1, h0, h1, name, top=None):
    m.prism(name, [local(u0, v0), local(u1, v0), local(u1, v1), local(u0, v1)], h0, h1, top)


def face(w, name, s0, s1, h0, h1, d=0):
    """A flat piece of wall that looks outwards."""
    a, b, c, e = w.at(s0, h0, d), w.at(s1, h0, d), w.at(s1, h1, d), w.at(s0, h1, d)
    f = np.array([[a, b, c], [a, c, e]])
    w.m.add(name, f if np.dot(np.cross(b - a, c - a), w.normal) > 0 else f[:, ::-1])


def back(w, name, s0, s1, h0, h1, d=0):
    """The same piece, seen from the inside."""
    size = len(w.m.tris[name])
    face(w, name, s0, s1, h0, h1, d)
    w.m.tris[name][size] = w.m.tris[name][size][:, ::-1]


def glazing(w, rng, s0, s1, count):
    """Glass between two points of a wall, with bars between the panes and a double metal line at every floor."""
    edge = np.linspace(s0, s1, count + 1)
    for j, (low, high) in enumerate(zip(LEVELS, LEVELS[1:])):
        tint = rng.choice([GLASS, DEEP, PALE, DARK], count, p=[.56, .27, .16, .01] if j not in SPECIAL else [.3, .7, 0, 0])
        start = 0
        for k in range(1, count + 1):           # panes of one colour side by side are one face
            if k == count or tint[k] != tint[start]:
                face(w, tint[start], edge[start], edge[k], low, high)
                start = k
    for s in edge[1:-1]:
        w.box(FRAME, s - .05, s + .05, BASE, TOP, 0, .07, (0, 1, 4))
    for h in LEVELS[:-1]:
        w.box(DARK, s0, s1, h - .22, h + .22, 0, .1, (3, 5, 4))
        for q in (-.2, .12):
            w.box(BAND, s0 - .05, s1 + .05, h + q - .04, h + q + .1, 0, .2, (4,))


def ends(m, rng):
    """The short ends: glass at both corners, a plain bay in the middle and a dark slot on each side of it."""
    for w in sides(m)[2:]:
        n = w.length
        marks = [0, *(n * x for slot in SLOTS for x in slot), n]
        for s0, s1 in ((marks[0], marks[1]), (marks[4], marks[5])):
            glazing(w, rng, s0, s1, 5)
            screen(w, s0, s1, 1)
        a, b = marks[2], marks[3]
        edge = np.linspace(a, b, 5)
        for j, (low, high) in enumerate(zip(LEVELS, LEVELS[1:])):
            for s0, s1 in ((a, edge[2]), (edge[2], b)):
                face(w, rng.choice([GLASS, DEEP]), s0, s1, low, high)
            face(w, FRAME, a, b, high - .08, high + .08, .06)
        face(w, DEEP, a, b, TOP, SCREEN)
        for s in edge:
            w.box(FRAME, s - .06, s + .06, BASE, SCREEN, 0, .1, (0, 4))
        for s0, s1 in (marks[1:3], marks[3:5]):
            face(w, DARK, s0, s1, BASE, SCREEN, -1.5)
            for s, look in ((s0, 1), (s1, -1)):
                w.box(FRAME, *sorted((s, s + look * .12)), BASE, SCREEN, -1.5, 0, (0, 4))
            middle = (s0 + s1) / 2
            w.box(BRONZE, middle - .2, middle + .2, BASE, SCREEN, -1.5, -.5, (0, 4))
            for h in LEVELS:
                face(w, FRAME, s0, s1, h - .15, h + .15, -1.2)
            for j in SPECIAL:                   # the slots are closed at the high floors
                w.box(DARK, s0, s1, LEVELS[j], LEVELS[j + 1], -1.4, -.1, (4,))


def screen(w, s0, s1, bays):
    """The glass screen round the roof. It is clear above, so that part is pale, between posts and rails."""
    middle = TOP + 2.2
    face(w, DEEP, s0, s1, TOP, middle)
    face(w, PALE, s0, s1, middle, SCREEN)
    back(w, PALE, s0, s1, TOP, SCREEN, -.12)
    w.box(BAND, s0 - .05, s1 + .05, TOP - .15, TOP + .3, 0, .2, (4,))
    w.box(FRAME, s0, s1, SCREEN - .2, SCREEN + .1, -.2, .08)
    for h in (middle, middle + 1.8):
        w.box(FRAME, s0, s1, h - .08, h + .08, 0, .06, (4,))
    for s in np.linspace(s0, s1, bays + 1)[1:-1]:
        w.box(FRAME, s - .3, s + .3, middle, SCREEN, 0, .06, (0, 1, 4))
    count = round((s1 - s0) / 1.36)
    for s in np.linspace(s0, s1, count + 1)[1:-1]:
        w.box(FRAME, s - .05, s + .05, TOP, SCREEN, 0, .05, (0, 1, 4))


def top(m):
    """The flat roof inside the screen, with the block of machines and the steel that holds the screen."""
    plates(m, -12.1, 12.1, -24.2, 24.2, TOP - .1, TOP, ROOF)
    plates(m, -5.6, 4.9, -20.5, 19, TOP, 233.4, FRAME, ROOF)
    for v0, v1 in ((-19, -9), (-6, 4), (7, 17)):
        plates(m, -4.4, 3.7, v0, v1, 233.4, 234.6, ROOF)
    for v in np.linspace(-21, 21, 7):
        for u0, u1 in ((-12, -5.6), (4.9, 12)):
            plates(m, u0, u1, v - .15, v + .15, 232.6, 233, BAND)


def foot(m):
    """Bronze ribs over a tall ground floor. The entrance is in the east side, under a flat canopy."""
    walls = sides(m)
    for number, w in enumerate(walls):
        n, east = w.length, number == 1
        door = (35.5, 44.7) if east else None
        solid = [(0, 35.5), (44.7, n)] if east else [(0, n)]
        glazed = [] if east else np.linspace(1.2, n - 1.2, 3 if number > 1 else 6)
        for s0, s1 in solid:
            face(w, BRONZE, s0, s1, FOOT, BASE)
        if east:
            face(w, BRONZE, *door, 4.6, BASE)
        for s in np.arange(.45, n, .9):
            hidden = (east and door[0] < s < door[1]) or (len(glazed) and glazed[0] < s < glazed[-1])
            w.box(BRONZE, s - .15, s + .15, 4.7 if hidden else FOOT, BASE - .2, 0, .16, (0, 1, 4) if not hidden else (1, 4))
        w.box(FRAME, 0, n, BASE - .45, BASE - .2, 0, .24, (4,))
        # Shop windows on the other three sides.
        for s0, s1 in zip(glazed, glazed[1:]):
            face(w, DEEP, s0, s1, .4, 4.5, .04)
            w.box(FRAME, s0, s1, 4.4, 4.65, 0, .3, (4,))
            for s in np.linspace(s0, s1, 6)[:-1]:
                w.box(FRAME, s - .06, s + .06, .3, 4.4, 0, .14, (0, 1, 4))
            w.box(DARK, s0, s1, FOOT, .4, 0, .12, (0, 4))
    w = walls[1]
    a, b = 35.5, 44.7
    # The entrance hall lies back in the wall. Its glass has a revolving door in the middle.
    face(w, DEEP, a, b, 0, 4.6, -4)
    w.box(DARK, a, b, FOOT, .15, -4, 0, (4,))
    w.box(BAND, a, b, 4.6, 4.8, -4, 0, (1, 2, 3, 4, 5))
    for s in (a - .1, b):
        w.box(BRONZE, s, s + .1, FOOT, 4.6, -4, 0, (0, 1, 2, 4))
    for s in np.linspace(a, b, 8)[1:-1]:
        w.box(FRAME, s - .06, s + .06, .15, 4.6, -4, -3.85, (0, 1, 4))
    c = (a + b) / 2
    turn = np.linspace(0, 2 * np.pi, 13)
    ring = lambda h, r=1.4: [w.at(c + r * np.cos(t), h, -3 + r * np.sin(t)) for t in turn]
    for low, high, name in ((.15, 2.6, PALE), (2.6, 3.1, DARK)):
        p, q = ring(low), ring(high)
        for k in range(12):
            m.add(name, [[p[k], q[k + 1], p[k + 1]], [p[k], q[k], q[k + 1]]])
    for k in range(0, 12, 3):
        s, d = c + 1.42 * np.cos(turn[k]), -3 + 1.42 * np.sin(turn[k])
        w.box(DARK, s - .07, s + .07, .15, 2.7, d - .07, d + .07, (0, 1))
    lid = ring(3.1)
    m.add(DARK, [[lid[0], q, p] for p, q in zip(lid[1:], lid[2:])])
    w.box(BAND, 28.7, 46, 4.6, 5, -.1, 3.4)
    for s in (a - .3, b + .3):
        w.box(BAND, s - .3, s + .3, FOOT, 4.6, -.3, .3)


def full():
    m = Model(MATERIALS)
    rng = np.random.default_rng(5)
    for w in sides(m)[:2]:
        glazing(w, rng, 0, w.length, PANES)
        screen(w, 0, w.length, 7)
    ends(m, rng)
    top(m)
    foot(m)
    return m


def simple():
    """The same shape for afar and for cars and people. Its glass has the mean colour of the panes and the metal lines."""
    m = Model({**{k: v for k, v in MATERIALS.items() if k != PALE}, FAR: (0x7898B6, .35, .15), PALE: MATERIALS[PALE]})
    del m.materials[GLASS], m.tris[GLASS]
    for number, w in enumerate(sides(m)):
        n = w.length
        marks = [0, *(n * x for slot in SLOTS for x in slot), n] if number > 1 else [0, n]
        for k, (s0, s1) in enumerate(zip(marks, marks[1:])):
            slot = k % 2
            # The faces lie 10 cm further out than the plan, so they meet at the corners only when they are longer too.
            s0, s1 = s0 - .1 * (s0 == 0), s1 + .1 * (s1 == n)
            d = -1.2 if slot else .1
            for low, high in zip((BASE, LEVELS[SPECIAL[0] + 1], LEVELS[SPECIAL[1] + 1]), (LEVELS[SPECIAL[0]], LEVELS[SPECIAL[1]], TOP)):
                face(w, FRAME if slot else FAR, s0, s1, low, high, d)
            for j in SPECIAL:
                face(w, DARK if slot else DEEP, s0, s1, LEVELS[j], LEVELS[j + 1], d)
            clear = not slot and k != 2
            face(w, FRAME if slot else DEEP, s0, s1, TOP, TOP + 2.2, d)
            face(w, PALE if clear else FRAME if slot else DEEP, s0, s1, TOP + 2.2, SCREEN, d)
            back(w, PALE if clear else FRAME, s0, s1, TOP, SCREEN, d - .1)
            if slot:
                for s, look in ((s0, 1), (s1, -1)):
                    w.box(FRAME, *sorted((s, s + look * .1)), BASE, SCREEN, -1.3, .1, (0, 4))
            else:
                w.box(BAND, s0, s1, TOP - .2, TOP + .4, 0, .2, (4,))
        face(w, BRONZE, -.1, n + .1, FOOT, BASE, .1)
        w.box(BRONZE, 0, n, BASE - .2, BASE, -1.3, .1, (0, 4))
        if number != 1:
            face(w, DEEP, 1.2, n - 1.2, .4, 4.5, .3)
        else:
            face(w, DARK, 35.5, 44.7, FOOT, 4.6, .2)
            w.box(BAND, 28.7, 46, 4.6, 5.1, 0, 3.4)
    plates(m, -12.3, 12.3, -24.45, 24.45, TOP - .1, TOP, ROOF)
    plates(m, -5.6, 4.9, -20.5, 19, TOP, 234, FRAME, ROOF)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
