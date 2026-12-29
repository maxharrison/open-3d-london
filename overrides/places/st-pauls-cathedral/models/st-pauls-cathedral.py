"""St Paul's Cathedral, by Christopher Wren, 1675 to 1710: the church up to its main cornice, with the porches, the steps
and the roofs. st-pauls-dome.py draws all that stands above the cornice. church.py explains the axes and the heights.

OSM gives the plan and the survey the roofs. The bays of the walls come from the photos."""

from pathlib import Path

import numpy as np
import shapely as s

from church import (APSE, CAP, CAP2, DEPTH, DOME, FLOOR, FOOT, HIGH, HIGH_LINE, LEVEL, LOW, LOW_LINE, LOW_TOP, OUT, PLINTH, ROUND, SIDE, TOP, Face, arc,
                    arched, at, band, box, column, finish, flat, frame, hole, mirrored, offset, pilaster, quad, turned)
from kit import Model

STONE, PALE, SOFT, LEAD, GLASS, DARK, STEP, DOOR = "stone", "stone:upper", "stone:round", "lead", "glass", "dark", "step", "door"
MATERIALS = {STONE: (0xA09786, 0, .9), PALE: (0xACA698, 0, .9), SOFT: (0xA59D8F, 0, .9), LEAD: (0x7C8084, 0, .8), GLASS: (0x39434B, .1, .2),
             DARK: (0x2E2C29, 0, .9), STEP: (0x6F6F6E, 0, .95), DOOR: (0x3F2F26, 0, .8)}

WEST, BACK = -86.3, -77.6                   # the front of the west porch and the wall behind it
WING, HALL = -84, 9.55                      # the walls beside the porch, and half the width of the deep part in the middle
COLUMNS = [(-85.7, y) for y in (-2.17, -3.95, -8.27, -10.1)]            # the upper row. The lower one has two more
PORCH = 35.9                                # the middle of the round porches, north and south
RING = [(1.75, 42), (4.7, 40.17)]           # their free columns
EAVES, RIDGE, SPAN = 48.72, 51.75, 8.3      # the main roofs, and half their width
WELL = 38.3                                 # the low roofs of the aisles, behind the outer walls


def swag(f, name, a, b, z, sag, d=.05):
    """Hanging fruit and leaves: a bent ribbon with a ridge."""
    t = np.linspace(0, 1, 5)
    p = np.stack([a + (b - a) * t, z - sag * (1 - (2 * t - 1) ** 2)], 1)
    w = .1 + .1 * (1 - np.abs(2 * t - 1))
    top, low, mid = f.map(p + np.stack([0 * w, w], 1), d), f.map(p - np.stack([0 * w, w], 1), d), f.map(p, d + .14)
    v = np.concatenate([np.stack([low[:-1], low[1:], mid[1:]], 1), np.stack([low[:-1], mid[1:], mid[:-1]], 1),
                        np.stack([mid[:-1], mid[1:], top[1:]], 1), np.stack([mid[:-1], top[1:], top[:-1]], 1)])
    f.m.add(name, v if (b > a) != f.flip else v[:, ::-1])


def niche(f, name, c, half, foot, spring, d, n=5):
    """A round recess with a round head."""
    t = np.linspace(0, np.pi, n + 1)
    x, y = c + half * np.cos(t), -half * np.sin(t)
    rows = [[(a, foot, b) for a, b in zip(x, y)], [(a, spring, b) for a, b in zip(x, y)]]
    for q in np.radians((45, 85)):
        rows.append([(c + (a - c) * np.cos(q), spring + half * np.sin(q), b * np.cos(q)) for a, b in zip(x, y)])
    rows = [np.array([f.at(a, h, d + b) for a, h, b in row]) for row in rows]
    middle = f.at(c, (foot + spring) / 2, d + .3)
    for low, high in zip(rows, rows[1:]):
        for i in range(n):
            for tri in ((low[i], low[i + 1], high[i + 1]), (low[i], high[i + 1], high[i])):
                look = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                m = middle * [1, 0, 1] + [0, min(tri[0][1], spring - LEVEL), 0]
                f.m.add(name, [tri if np.dot(look, m - tri[0]) > 0 else tri[::-1]])
    f.relief(name, s.Polygon([(c - half, spring + half * 1.0)] * 3), d, d, "none")
    flat_ = np.array([rows[0][0], *rows[0][1:]])
    f.m.add(name, [t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1] for t in (np.array([flat_[0], flat_[i], flat_[i + 1]]) for i in range(1, n))])


def gable(f, name, c, half, z, rise, out, thick=.3, back=0.):
    """A pediment on a wall: the field and two slanting cornices."""
    f.relief(name, s.Polygon([(c - half, z), (c + half, z), (c, z + rise)]), back, back + out * .3, "none")
    n = np.array([-rise, half]) / np.hypot(half, rise) * thick
    for q in (-1, 1):
        a, b = np.array([c + q * half, z]), np.array([c, z + rise])
        up = n * [-q, 1]
        p = [a, b, np.array([c, z + rise + thick * np.hypot(half, rise) / half]), a + up * [0, 1] * (np.hypot(half, rise) / half)]
        f.m.hexa(name, [f.at(*k, d) for d in (back, back + out) for k in p], (0,))


def small_window(f, name, c, half, foot, spring, deep=.3, rise=None):
    shape = arched(c, half, foot, spring, 6 if rise is None else 4, rise)
    hole(f, name, shape, deep, GLASS)
    return shape


def aedicule(f, c, window):
    """The upper storey of a bay: two small columns and a pediment round a niche or a window. The holes in the wall."""
    for q in (-1, 1):
        x = c + q * 1.72
        f.box(PALE, x - .42, x + .42, FOOT, 37.75, 0, .45, (0, 4))
        f.lathe(SOFT, x, .14, [(.3, 37.75), (.26, 41.95)], 6, half=True)
        f.box(PALE, x - .38, x + .38, 41.95, 42.4, 0, .5, (1, 4))
    f.box(PALE, c - 2.2, c + 2.2, 42.4, 42.98, 0, .55, (4,))
    gable(f, PALE, c, 2.35, 42.98, 1.15, .62)
    opening = s.box(c - .95, 38.35, c + .95, 41.95)
    frame(f, PALE, opening, .2, .12)
    if window:
        hole(f, PALE, opening, .35, GLASS, .12)
        f.box(PALE, c - .75, c + .75, 36, 36.85, 0, .14, (4,))
        return [opening]
    f.reveal(PALE, opening, -.3, .12)
    head = arched(c, .62, 38.75, 40.85, 5)
    f.relief(PALE, opening.difference(head), -.3, -.3, "none")
    niche(f, PALE, c, .62, 38.75, 40.85, -.3)
    low = small_window(f, PALE, c, .88, 35.75, 37, .3, .3)
    f.box(PALE, c - .42, c + .42, 37.3, 38.15, 0, .3, (4,))
    return [opening, low]


def arch_window(f, c, half=1.5, foot=24.45, spring=29.05):
    """The lower storey of a bay: a tall window with a round head."""
    shape = arched(c, half, foot, spring, 7)
    hole(f, STONE, shape, .5, GLASS, .16)
    frame(f, STONE, shape, .4, .16)
    f.box(STONE, c - half - .62, c + half + .62, foot - .42, foot - .02, 0, .36, (4,))
    f.box(STONE, c - half - .4, c + half + .4, foot - 1.45, foot - .42, 0, .14, (1, 4))
    f.box(STONE, c - .36, c + .36, spring + half - .1, LOW, 0, .36, (1, 4))
    f.relief(DARK, s.box(c - .85, 17.8, c + .85, 18.8), .27, .27, "none")
    return [shape]


def walls(f, low=(), high=()):
    f.relief(STONE, s.box(0, DEPTH, f.size, LOW).difference(s.union_all(low)), 0, 0, "none")
    f.relief(PALE, s.box(0, LOW_TOP, f.size, HIGH).difference(s.union_all(high)), 0, 0, "none")


# The bays. Each draws the wall between two pairs of pilasters.
def bay(f, window=False):
    c = f.size / 2
    walls(f, arch_window(f, c, min(1.5, c - 1)), aedicule(f, c, window))
    for q in (-1, 1):
        edge = min(c - .1, 3.3)
        if edge > 2.4:
            swag(f, PALE, c + q * .35, c + q * edge, 45.2, .55)


def bastion(f):
    """The narrow sides of the four corners round the dome, with small windows."""
    c = f.size / 2
    walls(f)
    for z, name in ((39.6, PALE), (27.4, STONE), (21.8, STONE)):
        opening = s.box(c - .5, z, c + .5, z + 1.7)
        f.relief(GLASS, opening, .02, .02, "none")
        frame(f, name, opening, .2, .1)


def blank(f):
    """The narrow bay near the east end: a sunk panel above and a niche below."""
    c = f.size / 2
    panel, head = s.box(c - .6, 37.6, c + .6, 42), arched(c, .6, 24, 27.6, 5)
    walls(f, [head], [panel])
    hole(f, PALE, panel, .2, PALE, .1)
    frame(f, PALE, panel, .18, .1)
    niche(f, STONE, c, .6, 24, 27.6, 0)


def chapel(f):
    """The long wall behind each west tower: a window between two small ones."""
    x = lambda k: k + 70.6
    c, high, low = x(-63.2), [], []
    high += aedicule(f, c, True)
    low += arch_window(f, c)
    for k in (x(-67.65), x(-58.75)):
        high.append(small_window(f, PALE, k, .62, 38.6, 41.4))
        frame(f, PALE, high[-1], .2, .1)
        f.box(PALE, k - .6, k + .6, 36.5, 37.1, 0, .12, (4,))
        low.append(arched(k, .6, 23.6, 27, 5))
        niche(f, STONE, k, .6, 23.6, 27, 0)
    walls(f, low, high)
    for k in (x(-66.1), x(-60.3), x(-69.3)):
        pilaster(f, k, PLINTH, CAP, LOW, name=STONE)
        pilaster(f, k, FOOT, CAP2, HIGH, name=PALE)


def tower_bay(f, door):
    """A side of a west tower: a deep round-headed recess, with a small window in it."""
    c = f.size / 2
    big, small = arched(c, 1.95, PLINTH, 26.7, 8), arched(c, .72, 24, 26.9, 6)
    f.reveal(STONE, big, -1.2, .2)
    f.relief(STONE, big.difference(small), -1.2, -1.2, "none")
    f.relief(GLASS, small, -1.3, -1.3, "none")
    f.relief(STONE, small.buffer(.2, join_style="mitre").difference(small), -1.2, -1.08)
    frame(f, STONE, big, .62, .2)
    f.box(STONE, c - 1.1, c + 1.1, 22, 23.7, -1.2, -.9, (4,))
    if door:
        f.box(DOOR, c - .8, c + .8, DEPTH, 20.4, 0, .28, (0, 1, 4))
        f.box(STONE, c - 1.2, c + 1.2, 20.4, 20.8, 0, .6, (4,))
    for q in (-1, 1):
        swag(f, STONE, c + q * .3, c + q * 3.1, 31.1, .7)
        swag(f, PALE, c + q * .35, c + q * 3.1, 45.2, .55)
    f.box(STONE, c - .3, c + .3, 28.6, 31.6, 0, .36, (4,))
    f.relief(DARK, s.Point(c, 32.95).buffer(.45, quad_segs=3), .06, .06, "none")
    walls(f, [big], aedicule(f, c, True))


def apse_window(f, half=1.2):
    """A tall window below, and a deep open arch above."""
    c = f.size / 2
    low = arch_window(f, c, half + .1, 24.45, 29.2)
    big = arched(c, half, 37, 42.2)
    hole(f, PALE, big, 1.3, None, .14)
    f.relief(GLASS, arched(c, half, 37, 39.9), -1.3, -1.3, "none")
    f.relief(PALE, big.difference(arched(c, half, 37, 39.9)), -1.3, -1.3, "none")
    frame(f, PALE, big, .34, .14)
    f.box(PALE, c - .3, c + .3, 43.2, 44.6, 0, .32, (4,))
    walls(f, low, [big])


def pair(f, gap=.93):
    c = f.size / 2
    walls(f)
    for q in (-gap, gap):
        pilaster(f, c + q, PLINTH, CAP, LOW, name=STONE)
        pilaster(f, c + q, FOOT, CAP2, HIGH, name=PALE)


def one(f):
    walls(f)
    pilaster(f, .75, PLINTH, CAP, LOW, name=STONE)
    pilaster(f, .75, FOOT, CAP2, HIGH, name=PALE)


# What each wall has, by the middle of the wall. Those near the dome are alike on both sides of x = 0.
KINDS = {(-83.9, -20.45): lambda f: tower_bay(f, False), (-77.5, -26.8): lambda f: tower_bay(f, True), (-64.1, -26.9): chapel, (-53.7, -23.05): one,
         (-50.3, -18.7): bay, (-39.5, -18.7): bay, (-28.7, -18.7): bay, (25, -20.2): bastion, (20.2, -25.2): bastion, (18.8, -28.75): bay,
         (11.8, -37.2): bay, (28.55, -18.7): bay, (39.3, -18.7): bay, (49.5, -18.7): bay, (57.75, -18.9): blank, (63, -11.15): bay}
PAIRS = [(-84.5, -25.6), (-82.75, -27.4), (-72.3, -27.4), (-55.65, -27.4), (-44.95, -19.4), (-34.2, -19.4), (25.7, -23.75), (23.65, -25.8),
         (19.4, -34.3), (16.25, -37.7), (34.05, -19.4), (44.4, -19.4), (54.65, -19.4), (61.05, -19.4), (63.6, -15.85)]


def side(m):
    """All walls of the south side."""
    for a, b in zip(SIDE, SIDE[1:]):
        x, y = (np.array(a) + b) / 2
        if y == -37.8 or a[0] > 69.5 and b[1] == 0:
            continue
        spot = lambda k: abs(k[1] - y) < .02 and (abs(k[0] - x) < .02 or abs(x) < 26 and abs(k[0] - abs(x)) < .02)
        f = Face(m, a, b)
        kind = [v for k, v in KINDS.items() if spot(k)] + [pair for k in PAIRS if spot(k)]
        if kind:
            kind[0](f)
        elif a == SIDE[-7]:
            apse_window(f)
        else:
            walls(f)
    # The pairs of columns on the apse.
    for t in np.radians((-35.5, -21.5)):
        p = np.array([APSE + OUT * np.cos(t), OUT * np.sin(t)])
        way = np.array([-np.sin(t), np.cos(t)])
        f = Face(m, p - way * .57, p + way * .57)
        pilaster(f, .57, PLINTH, CAP, LOW, w=1, name=STONE)
        q = p + .12 * np.array([np.cos(t), np.sin(t)])
        column(m, *q, FOOT + .3, HIGH, .52, 1.35, 10, 0, PALE, SOFT, t)
    band(m, STONE, SIDE, [(.25, DEPTH), (.25, 20.2), (.02, PLINTH)])


def mouldings(m):
    """The two long cornices. Tall brackets carry the upper one."""
    band(m, STONE, LOW_LINE, [(0, LOW), (.1, 32.5), (.2, 32.95), (.02, 33), (.02, 33.75), (.85, 34.12), (.95, 34.5), (0, LOW_TOP + .05)])
    band(m, PALE, HIGH_LINE, [(0, HIGH), (.16, 46), (.02, 46.08), (.02, 47), (.92, 47.08), (1.05, 47.62), (-.15, TOP)])
    for a, b in zip(HIGH_LINE, HIGH_LINE[1:]):
        f = Face(m, a, b)
        if f.size < 1:
            continue
        n = max(1, round(f.size / 1.05))
        for k in range(n):
            c = (k + .5) * f.size / n
            p = [f.at(c - .17, z, d) for z, d in ((46.12, .16), (47.06, .72), (47.06, 0), (46.12, 0))]
            q = [f.at(c + .17, z, d) for z, d in ((46.12, .16), (47.06, .72), (47.06, 0), (46.12, 0))]
            m.add(PALE, [t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), look) > 0 else t[::-1] for t, look in (
                (np.array([p[0], q[0], q[1]]), f.normal), (np.array([p[0], q[1], p[1]]), f.normal),
                (np.array([p[0], p[1], p[2]]), p[0] - q[0]), (np.array([p[0], p[2], p[3]]), p[0] - q[0]),
                (np.array([q[0], q[1], q[2]]), q[0] - p[0]), (np.array([q[0], q[2], q[3]]), q[0] - p[0]))])


# The west front.
def west(m):
    """The two porches above each other, south half."""
    for x, y in COLUMNS:
        column(m, x, y, 35.95, HIGH, .48, 1.3, 11, 0, PALE, SOFT)
    for x, y in COLUMNS + [(-85.7, -14.4), (-85.7, -16.2)]:
        column(m, x, y, FLOOR, LOW, .6, 1.4, 11, 0, STONE, SOFT)
    # The walls beside the porch. The lower one ends behind the last column.
    f = Face(m, (WING, -HALL), (WING, -17.1))
    c = 11.5 - HALL
    door, light = s.box(c - .85, FLOOR, c + .85, 23.5), arched(c, .72, 24.8, 26.9, 6)
    f.relief(STONE, s.box(0, DEPTH, f.size, LOW).difference(s.union(door, light)), 0, 0, "none")
    hole(f, STONE, door, .4, DOOR)
    hole(f, STONE, light, .4, GLASS, .1)
    frame(f, STONE, light, .22, .1)
    f.box(STONE, c - 1.2, c + 1.2, 23.6, 24.2, 0, .35, (4,))
    f.box(STONE, c - .95, c + .95, 28.4, 30.8, 0, .12, (4,))
    f = Face(m, (WING, -HALL), (WING, -13.4))
    light, low = arched(c, .72, 37.6, 40.6, 6), arched(c, .72, 35.98, 36.6, 4, .2)
    f.relief(PALE, s.box(0, LOW_TOP, f.size, HIGH).difference(s.union(light, low)), 0, 0, "none")
    hole(f, PALE, light, .35, GLASS, .1)
    hole(f, PALE, low, .35, GLASS)
    frame(f, PALE, light, .22, .1)
    f.box(PALE, c - .9, c + .9, 42.3, 44.4, 0, .12, (4,))
    f = Face(m, (-84.5, -13.4), (-84.5, -17.1))
    f.relief(PALE, s.box(0, LOW_TOP, f.size, HIGH), 0, 0, "none")
    for k in (-.93, .93):
        pilaster(f, f.size / 2 + k, FOOT, CAP2, HIGH, name=PALE)
    quad(m, PALE, at(WING, -13.4, LOW_TOP), at(-84.5, -13.4, LOW_TOP), at(-84.5, -13.4, HIGH), at(WING, -13.4, HIGH), (0, 1, 0))
    # The deep part in the middle, with a wall on its side.
    for z0, z1, foot, neck, name in ((FLOOR, LOW, FLOOR, CAP, STONE), (35.95, HIGH, 35.95, CAP2, PALE)):
        f = Face(m, (BACK, -HALL), (WING, -HALL))
        f.relief(name, s.box(0, z0, f.size, z1), 0, 0, "none")
        for k in (.7, f.size - .7):
            pilaster(f, k, foot, neck, z1, .15, name=name)
        f = Face(m, (BACK, 0), (BACK, -HALL))
        head = arched(6.6, .9, z0 + 3, z0 + 6.2, 5)
        f.relief(name, s.box(0, z0, f.size, z1).difference(head), 0, 0, "none")
        niche(f, name, 6.6, .9, z0 + 3, z0 + 6.2, 0)
        f.box(name, 5.6, 7.6, z0 + 7.9, z0 + 9.8, 0, .1, (4,))
        for k in (4.2, 8.85):
            pilaster(f, k, foot, neck, z1, .15, name=name)
    floor = s.box(-87.05, -17.1, WING, 0) | s.box(WING, -HALL, BACK, 0)
    flat(m, STEP, floor, FLOOR)
    flat(m, STONE, s.box(WEST, -17.1, WING, 0) | s.box(WING, -HALL, BACK, 0), LOW, False)
    flat(m, PALE, s.box(-86, -10.65, WING, 0) | s.box(WING, -HALL, BACK, 0), HIGH, False)
    for x, y in ((-85.1, -6.1), (-81, -6.1)):   # sunk fields in the ceiling of the upper porch
        flat(m, STONE, s.box(x - .8, y - 1.8, x + .8, y + 1.8), HIGH - .03, False)
    # The low wall on the lower cornice, and the floor of the upper porch.
    band(m, PALE, [(-86.2, 0), (-86.2, -17), (-84.5, -17)], [(0, LOW_TOP), (0, 35.8), (.1, 35.95), (-.4, 35.95)])
    flat(m, PALE, s.box(-86.2, -17, -84.4, 0) | s.box(-84.6, -13.4, WING, 0) | s.box(WING, -HALL, BACK, 0), 35.94)
    # The steps: a wide flight that also runs down at the sides, a landing, and a flight up to the columns.
    n, rise = 11, (FLOOR - 16.35) / 22
    for k in range(n):
        x, y, z = -100.7 + .66 * k, -23 + .33 * k, 16.35 + rise * (k + 1)
        band(m, STEP, [(x, 0), (x, y), (-84.4, y)], [(0, z - rise if k else DEPTH), (0, z)])
        inner = s.box(x + .66, y + .33, -84.4, 0) if k < n - 1 else s.box(-91.2, -17.1, -84.4, 0)
        flat(m, STEP, s.box(x, y, -84.4, 0).difference(inner), z)
        x, z = -91.2 + .377 * k, z + rise * n
        quad(m, STEP, at(x, 0, z - rise), at(x, -17.1, z - rise), at(x, -17.1, z), at(x, 0, z), (-1, 0, 0))
        quad(m, STEP, at(x, 0, z), at(x, -17.1, z), at(x + .377, -17.1, z), at(x + .377, 0, z), (0, 0, 1))
    # The blocks at both ends of the steps, with a lamp on each.
    box(m, STONE, -91.2, -84.4, -19.3, -17.1, 18, 20.05)
    box(m, STONE, -91.35, -84.4, -19.45, -16.95, 20.05, 20.3)
    box(m, STONE, -90.6, -89.2, -18.9, -17.5, 20.3, 21, (0,), -.35)
    turned(m, DARK, -89.9, -18.2, [(.3, 21), (.16, 21.6), (.13, 23.9), (.3, 24.1), (.36, 24.9), (0, 25.4)], 5)


def west_middle(m):
    """What crosses the middle of the west front: the door and the window above it."""
    f = Face(m, (BACK, 2.6), (BACK, -2.6))
    door = s.box(.75, FLOOR, 4.45, 28.4)
    f.relief(DOOR, door, .06, .06, "none")
    frame(f, STONE, door, .4, .25)
    f.box(STONE, .1, 5.1, 28.8, 29.3, 0, .5, (4,))
    f.box(STONE, .7, 4.5, 29.5, 31.3, 0, .15, (4,))
    for k in (1.67, 3.53):                  # the leaves of the door
        for z in (20.3, 22.4, 24.5, 26.6):
            f.relief(DOOR, s.box(k - .7, z, k + .7, z + 1.7), .06, .14)
    light = arched(2.6, 1.87, 36.4, 43.3, 6, .7)
    f.relief(GLASS, light, .04, .04, "none")
    frame(f, PALE, light, .35, .18)


# The fronts of the transepts.
def transept(m):
    """The wall behind a round porch, with the great window above it. South half, so that it is drawn once."""
    f = Face(m, (-9.1, -37.8), (9.1, -37.8))
    c = 9.1
    door, light = s.box(c - 1.6, FLOOR, c + 1.6, 27), arched(c, 1.85, 37.95, 43.5, 6, .6)
    f.relief(STONE, s.box(0, DEPTH, f.size, LOW).difference(door), 0, 0, "none")
    hole(f, STONE, door, .6, DOOR, .25)
    frame(f, STONE, door, .4, .25)
    f.box(STONE, c - 2.5, c + 2.5, 27.5, 28, 0, .6, (4,))
    f.box(STONE, c - 1.7, c + 1.7, 28.5, 30.8, 0, .12, (4,))
    holes = [light]
    hole(f, PALE, light, .45, GLASS, .2)
    frame(f, PALE, light, .42, .2)
    f.box(PALE, c - .7, c + .7, 43.9, 45.3, 0, .4, (4,))
    for q in (-1, 1):
        x = c + q * 3.3
        f.box(PALE, x - .3, x + .3, 37.9, 45.3, 0, .1, (0, 1, 4))
        for k in range(8):                  # hanging fruit beside the window
            f.bump(PALE, x, 38.4 + k * .9, .42 - .1 * (k % 2), .05, .28, 5)
        x = c + q * 4.85
        holes.append(arched(x, .6, 39, 41.5, 5))
        niche(f, PALE, x, .6, 39, 41.5, 0)
        frame(f, PALE, holes[-1], .16, .1)
        f.box(PALE, x - .6, x + .6, 42.9, 44.2, 0, .1, (4,))
        f.box(PALE, x - .6, x + .6, 37.8, 38.4, 0, .1, (4,))
        for k in (8.25, 6.5):
            pilaster(f, c + q * k, FOOT, CAP2, HIGH, name=PALE)
        pilaster(f, c + q * 8.25, PLINTH, CAP, LOW, name=STONE)
        for x, y in RING:
            column(m, q * x, -y, FLOOR, LOW, .62, 1.4, 11, 0, STONE, SOFT, np.arctan2(PORCH - y, q * x))
        column(m, q * 6.35, -38, FLOOR, LOW, .6, 1.4, 11, 0, STONE, SOFT)
    f.relief(PALE, s.box(0, LOW_TOP, f.size, HIGH).difference(s.union_all(holes)), 0, 0, "none")
    # The round entablature, and the stepped roof above it.
    a = np.degrees(np.arcsin((37.8 - PORCH) / 7))
    line = arc(0, -PORCH, 7, 180 + a, 360 - a, 14)
    band(m, STONE, line, [(0, LOW), (.1, 32.5), (.2, 32.95), (.02, 33), (.02, 33.75), (.62, 34.12), (.72, 34.5), (-.1, LOW_TOP + .05), (-.1, 35.95),
                          (-.9, 36), (-.9, 36.4), (-1.8, 36.45), (-1.8, 36.85), (-2.7, 36.9), (-2.7, 37.3), (-3.6, 37.35), (-3.6, 37.7)])
    top = arc(0, -PORCH, 3.4, 180 + 34, 360 - 34, 12)
    flat(m, STONE, s.Polygon(top), 37.7)
    flat(m, STONE, s.Polygon(line), LOW, False)
    flat(m, STEP, s.Polygon(arc(0, -PORCH, 7.45, 180 + a, 360 - a, 20)), FLOOR)


def porch_steps(m, sign, r1, z1, n):
    """The round steps of a porch, from its floor down to the radius r1 and the height z1."""
    r0, rise = 7.45, (FLOOR - z1) / n
    rows = [(r1, DEPTH)]
    for k in range(n):
        r = r1 + (r0 - r1) * k / (n - 1)
        rows += [(r, z1 + rise * (k + 1)), (r1 + (r0 - r1) * (k + 1) / (n - 1), z1 + rise * (k + 1))] if k < n - 1 else [(r0, FLOOR)]
    turned(m, STEP, 0, sign * PORCH, rows, 10, np.radians(5 if sign > 0 else 185), 0, 170 / 360)


def terrace(m):
    """The low round wall in front of the south steps. It is open at both ends."""
    for r, a, b in ((12.75, 222, 318), (12.35, 318, 222)):
        band(m, STONE, arc(0, -PORCH, r, a, b, 14), [(0, DEPTH), (0, 18.25)])
    ring = arc(0, -PORCH, 12.75, 222, 318, 14) + arc(0, -PORCH, 12.35, 318, 222, 14)
    flat(m, STONE, s.Polygon(ring), 18.25)
    for t in (222, 318):
        x, y = arc(0, -PORCH, 12.55, t, t, 1)[0]
        box(m, STONE, x - .5, x + .5, y - .5, y + .5, DEPTH, 18.7)
        turned(m, STONE, x, y, [(.45, 18.7), (.25, 18.9), (.6, 19.5), (.6, 19.9), (.2, 20.2), (0, 20.6)], 6)


# The roofs, south half.
def slope(x, y):
    return RIDGE - (RIDGE - EAVES) / SPAN * abs(y)


def roofs(m):
    nave = s.box(-85.2, -SPAN, -20, 0) | s.box(-85.2, -9.6, -54.6, 0)
    fan = s.Polygon([(APSE, 0), *arc(APSE, 0, SPAN, -90, 0, 6)])
    flat(m, LEAD, nave, slope)
    flat(m, LEAD, s.box(20, -SPAN, APSE, 0), slope)
    for a, b in zip(fan.exterior.coords[1:-1], fan.exterior.coords[2:-1]):
        quad(m, LEAD, at(APSE, 0, RIDGE), at(*a, EAVES), at(*b, EAVES), at(*b, EAVES), (0, 0, 1))
    for q in (-1, 1):
        quad(m, LEAD, at(0, -19, RIDGE), at(0, -37.3, RIDGE), at(q * SPAN, -37.3, EAVES), at(q * SPAN, -19, EAVES), (0, 0, 1))
        # The four corners round the drum rise towards it.
        k = 24.6
        flat(m, LEAD, s.Polygon([(q * SPAN, -SPAN), (q * k, -SPAN), (q * k, -k)]).difference(s.Point(0, 0).buffer(20.8)), lambda x, y: 47.8 + (k - abs(x)) * .33)
        flat(m, LEAD, s.Polygon([(q * SPAN, -SPAN), (q * SPAN, -k), (q * k, -k)]).difference(s.Point(0, 0).buffer(20.8)), lambda x, y: 47.8 + (k - abs(y)) * .33)
    # Deep wells between the outer walls and the roofs.
    wells = [(s.box(-53, -17.6, -24.6, -SPAN), WELL), (s.box(24.6, -17.6, 61.8, -SPAN), WELL), (s.box(-69.9, -13.9, -53, -9.6), 39.6),
             (s.box(-17.2, -35.9, -SPAN, -24.6), WELL), (s.box(SPAN, -35.9, 17.2, -24.6), WELL)]
    for shape, z in wells:
        ring = np.array(s.geometry.polygon.orient(shape, -1).exterior.coords)[:-1]
        band(m, PALE, ring, [(0, z), (0, TOP)], True)
        flat(m, LEAD, shape, z)
    line = [(-20, -SPAN), (-54.6, -SPAN), (-54.6, -9.6), (-70.5, -9.6)]
    for a, b in ((line[1], line[0]), (line[3], line[2]), ((20, -SPAN), (APSE, -SPAN)), ((-SPAN, -20), (-SPAN, -37))):
        band(m, PALE, [a, b], [(0, TOP), (0, slope(0, SPAN if a[1] != -9.6 else 9.6))])
    band(m, PALE, [(SPAN, -37), (SPAN, -20)], [(0, TOP), (0, EAVES)])
    for x in (-50.3, -39.5, -28.7, 28.6, 39.3, 49.5):
        f = Face(m, (x - 2, -SPAN), (x + 2, -SPAN))
        f.relief(GLASS, arched(2, 1.35, 40.9, 43.1, 4, .5), .03, .03, "none")
    for x in (-44.95, -34.2, 34.05, 44.4, 54.65):
        m.hexa(PALE, [at(*p) for p in ((x - .8, -10.6, WELL), (x + .8, -10.6, WELL), (x + .8, -SPAN, WELL), (x - .8, -SPAN, WELL),
                                       (x - .8, -10.6, 44), (x + .8, -10.6, 44), (x + .8, -SPAN, 46.8), (x - .8, -SPAN, 46.8))], (0,))
    # The roof of the chapel behind the tower.
    for y0, y1 in ((-14.3, -20.3), (-26, -20.3)):
        quad(m, LEAD, at(-69.6, y0, TOP + .05), at(-55, y0, TOP + .05), at(-56.5, y1, 49), at(-69.6, y1, 49), (0, 0, 1))
    quad(m, LEAD, at(-55, -14.3, TOP + .05), at(-55, -26, TOP + .05), at(-56.5, -20.3, 49), at(-56.5, -20.3, 49), (0, 0, 1))
    # The level top of the walls, between all of these.
    whole = s.Polygon([*HIGH_LINE, (-86, 0)])
    raised = s.union_all([shape for shape, _ in wells] + [nave, s.box(20, -SPAN, APSE, 0), fan, s.box(-SPAN, -37.3, SPAN, 0), s.box(-24.6, -24.6, 24.6, 0)])
    flat(m, STONE, whole.buffer(-.1, join_style="mitre").difference(raised), TOP)


def full():
    m, half = Model(MATERIALS), Model(MATERIALS)
    flat(m, STONE, s.Polygon(arc(0, 0, 21.2, 0, 337.5, 15)), 47.3)          # what the dome stands on
    side(half), mouldings(half), west(half), transept(half), roofs(half)
    mirrored(m, half)
    west_middle(m)
    x = APSE + ROUND * np.cos(np.radians(12))
    y = ROUND * np.sin(np.radians(12))
    apse_window(Face(m, (x, -y), (x, y)))
    porch_steps(m, 1, 14, 17.4, 15)
    porch_steps(m, -1, 11.8, 16.45, 21)
    terrace(m)
    return m


# The simple file. It is also the solid shape.
OUTER = [(-84.5, -27.4), (-53.7, -27.4), (-53.7, -19), (-25.6, -19), (-25.6, -25.7), (-19.2, -25.7), (-19.2, -37.5), (19.2, -37.5), (19.2, -25.7), (25.6, -25.7),
         (25.6, -19), (63.4, -19), (63.4, -8.8), *arc(APSE, 0, ROUND + .15, -62, 0, 4)]


def under(m, a, b):
    """The underside of a ramp between two lines. The ground is lower in places, and people would walk in below it."""
    a, b = (line - [0, .1, 0] for line in (a, b))
    m.add(STEP, np.concatenate([np.stack([a[:-1], b[1:], a[1:]], 1), np.stack([a[:-1], b[:-1], b[1:]], 1)]))


def simple():
    m, half = Model(MATERIALS), Model(MATERIALS)
    h = half
    flat(m, STONE, s.Polygon(arc(0, 0, 21.2, 0, 315, 7)), 47.3)
    line = [(-84.3, -17.1)] + [(-84.3, -27.4)] + OUTER[1:]
    band(h, STONE, line, [(.1, DEPTH), (0, 33.6), (.9, 34.4)])
    band(h, PALE, line, [(.9, 34.4), (0, 34.8), (0, 46.6), (1, 47.4), (-.1, TOP)])
    # The west porches. Each pair of columns is one block.
    band(h, STONE, [(WEST, 0), (WEST, -17.1), (-84.3, -17.1)], [(0, LOW), (0, 33.6), (.9, 34.4), (.1, 34.7), (.1, 35.95)])
    band(h, PALE, [(-86, 0), (-86, -10.65), (-84, -10.65)], [(0, HIGH), (0, 46.6), (1, 47.4), (0, TOP)])
    for y in (3.06, 9.18, 15.3):
        box(h, SOFT, -86.2, -85.3, -y - 1.35, -y + 1.35, FLOOR - .2, LOW, (0, 1))
        if y < 12:
            box(h, SOFT, -86.1, -85.3, -y - 1.3, -y + 1.3, 35.9, HIGH, (0, 1))
    for z0, z1, name, end in ((FLOOR - .2, LOW, STONE, -17.1), (35.95, HIGH, PALE, -13.4)):
        band(h, name, [(BACK, 0), (BACK, -HALL), (WING, -HALL), (WING, end)], [(0, DEPTH if z0 < 30 else z0), (0, z1)])
        shape = s.box(WING - .1, -HALL, BACK, 0)
        flat(h, name, shape | s.box(WEST + .1, end, WING, 0), z1, False)
        flat(h, STEP if z0 < 30 else PALE, shape | s.box(-87.05 if z0 < 30 else WEST, -17.1, WING, 0), FLOOR if z0 < 30 else 35.95)
    quad(h, PALE, at(-84.3, -13.4, 35.9), at(-84.3, -17.1, 35.9), at(-84.3, -17.1, HIGH), at(-84.3, -13.4, HIGH), (-1, 0, 0))
    quad(h, DOOR, at(BACK - .05, 0, FLOOR), at(BACK - .05, -1.85, FLOOR), at(BACK - .05, -1.85, 28.4), at(BACK - .05, 0, 28.4), (-1, 0, 0))
    quad(h, GLASS, at(BACK - .05, 0, 36.4), at(BACK - .05, -1.85, 36.4), at(BACK - .05, -1.85, 43.8), at(BACK - .05, 0, 43.8), (-1, 0, 0))
    # The steps are ramps here.
    low = [(-101, 0), (-101, -23.2), (-84.3, -23.2)]
    high = [(-93.8, 0), (-93.8, -19.5), (-84.3, -19.5)]
    rows = [np.array([at(*p, z) for p in line]) for line, z in ((low, DEPTH), (low, 16.35), (high, 18.1))]
    for a, b in zip(rows, rows[1:]):
        h.add(STEP, np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)]))
    under(h, a, b)
    flat(h, STEP, s.box(-93.8, -19.5, -84.3, 0).difference(s.box(-91.2, -17.1, -84.3, 0)), 18.1)
    quad(h, STEP, at(-91.2, 0, 18.1), at(-91.2, -17.1, 18.1), at(-87.05, -17.1, FLOOR), at(-87.05, 0, FLOOR), (-1, 0, 1))
    flat(h, STEP, s.box(-93.8, -19.5, -84.3, 0), 18, False)
    box(h, STONE, -91.2, -84.3, -19.4, -17.1, 18, 21)
    # The round porch, with its columns, its stepped roof and the wall behind it.
    ring = arc(0, -PORCH, 7.1, 194, 346, 8)
    band(h, STONE, ring, [(0, LOW), (0, 33.7), (.6, 34.4), (-.1, 35.9), (-.7, 36.2), (-4, 37.8)])
    flat(h, STONE, s.Polygon(ring), LOW, False)
    for x, y in [(q * x, -y) for q in (-1, 1) for x, y in RING + [(6.35, 37.9)]]:
        box(h, SOFT, x - .58, x + .58, y - .58, y + .58, FLOOR - .2, LOW, (0, 1))
    quad(h, DOOR, at(-1.6, -37.6, FLOOR), at(1.6, -37.6, FLOOR), at(1.6, -37.6, 27), at(-1.6, -37.6, 27), (0, -1, 0))
    quad(h, GLASS, at(-1.85, -37.55, 38), at(1.85, -37.55, 38), at(1.85, -37.55, 43.9), at(-1.85, -37.55, 43.9), (0, -1, 0))
    # The windows. The niches of the upper storey are a little darker than the wall.
    for a, b in zip(SIDE, SIDE[1:]):
        x, y = (np.array(a) + b) / 2
        if y in (-18.7, -28.75, -37.2, -20.45, -26.8, -26.9, -11.15) or a == SIDE[-7]:
            f = Face(h, a, b)
            c = f.size / 2 if y != -26.9 else 7.4
            d = {-26.8: .65, -26.9: .55, -18.7: .35, -37.2: .35}.get(round(y, 2), .45)
            wide, z0, z1 = (.8, 24, 27.5) if y in (-20.45, -26.8) else (1.4, 24.4, 30.4)
            f.relief(GLASS, s.box(c - wide, z0, c + wide, z1), d, d, "none")
            dark = y in (-20.45, -26.8, -26.9) or a == SIDE[-7]
            f.relief(GLASS, s.box(c - .9, *((38.4,) if dark else (35.8,)), c + .9, 41.9 if dark else 37.3), d, d, "none")
    # A pair of pilasters is one flat strip.
    for a, b in zip(SIDE, SIDE[1:]):
        x, y = (np.array(a) + b) / 2
        if any(abs(k[1] - y) < .02 and (abs(k[0] - x) < .02 or abs(x) < 26 and abs(k[0] - abs(x)) < .02) for k in PAIRS):
            f = Face(h, a, b)
            for z0, z1, name in ((PLINTH, LOW, STONE), (FOOT, HIGH, PALE)):
                f.box(name, .35, f.size - .35, z0, z1, -.6, .28, (0, 1, 4))
    simple_roofs(h)
    mirrored(m, h)
    for f, half_, apex in ((Face(m, (-86, 10.65), (-86, -10.65)), 11.55, 52.75), (Face(m, (-9.1, -37.5), (9.1, -37.5)), 10, 52.5), (Face(m, (9.1, 37.5), (-9.1, 37.5)), 10, 52.5)):
        c = f.size / 2
        m.hexa(PALE, [f.at(x, z, d) for d in (-1, .9) for x, z in ((c - half_, TOP - .1), (c + half_, TOP - .1), (c + .1, apex), (c - .1, apex))], (0,))
    x = APSE + ROUND + .2
    for z0, z1 in ((24.4, 30.4), (37, 41.2)):
        quad(m, GLASS, at(x, -1.3, z0), at(x, 1.3, z0), at(x, 1.3, z1), at(x, -1.3, z1), (1, 0, 0))
    for sign, r, z in ((1, 14.1, 17.45), (-1, 11.8, 16.4)):
        a, b = (7, 173) if sign > 0 else (187, 353)
        p, q = (np.array([at(*k, h_) for k in arc(0, sign * PORCH, r_, a, b, 8)]) for r_, h_ in ((r, z), (7.45, FLOOR)))
        m.add(STEP, np.concatenate([np.stack([p[:-1], p[1:], q[1:]], 1), np.stack([p[:-1], q[1:], q[:-1]], 1)]))
        under(m, p, q)
        flat(m, STEP, s.Polygon([*arc(0, sign * PORCH, 7.45, a, b, 8)]), FLOOR)
        band(m, STEP, arc(0, sign * PORCH, r, a, b, 8), [(0, DEPTH), (0, z)])
    for r, a, b in ((12.75, 222, 318), (12.35, 318, 222)):
        band(m, STONE, arc(0, -PORCH, r, a, b, 6), [(0, DEPTH), (0, 18.3)])
    flat(m, STONE, s.Polygon(arc(0, -PORCH, 12.75, 222, 318, 6) + arc(0, -PORCH, 12.35, 318, 222, 6)), 18.3)
    return m


def simple_roofs(m):
    fan = arc(APSE, 0, SPAN, -90, 0, 3)
    flat(m, LEAD, s.box(-85.2, -9, -20, 0), slope)
    flat(m, LEAD, s.box(20, -SPAN, APSE, 0), slope)
    for a, b in zip(fan, fan[1:]):
        quad(m, LEAD, at(APSE, 0, RIDGE), at(*a, EAVES), at(*b, EAVES), at(*b, EAVES), (0, 0, 1))
    for q in (-1, 1):
        quad(m, LEAD, at(0, -18, RIDGE), at(0, -37, RIDGE), at(q * SPAN, -37, EAVES), at(q * SPAN, -18, EAVES), (0, 0, 1))
        k = 24.6
        quad(m, LEAD, at(q * SPAN, -SPAN, 53.2), at(q * k, -SPAN, 47.8), at(q * k, -k, 47.8), at(q * k, -k, 47.8), (0, 0, 1))
        quad(m, LEAD, at(q * SPAN, -SPAN, 53.2), at(q * SPAN, -k, 47.8), at(q * k, -k, 47.8), at(q * k, -k, 47.8), (0, 0, 1))
    wells = [s.box(-53, -17.6, -24.6, -SPAN), s.box(24.6, -17.6, 61.8, -SPAN), s.box(-17.2, -35.9, -SPAN, -24.6), s.box(SPAN, -35.9, 17.2, -24.6)]
    for shape in wells:
        band(m, PALE, np.array(s.geometry.polygon.orient(shape, -1).exterior.coords)[:-1], [(0, WELL), (0, TOP)], True)
        flat(m, LEAD, shape, WELL)
    for a, b in (((-85, -9), (-20, -9)), ((20, -SPAN), (APSE, -SPAN)), ((-SPAN, -20), (-SPAN, -37)), ((SPAN, -37), (SPAN, -20))):
        band(m, PALE, [a, b], [(0, TOP), (0, EAVES)])
    whole = s.Polygon([(-84.3, 0), (-84.3, -27.4), *OUTER[1:]]) | s.box(-86, -10.65, -84, 0)
    raised = s.union_all(wells + [s.box(-85.2, -9, -20, 0), s.box(20, -SPAN, APSE, 0), s.Polygon([(APSE, 0), *fan]), s.box(-SPAN, -37, SPAN, 0), s.box(-24.6, -24.6, 24.6, 0)])
    flat(m, STONE, whole.difference(raised), TOP)


here = Path(__file__).resolve()
POINT = np.array([532055, 181143])
model = full()
print({k: sum(map(len, v)) for k, v in model.tris.items()})
finish(model, POINT, here.with_suffix(".glb"), {SOFT: 50})
finish(simple(), POINT, here.with_name("st-pauls-cathedral-far.glb"), {})
