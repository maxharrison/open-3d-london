"""The Crystal Palace transmitter: an open steel mast on four legs, with its aerials on top.

The survey gives the height, the foot and the four galleries. The other levels and widths come from a photo taken
from far away, which shows the mast without distortion."""

from pathlib import Path

import numpy as np

from kit import Model

STEEL, PALE, DARK, WHITE = "steel", "steel:pale", "steel:dark", "white"
MATERIALS = {STEEL: (0x8A9094, .3, .6), PALE: (0xA9AEB0, .3, .6), DARK: (0x4A4F53, .2, .7), WHITE: (0xDCDDD8, 0, .6)}
TURN = np.radians(19.9)

# The width between the legs at each level, in metres above the ground.
LEVELS = [(-2, 36.5), (0, 35.8), (24, 27.5), (46.5, 19.6), (65.5, 14.4), (79.5, 11.1), (89.5, 9.4), (98.5, 8.2), (107, 7.2),
          (119, 6.2), (131, 5.4)]
TOP, COLUMN, AERIAL, COLLAR, TIP = 134, 157, 181.5, 198, 217.5


def width(h):
    return np.interp(h, *zip(*LEVELS))


def spot(x, z, h):
    """A point beside the axis of the mast, turned with it."""
    return np.array([x * np.cos(TURN) + z * np.sin(TURN), h, z * np.cos(TURN) - x * np.sin(TURN)])


def corner(k, h, w=None):
    w = (width(h) if w is None else w) / 2
    return spot(*[(w, w), (w, -w), (-w, -w), (-w, w)][k % 4], h)


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def drum(m, name, h0, h1, r0, r1, sides=12, x=0, z=0):
    """An upright drum or cone with both ends closed."""
    t = np.arange(sides + 1) * 2 * np.pi / sides
    low, high = (np.array([spot(x + r * np.cos(a), z + r * np.sin(a), h) for a in t]) for r, h in ((r0, h0), (r1, h1)))
    a, b = spot(x, z, h0), spot(x, z, h1)
    for k in range(sides):
        m.add(name, [[low[k + 1], low[k], high[k]], [low[k + 1], high[k], high[k + 1]],
                     [b, high[k + 1], high[k]], [a, low[k], low[k + 1]]])


def lattice(m, h0, h1, w0, w1, bays, leg, brace, name=STEEL, sides=4):
    """A square tower with one diagonal in each bay of each face, turned about from bay to bay."""
    for j in range(bays):
        a, b = (h0 + (h1 - h0) * q / bays for q in (j, j + 1))
        p, q = (w0 + (w1 - w0) * v / bays for v in (j, j + 1))
        for k in range(4):
            bar(m, name, corner(k, a, p), corner(k, b, q), leg, sides)
            bar(m, name, corner(k + j % 2, a, p), corner(k + 1 - j % 2, b, q), brace, sides)
            bar(m, name, corner(k, b, q), corner(k + 1, b, q), brace, sides)


def gallery(m, h, over):
    """A walkway round the mast, on trusses between the legs, with rails."""
    w = width(h) + over
    for k in range(4):
        a, b, c, d = corner(k, h, w), corner(k + 1, h, w), corner(k, h, w - 3), corner(k + 1, h, w - 3)
        up = np.array([0, .3, 0])
        m.hexa(DARK, [a - up, b - up, d - up, c - up, a, b, d, c])
        low = np.array([0, 2.2, 0])
        bar(m, STEEL, a - low, b - low, .3)
        n = max(4, round(w / 2.6))
        for j in range(n):
            p, q = (a + (b - a) * v / n for v in (j, j + 1))
            bar(m, STEEL, p - low * (j % 2), q - low * ((j + 1) % 2), .2)
            bar(m, PALE, p, p + [0, 1.5, 0], .12)
        for y in (.8, 1.5):
            bar(m, PALE, a + [0, y, 0], b + [0, y, 0], .16)


def full():
    m = Model(MATERIALS)
    stops = [0, 24, 46.5, 65.5, 79.5, 89.5, 98.5, 107]
    for k in range(4):
        bar(m, STEEL, corner(k, -2), corner(k, 0), 1.6)
        foot = corner(k, 0, width(0))
        m.hexa(PALE, [foot + [x, y, z] for y in (-2, .5) for x, z in ((-1.6, -1.6), (-1.6, 1.6), (1.6, 1.6), (1.6, -1.6))])
    for low, high in zip(stops, stops[1:]):
        w = width(high)
        for k in range(4):
            bar(m, STEEL, corner(k, low), corner(k, high), .62 if low < 70 else .5)
            for near, far in ((k, k + 1), (k + 1, k)):
                # Beside each leg, a second bar leans in to the middle of the frame above, and struts tie the two.
                a, b, c = corner(near, low), corner(near, high), corner(far, high)
                reach = .32 if low < 60 else .4
                knee = b + (c - b) * reach
                bar(m, STEEL, a, knee, .34)
                n = 6 if low < 60 else 4
                for j in range(1, n + 1):
                    p, q = a + (b - a) * j / n, a + (knee - a) * j / n
                    bar(m, STEEL, p, q, .2)
                    if j < n:
                        bar(m, STEEL, p, a + (knee - a) * (j + 1) / n, .2)
            if high > 70 or high == 24:
                a, b = corner(k, high), corner(k + 1, high)
                bar(m, STEEL, a, b, .36)
                if high < 85:
                    drop = np.array([0, 2.4, 0])
                    bar(m, STEEL, a - drop, b - drop, .28)
                    n = max(4, round(w / 2.8))
                    for j in range(n):
                        bar(m, STEEL, a + (b - a) * j / n - drop * (j % 2), a + (b - a) * (j + 1) / n - drop * ((j + 1) % 2), .2)
    gallery(m, 46.5, 2.4)
    gallery(m, 65.5, 2.4)
    lattice(m, 107, 131, width(107), width(131), 7, .46, .22)
    # Cables and the ladder climb one leg.
    for low, high in zip([0, *stops[1:]], [*stops[1:], 131]):
        a, b = (corner(2, h, width(h) - 1.6) for h in (low, high))
        bar(m, DARK, a, b, .8)

    # The platform under the column.
    drum(m, DARK, 131, 132.6, 3.6, 5.4, 8)
    drum(m, STEEL, 132.6, 133.2, 5.6, 5.6, 8)
    drum(m, DARK, 133.2, 136.4, 4.6, 2.6, 8)
    for k in range(8):
        a, b = (np.pi / 4 * q for q in (k, k + 1))
        p, q = (spot(5.5 * np.cos(t), 5.5 * np.sin(t), 134.3) for t in (a, b))
        bar(m, PALE, p, q, .16)
        bar(m, PALE, p - [0, 1.1, 0], p, .12)

    lattice(m, 134, COLUMN, 3.5, 3.1, 11, .34, .18)
    bar(m, DARK, spot(0, 0, 134), spot(0, 0, AERIAL), .9)
    drum(m, DARK, COLUMN - .3, COLUMN + .3, 2.5, 2.5, 8)
    lattice(m, COLUMN, AERIAL, 2.3, 2.1, 13, .32, .18, DARK)
    # The two aerials, in white casings with dark joints.
    for h0, h1, r, n in ((AERIAL, COLLAR - .6, 1.5, 8), (COLLAR + .8, TIP, 1.0, 12)):
        for j in range(n):
            a, b = (h0 + (h1 - h0) * q / n for q in (j, j + 1))
            drum(m, WHITE, a + .12, b - .12, r, r, 10)
        drum(m, DARK, h0, h1, r * .85, r * .85, 6)
    drum(m, DARK, COLLAR - .6, COLLAR + .2, 2.2, 2.2, 10)
    drum(m, DARK, COLLAR + .2, COLLAR + 1, 1.4, 1.4, 8)

    # Dishes on the galleries and the upper tower, facing outwards.
    for h, k, side, r in ((25.6, 3, .72, 1.5), (47.5, 0, .3, 1.3), (47.5, 2, .6, 1.1), (66.8, 1, .4, 1.2), (109, 0, .5, 1.1),
                          (109, 2, .4, 1.1), (118.5, 1, .5, 1.2), (118.5, 3, .5, 1), (126, 0, .5, .9), (126, 2, .6, .9)):
        w = width(h) + 2.6
        a, b = corner(k, h + 1, w), corner(k + 1, h + 1, w)
        middle = a + (b - a) * side
        out = np.cross(b - a, [0, 1, 0]); out /= np.linalg.norm(out)
        out = out if np.dot(out, middle) > 0 else -out
        across, t = np.cross([0, 1, 0], out), np.arange(13) * np.pi / 6
        ring = middle + r * (np.cos(t)[:, None] * across + np.sin(t)[:, None] * np.array([0, 1, 0]))
        for p, q in zip(ring, ring[1:]):
            face = [[middle + out * .8, p + out * .8, q + out * .8], [p, q, q + out * .8], [p, q + out * .8, p + out * .8], [middle, q, p]]
            m.add(WHITE, [f if np.dot(np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])), v) > 0 else f[::-1]
                          for f, v in zip(face, (out, p - middle, p - middle, -out))])
    return m


def simple():
    """The same mast with fewer and thicker bars, so that it still shows as a lattice from a long way off."""
    m = Model(MATERIALS)
    stops = [-2, 24, 46.5, 65.5, 79.5, 98.5, 115, 131]
    for low, high in zip(stops, stops[1:]):
        for k in range(4):
            bar(m, STEEL, corner(k, low), corner(k, high), 1.1 if low < 70 else .9, 3)
            a, b = corner(k, high), corner(k + 1, high)
            bar(m, STEEL, a, b, 1.3 if high in (46.5, 65.5) else .7, 3)
            if high < 80:
                for near, far in ((k, k + 1), (k + 1, k)):
                    knee = corner(near, high) + (corner(far, high) - corner(near, high)) * .32
                    bar(m, STEEL, corner(near, low), knee, .7, 3)
            else:
                bar(m, STEEL, corner(k, low), corner(k + 1, high), .55, 3)
                bar(m, STEEL, corner(k + 1, low), corner(k, high), .55, 3)
    drum(m, DARK, 131, 133, 3.6, 5.4, 8)
    drum(m, DARK, 133, 136.4, 5.4, 2.4, 8)
    lattice(m, 135, COLUMN, 3.4, 3.1, 4, .7, .5, sides=3)
    lattice(m, COLUMN, AERIAL, 2.3, 2.1, 4, .7, .5, DARK, 3)
    drum(m, WHITE, AERIAL, COLLAR - .6, 1.5, 1.5, 8)
    drum(m, DARK, COLLAR - .6, COLLAR + .6, 2.2, 2.2, 8)
    drum(m, WHITE, COLLAR + .6, TIP, 1.0, 1.0, 6)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
