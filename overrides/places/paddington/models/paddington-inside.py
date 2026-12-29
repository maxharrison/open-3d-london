"""The inside of Paddington station: the ticket gates, the shops and boards of the concourse, the Lawn behind the hotel with
its two galleries, and what stands on the platforms. paddington.py has the roofs, the platforms and the tracks. station.py
explains the axes.

OSM gives the place of most shops, gates, stairs and escalators. The photos give their looks and the heights of the
galleries, measured against the roof in the survey. What is guessed: the goods, the lengths of the kiosks and the
places of lamps, benches and tables."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from station import (DEPTH, DOWN, FLOOR, IN, LEFT, OUT, RIGHT, UP, at, ball, bar, board, box, decal, flat, lawn, limb, melt, number, panel, post, quad, rail,
                     shop, sign, slab, stand, statue, street, way)

STEEL, DARK, CLEAR, AMBER, BLUE, WHITE, WOOD, RED = "steel", "dark", "clear", "amber", "blue", "white", "wood", "red"
MATERIALS = {STEEL: (0x8E9091, .1, .6), DARK: (0x25282B, 0, .75), CLEAR: (0xA9BABC, 0, .1), AMBER: (0xCF9430, 0, .6), BLUE: (0x1E2C63, 0, .7),
             WHITE: (0xD6D5CE, 0, .7), WOOD: (0x9A6D42, 0, .8), RED: (0xA12D22, 0, .7)}

GATES = 67                                  # the long line of ticket gates
WEST_TOP, WEST_EDGE = 6.5, 11.5             # the upper floor on the west side of the Lawn, and its edge
EAST_TOP, EAST_EDGE = 4.2, 53.4             # the same on the east side, which lies lower
SCREEN = 25.3                               # the glass wall between the Lawn and the shed
STAIR = 90.3, 62., 70.5                     # the stair to the taxi road: its edge, and the l of its foot and its top
# Of each platform: its edges, the first l behind the buffers, and the numbers on its left and right side.
PLATFORMS = [(1.7, 10.5, 88, "", "1"), (17.5, 26.5, 88, "2", "3"), (33.5, 41, 88, "4", "5"), (48, 57.5, 88, "6", "7"), (64.5, 78, 100, "8", "9"), (85, 93, 104, "10", "")]
TRACKS = [(10.5, 17.5, 88), (26.5, 33.5, 88), (41, 48, 88), (57.5, 64.5, 100), (78, 85, 104)]
RAMP = 234.9                                # where the platforms begin to slope down


# The concourse.
def gate(m, c, l, z, turn=False):
    """One cabinet of a line of gates, with its paddles folded back. turn is for a line along the station."""
    spot = (lambda a, b: (c + b, l + a)) if turn else (lambda a, b: (c + a, l + b))

    def part(name, a0, a1, b0, b1, z0, z1, skip=(0,)):
        p, q = spot(a0, b0), spot(a1, b1)
        box(m, name, min(p[0], q[0]), max(p[0], q[0]), min(p[1], q[1]), max(p[1], q[1]), z0, z1, skip)
    part(STEEL, -.1, .1, -.85, .85, z, z + .95)
    for b in (-.72, .72):
        part(DARK, -.08, .08, b - .13, b + .13, z + .95, z + 1.12)
        part(AMBER, -.05, .05, b - .05, b + .05, z + 1.12, z + 1.14, (0, 2, 3, 4, 5))
    part(DARK, -.16, .16, -.33, .33, z + .4, z + 1.25, (0,))


def cabinets(c0, c1, pitch=1.16):
    """The places of the cabinets of a line. People walk between them."""
    n = int((c1 - c0) / pitch)
    return np.linspace(c0, c1, n + 1)


LINES = [(11.4, 44.9, GATES + 1), (82.4, 92.4, 79.5)]
FENCES = [((10.8, GATES + 1), (10.8, 87.6)), ((57.2, 82), (57.2, 99.6)), ((78.2, 79.6), (78.2, 103.6))]


def gates(m):
    for c0, c1, l in LINES:
        for c in cabinets(c0, c1):
            gate(m, c, l, FLOOR)
        flat(m, DARK, c0, c1, l - .85, l + .85, FLOOR + .015)
    for q in (-1, 0, 1):                    # the small line at the end of the footbridge
        gate(m, 90.6, 238.5 + 1.12 * q, 4.95, True)
    for p, q in FENCES:
        rail(m, [p, q], FLOOR, posts=2)
    # The boards over the heads of the platforms, with the numbers beside them.
    for c0, c1, l, left, right in PLATFORMS:
        l = {88: 81, 100: 92, 104: 96}[l]
        middle = (c0 + c1) / 2 + (.9 if c0 < 10 else 0)
        box(m, STEEL, middle - .16, middle + .16, l - .16, l + .16, FLOOR, 5.3, (0,))
        box(m, STEEL, c0 + .6, c1 - .4, l - .12, l + .12, 5.05, 5.35)
        for text, c in ((left, c0 + 1.3), (right, c1 - 1.1)):
            if text:
                sign(m, (c - .4, l - .2), (c + .4, l - .2), 3.85, 4.95, text)
                away = 1 if c < middle else -1
                for k in (.95, 1.85):
                    board(m, (c + away * k - .4, l - .2), (c + away * k + .4, l - .2), 3.95, 4.95, int(c + 10 * k), rows=6)
        slab(m, DARK, (middle - .75, l), (middle + .75, l), .3, 5.35, 5.85)
        for hand in (-1, 1):                # a clock that shows a plain row of light
            for k in (-.42, -.2, .1, .32):
                quad(m, AMBER, *(at(middle + k + a, l + .16 * hand, z) for a, z in ((-.07, 5.46), (.07, 5.46), (.07, 5.74), (-.07, 5.74))), way(0, hand))


def main_board(m):
    """The long departure board, and the round desk under it."""
    board(m, (49, 46), (49, 57.2), 4.05, 6.1, 5, rows=1)
    for k in range(10):                     # ten panels, each with a column of rows
        l = 46.1 + 1.11 * k
        for hand in (-1, 1):
            rng = np.random.default_rng(100 + k)
            for j in range(9):
                z, w = 5.9 - .2 * j, rng.uniform(.3, .9)
                quad(m, AMBER, *(at(49 + .11 * hand, a, b) for a, b in ((l + .06, z), (l + .06 + w, z), (l + .06 + w, z + .07), (l + .06, z + .07))), way(hand))
    for l in (47.2, 51.6, 56):
        box(m, STEEL, 48.85, 49.15, l - .15, l + .15, FLOOR, 4.05, (0, 1))
    for l in (48.4, 53.6):                  # screens and posters under it
        board(m, (49, l), (49, l + 1.6), 2.9, 3.85, int(l), rows=4)
        slab(m, WHITE, (49, l - .4), (49, l + 2), .2, FLOOR + .6, 2.75)
    ring = [(49 + 2.1 * np.cos(t), 59.6 + 1.9 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 13)]
    for p, q in zip(ring[1:], ring):
        panel(m, DARK, p, q, FLOOR, FLOOR + .85, way(p[0] + q[0] - 98, p[1] + q[1] - 119.2))
        panel(m, WHITE, p, q, FLOOR + .85, FLOOR + 1.05, way(p[0] + q[0] - 98, p[1] + q[1] - 119.2))
        m.add(WHITE, [f if np.cross(f[1] - f[0], f[2] - f[0])[1] > 0 else f[::-1] for f in [np.array([at(49, 59.6, FLOOR + 1.05), at(*p, FLOOR + 1.05), at(*q, FLOOR + 1.05)])]])


def kiosk(m, c0, c1, l0, l1, top, seed, colours, doors=None):
    """A free block of shops, open on all four sides."""
    corners = [(c0, l0), (c0, l1), (c1, l1), (c1, l0)]
    for k, (p, q) in enumerate(zip(corners, corners[1:] + corners[:1])):
        shop(m, q, p, FLOOR, top, seed + k, colours[k % len(colours)], .6, 2.4, doors)
    flat(m, STEEL, c0, c1, l0, l1, top)


def concourse(m):
    # The pavilion of food stalls between platforms 5 and 6, under a roof with round ends.
    kiosk(m, 49.6, 55.6, 73.6, 80.6, 4.2, 11, (RED, DARK, WOOD, DARK))
    ends = [[(52.6 + 5.6 * np.cos(t), l + 3.2 * np.sin(t)) for t in np.linspace(a, a + np.pi, 9)] for l, a in ((79.6, 0), (74.6, np.pi))]
    ring = s.Polygon(ends[0] + ends[1])
    line = np.array(s.geometry.polygon.orient(ring).exterior.coords)
    for p, q in zip(line, line[1:]):
        look = way(q[1] - p[1], p[0] - q[0])
        panel(m, STEEL, p, q, 4.25, 4.6, look)
    for tri in s.get_parts(s.constrained_delaunay_triangles(ring)):
        c = np.array(tri.exterior.coords)[:3]
        for z, up in ((4.6, 1), (4.25, -1)):
            f = np.array([at(*p, z) for p in c])
            m.add(STEEL, [f if np.cross(f[1] - f[0], f[2] - f[0])[1] * up > 0 else f[::-1]])
    for c, l in ((47.6, 75), (47.6, 79.2), (57, 75), (57, 79.2)):
        post(m, STEEL, c, l, [(.12, FLOOR), (.12, 4.25)])
    # The ticket office beside the gates, with a round corner and machines on its front.
    box(m, STEEL, 45.6, 51.4, 66.2, 71, FLOOR, 4.4, (0,))
    box(m, DARK, 45.5, 51.5, 66.1, 71.1, 3.7, 4.2)
    for k in range(4):
        c = 46.5 + 1.35 * k
        box(m, DARK, c - .42, c + .42, 65.95, 66.2, FLOOR, 3.2, (0, 4))
        box(m, BLUE, c - .3, c + .3, 65.9, 65.95, 2.3, 2.85, (0, 4))
        box(m, WHITE, c - .42, c + .42, 65.88, 65.95, 3.2, 3.5, (0, 4))
    # The blocks towards platform 9, and the pub at the raised road.
    kiosk(m, 63.6, 68.2, 62.6, 75.4, 4.3, 21, (DARK, RED, WOOD, RED), 5)
    kiosk(m, 70, 74.2, 62.6, 75.4, 4.3, 31, (WOOD, DARK, BLUE, DARK), 6)
    kiosk(m, 78.2, 81.8, 68.4, 79.4, 4.3, 41, (DARK, DARK, DARK, WOOD), 3)
    # Shops against the wall of the raised road, on the way to London Street.
    shop(m, (92.4, 48), (92.4, 60.6), FLOOR + .12, 4.3, 51, DARK, .32)
    # Two steel pillars with screens, and blue signs. The pillars reach into the ground, as every model has to.
    for c, l in ((43.5, 44), (60.5, 50)):
        box(m, STEEL, c - .55, c + .55, l - .3, l + .3, DEPTH, 5.2, (0,))
        box(m, STEEL, c - .9, c + .9, l - .6, l + .6, FLOOR, FLOOR + .15, (0,))
        for hand in (-1, 1):
            box(m, BLUE, c - .42, c + .42, *sorted((l + .3 * hand, l + .33 * hand)), 2.3, 3.7)
    for c, l in ((20, 45), (60, 42), (70, 50)):
        post(m, STEEL, c, l, [(.07, FLOOR), (.07, 4.2)], 4)
        sign(m, (c - 1.2, l), (c + 1.2, l), 3.2, 4.2)
    for k, (c, l) in enumerate([(56.5 + 3.4 * j, l) for j in range(2) for l in (46, 49.5, 53, 56.5)] + [(43, l) for l in (48.5, 52, 55.5)] + [(34, l) for l in (47, 50.5, 54)]):
        bench(m, c, l, k % 2 == 0)
    for c, l in ((22.3, 42.5), (54.5, 42.5), (54.5, 61), (75.2, 57)):
        post(m, DARK, c, l, [(.3, FLOOR), (.32, FLOOR + .9), (0, FLOOR + 1.1)], 8)


def bench(m, c, l, wood=True, long=2.8):
    """Two rows of seats, back to back, along the station."""
    z = FLOOR if l > SCREEN else lawn(l)
    name = WOOD if wood else STEEL
    for hand in (-1, 1):
        box(m, name, *sorted((c + .08 * hand, c + .55 * hand)), l - long / 2, l + long / 2, z + .4, z + .46)
    box(m, name, c - .05, c + .05, l - long / 2, l + long / 2, z + .4, z + .88, (0,))
    for k in (-1, 1):
        box(m, DARK, c - .4, c + .4, l + k * long * .36 - .05, l + k * long * .36 + .05, z, z + .4, (0, 1))


# The way down to the Bakerloo, Circle and District lines. It stays closed. Its foot lies towards the hotel.
TUBE = 24.9, 31.6, 30.4, 39.4


def underground(m):
    c0, c1, l0, l1 = TUBE
    rail(m, [(c0, l1), (c0, l0), (c1, l0), (c1, l1)], FLOOR)
    flat(m, DARK, c0, c1, l0, l1, FLOOR + .02)
    for k in range(1, 20):                  # the edges of the steps
        flat(m, STEEL, c0 + .3, c1 - .3, l1 - .45 * k - .06, l1 - .45 * k, FLOOR + .035)
    for c in (27, 29.4):
        box(m, STEEL, c - .04, c + .04, l0 + .2, l1, FLOOR + .9, FLOOR + .97)
    closed(m, (c1, l1), (c0, l1), FLOOR, 2.4)
    post(m, STEEL, 24.3, 40.3, [(.06, FLOOR), (.06, 4)], 4)
    sign(m, (23.5, 40.3), (25.1, 40.3), 3.1, 4)


def closed(m, p, q, z, high):
    """A closed gate of dark bars in a steel frame, with a plain blue band above."""
    d = (np.array(q, float) - p) / np.linalg.norm(np.array(q, float) - p)
    long = np.linalg.norm(np.array(q, float) - p)
    panel(m, DARK, p, q, z, z + high)
    for k in range(int(long / .55) + 1):
        x = np.array(p) + d * min(long, k * .55)
        slab(m, STEEL, x - d * .05, x + d * .05, .16, z, z + high, (0, 1))
    slab(m, BLUE, np.array(p) - d * .12, np.array(q) + d * .12, .3, z + high, z + high + .5)


# The Lawn.
def lift(m, c0, c1, l0, l1, z, top):
    for p, q in (((c0, l0), (c1, l0)), ((c1, l0), (c1, l1)), ((c1, l1), (c0, l1)), ((c0, l1), (c0, l0))):
        panel(m, CLEAR, p, q, z, top)
        box(m, WHITE, p[0] - .08, p[0] + .08, p[1] - .08, p[1] + .08, z, top, (0,))
        for h in np.arange(z + 2.3, top + .1, 1.55):
            bar(m, WHITE, at(*p, h), at(*q, h), .09, 3)
    flat(m, STEEL, c0, c1, l0, l1, top)
    box(m, STEEL, c0 + .25, c1 - .25, l0 + .25, l1 - .25, z + .1, z + 2.4)


def flight(m, a, b, side, wide, z0, z1, n, name=WHITE):
    """A stair from a up to b in the plan. side is the way across it."""
    a, b, w = np.array(a, float), np.array(b, float), np.array(side, float) * wide
    d = (b - a) / n
    for k in range(n):
        p, z = a + d * k, z0 + (z1 - z0) * k / n
        h = z + (z1 - z0) / n
        quad(m, DARK, at(*p, z), at(*(p + w), z), at(*(p + w), h), at(*p, h), way(*-d))
        quad(m, name, at(*p, h), at(*(p + w), h), at(*(p + d + w), h), at(*(p + d), h), UP)
    under = [at(*a, z0 - .05), at(*(a + w), z0 - .05), at(*(b + w), z1 - .4), at(*b, z1 - .4)]
    quad(m, WHITE, *under, DOWN)
    for off, hand in ((0 * w, -1), (w, 1)):
        p, q = a + off, b + off
        for look in (1, -1):
            quad(m, WHITE, at(*p, z0 - .25), at(*q, z1 - .4), at(*q, z1 + .08), at(*p, z0 + .15), look * way(*(w * hand)))


def slope(m, a, b, side, wide, z0, z1):
    """The handrails of a stair."""
    a, b, w = np.array(a, float), np.array(b, float), np.array(side, float) * wide
    for off in (0 * w, w):
        p, q = a + off, b + off
        t = lambda c, l: z0 + (z1 - z0) * np.dot(np.array([c, l]) - p, q - p) / np.dot(q - p, q - p)
        rail(m, [tuple(p), tuple(q)], t, posts=1.7)


def escalator(m, a, b, side, wide, z0, z1):
    """A moving stair, which stands still here. Its steps are drawn as a slope with ribs."""
    a, b, w = np.array(a, float), np.array(b, float), np.array(side, float) * wide
    quad(m, DARK, at(*a, z0), at(*(a + w), z0), at(*(b + w), z1), at(*b, z1), UP)
    quad(m, STEEL, at(*a, z0 - .05), at(*(a + w), z0 - .05), at(*(b + w), z1 - .5), at(*b, z1 - .5), DOWN)
    n = 22
    for k in range(1, n):
        t = k / n
        p, z = a + (b - a) * t, z0 + (z1 - z0) * t + .02
        quad(m, STEEL, at(*(p + w * .14), z), at(*(p + w * .86), z), at(*(p + w * .86 + (b - a) * .012), z + (z1 - z0) * .012), at(*(p + w * .14 + (b - a) * .012), z + (z1 - z0) * .012), UP)
    for off, hand in ((0 * w, -1), (w, 1)):
        p, q = a + off, b + off
        for look in (1, -1):
            quad(m, STEEL, at(*p, z0 - .05), at(*q, z1 - .5), at(*q, z1 + .3), at(*p, z0 + .3), look * way(*(w * hand)))
            quad(m, CLEAR, at(*p, z0 + .3), at(*q, z1 + .3), at(*q, z1 + .95), at(*p, z0 + .95), look * way(*(w * hand)))
        bar(m, DARK, at(*p, z0 + 1), at(*q, z1 + 1), .13)


WEST_STAIR = [((16.2, 4.6), (11.5, 4.6), 3.7, 6.5), ((11.7, 7.1), (16.2, 7.1), .9, 3.7)]        # upper and lower flight, 1.8 wide
ROUND = 17.4, 6.75, 2.5                     # the round landing between them
EAST_STAIR = (51.5, 12.4), (51.5, 5), 1.9
MOVING = (20.4, 14.9), (11.5, 14.9)         # the escalators, two beside each other


def landing():
    c, l, r = ROUND
    return [(c + r * np.cos(t), l + r * np.sin(t)) for t in np.linspace(-np.pi * .66, np.pi * .66, 13)]


def ring_floor(m, name, line, z, up):
    for tri in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(line))):
        f = np.array([at(*p, z) for p in np.array(tri.exterior.coords)[:3]])
        m.add(name, [f if np.cross(f[1] - f[0], f[2] - f[0])[1] * up > 0 else f[::-1]])


def the_lawn(m):
    top, edge = WEST_TOP, WEST_EDGE
    # The hotel side: shops behind tall glass, slats of wood above, and a white truss across them.
    shop(m, (55.4, .95), (15.6, .95), .8, 4.1, 61, DARK, .8, 2.5, 4, 6.75)
    shop(m, (12.2, .95), (1.9, .95), .8, 4.1, 62, BLUE, .8, 2.5, 3, 6.1)
    slats(m, (59.6, .35), (1.75, .35), 6.7, 10.7)
    truss(m, (59.6, .75), (12.6, .75), 7.7, 10.3, 12)
    # The east side: a gallery with a row of shops below and another above.
    shop(m, (55.6, 24.4), (55.6, 1), .95, EAST_TOP - .36, 63, WHITE, .8, 2.6, 4)
    box(m, WHITE, EAST_EDGE, 59.8, .4, 24.6, EAST_TOP - .4, EAST_TOP)
    shop(m, (57.2, 24.4), (57.2, .5), EAST_TOP, EAST_TOP + 2.7, 64, WOOD, .8, 2.6, 2)
    slats(m, (57.2, 24.6), (57.2, .4), EAST_TOP + 2.7, 10.7)
    truss(m, (56.8, 24.6), (56.8, .8), 7.7, 10.3, 6)
    rail(m, [(EAST_EDGE, 24.6), (EAST_EDGE, 5)], EAST_TOP)
    rail(m, [(EAST_EDGE, 3.1), (EAST_EDGE, .5)], EAST_TOP)
    rail(m, [(EAST_EDGE, 24.6), (57.2, 24.6)], EAST_TOP)
    for l in (.9, 8.6, 16.4, 24.4):
        post(m, WHITE, 54, l, [(.14, .8), (.14, EAST_TOP - .4)])
    for l in (.9, 24.4):
        post(m, WHITE, 54, l, [(.16, EAST_TOP), (.16, 10.6)])
    a, b, wide = EAST_STAIR
    flight(m, a, b, (1, 0), wide, .97, EAST_TOP, 20)
    slope(m, a, b, (1, 0), wide, .97, EAST_TOP)
    box(m, WHITE, 51.5, EAST_EDGE, 3.1, 5, EAST_TOP - .4, EAST_TOP)
    rail(m, [(51.5, 5), (51.5, 3.1), (EAST_EDGE, 3.1)], EAST_TOP)
    # The west side: a higher floor with a pub, over the shops at the wall.
    box(m, WHITE, 1.75, edge, .4, 24.6, top - .4, top)
    box(m, WOOD, edge - .05, edge + .05, .4, 24.6, top - .62, top - .05)
    shop(m, (2.6, 9.4), (2.6, 24.4), .95, 4.2, 65, DARK, .8, 2.6, 3)
    shop(m, (3.4, .5), (3.4, 24.4), top, top + 2.9, 66, WOOD, .8, 2.7, 2)
    slats(m, (1.8, .4), (1.8, 24.6), top + 2.9, 10.7)
    for l in (9.6, 13.6, 19.2, 24.4):
        post(m, WHITE, 11.1, l, [(.16, .8), (.16, top - .4)])
    rail(m, [(edge, 6.4), (edge, 14.8)], top)
    rail(m, [(edge, 17.7), (edge, 24.6), (3.4, 24.6)], top)
    for (p, q, z0, z1) in WEST_STAIR:
        foot, head = (p, q) if z0 < z1 else (q, p)
        flight(m, foot, head, (0, 1), 1.8, z0, z1, 17)
        slope(m, foot, head, (0, 1), 1.8, z0, z1)
    line = landing()
    ring_floor(m, WHITE, line, 3.7, 1), ring_floor(m, WHITE, line, 3.35, -1)
    for p, q in zip(landing(), landing()[1:]):
        panel(m, WHITE, p, q, 3.35, 3.72)
    rail(m, landing(), 3.7, posts=2)
    rail(m, [(16.2, 6.4), (16.2, 7.1)], 3.7)
    post(m, WHITE, 17.4, 6.75, [(.2, .8), (.2, 3), (.7, 3.35)], 8)
    lift(m, 12.6, 14.9, 1.2, 3.4, .8, 10)
    box(m, WHITE, edge, 12.6, 1.2, 3.4, top - .4, top)
    rail(m, [(edge, 1.2), (12.6, 1.2)], top), rail(m, [(12.6, 3.4), (edge, 3.4), (edge, 4.6)], top)
    for k in range(2):
        foot, head = (np.array(p) + (0, 1.42 * k) for p in MOVING)
        escalator(m, foot, head, (0, 1), 1.3, lawn(15.6) + .02, top)
    # The glass wall towards the trains. Its doorways have no doors.
    for a, b in OPENINGS:
        slab(m, WHITE, (a, SCREEN), (b, SCREEN), .3, 3.4, 3.65)
    walls = [1.75, *[x for o in OPENINGS for x in o], 59.8]
    for a, b in zip(walls[::2], walls[1::2]):
        panel(m, CLEAR, (a, SCREEN), (b, SCREEN), 1.2, 3.65)
        bar(m, STEEL, at(a, SCREEN + .2, 2.2), at(b, SCREEN + .2, 2.2), .07)
    panel(m, CLEAR, (1.75, SCREEN), (59.8, SCREEN), 3.65, 8.1)
    for c in sorted({*np.arange(4.2, 59, 4.27), *walls}):
        box(m, DARK, c - .07, c + .07, SCREEN - .12, SCREEN + .12, 1.1, 8.1, (0, 1))
    box(m, STEEL, 1.75, 59.8, SCREEN - .3, SCREEN + .3, 5.6, 6.3)
    truss(m, (1.75, SCREEN - .45), (59.8, SCREEN - .45), 7, 10.4, 13)
    cafe(m)


OPENINGS = [(4.5, 9.5), (14.5, 22.5), (33, 44), (47.5, 53)]


def slats(m, p, q, z0, z1):
    """A wall of upright strips of wood."""
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.linalg.norm(q - p)
    look = way(d[1], -d[0])
    panel(m, WOOD, p, q, z0, z1, look)
    out = np.array([d[1], -d[0]]) * .02
    for x in np.arange(.45, np.linalg.norm(q - p), .6):
        panel(m, DARK, p + d * (x - .05) + out, p + d * (x + .05) + out, z0, z1 - .3, look)


def truss(m, p, q, z0, z1, n):
    """White tubes in the shape of a V in each bay."""
    p, q = np.array(p, float), np.array(q, float)
    for z in (z0, z1):
        bar(m, WHITE, at(*p, z), at(*q, z), .26, 5)
    for k in range(n):
        a, b = p + (q - p) * k / n, p + (q - p) * (k + 1) / n
        middle = (a + b) / 2
        bar(m, WHITE, at(*a, z1), at(*middle, z0), .16, 4)
        bar(m, WHITE, at(*middle, z0), at(*b, z1), .16, 4)
        bar(m, WHITE, at(*middle, z0), at(*middle, z1), .14, 4)


def cafe(m):
    """The coffee bar in the middle of the Lawn, and the tables beside it."""
    z = .95
    for c0, c1, l0, l1 in ((40.4, 41.1, 8.6, 17.6), (44, 44.7, 8.6, 17.6), (41.1, 44, 8.6, 9.2), (41.1, 44, 17, 17.6)):
        box(m, WHITE, c0, c1, l0, l1, z - .1, z + .95, (0, 1))
        box(m, DARK, c0 - .08, c1 + .08, l0 - .08, l1 + .08, z + .95, z + 1.05)
    box(m, DARK, 42, 43, 10.2, 16, z, z + 2, (0,))
    for k, l in enumerate(np.arange(10.4, 15.8, .8)):
        for hand in (-1, 1):
            box(m, (AMBER, RED, WHITE, STEEL)[k % 4], *sorted((42.5 + .5 * hand, 42.5 + .62 * hand)), l, l + .5, z + 1.2, z + 1.7)
    for c in (41.6, 43.4):
        for l in (9.6, 16.6):
            box(m, DARK, c - .05, c + .05, l - .05, l + .05, z, z + 3, (0,))
    box(m, DARK, 41.4, 43.6, 9.4, 16.8, z + 2.6, z + 3.05)
    for k, l in enumerate(np.arange(9.6, 17.4, .75)):
        box(m, (STEEL, RED, WHITE, AMBER)[k % 4], 40.5, 40.95, l, l + .4, z + 1.05, z + 1.3, (0,))
    rng = np.random.default_rng(3)
    for k in range(18):
        c, l = 25.5 + 2.6 * (k % 5) + rng.uniform(-.2, .2), 5.5 + 3.3 * (k // 5) + rng.uniform(-.2, .2)
        table(m, c, l, lawn(l))
    for l in (3, 6, 9, 12, 19.5, 22.5):
        table(m, 8, l, WEST_TOP), table(m, 5.6, l, WEST_TOP)
    for l in np.arange(7, 24, 2.7):
        table(m, 55, l, EAST_TOP)
    for c in (24, 29, 47):
        for l in (21.5, 23.4):
            bench(m, c, l, c > 40, 1.6)


def table(m, c, l, z):
    box(m, WOOD, c - .35, c + .35, l - .35, l + .35, z + .7, z + .75)
    box(m, DARK, c - .05, c + .05, l - .05, l + .05, z, z + .7, (0, 1))
    for hand in (-1, 1):
        box(m, DARK, c - .2, c + .2, *sorted((l + .5 * hand, l + .9 * hand)), z + .42, z + .47)
        box(m, WOOD, c - .2, c + .2, *sorted((l + .86 * hand, l + .9 * hand)), z + .47, z + .85, (0,))
        for a in (-.17, .17):
            box(m, DARK, c + a - .025, c + a + .025, l + .68 * hand - .2, l + .68 * hand + .2, z, z + .42, (0, 1, 2, 4))


# The platforms.
def platforms(m):
    for c0, c1, l0 in TRACKS:
        for c, d in ((c0, -1), (c1, 1)):    # the ribbed strip and the yellow line along each edge
            a, b = sorted((c + d * .5, c + d * .95))
            flat(m, DARK, a, b, l0, RAMP, FLOOR + .02)
            a, b = sorted((c + d * 1.05, c + d * 1.2))
            flat(m, AMBER, a, b, l0, RAMP, FLOOR + .02)
        for middle in (c0 + 1.75, c1 - 1.75):               # red buffer stops
            box(m, RED, middle - 1.25, middle + 1.25, l0 + .5, l0 + 1, .75, 1.45)
            for x in (-.85, .85):
                box(m, RED, middle + x - .16, middle + x + .16, l0 + .05, l0 + 1.9, .22, 1.1, (0,))
                box(m, STEEL, middle + x - .13, middle + x + .13, l0 + 1, l0 + 2.4, .95, 1.2)
                box(m, WHITE, middle + x - .25, middle + x + .25, l0 + 2.4, l0 + 2.5, .8, 1.35)
    for c0, c1, l0, left, right in PLATFORMS:
        c = {1.7: 8.2, 17.5: 20.2, 64.5: 68}.get(c0, (c0 + c1) / 2)
        for l in (l0 + 26, l0 + 78):        # steel pillars with the number, a screen on an arm and blue panels
            box(m, STEEL, c - .2, c + .2, l - .5, l + .5, FLOOR, 5.3, (0,))
            box(m, STEEL, c - .5, c + .5, l - .8, l + .8, FLOOR, FLOOR + .14, (0,))
            for hand, text in ((-1, left), (1, right)):
                for z in (1.9, 2.5, 3.1):
                    box(m, BLUE, *sorted((c + .2 * hand, c + .22 * hand)), l - .42, l + .42, z, z + .5)
                if text:
                    decal(m, DARK, number(text, .5), (c + .215 * hand, l, 4.9), (0, -hand), way(hand))
                board(m, (c + hand * 1.3, l), (c + hand * .3, l), 3.95, 4.5, int(c * l), rows=2)
        for l in np.arange(l0 + 14, 220, 26):
            bench(m, c, l, False)
    # The sign over the stair to the bridge on each platform.
    for c in (6.2, 20, 37.2, 51.4, 70.8, 89.2):
        sign(m, (c - 1.6, 229.6), (c + 1.6, 229.6), 4.4, 5.6)
    for l in np.arange(102, 222, 2.8):      # posts with blue heads
        post(m, STEEL, 66.4, l, [(.09, FLOOR), (.09, FLOOR + .95)], 5)
        post(m, BLUE, 66.4, l, [(.13, FLOOR + .95), (.13, FLOOR + 1.03), (0, FLOOR + 1.12)], 5)
    bicycles(m)
    lamps(m)
    statues(m)
    clock(m)


def bicycles(m):
    """Racks of bicycles on platform 9."""
    for l in (113, 131, 149):
        for a, b in ((l - .2, l), (l + 13, l + 13.2)):
            box(m, STEEL, 71.4, 74, a, b, FLOOR, FLOOR + 1.1, (0,))
        rng = np.random.default_rng(l)
        for x in np.arange(l + .8, l + 12.8, .95):
            c = 72.7 + rng.uniform(-.15, .15)
            z = FLOOR + .34
            t = np.linspace(0, 2 * np.pi, 9)
            for w in (-.52, .52):
                for r, look in ((x + .03, IN), (x - .03, OUT)):
                    p, q = ([at(c + w + k * np.cos(a), r, z + k * np.sin(a)) for a in t] for k in (.34, .25))
                    for u, v, g, h in zip(p, p[1:], q[1:], q):
                        quad(m, DARK, u, v, g, h, look)
            name = (RED, BLUE, STEEL, DARK, WHITE)[rng.integers(5)]
            for p, q in (((-.52, 0), (-.2, .48)), ((-.2, .48), (.38, .52)), ((.38, .52), (.52, 0)), ((-.2, .48), (-.02, -.02)), ((-.02, -.02), (.38, .52))):
                panel(m, name, (c + p[0], x), (c + q[0], x), (z + p[1], z + q[1]), (z + p[1] + .05, z + q[1] + .05))


def lamps(m):
    """The silver lamps that hang from the arches."""
    for c, z, over in ((7.6, 8.3, 11.8), (16.4, 8.3, 11.8), (31, 9.3, 14.6), (45.6, 9.3, 14.6), (60.2, 8.3, 11.8), (69.4, 8.3, 11.8), (84.5, 9.6, 14.8), (98.5, 10, 14.8)):
        for l in np.arange(33.5, 236, 9.27):
            if c > 80 and l < 60 or min(abs(l - x) for x in (100.5, 170.5)) < 7:
                continue
            post(m, STEEL, c, l, [(.09, z + .95), (.14, z + .6), (.36, z)][::-1], 6)
            hexagon = [at(c + .33 * np.cos(t), l + .33 * np.sin(t), z + .03) for t in np.arange(6) * np.pi / 3]
            for k in range(1, 5):
                f = np.array([hexagon[0], hexagon[k], hexagon[k + 1]])
                m.add(WHITE, [f if np.cross(f[1] - f[0], f[2] - f[0])[1] < 0 else f[::-1]])
            bar(m, DARK, at(c, l, z + .9), at(c, l, over), .1, 3)


def clock(m):
    """The clock with three faces above platform 1, on two scrolls."""
    l, c0, c1, z0, z1 = 130.9, 2.0, 4.5, 4.75, 7.45
    box(m, WHITE, c0, c1, l - 1.25, l + 1.25, z0, z1)
    box(m, DARK, 1.72, c1 + .15, l - 1.4, l + 1.4, z0 - .3, z0)
    box(m, WHITE, 1.72, c1 + .22, l - 1.47, l + 1.47, z1, z1 + .25)
    for d in (-.75, .75):
        for a, b, h in ((1.72, 3.6, .3), (1.72, 2.9, .75), (1.72, 2.3, 1.25)):
            box(m, WHITE, a, b, l + d - .14, l + d + .14, z0 - .3 - h, z0 - .3 - h + .5)
    face = s.Point(0, 0).buffer(1.02, quad_segs=6)
    for spot, right, out in (((c1 + .02, l), (0, -1), (1, 0)), ((3.25, l - 1.27), (1, 0), (0, -1)), ((3.25, l + 1.27), (-1, 0), (0, 1))):
        place = lambda d: (spot[0] + out[0] * d, spot[1] + out[1] * d, 6.1)
        look = way(*out)
        decal(m, DARK, s.Point(0, 0).buffer(1.16, quad_segs=6).difference(face), place(.02), right, look)
        decal(m, WHITE, face, place(.01), right, look)
        marks = [s.LineString([(np.sin(a) * .7, np.cos(a) * .7), (np.sin(a) * .93, np.cos(a) * .93)]).buffer(.055, cap_style="flat") for a in np.arange(12) * np.pi / 6]
        hands = [s.LineString([(0, 0), (np.sin(a) * k, np.cos(a) * k)]).buffer(w, cap_style="flat") for a, k, w in ((np.radians(305), .5, .06), (np.radians(60), .82, .045))]
        decal(m, DARK, s.union_all(marks + hands), place(.03), right, look)


def statues(m):
    """The engineer in his chair on platform 8, the soldier of the war memorial and the small bear on platform 1."""
    seat = melt(.07, limb((.32, .08, .14, .09), (.36, .5, .14, .1), (0, .55, .11, .13)), limb((.5, .08, -.1, .08), (.42, .48, -.1, .09), (0, .55, -.11, .13)),
                limb((-.03, .55, 0, .18), (-.05, .95, 0, .18)), ball((-.03, 1.05, 0), (.15, .12, .23)), ball((.02, 1.32, 0), (.12, .14, .11)), ball((0, 1.5, 0), (.12, .12, .12)),
                limb((-.02, 1.05, .22, .08), (.12, .8, .3, .07), (.35, .72, .2, .06)), limb((-.02, 1.05, -.22, .08), (.12, .8, -.3, .07), (.35, .72, -.2, .06)),
                ball((-.12, .3, 0), (.26, .26, .3)), limb((-.35, .5, -.25, .04), (-.38, 1.05, -.22, .04), (-.38, 1.05, .22, .04), (-.35, .5, .25, .04)))
    soldier = melt(.06, limb((.05, .08, .12, .09), (.02, .5, .12, .09), (0, .9, .08, .13)), limb((.05, .08, -.12, .09), (.02, .5, -.12, .09), (0, .9, -.08, .13)),
                   limb((0, .75, 0, .22), (0, 1.35, 0, .2)), ball((0, 1.38, 0), (.15, .12, .25)), ball((.08, 1.6, 0), (.12, .14, .11)), ball((.06, 1.72, 0), (.17, .07, .17)),
                   limb((0, 1.36, .23, .09), (.05, 1.08, .32, .08), (.27, 1.1, .08, .07)), limb((0, 1.36, -.23, .09), (.05, 1.08, -.32, .08), (.27, 1.14, -.06, .07)),
                   limb((-.1, 1.3, 0, .2), (-.18, .45, 0, .2)))
    bear = melt(.05, ball((0, .3, 0), (.2, .26, .22)), ball((.05, .68, 0), (.16, .15, .16)), ball((.18, .64, 0), (.08, .06, .07)), ball((.03, .84, 0), (.23, .04, .23)), ball((.02, .9, 0), (.13, .09, .13)),
                limb((.05, .15, .12, .09), (.3, .08, .14, .08)), limb((.05, .15, -.12, .09), (.3, .08, -.14, .08)), limb((.03, .45, .2, .07), (.14, .25, .25, .06)), limb((.03, .45, -.2, .07), (.14, .25, -.25, .06)))
    size = (-.6, 0, -.6), (.75, 1.9, .6)
    box(m, WHITE, 68.4, 71, 106.6, 108.6, FLOOR, FLOOR + .45, (0,))
    stand(m, DARK, statue(seat, *size, .06, 260), 69.8, 107.6, FLOOR + .45, (-1, -.4), 1.35)
    box(m, WHITE, 1.72, 3.6, 169, 172, FLOOR, FLOOR + 1.5, (0,))
    box(m, WHITE, 1.72, 2.1, 168, 173, FLOOR, 5.6, (0,))
    stand(m, DARK, statue(soldier, *size, .06, 260), 2.9, 170.5, FLOOR + 1.5, (1, 0), 1.35)
    box(m, WHITE, 2.2, 3.1, 118.6, 119.5, FLOOR, FLOOR + .5, (0,))
    stand(m, DARK, statue(bear, *size, .05, 200), 2.65, 119.05, FLOOR + .5, (1, -.2), 1)


def to_the_street(m):
    """The stair along the wall up to the raised road, and the glass at the edge of that road. In reality escalators lead
    down from there into a passage under the road, which comes out here. The ground of the map leaves no room for it."""
    edge, foot, head = STAIR
    top = street(head)
    flight(m, (92.9, foot), (92.9, head), (-1, 0), 92.9 - edge, FLOOR, top, 24, STEEL)
    slope(m, (92.9, foot), (92.9, head), (-1, 0), 92.9 - edge, FLOOR, top)
    box(m, WHITE, edge, 93, head, 73.2, top - .35, top)
    rail(m, [(edge, head), (edge, 73.2), (93, 73.2)], top)
    rail(m, [(93, 30.8), (93, 55), (93, head)], lambda c, l: street(l), posts=3)
    rail(m, [(93, l) for l in (73.2, 91, 102, 132, 136, 154, 181, 208, 226, 235, 236.4)], lambda c, l: street(l), posts=3)
    sign(m, (90.6, 61.6), (92.8, 61.6), 3.9, 4.8)


def full():
    m = Model(MATERIALS)
    gates(m), main_board(m), concourse(m), underground(m), the_lawn(m), platforms(m), to_the_street(m)
    return m


# The simple file is only the solid shape: what people bump into, and the floors that they walk on.
def wall(m, line, z0, z1, name=WHITE):
    for p, q in zip(line, line[1:]):
        a, b = ((z(*p), z(*q)) if callable(z) else (z, z) for z in (z0, z1))
        panel(m, name, p, q, a, b)


def solid(m, c0, c1, l0, l1, z0, z1, name=WHITE, skip=(0,)):
    box(m, name, c0, c1, l0, l1, z0, z1, skip)


def climb(m, a, b, side, wide, z0, z1, high=1.05):
    """A slope with a wall on each side, open below."""
    a, b, w = np.array(a, float), np.array(b, float), np.array(side, float) * wide
    more = (b - a) / np.linalg.norm(b - a) * .03            # a hair longer, so that nobody falls through a seam
    quad(m, WHITE, at(*(a - more), z0), at(*(a + w - more), z0), at(*(b + w + more), z1), at(*(b + more), z1), UP)
    quad(m, WHITE, at(*a, z0 - .1), at(*(a + w), z0 - .1), at(*(b + w), z1 - .4), at(*b, z1 - .4), DOWN)
    for off in (0 * w, w):
        panel(m, WHITE, a + off, b + off, (z0 - .1, z1 - .4), (z0 + high, z1 + high))


def simple():
    m = Model(MATERIALS)
    for c0, c1, l in LINES:
        for c in cabinets(c0, c1):
            panel(m, STEEL, (c, l - .85), (c, l + .85), FLOOR, FLOOR + 1.2)
    for q in (-1, 0, 1):
        panel(m, STEEL, (89.75, 238.5 + 1.12 * q), (91.45, 238.5 + 1.12 * q), 4.95, 6.1)
    for p, q in FENCES:
        wall(m, [p, q], FLOOR, FLOOR + 1.1)
    solid(m, 48.8, 49.2, 46, 57.2, FLOOR, 6.1, DARK), solid(m, 47.2, 50.8, 58, 61.2, FLOOR, 2.3, DARK)
    solid(m, 49.6, 55.6, 73.6, 80.6, FLOOR, 4.6, STEEL), solid(m, 45.6, 51.4, 66, 71, FLOOR, 4.4, STEEL)
    for c0, c1, l0, l1 in ((63.6, 68.2, 62.6, 75.4), (70, 74.2, 62.6, 75.4), (78.2, 81.8, 68.4, 79.4)):
        solid(m, c0, c1, l0, l1, FLOOR, 4.3, DARK)
    wall(m, [(92.4, 48), (92.4, 60.6)], FLOOR, 4.3, DARK)
    for c, l in ((43.5, 44), (60.5, 50)):
        solid(m, c - .55, c + .55, l - .3, l + .3, DEPTH, 5.2, STEEL, (0, 1))
    for c, l in [(56.5 + 3.4 * j, l) for j in range(2) for l in (46, 49.5, 53, 56.5)] + [(43, l) for l in (48.5, 52, 55.5)] + [(34, l) for l in (47, 50.5, 54)]:
        wall(m, [(c, l - 1.4), (c, l + 1.4)], FLOOR, FLOOR + .9, WOOD)
    c0, c1, l0, l1 = TUBE
    wall(m, [(c0, l1), (c0, l0), (c1, l0), (c1, l1), (c0, l1)], FLOOR, FLOOR + 2.4, DARK)
    # The Lawn.
    top, edge = WEST_TOP, WEST_EDGE
    wall(m, [(55.6, .95), (1.75, .95)], .7, 6.7, CLEAR), wall(m, [(55.6, .95), (55.6, 24.4), (59.8, 24.4)], .7, EAST_TOP - .4, DARK)
    solid(m, EAST_EDGE, 59.8, .4, 24.6, EAST_TOP - .4, EAST_TOP, WHITE, ())
    wall(m, [(57.2, .5), (57.2, 24.6)], EAST_TOP, 7, WOOD)
    for line in ([(EAST_EDGE, 5), (EAST_EDGE, 24.6), (57.2, 24.6)], [(51.5, 5), (51.5, 3.1), (EAST_EDGE, 3.1), (EAST_EDGE, .5), (57.2, .5)]):
        wall(m, line, EAST_TOP, EAST_TOP + 1.1)
    solid(m, 51.5, EAST_EDGE + .02, 3.1, 5, EAST_TOP - .4, EAST_TOP, WHITE, ())
    a, b, wide = EAST_STAIR
    climb(m, a, b, (1, 0), wide, .97, EAST_TOP)
    solid(m, 1.75, edge, .4, 24.6, top - .4, top, WHITE, ())
    wall(m, [(2.6, 9.4), (2.6, 24.4)], .7, 4.2, DARK), wall(m, [(3.4, .5), (3.4, 24.6)], top, top + 2.9, WOOD)
    for line in ([(3.4, .5), (edge, .5), (edge, 4.6)], [(edge, 6.4), (edge, 14.9)], [(edge, 17.62), (edge, 24.6), (3.4, 24.6)]):
        wall(m, line, top, top + 1.1)
    for p, q, z0, z1 in WEST_STAIR:
        climb(m, p, q, (0, 1), 1.8, z0, z1)
    line = landing()[::2]
    ring_floor(m, WHITE, line, 3.7, 1), ring_floor(m, WHITE, line, 3.35, -1)
    wall(m, landing()[::2], 3.35, 4.8), wall(m, [(16.2, 6.4), (16.2, 7.1)], 3.35, 4.8)
    solid(m, 12.6, 14.9, 1.2, 3.4, .7, 10, CLEAR)
    climb(m, *MOVING, (0, 1), 2.72, lawn(15.6), top)
    walls = [1.75, *[x for o in OPENINGS for x in o], 59.8]
    for a, b in zip(walls[::2], walls[1::2]):
        wall(m, [(a, SCREEN), (b, SCREEN)], 1, 8.1, CLEAR)
    solid(m, 40.4, 44.7, 8.6, 17.6, .8, 2)
    for k in range(18):
        c, l = 25.5 + 2.6 * (k % 5), 5.5 + 3.3 * (k // 5)
        if k % 2 == 0:
            wall(m, [(c - .3, l), (c + .3, l)], .8, 1.7, WOOD)
    # The platforms.
    for c0, c1, l0, *_ in PLATFORMS:
        c = {1.7: 8.2, 17.5: 20.2, 64.5: 68}.get(c0, (c0 + c1) / 2)
        for l in (l0 + 26, l0 + 78):
            solid(m, c - .2, c + .2, l - .5, l + .5, FLOOR, 5.3, STEEL, (0, 1))
    for l in (113, 131, 149):
        solid(m, 71.8, 73.6, l, l + 13, FLOOR, FLOOR + 1.1, DARK)
    solid(m, 68.4, 71, 106.6, 108.6, FLOOR, 2.7), solid(m, 1.72, 3.6, 169, 172, FLOOR, 4)
    edge, foot, head = STAIR
    climb(m, (92.9, foot), (92.9, head), (-1, 0), 92.9 - edge, FLOOR, street(head))
    solid(m, edge, 93.02, head, 73.2, street(head) - .35, street(head), WHITE, ())
    wall(m, [(edge, head), (edge, 73.2), (93, 73.2), (93, 91), (93, 102), (93, 132), (93, 136), (93, 154), (93, 181), (93, 208), (93, 226), (93, 236.5)], lambda c, l: street(max(l, head)) - .1, lambda c, l: street(max(l, head)) + 1.1)
    wall(m, [(93, 30.8), (93, 55), (93, head)], lambda c, l: street(l) - .1, lambda c, l: street(l) + 1.1)
    return m


here = Path(__file__).resolve()
model = full()
print({k: sum(map(len, v)) for k, v in model.tris.items()})
model.save(here.with_suffix(".glb"))
simple().save(here.with_name("paddington-inside-far.glb"))
