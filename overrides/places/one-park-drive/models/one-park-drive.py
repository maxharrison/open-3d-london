"""One Park Drive, a round tower of flats in three zones: deep round balconies, shifted boxes, and curved loggias.

The middle and the largest radius come from the circle in OSM. The survey gives the podium at 10 m, the rim of the roof
at 203 m, the plant at 205 m and the radius of the top zone. Photos 02, 04 and 05 give the zones, the number of
floors and bays, and how each floor is shifted from the one below. The survey has the tower 3.7 m further south."""

from pathlib import Path

import numpy as np

from kit import Model

WHITE, SIDE, GLASS, DEEP, RAIL, FRAME, ROOF = "white", "white:side", "glass", "glass:dark", "clear", "frame", "roof"
MATERIALS = {WHITE: (0xEAE7E0, 0, .7), SIDE: (0xD2CEC5, 0, .8), GLASS: (0x9DBCC6, .1, .12), DEEP: (0x33474F, .1, .15),
             RAIL: (0xB9D0D2, .1, .1), "glass:far": (0x8B9FA8, .1, .2), FRAME: (0x5A544A, .3, .5), ROOF: (0xAEB0AC, 0, .9)}
MIDDLE = np.array([.28, 0, .14])
LOW, MID, HIGH = 21.75, 20.75, 18.6         # the outer radius of the three zones
PODIUM, FLOOR, CROWN = 10, 3.422, 4.2       # height of the podium, of a floor and of each of the two top floors
BOXES = PODIUM + 8 * FLOOR                  # eight floors with balconies all round
LOGGIAS = BOXES + 22 * FLOOR                # 22 floors of boxes
TOP = LOGGIAS + 24 * FLOOR                  # 24 floors of loggias, then two high ones
RIM = TOP + 2 * CROWN
rng = np.random.default_rng(3)


def at(t, r, h):
    """A point by its angle from the east in degrees, its radius and its height."""
    t = np.radians(t)
    return MIDDLE + [r * np.cos(t), h, -r * np.sin(t)]


def quad(m, name, a, b, c, d, both=False):
    m.add(name, [[a, b, c], [a, c, d]])
    if both:
        m.add(name, [[a, c, b], [a, d, c]])


def ring(m, name, low, high, n=48, start=0, end=360):
    """A band from one (radius, height) to the next. Upwards it faces out, outwards it faces down."""
    t = np.linspace(start, end, n + 1)
    for a, b in zip(t, t[1:]):
        p, q, r, s = at(a, *low), at(b, *low), at(b, *high), at(a, *high)
        m.add(name, [f for f, radius in (([p, q, r], low[0]), ([p, r, s], high[0])) if radius > 1e-6])


def rail(m, a, b, h, both=True):
    """A glass balustrade between two points, with a thin metal rail on it."""
    up = np.array([0, h, 0])
    quad(m, RAIL, a, b, b + up, a + up, both)
    quad(m, WHITE, a + up, b + up, b + up * 1.08, a + up * 1.08)


def box(m, corners, h0, h1, frame, sheets):
    """A bay that stands out: a white frame, and glass set back in it. corners are the front points from left to right as
    (angle, radius), then the points where its two sides meet the wall behind."""
    front, left, right = corners
    pts = lambda h: [at(t, r, h) for t, r in front]
    low, high = pts(h0), pts(h1)
    n = len(front) - 1
    whole = np.linalg.norm(low[-1] - low[0])
    into = MIDDLE - sum(low) / len(low)
    into = into * [1, 0, 1] / np.linalg.norm(into * [1, 0, 1]) * .22
    g0, g1 = h0 + frame, h1 - frame * .8
    y = lambda p, h: np.array([p[0], h, p[2]])
    share = frame * .8 / whole
    glass = GLASS if rng.random() < .62 else DEEP
    for i in range(n):
        a, b = low[i], low[i + 1]
        quad(m, WHITE, a, b, y(b, g0), y(a, g0))
        quad(m, WHITE, y(a, g1), y(b, g1), y(b, h1), y(a, h1))
        # The glass, and the sill and head in front of it.
        s, e = a + (b - a) * share * n * (i == 0), b - (b - a) * share * n * (i == n - 1)
        quad(m, glass, y(s, g0) + into, y(e, g0) + into, y(e, g1) + into, y(s, g1) + into)
        quad(m, SIDE, y(s, g0), y(e, g0), y(e, g0) + into, y(s, g0) + into)
        for k in range(sheets):
            q = s + (e - s) * (k + 1) / sheets
            if i < n - 1 or k < sheets - 1:
                w = (e - s) / np.linalg.norm(e - s) * .05
                f = into * .75
                quad(m, FRAME, y(q - w, g0) + f, y(q + w, g0) + f, y(q + w, g1) + f, y(q - w, g1) + f)
        if i == 0:
            quad(m, WHITE, y(a, g0), y(s, g0), y(s, g1), y(a, g1))
            quad(m, SIDE, y(s, g0), y(s, g0) + into, y(s, g1) + into, y(s, g1))
        if i == n - 1:
            quad(m, WHITE, y(e, g0), y(b, g0), y(b, g1), y(e, g1))
            quad(m, SIDE, y(e, g0) + into, y(e, g0), y(e, g1), y(e, g1) + into)
    l0, r0, l1, r1 = at(*left, h0), at(*right, h0), at(*left, h1), at(*right, h1)
    quad(m, SIDE, l0, low[0], high[0], l1)
    quad(m, SIDE, low[-1], r0, r1, high[-1])
    under, over = [l0, *low, r0], [l1, *high, r1]
    for k in range(1, len(under) - 1):
        m.add(SIDE, [[under[k + 1], under[k], under[0]]])
        m.add(ROOF, [[over[0], over[k], over[k + 1]]])


def back(m, a, b, r, h0, h1, plain):
    """The wall behind a balcony: glass doors, and a white part beside them."""
    c = a + (b - a) * plain
    quad(m, DEEP, at(c, r, h0), at(b, r, h0), at(b, r, h1), at(c, r, h1))
    quad(m, WHITE, at(a, r, h0), at(c, r, h0), at(c, r, h1), at(a, r, h1))
    q, w = (b + c) / 2, .18
    quad(m, FRAME, at(q - w, r + .05, h0), at(q + w, r + .05, h0), at(q + w, r + .05, h1), at(q - w, r + .05, h1))


def balconies(m):
    """The street and the eight floors with round balconies."""
    n = 36
    ring(m, WHITE, (19.6, -3), (19.6, .4), 36)
    ring(m, DEEP, (19.6, .4), (19.6, 4.9), 36)
    ring(m, SIDE, (19.6, 4.9), (21.3, 4.9), n)
    ring(m, WHITE, (21.3, 4.9), (21.3, 5.5), n)
    ring(m, ROOF, (21.3, 5.5), (20.4, 5.5), n)
    ring(m, GLASS, (20.4, 5.5), (20.4, 8.8), 36)
    ring(m, SIDE, (20.4, 8.8), (21.9, 8.8), n)
    ring(m, WHITE, (21.9, 8.8), (21.9, PODIUM + .1), n)
    ring(m, ROOF, (21.9, PODIUM + .1), (18.6, PODIUM + .1), n)
    for k in range(36):
        t = 10 * k
        for r, h0, h1 in ((19.72, 0, 4.9), (20.5, 5.5, 8.8)):
            quad(m, FRAME, at(t - .25, r, h0), at(t + .25, r, h0), at(t + .25, r, h1), at(t - .25, r, h1))
        if k % 2 == 0:                      # round columns on the pavement, drawn with six sides
            c = at(t, 20.9, 0)
            turn = [c + [.32 * np.cos(q), 0, -.32 * np.sin(q)] for q in np.arange(7) * np.pi / 3]
            for a, b in zip(turn, turn[1:]):
                quad(m, WHITE, a - [0, 3, 0], b - [0, 3, 0], b + [0, 4.9, 0], a + [0, 4.9, 0])
    for a in range(n):
        s, t = 360 * a / n, 360 * (a + 1) / n
        rail(m, at(s, 21.2, 5.5), at(t, 21.2, 5.5), 1.1, False)
    for j in range(8):
        z = PODIUM + FLOOR * j
        if j:
            ring(m, SIDE, (18.4, z - .38), (LOW, z - .38), n)
            ring(m, WHITE, (LOW, z - .38), (LOW, z + .12), n)
            ring(m, ROOF, (LOW, z + .12), (18.4, z + .12), n)
        for a in range(n):
            s, t = 360 * a / n, 360 * (a + 1) / n
            rail(m, at(s, LOW - .15, z + .12), at(t, LOW - .15, z + .12), 1.05)
        for k in range(30):                 # white piers, and doors set back between them
            a, b = 12 * k, 12 * (k + 1)
            back(m, a + 2.6, b, 18.5, z, z + FLOOR, .0)
            p = [at(a, 18.5, 0), at(a, 19.1, 0), at(a + 2.6, 19.1, 0), at(a + 2.6, 18.5, 0)]
            for x, y in zip(p, p[1:]):
                quad(m, WHITE if x is p[1] else SIDE, x + [0, z, 0], y + [0, z, 0], y + [0, z + FLOOR, 0], x + [0, z + FLOOR, 0])


def boxes(m):
    """22 floors of boxes. A box and an open balcony take turns, up the tower and round it."""
    n, inner = 32, MID - 2.3
    pitch = 360 / n
    ring(m, SIDE, (18.4, BOXES), (inner + .4, BOXES), n)
    ring(m, ROOF, (inner + .3, LOGGIAS + .05), (HIGH - 2.5, LOGGIAS + .05), n)
    for j in range(22):
        z = BOXES + FLOOR * j
        for k in range(n):
            a, b = pitch * k, pitch * (k + 1)
            # The boxes do not look straight out. Their fronts turn to the south-west, or on the other side to the north-east.
            turn = np.sin(2 * np.radians(225 - (a + b) / 2)) * 1.35
            r0, r1 = MID - max(0, turn), MID - max(0, -turn)
            if (j + k) % 2 == 0:
                box(m, ([(a - .7, r0), (b + .7, r1)], (a - .7, inner), (b + .7, inner)), z, z + FLOOR, .56, 2)
            else:
                back(m, a, b, inner, z, z + FLOOR, .22)
                edge = [at(a + .7, r0 - .25, z), at(b - .7, r1 - .25, z)]
                if j:
                    rail(m, *edge, 1.05)
        if j in (0, 21):                    # the rails of the first and the last floor stand on a slab
            for k in range(n):
                if (j + k) % 2:
                    h = z if j == 0 else z + FLOOR
                    a, b = pitch * k, pitch * (k + 1)
                    p = [at(a, inner, h), at(a, MID - .9, h), at(b, MID - .9, h), at(b, inner, h)]
                    m.hexa(WHITE, [*(q - [0, .4, 0] for q in p), *p])
    for a in range(n):
        rail(m, at(pitch * a, MID - .9, LOGGIAS), at(pitch * (a + 1), MID - .9, LOGGIAS), 1.05)


def loggias(m):
    """24 floors in which each bay steps down by one floor from its neighbour. A box has a balcony on its roof and an
    open floor above that. The steps run down to both sides from two lines, as photo 02 shows on the west side."""
    n, inner = 24, HIGH - 2.2
    pitch = 360 / n
    for j in range(24):
        z = LOGGIAS + FLOOR * j
        for k in range(n):
            a, b = pitch * k, pitch * (k + 1)
            kind = (j + min(k, n - k)) % 3
            down = 1 if k < n / 2 else -1   # the side on which the next box is one floor lower
            if kind == 0:
                wide = (.5, 1.5) if down > 0 else (1.5, .5)
                front = [(a - wide[0], HIGH), ((a + b) / 2, HIGH), (b + wide[1], HIGH)]
                box(m, (front, (a, inner), (b, inner)), z, z + FLOOR, .5, 2)
            else:
                back(m, a, b, inner, z, z + FLOOR, .5 if kind == 2 else .25)
            if kind == 1:
                c = (a + b) / 2
                for s, t in ((a + .4, c), (c, b - .4)):
                    rail(m, at(s, HIGH - .2, z), at(t, HIGH - .2, z), 1.05)
            if kind == 2 and min(k % 12, 11 - k % 12) < 2:      # beside the two lines, a blank slanting wall
                s, t = (at(a, HIGH - .3, z), at(b, inner + .1, z)) if down > 0 else (at(a, inner + .1, z), at(b, HIGH - .3, z))
                up = np.array([0, FLOOR, 0])
                quad(m, SIDE, s, t, t + up, s + up)


def crown(m):
    """Two high floors of wide curved windows, with slots between them that stay open to the sky."""
    inner = HIGH - 2.2
    for j, shift in ((0, 0), (1, 9)):
        z = TOP + CROWN * j
        for k in range(12):
            a = 30 * k + shift
            front = [(a, HIGH), (a + 7.6, HIGH), (a + 15.2, HIGH), (a + 23, HIGH)]
            box(m, (front, (a + 2, inner), (a + 21, inner)), z, z + CROWN, .5, 2)
            back(m, a + 21, a + 32, inner, z, z + CROWN, .5)
            if j == 0:
                rail(m, at(a + 23, HIGH - .3, z), at(a + 30, HIGH - .3, z), 1.05)
    ring(m, ROOF, (inner, RIM - .8), (0, RIM - .8), 24)
    ring(m, SIDE, (inner, RIM), (inner, RIM - .8), 48)
    ring(m, SIDE, (8, RIM - .8), (8, 205), 24)
    ring(m, ROOF, (8, 205), (0, 205), 24)


def full():
    m = Model(MATERIALS)
    balconies(m)
    boxes(m)
    loggias(m)
    crown(m)
    return m


def simple():
    """Three plain white drums. Only the dark glass of the balconies and of the open floors stands out from them."""
    m = Model(MATERIALS)
    dark = lambda r, z0, z1, n, a: ring(m, "glass:far", (r + .2, z0), (r + .2, z1), 1, 360 * a / n, 360 * (a + 1) / n)
    n = 24
    low = LOW * 1.01                        # sixteen sides, a little wider, to be as wide as the round slabs
    ring(m, DEEP, (low, -3), (low, 4.9), 16)
    ring(m, WHITE, (low, 4.9), (low, PODIUM), 16)
    for j in range(8):
        z = PODIUM + FLOOR * j
        ring(m, "glass:far", (low, z), (low, z + 2.5), 16)
        ring(m, WHITE, (low, z + 2.5), (low, z + FLOOR), 16)
    ring(m, WHITE, (low, BOXES), (MID - .4, BOXES), 16)
    ring(m, SIDE, (MID - .2, BOXES), (MID - .2, LOGGIAS), 32)
    ring(m, ROOF, (MID, LOGGIAS), (HIGH - .2, LOGGIAS), n)
    ring(m, SIDE, (HIGH - .2, LOGGIAS), (HIGH - .2, RIM), n)
    for j in range(22):
        for k in range(j % 2, 32, 2):
            dark(MID - .2, BOXES + FLOOR * j + .3, BOXES + FLOOR * (j + 1) - .3, 32, k)
    for k in range(n):
        for j in range(24):
            if (j + min(k, n - k)) % 3 == 1:
                z = LOGGIAS + FLOOR * j
                dark(HIGH - .2, z + .3, min(z + 1.5 * FLOOR, TOP), n, k)
    for k in range(12):
        for z, shift in ((TOP, 0), (TOP + CROWN, 9)):
            ring(m, "glass:far", (HIGH, z + .5), (HIGH, z + CROWN - .5), 1, 30 * k + shift, 30 * k + shift + 23)
    ring(m, ROOF, (HIGH, RIM), (0, RIM), n)
    ring(m, SIDE, (8, RIM), (8, 205), 8)
    ring(m, ROOF, (8, 205), (0, 205), 8)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
