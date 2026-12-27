"""Victoria station: the red brick and stone front in the west, the white stone front in the east, the canopy before them,
the four ridges over the western concourse, the two arched roofs over platforms 1 to 8 and the offices in Wilton Road.
The offices on the island north of the bus station belong to the same outlines, so they are here too.

c goes from west to east along the front, l goes back from it to the south, z is the height above the sea, all in metres.
The survey gives every roof, OSM the outlines. Photos 01, 03 and 13, fitted to the survey, give the two fronts and the
canopy. Photos 09 to 12 give the inside."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 4.1                                 # y = 0 of the model
STONE, BRICK, SLATE, ROOF, NAVY, GLASS, PAVING, TAN = "stone", "brick", "slate", "roof", "navy", "glass", "paving", "tan"
MATERIALS = {STONE: (0xDDD6C9, 0, .85), BRICK: (0x94685A, 0, .9), SLATE: (0x4A4D4E, 0, .85), ROOF: (0x8F9290, .1, .7),
             NAVY: (0x252D40, .1, .6), GLASS: (0x8FA2AB, .1, .12), PAVING: (0xBCAF9F, 0, .75), TAN: (0xAE9B77, 0, .85)}

START = np.array([-35.88, 58.44])           # c = 0, l = 0, the west end of the canopy in OSM
BACK = np.array([-41.38, -95.19]) / np.hypot(41.38, 95.19)
RIGHT_ = np.array([-BACK[1], BACK[0]])
BASE = 0.                                   # 4 m below the street, under the lowest ground

FACE = 13.2                                 # the west front
REAR = 30.5
PARTY = 65.4                                # the wall between the two stations
GATE = 57.5                                 # the ticket gates of the western concourse
WEST_END = 118.3
SHEDS = [(85, 17.5, 143.2), (124.8, 37.5, 142.3)]           # the ridge and both ends of each arched roof
RAFT, DECK = 108, 9.7                       # the car park over the tracks reaches into the first arched roof
BED, PLATFORM, RAILS = 4.4, 5.4, 64
# People walk on the simple file. The viewer cuts its walls into level strips, so the top of a long wall can be missing, and a
# rise of .5 to .6 m neither stops people nor lets them step up. There the edges of the floors rise this much.
LIP = .35

# The four ridges over the western concourse, as (c, z). The steps are the feet of the glazed lanterns.
RIDGES = [[(-6.6, 15.9), (-4.6, 16.8), (-4.4, 17.5), (-.2, 20.3), (3.7, 17.8), (3.9, 16.9), (9.1, 14.4)],
          [(9.1, 14.4), (14, 16.8), (14.2, 17.6), (18.2, 19.9), (22, 17.7), (22.2, 16.4), (26.7, 14.4)],
          [(26.7, 14.4), (31, 16.7), (31.2, 17.6), (35, 19.7), (38.8, 17.8), (39, 16.6), (43.8, 14.4)],
          [(43.8, 14.4), (49, 17.6), (49.2, 18.4), (53.2, 21.4), (57.3, 18.7), (57.5, 17.6), (PARTY, 14.4)]]
# Half an arched roof, as (distance from the ridge, z). The last two pieces are the raised lantern.
ARCH = [(19.7, 14.8), (17.6, 16.3), (15.6, 18), (13.4, 20.2), (11, 21.2), (8, 22.3), (6.8, 22.7), (6.7, 23.3), (5, 23.3), (0, 25.5)]
ARCH_SKIN = [ROOF, ROOF, ROOF, GLASS, ROOF, ROOF, ROOF, ROOF, GLASS]
# The canopy: its front edge at both ends, its back, and the columns.
EDGE = [(-2, -4.5), (63.3, -5.4)]
COLUMNS = [-1.6, 20.7, 41.8, 62.9]
# The street side of the eastern range, from the wall beside the canopy round to Wilton Road. 1.4 m inside the outline.
CHAMFER = [(65.7, -5.4), (97.8, -6.5), (115, -7.4), (157.9, 35.4)]


def at(c, l, z):
    e, n = START + c * RIGHT_ + l * BACK
    return np.array([e, z - LEVEL, -n])


def en(c, l):
    return tuple(START + c * RIGHT_ + l * BACK)


def way(c, l, z=0):
    return at(c, l, z) - at(0, 0, 0)


UP, DOWN, EAST, WEST, SOUTH, NORTH = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def tri(m, name, a, b, c, look):
    f = np.array([a, b, c])
    m.add(name, f if np.dot(np.cross(b - a, c - a), look) > 0 else f[::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def both(m, name, left, right, look):
    strip(m, name, left, right, look)
    strip(m, name, left, right, -look)


def flat(m, name, c0, c1, l0, l1, z, look=UP):
    quad(m, name, at(c0, l0, z), at(c1, l0, z), at(c1, l1, z), at(c0, l1, z), look)


def box(m, name, c0, c1, l0, l1, z0, z1, skip=()):
    m.hexa(name, [at(c, l, z) for z in (z0, z1) for c, l in ((c0, l0), (c1, l0), (c1, l1), (c0, l1))], skip)


def upright(m, name, c, l0, l1, z0, z1, look):
    """A wall that runs back from the front."""
    quad(m, name, at(c, l0, z0), at(c, l1, z0), at(c, l1, z1), at(c, l0, z1), look)


def facing(m, name, c0, c1, l, z0, z1, look):
    """A wall that runs along the front."""
    quad(m, name, at(c0, l, z0), at(c1, l, z0), at(c1, l, z1), at(c0, l, z1), look)


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, UP if abs(along[1]) < .9 else EAST)
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def cylinder(m, name, c, l, z0, z1, r0, r1, sides=8):
    """An upright shaft without ends."""
    turn = np.arange(sides + 1) * 2 * np.pi / sides
    low, high = ([at(c + r * np.cos(t), l + r * np.sin(t), z) for t in turn] for r, z in ((r0, z0), (r1, z1)))
    for k in range(sides):
        t = turn[k] + np.pi / sides
        quad(m, name, low[k], low[k + 1], high[k + 1], high[k], way(np.cos(t), np.sin(t)))


def block(m, name, ring, z0, z1, top=None):
    m.prism(name, [en(*p) for p in ring], z0 - LEVEL, z1 - LEVEL, top)


class Face(Front):
    """A front between two points (c, l), measured from the first one, with heights above the sea."""
    def __init__(self, m, a, b, inside, origin=0):
        super().__init__(m, en(*a), en(*b), en(*inside))
        self.origin = origin

    def at(self, s_, h, d):
        return super().at(s_ - self.origin, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [self.origin, LEVEL], d)


def pane(f, shape, d=.05, frame=.12, wood=STONE, cols=2, rows=2, deep=.12):
    """A window on a wall: glass in a raised frame, with bars."""
    x0, y0, x1, y1 = shape.bounds
    f.relief(GLASS, shape, d, d, "none")
    f.relief(wood, shape.buffer(frame, join_style="mitre").difference(shape), 0, deep)
    bars = [s.box(x0 + (x1 - x0) * k / cols - .05, y0, x0 + (x1 - x0) * k / cols + .05, y1) for k in range(1, cols)]
    bars += [s.box(x0, y0 + (y1 - y0) * k / rows - .05, x1, y0 + (y1 - y0) * k / rows + .05) for k in range(1, rows)]
    for b in bars:
        f.relief(wood, b.intersection(shape), d + .03, d + .03, "none")


def floor(l):
    """The floor lies just above the ground of the map, which rises to the south."""
    return np.interp(l, [-8, 20, 34, 58, RAILS], [4.5, 4.55, 4.75, 5.15, PLATFORM])


# The west front

DOORS_WEST = [(3.4, 2.3, 6.7), (31, 2.6, 7.2), (47, 2.3, 6.7)]              # the middle, half the width and the top
ROWS = [(26.6, .95), (23.75, .95), (20.5, 1), (17.25, 1), (14.1, 1)]        # the middle of each row of windows, and half its height
BAYS = [41.05, 43.95, 46.8, 49.7, 52.5]
WEST_BAYS = [62 - c for c in BAYS]


def door(c, half, top, n=8):
    """A round or flat arched way through a building."""
    t = np.linspace(0, np.pi, n + 1)
    rise = min(half, 1.6)
    return s.Polygon([(c - half, BASE), (c + half, BASE), *zip(c + half * np.cos(t), top - rise + rise * np.sin(t))])


def west_block(m, detail):
    """The hotel part of 1909: brick between a stone middle and two stone corners, all on a stone ground floor."""
    west, east = -3.2, 64.3
    f = Face(m, (0, FACE), (1, FACE), (0, 20))
    back = Face(m, (0, REAR), (1, REAR), (0, 20))
    ways = s.union_all([door(*d, n=8 if detail else 4) for d in DOORS_WEST])
    f.relief(STONE, s.box(west, BASE, east, 12.6).difference(ways), 0, 0, "none")
    # The brick starts above the canopy.
    for x0, x1, name in ((west, 7.9, STONE), (7.9, 22.8, BRICK), (22.8, 39.2, STONE), (39.2, 54.1, BRICK), (54.1, east, STONE)):
        f.relief(name, s.box(x0, 12.6, x1, 28.7), 0, 0, "none")
    back.relief(BRICK, s.box(west, BASE, 25.5, 34.8).union(s.box(37.5, BASE, east, 34.8)).difference(ways), 0, 0, "none")
    back.relief(BRICK, s.box(25.5, BASE, 37.5, 10).difference(ways), 0, 0, "none")
    for c, look, name in ((west, WEST, STONE), (east, EAST, STONE)):
        upright(m, name, c, FACE, REAR, BASE, 28.7, look)
        p = [at(c, l, z) for l, z in ((FACE, 28.7), (16, 35), (20, 36.4), (24, 35), (REAR, 34.8), (REAR, 28.7))]
        for a, b in zip(p[1:], p[2:]):
            tri(m, name, p[0], a, b, look)
    # The ways through the ground floor.
    for c, half, top in DOORS_WEST:
        flat(m, PAVING, c - half, c + half, FACE, REAR, floor(FACE))
        ring = np.array(door(c, half, top, 8 if detail else 4).exterior.coords)[1:]
        for a, b in zip(ring, ring[1:]):
            middle = np.array([c, 5.5]) - (a + b) / 2
            quad(m, STONE, at(a[0], FACE, a[1]), at(b[0], FACE, b[1]), at(b[0], REAR, b[1]), at(a[0], REAR, a[1]), way(middle[0], 0, middle[1]))
    # The main roof, with the higher roofs of the middle and the corners.
    lines = [(FACE, 28.7), (16, 35), (20, 36.4), (24, 35), (REAR, 34.8)]
    for (l0, z0), (l1, z1), name in zip(lines, lines[1:], (SLATE, SLATE, SLATE, ROOF)):
        quad(m, name, at(west, l0, z0), at(east, l0, z0), at(east, l1, z1), at(west, l1, z1), UP + .3 * NORTH)
    for low, high in (((25, 36.6, 14.2, 21), (26.3, 35.2, 15.4, 18.8, 39.2)), ((54.9, 63, 14, 25), (56.4, 61.3, 16, 19.5, 38.4)),
                      ((-1.3, 7.1, 14, 25), (.4, 5.3, 16, 19.5, 38.4))):
        a = [at(c, l, 28.6 if l < 20 else 34.5) for c, l in ((low[0], low[2]), (low[1], low[2]), (low[1], low[3]), (low[0], low[3]))]
        b = [at(c, l, high[4]) for c, l in ((high[0], high[2]), (high[1], high[2]), (high[1], high[3]), (high[0], high[3]))]
        for k, look in enumerate((NORTH, EAST, SOUTH, WEST)):
            quad(m, SLATE, a[k], a[k - 3], b[k - 3], b[k], look)
        quad(m, ROOF, *b, UP)
    # The back of the middle reaches further out, over the concourse.
    block(m, BRICK, [(25.5, REAR), (37.5, REAR), (37.5, 34), (25.5, 34)], 10, 34.9, ROOF)
    flat(m, TAN, 25.5, 37.5, REAR, 34, 10, DOWN)
    # The narrow wing towards the Grosvenor Hotel.
    block(m, BRICK, [(-7.2, 19), (west, 19), (west, 26.6), (-7, 26.6)], BASE, 29.2, ROOF)
    block(m, BRICK, [(-7.3, 10.5), (west, 10.5), (west, 19), (-7.2, 19)], BASE, 12.8, ROOF)
    block(m, BRICK, [(-7, 26.6), (west, 26.6), (west, REAR), (-7, REAR)], BASE, 12.6, ROOF)
    # The gables: a round one on each corner and the high one with the clock.
    for c in (3.55, 58.5):
        n = 12 if detail else 6
        t = np.linspace(0, np.pi, n + 1)
        shape = s.Polygon(zip(c + 4.2 * np.cos(t), 28.7 + 4.2 * np.sin(t)))
        f.relief(STONE, shape, -1.6, .25, "all" if detail else "none")
        if detail:
            f.relief(STONE, shape.difference(shape.buffer(-.55)), .25, .6)
            for k in (-1, 0, 1):
                pane(f, s.box(c + k * 1.15 - .42, 29.3, c + k * 1.15 + .42, 30.9 + (.4 if k == 0 else 0)), .3, .1, deep=.38)
        else:
            quad(m, SLATE, at(c - 3, FACE, 31.7), at(c + 3, FACE, 31.7), at(c + 3, 16, 33), at(c - 3, 16, 33), UP)
    gable = s.Polygon([(25.2, 28.7), (36.8, 28.7), (36.4, 30.2), (34.6, 31.8), (34.4, 33.9), (31, 36.2), (27.6, 33.9), (27.4, 31.8), (25.6, 30.2)])
    f.relief(STONE, gable, -1.4, .35, "all")
    clock(m, f, detail)
    # The chimneys. Photo 01 gives their places, the survey their depth.
    for c in (62.4, 54.4, 50.5, 42.2, 38.3, 23, 18.9, 10.6, 6.7, -1.4):
        box(m, STONE, c - .75, c + .75, 15.6, 17, 30, 38.6, (0,))
        if detail:
            box(m, STONE, c - .95, c + .95, 15.4, 17.2, 37.6, 38.1)
            box(m, BRICK, c - .55, c + .55, 15.8, 16.8, 38.6, 39.3, (0,))
    if not detail:
        f.box(STONE, west, east, 28.2, 28.9, 0, .6, (3, 5))
        far_windows(f, back)
        return
    f.cornice(STONE, west - .3, east + .3, 27.6, 28.8, .75)
    for x0, x1, h, deep in ((west, east, 12.3, .35), (west, east, 7.75, .25), (west, east, 11, .2), (22.8, 39.2, 25.4, .2)):
        f.box(STONE, x0, x1, h, h + .35, 0, deep, (3, 5))
    for c in BAYS + WEST_BAYS:
        for k, (h, half) in enumerate(ROWS):
            pane(f, s.box(c - .6, h - half, c + .6, h + half), .05, .22, deep=.14)
            if k == 3:
                f.gable(STONE, c - 1.05, c + 1.05, h + 1.35, .65, 0, .35)
            elif k == 2:
                f.gable(STONE, c - .95, c + .95, h + 1.25, .5, 0, .28, True)
    # Stone bands across the brick.
    for x0, x1 in ((7.9, 22.8), (39.2, 54.1)):
        f.box(STONE, x0, x1, 25.05, 25.3, 0, .1, (3, 5))
        f.box(STONE, x0, x1, 15.55, 15.85, 0, .12, (3, 5))
    for k, c in enumerate(BAYS + WEST_BAYS):
        dormer(m, c, k % 2)
    # The stone corners, with columns between their windows.
    for middle in (3.55, 58.5):
        for x in (middle - 4, middle + 4):
            for h in np.arange(12.9, 27.2, 1.3):
                f.box(STONE, x - .7, x + .7, h, h + .95, 0, .16, (0, 3))
        for q in (-1.85, 0, 1.85):
            for h, half in ROWS:
                pane(f, s.box(middle + q - .55, h - half, middle + q + .55, h + half), .05, .12)
        for q in (-.92, .92):
            f.lathe(STONE, middle + q, .12, [(.34, 18.7), (.26, 19), (.24, 24.8), (.4, 25.3)], 6, half=True)
        f.box(STONE, middle - 2.9, middle + 2.9, 18.2, 18.7, 0, .5, (3,))
        f.box(STONE, middle - 2.9, middle + 2.9, 25.3, 25.6, 0, .45, (0,))
    # The stone middle, with its bay window and the arched window above it.
    for x in (23.6, 38.4, 27.4, 34.6):
        for h in np.arange(12.9, 27.2, 1.3):
            f.box(STONE, x - .7, x + .7, h, h + .95, 0, .16, (0, 3))
    for c in (25.6, 36.4):
        for h, half in ROWS:
            pane(f, s.box(c - .55, h - half, c + .55, h + half), .05, .14)
    f.box(STONE, 28.9, 33.1, 15.6, 23.2, 0, 1)
    for h in (17.3, 20.6):
        for q in (-1.25, 0, 1.25):
            f.relief(GLASS, s.box(31 + q - .45, h - .95, 31 + q + .45, h + .95), 1.04, 1.04, "none")
            f.relief(STONE, s.box(31 + q - .05, h - .95, 31 + q + .05, h + .95), 1.08, 1.08, "none")
    f.box(STONE, 28.6, 33.4, 23.2, 23.6, 0, 1.25)
    f.box(STONE, 28.6, 33.4, 18.8, 19.1, 1, 1.15)
    pane(f, f.opening(31, 1.6, 23.9, 26.9, True, 8), .06, .4, cols=3)
    # The first floor above the ways in, under the canopy.
    for c in [2.2, 4.7, 9.9, 11.8, 16, 18, 22, 24, 27.6, 29.8, 32.2, 34.4, 38, 40, 44, 46, 50, 52, 56, 58.2, 60.4]:
        half = 1 if c < 5 else .7
        pane(f, s.box(c - half, 8.35, c + half, 10.55), .05, .15, NAVY, 2, 3)
    # Shops of dark glass on the ground floor.
    for x0, x1 in ((7, 23), (36, 43.5), (51.5, 62)):
        box(m, GLASS, x0, x1, 9.4, FACE, BASE, 7.5, (0, 4))
        box(m, NAVY, x0 - .1, x1 + .1, 9.3, FACE, 7.3, 7.6, (4,))
        for x in np.linspace(x0, x1, round((x1 - x0) / 2.4) + 1):
            box(m, NAVY, x - .08, x + .08, 9.3, 9.45, 4, 7.4, (0, 1, 4))
    link = Face(m, (-7.2, 19), (west, 19), (-5, 22), -7.2)
    link.origin = -7.2
    for h, half in ROWS:
        pane(link, s.box(-6, h - half, -4.8, h + half), .05, .15)
    for c, half, top in DOORS_WEST:
        shape = door(c, half, top)
        f.relief(STONE, shape.buffer(.4, join_style="mitre").difference(shape), 0, .3)
    for c in np.arange(6, 62, 4.6):
        if min(abs(c - x) for x in (31, 3.4)) > 4:
            pane(back, s.box(c - .7, 8.6, c + .7, 11), .05, .3, cols=2, rows=3)
            pane(back, s.box(c - .6, 22, c + .6, 24), .05, .15)
            pane(back, s.box(c - .6, 26, c + .6, 28), .05, .15)


def far_windows(f, back):
    """The rows of windows as dark bands, so that the front keeps its colour from afar."""
    for k, (x0, x1) in enumerate(((8.4, 22.4), (39.6, 53.6))):
        for c in np.linspace(x0, x1, 6)[:-1] + 1.4:
            f.relief(GLASS, s.box(c - .6, 13.2, c + .6, 27.6), .05, .05, "none")
    for c in (1.7, 3.55, 5.4, 25.6, 31, 36.4, 56.65, 58.5, 60.35):
        f.relief(GLASS, s.box(c - .55, 13.2, c + .55, 27.4), .05, .05, "none")


def clock(m, f, detail):
    n = 20 if detail else 8
    disc = s.Point(31, 31.7).buffer(1.5, quad_segs=n // 4)
    f.relief(STONE, disc, .4, .4, "none")
    f.relief(NAVY, disc.difference(disc.buffer(-.22)), .45, .45, "none")
    if not detail:
        return
    f.relief(STONE, disc.buffer(.35).difference(disc), .35, .65)
    for k in range(12):
        t = np.pi * k / 6
        a, b = (np.array([31 + r * np.cos(t), 31.7 + r * np.sin(t)]) for r in (.95, 1.25))
        f.relief(NAVY, s.LineString([a, b]).buffer(.05, cap_style="flat"), .47, .47, "none")
    for t, r in ((2.2, .75), (.5, 1.15)):
        f.relief(NAVY, s.LineString([(31, 31.7), (31 + r * np.cos(t), 31.7 + r * np.sin(t))]).buffer(.07, cap_style="flat"), .49, .49, "none")
    for q in (-1, 1):                       # scrolls and figures beside the clock
        f.relief(STONE, s.Point(31 + q * 4.3, 29.9).buffer(1, quad_segs=2), .35, .7)
        f.bump(STONE, 31 + q * 3.1, 32.6, .8, .35)
        f.bump(STONE, 31 + q * 3.1, 34, .45, .35)
    gable = s.Polygon([(26.9, 33.7), (31, 36.5), (35.1, 33.7), (35.1, 33.2), (31, 35.9), (26.9, 33.2)])
    f.relief(STONE, gable, -.8, .8)


def dormer(m, c, round_):
    """Two windows above each other in the slates."""
    f = Face(m, (0, FACE), (1, FACE), (0, 20))
    f.box(STONE, c - .85, c + .85, 28.8, 31.1, -1.6, -.1, (0, 5))
    f.relief(GLASS, s.box(c - .5, 29.05, c + .5, 30.8), -.05, -.05, "none")
    f.relief(STONE, s.box(c - .05, 29.05, c + .05, 30.8), -.02, -.02, "none")
    f.gable(STONE, c - 1.05, c + 1.05, 31.05, .65, -2, .1, bool(round_))
    f.box(STONE, c - .7, c + .7, 32, 33.6, -3, -1.8, (0, 5))
    f.relief(GLASS, s.box(c - .5, 32.2, c + .5, 33.4), -1.75, -1.75, "none")


# The canopy

def canopy(m, detail):
    """Three glazed hipped roofs behind a deep white edge, on blue columns."""
    front = lambda c: np.interp(c, [EDGE[0][0], EDGE[1][0]], [EDGE[0][1], EDGE[1][1]])
    ends = [EDGE[0][0], 20.7, 41.8, EDGE[1][0]]
    for c0, c1 in zip(ends, ends[1:]):
        low = [(c0, front(c0) + .3), (c1, front(c1) + .3), (c1, FACE), (c0, FACE)]
        high = [(c0 + 5.2, .8), (c1 - 5.2, .8), (c1 - 5.2, 5.6), (c0 + 5.2, 5.6)]
        for up, look in ((0, UP), (-.12, DOWN)):
            if not detail and look is DOWN:
                quad(m, GLASS, *[at(*p, 12.3) for p in low], DOWN)
                continue
            for k in range(4):
                (a, b), (p, q) = (low[k], low[k - 3]), (high[k], high[k - 3])
                n = (1 if not detail else 14 if k % 2 == 0 else 10)
                for j in range(n):
                    e = lambda x, y, r: tuple(np.array(x) + (np.array(y) - x) * r)
                    name = ROOF if j % 2 == 0 and detail else GLASS if detail else ROOF
                    quad(m, name, at(*e(a, b, j / n), 12.5 + up), at(*e(a, b, (j + 1) / n), 12.5 + up),
                         at(*e(p, q, (j + 1) / n), 15.2 + up), at(*e(p, q, j / n), 15.2 + up), look)
            quad(m, ROOF, *[at(*p, 15.2 + up) for p in high], look)
        if detail:
            # Dark iron trusses under the glass.
            for l in (0, 6.5):
                bar(m, NAVY, at(c0, l, 11.3), at(c1, l, 11.3), .18)
                bar(m, NAVY, at(c0, l, 12.3), at(c0 + 5.2, l, 14.7), .16)
                bar(m, NAVY, at(c0 + 5.2, l, 14.7), at(c1 - 5.2, l, 14.7), .16)
                bar(m, NAVY, at(c1 - 5.2, l, 14.7), at(c1, l, 12.3), .16)
                xs = np.linspace(c0, c1, 9)
                for k, (a, b) in enumerate(zip(xs, xs[1:])):
                    top = lambda c: min(14.7, 12.3 + min(c - c0, c1 - c) / 5.2 * 2.4)
                    bar(m, NAVY, at(a, l, 11.3 if k % 2 else top(a)), at(b, l, top(b) if k % 2 else 11.3), .12, 3)
    n = 8 if detail else 3
    f = Face(m, EDGE[0], EDGE[1], (30, 5), -EDGE[0][0])
    f.origin = EDGE[0][0]
    side = Face(m, EDGE[0], (EDGE[0][0], FACE), (30, 5), EDGE[0][1])
    side.origin = EDGE[0][1]
    fringe(f, ends, detail, n)
    fringe(side, [EDGE[0][1], FACE], detail, n)
    for c in COLUMNS[:3]:
        column(m, c, front(c) + .4, detail)


def fringe(f, ends, detail, n):
    """The white edge: a dark cornice, a plain band and pierced boards that curve down to the columns."""
    x0, x1 = ends[0], ends[-1]
    f.box(NAVY, x0 - .25, x1, 12.5, 13, -.35, .3)
    f.box(STONE, x0, x1, 11.6, 12.5, -.25, .05, (0, 1))
    if detail:
        f.box(NAVY, x0, x1, 11.5, 11.62, -.25, .12)
    for a, b in zip(ends, ends[1:]):
        t = np.linspace(0, 1, n + 1)
        reach = min(6, (b - a) / 3)
        low = lambda q: 8.7 + 2 * np.sqrt(np.clip(1 - (1 - np.clip(q / reach, 0, 1)) ** 2, 0, 1))
        left = [(a + .35 + reach * q, low(reach * q)) for q in t ** 1.6]
        right = [(b - .35 - reach * q, low(reach * q)) for q in t[::-1] ** 1.6]
        line = left + right
        shape = s.Polygon([(a, 8.7), *line, (b, 8.7), (b, 11.6), (a, 11.6)])
        f.relief(STONE, shape, -.18, 0, "none")
        f.m.add(STONE, back_of(f, shape, -.18))
        if not detail:
            continue
        f.relief(NAVY, s.LineString(line).buffer(.12, cap_style="flat"), -.24, .07)
        for x in np.arange(a + 1, b - .8, .75):
            f.relief(NAVY, s.Polygon([(x - .14, 11.1), (x, 10.86), (x + .14, 11.1), (x, 11.34)]), .03, .03, "none")
        for x in (a, b):
            for k, h in enumerate(np.arange(9, 11.5, .5)):
                f.box(BRICK if k % 2 else STONE, x - .3, x + .3, h, h + .5, 0, .12, (0, 1, 4))


def back_of(f, shape, d):
    """The same flat shape, seen from behind."""
    t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
    v = f.map(np.array(t), d)
    return v if f.flip else v[:, ::-1]


def column(m, c, l, detail):
    if not detail:
        box(m, NAVY, c - .35, c + .35, l - .35, l + .35, BASE, 12.5, (0, 1))
        return
    for z0, z1, r0, r1, name in ((BASE, 4.6, .75, .75, NAVY), (4.6, 5.6, .55, .5, NAVY), (5.6, 6.3, .5, .42, NAVY), (6.3, 6.6, .55, .55, NAVY),
                                 (6.6, 8.3, .4, .36, NAVY), (8.3, 9, .4, .62, NAVY)):
        cylinder(m, name, c, l, z0, z1, r0, r1)
    for t in np.arange(8) * np.pi / 4:      # pale lines on the shaft
        d = np.array([np.cos(t), np.sin(t)])
        p, e = np.array([c, l]) + .4 * d, np.array([-d[1], d[0]]) * .06
        quad(m, STONE, at(*(p - e), 6.7), at(*(p + e), 6.7), at(*(p + e), 8.2), at(*(p - e), 8.2), way(*d))
    box(m, NAVY, c - .34, c + .34, l - .34, l + .34, 9, 12.5, (0, 1))


# The east front and Wilton Road

ARCHWAY = (84.5, 6.5)                       # the middle of the arch and half its width
PAVILIONS = 74.7, 94.3


def archway(n=10):
    """The flat arch of the main way in: photo 03 gives 13 m of width, feet at 7.9 m and the crown at 10.6 m."""
    middle, half = ARCHWAY
    rise = 2.7
    r = (half ** 2 + rise ** 2) / 2 / rise
    x = np.linspace(half, -half, n + 1)
    return s.Polygon([(middle - half, BASE), (middle + half, BASE), *zip(middle + x, 10.6 - r + np.sqrt(r * r - x * x))])


def east_front(m, detail):
    """White stone: an arch with a high parapet between two gables, lower wings, and the offices round the corner."""
    a, b, corner, end = CHAMFER
    f = Face(m, a, b, (80, 5))
    f.origin = a[0]
    inner = 2.2
    arch = archway(10 if detail else 4)
    x0, x1 = 65.7, 97.8
    f.relief(STONE, s.box(x0, BASE, x1, 18).difference(arch), 0, 0, "none")
    f.relief(STONE, s.box(71, 18, 98, 21.9), 0, 0, "none")
    # The arch goes through to the concourse.
    ring = np.array(arch.exterior.coords)[1:-1]
    for p, q in zip(ring, ring[1:]):
        middle = np.array([84.5, 6]) - (p + q) / 2
        quad(m, STONE, at(p[0], -6, p[1]), at(q[0], -6, q[1]), at(q[0], inner, q[1]), at(p[0], inner, p[1]), way(middle[0], 0, middle[1]))
    behind = Face(m, (0, inner), (1, inner), (0, 0))
    behind.relief(STONE, s.box(PARTY, BASE, 118, 17.7).difference(arch), 0, 0, "none")
    flat(m, PAVING, 78, 91, -6.1, inner, 4.52)
    # The high part, whose roof slopes back.
    for c, look in ((71, WEST), (98, EAST)):
        p = [at(c, l, z) for l, z in ((-6, 18), (-6, 21.9), (.5, 21.7), (inner, 18))]
        tri(m, STONE, *p[:3], look)
        tri(m, STONE, p[0], p[2], p[3], look)
    quad(m, ROOF, at(71, -5.6, 21.9), at(98, -6.2, 21.9), at(98, .5, 21.7), at(71, .5, 21.7), UP)
    quad(m, SLATE, at(71, .5, 21.7), at(98, .5, 21.7), at(98, inner, 18.2), at(71, inner, 18.2), SOUTH + UP)
    f.box(STONE, 78, 91, 21.9, 24.4, -1.1, 0, (0,))
    for middle in PAVILIONS:
        f.box(STONE, middle - 3.3, middle + 3.3, 21.4, 22.6, -2.6, 0, (0, 3) if detail else (0,))
        f.pediment(STONE, middle - 3.9, middle + 3.9, 21.5, 2.2, -2.4, .5) if detail else f.gable(STONE, middle - 3.9, middle + 3.9, 21.5, 2.2, -2.4, .5)
    # The wing beside the canopy.
    wing(m, [(65.7, -5.4), (71, -5.6)], 13, detail)
    upright(m, STONE, 65.7, -5.4, inner, BASE, 18, WEST)
    # The wing to the corner and the offices along Wilton Road.
    wing(m, [(97.8, -6.5), corner], 12, detail)
    chamfer(m, corner, end, detail)
    if detail:
        east_detail(m, f, arch)
    else:
        for c in (80.9, 84.2, 87.6):
            f.relief(GLASS, s.box(c - .8, 12.9, c + .8, 16), .05, .05, "none")
        for middle in PAVILIONS:
            f.relief(GLASS, s.box(middle - 1.4, 12.3, middle + 1.4, 17), .05, .05, "none")
            f.relief(GLASS, s.box(middle - 2.4, 4.6, middle + 2.4, 10.6), .05, .05, "none")


def wing(m, line, deep, detail):
    """Two storeys, a parapet and a slate roof with dormers. line runs from west to east."""
    a, b = line
    f = Face(m, a, b, (100, 20))
    f.origin = a[0]
    long = np.hypot(b[0] - a[0], b[1] - a[1])
    x0, x1 = a[0], a[0] + long
    f.relief(STONE, s.box(x0, BASE, x1, 18), 0, 0, "none")
    f.box(STONE, x0, x1, 18, 19.3, -.5, 0, (0,))
    for (d0, z0), (d1, z1), name in zip([(-.5, 19), (-2.6, 21.3), (-6, 21)], [(-2.6, 21.3), (-6, 21), (-8.6, 18)], (SLATE, ROOF, SLATE)):
        quad(m, name, f.at(x0, z0, d0), f.at(x1, z0, d0), f.at(x1, z1, d1), f.at(x0, z1, d1), UP + (f.normal if d0 > -1 else -f.normal if d0 < -5 else 0))
    n = max(1, round(long / 3.7))
    for k in range(n):
        c = x0 + long * (k + .5) / n
        if not detail:
            f.relief(GLASS, s.box(c - .7, 12.7, c + .7, 16.2), .05, .05, "none")
            continue
        pane(f, s.box(c - .7, 13, c + .7, 16.1), .05, .25, cols=2, rows=3, deep=.16)
        f.gable(STONE, c - 1.1, c + 1.1, 16.6, .5, 0, .3)
        pane(f, s.box(c - .6, 9, c + .6, 11), .05, .2)
        pane(f, s.box(c - 1.2, 4.8, c + 1.2, 7.7), .05, .12, NAVY, 2, 1)
        f.box(SLATE, c - .8, c + .8, 19.2, 21, -2.2, -.7, (0, 5))
        f.relief(GLASS, s.box(c - .5, 19.5, c + .5, 20.7), -.66, -.66, "none")
        f.gable(STONE, c - .95, c + .95, 21, .4, -2.2, -.6, True)
    if detail:
        f.cornice(STONE, x0 - .1, x1 + .1, 17.3, 18.1, .6)
        f.box(STONE, x0, x1, 12, 12.3, 0, .2, (3, 5))
        f.box(STONE, x0, x1, 8.2, 8.5, 0, .2, (3, 5))


def east_detail(m, f, arch):
    f.cornice(STONE, 71, 98, 17.2, 18.2, .7)
    f.box(STONE, 77.8, 91.2, 21.6, 22, 0, .4)
    f.box(STONE, 78, 91, 24.1, 24.5, -1.2, .2)
    f.relief(STONE, s.box(79.2, 22.4, 89.8, 23.8).difference(s.box(79.4, 22.6, 89.6, 23.6)), 0, .08)
    f.box(STONE, 71, 98, 12, 12.35, 0, .3)
    ring = arch.buffer(.8, join_style="mitre").difference(arch).intersection(s.box(70, 7.9, 99, 14))
    f.relief(STONE, ring, 0, .22)
    f.box(STONE, 83.9, 85.1, 10.4, 12.2, 0, .6)                     # the keystone, with the arms as plain lumps
    for q, h, r in ((-1.3, 11, .8), (1.3, 11, .8), (0, 11.9, .9), (0, 12.9, .4)):
        f.bump(STONE, 84.5 + q, h, r, .2, .5)
    for c in (80.9, 84.2, 87.6):
        pane(f, s.box(c - .8, 12.9, c + .8, 16), .05, .3, NAVY, 2, 3)
        pane(f, s.box(c - .45, 19.2, c + .45, 20.4), .05, .2)
    f.row(STONE, 78, 91, 1, .3, 16.6, 17.2, 0, .5)
    for x in np.arange(5, 21, 1.2):                                 # the joints of the big blocks beside the arch
        for c in (77.4, 91.6):
            f.box(STONE, c - .4, c + .4, x, x + .85, 0, .16, (0, 3))
    for middle in PAVILIONS:
        # A round window under the pediment, a window between two columns, and a shop below.
        pane(f, f.opening(middle, 1.7, 18.4, 21, True, 8), .06, .35, cols=3)
        f.relief(GLASS, f.opening(middle, 1.15, 12.6, 17, True, 8), .06, .06, "none")
        for q in (-1.75, 1.75):
            f.lathe(STONE, middle + q, .3, [(.45, 12.4), (.34, 12.8), (.3, 16.2), (.5, 16.8)], 8, half=True)
            f.bump(STONE, middle + q * 1.55, 20, .6, .1, .5)
            f.bump(STONE, middle + q * 1.55, 21, .35, .1, .4)
            f.box(STONE, middle + q - .5, middle + q + .5, 11.3, 12.4, 0, .7)
        f.box(STONE, middle - 2.5, middle + 2.5, 16.8, 17.3, 0, .7)
        pane(f, s.box(middle - 1.85, 4.8, middle + 1.85, 10.6), .05, .2, NAVY, 3, 2)


def chamfer(m, corner, end, detail):
    """The offices along Wilton Road: high to the first third, then two storeys lower."""
    f = Face(m, corner, end, (110, 20))
    long = np.hypot(end[0] - corner[0], end[1] - corner[1])
    f.origin = 0
    turn = 26.5                             # where the survey shows the step
    f.relief(STONE, s.box(0, BASE, turn, 18), 0, 0, "none")
    f.relief(STONE, s.box(turn, BASE, long, 16.4), 0, 0, "none")
    f.box(STONE, 0, turn, 18, 19.2, -.5, 0, (0,))
    f.box(STONE, turn, long, 16.4, 17.2, -.5, 0, (0,))
    def slope(x0, x1, lines):
        for (d0, z0), (d1, z1), name in zip(lines, lines[1:], (SLATE, ROOF, SLATE)):
            quad(m, name, f.at(x0, z0, d0), f.at(x1, z0, d0), f.at(x1, z1, d1), f.at(x0, z1, d1), UP + (f.normal if d0 > -1 else -f.normal if d0 < -5 else 0))
        for x, look in ((x0, -1), (x1, 1)):
            p = [f.at(x, z, d) for d, z in ((0, 15), *lines, (lines[-1][0], 15))]
            along = f.at(1, 0, 0) - f.at(0, 0, 0)
            for q, r in zip(p[1:], p[2:]):
                tri(m, STONE, p[0], q, r, along * look)
    slope(0, turn, [(-.5, 18.9), (-3.4, 21.4), (-7.6, 21.2), (-11, 17.3)])
    slope(turn, long, [(-.5, 17), (-4.5, 18.3), (-6, 18.3), (-9, 17)])
    f.box(STONE, turn - 3, turn + .4, 17, 22.2, -10.5, -6, (0,))    # a stair at the step
    quad(m, STONE, f.at(0, 15, -10.6), f.at(long, 15, -10.6), f.at(long, 17.4, -10.6), f.at(0, 17.4, -10.6), -f.normal)
    n = 16
    for k in range(n):
        c = long * (k + .5) / n
        high = c < turn
        if not detail:
            if k % 2 == 0:
                f.relief(GLASS, s.box(c - .7, 12.6, c + 3, 15.4), .05, .05, "none")
            continue
        for h0, h1 in ((13, 15.6), (9.3, 11.4)):
            pane(f, s.box(c - .7, h0, c + .7, h1), .05, .2, cols=2, rows=2)
        pane(f, s.box(c - 1.5, 4.9, c + 1.5, 7.8), .05, .12, NAVY, 3, 1)
        if high:
            f.box(SLATE, c - .8, c + .8, 19.1, 20.9, -2.6, -.9, (0, 5))
            f.relief(GLASS, s.box(c - .5, 19.4, c + .5, 20.6), -.86, -.86, "none")
    if detail:
        f.cornice(STONE, 0, turn, 17.3, 18.1, .6)
        f.cornice(STONE, turn, long, 15.9, 16.5, .5)
        for x0, x1, h in ((0, long, 8.3), (0, long, 12)):
            f.box(STONE, x0, x1, h, h + .3, 0, .2, (3, 5))


def wilton(m, detail):
    """The long range along Wilton Road: a slate gable roof, then a flat part with a yard."""
    c0, c1 = 146.2, 159.6
    f = Face(m, (c1, 35.4), (c1, 154.5), (150, 90))
    f.origin = 35.4
    f.relief(STONE, s.box(35.4, BASE, 96.5, 18.7), 0, 0, "none")
    f.relief(STONE, s.box(96.5, BASE, 154, 14.6), 0, 0, "none")
    for a, b, za, zb, look in ((c0, 151.7, 18.7, 21.2, WEST), (151.7, c1 + .1, 21.2, 18.8, EAST)):
        quad(m, SLATE, at(a, 36.5, za), at(b, 36.5, zb), at(b, 96.5, zb), at(a, 96.5, za), UP + .2 * look)
    for l, look in ((36.5, NORTH), (96.5, SOUTH)):
        p = [at(c, l, z) for c, z in ((c0, 14), (c0, 18.7), (151.7, 21.2), (c1, 18.8), (c1, 14))]
        for a, b in zip(p[1:], p[2:]):
            tri(m, STONE, p[0], a, b, look)
    upright(m, STONE, c0, 36.5, 96.5, 14, 18.7, WEST)
    # The flat part. The survey shows a yard over the ground floor.
    flat(m, ROOF, c0, c1, 96.5, 104.5, 14.6)
    flat(m, ROOF, c0, 152.5, 104.5, 121, 14.4)
    flat(m, ROOF, 152.5, c1 - .3, 104.5, 121, 9.6)
    flat(m, ROOF, c0, c1, 121, 146, 14.9)
    flat(m, ROOF, c0, c1, 146, 154, 13.2)
    upright(m, STONE, 152.5, 104.5, 121, 9.6, 14.4, EAST)
    facing(m, STONE, 152.5, c1, 104.5, 9.6, 14.6, SOUTH)
    facing(m, STONE, 152.5, c1, 121, 9.6, 14.9, NORTH)
    upright(m, STONE, c1 - .3, 104.5, 121, 9.6, 14.6, WEST)
    facing(m, STONE, c0, c1, 146, 13.2, 14.9, SOUTH)
    facing(m, STONE, c0, c1, 154, BASE, 13.2, SOUTH)
    upright(m, BRICK, c0, 142.3, 154, BASE, 14.9, WEST)
    box(m, STONE, 147, 151, 140, 146, 14.9, 17.2, (0,))
    upright(m, BRICK, c0 - .2, 37.5, 142.3, BASE, 15, WEST)         # the wall beside platform 1
    for l in np.arange(39, 153, 3.8):
        high = l < 95
        if not detail:
            if round((l - 39) / 3.8) % 3 == 0:
                f.relief(GLASS, s.box(l - 1, 9, l + 6, 11.4), .05, .05, "none")
                if high:
                    f.relief(GLASS, s.box(l - 1, 13.6, l + 6, 16), .05, .05, "none")
            continue
        for h0, h1 in ((13.4, 16), (9.2, 11.4))[0 if high else 1:]:
            pane(f, s.box(l - .75, h0, l + .75, h1), .05, .2, cols=2, rows=2)
        pane(f, s.box(l - 1.4, 4.4, l + 1.4, 7.6), .05, .12, NAVY, 3, 1)
    if detail:
        f.cornice(STONE, 35.4, 96.5, 18, 18.8, .5)
        f.cornice(STONE, 96.5, 154, 14, 14.7, .4)
        f.box(STONE, 35.4, 154, 8.2, 8.5, 0, .2, (3, 5))


# The roofs over the concourses

def folded(m, rows, l0, l1, names, thick=.25, under=TAN):
    """A roof that keeps one section along the station. rows are (c, z)."""
    for (a, za), (b, zb), name in zip(rows, rows[1:], names):
        quad(m, name, at(a, l0, za), at(b, l0, zb), at(b, l1, zb), at(a, l1, za), UP + (.01 * WEST if zb > za else .01 * EAST))
        if thick:
            quad(m, GLASS if name == GLASS else under, at(a, l0, za - thick), at(b, l0, zb - thick), at(b, l1, zb - thick), at(a, l1, za - thick), DOWN)


def west_roof(m, detail):
    """Four ridges with glazed lanterns, hipped at the front."""
    names = [ROOF, ROOF, GLASS, GLASS, ROOF, ROOF]
    hip, start = 41.5, REAR + .3
    for k, rows in enumerate(RIDGES):
        south = 95 if k == 0 else WEST_END
        folded(m, rows, hip, south, names, .25 if detail else 0)
        if not detail:
            for (a, _), (b, _) in ((rows[0], rows[-1]),):
                flat(m, TAN, a, b, start, WEST_END, 14.2, DOWN)
        # The hip rises from the wall of the front block.
        ridge = rows[3]
        for up, look in ((0, UP), (-.25, DOWN))[:2 if detail else 1]:
            edge = [rows[0], rows[1], (ridge[0], ridge[1] - .4), rows[5], rows[6]]
            for (a, za), (b, zb), name in zip(edge, edge[1:], (ROOF, GLASS, GLASS, ROOF)):
                quad(m, name if up == 0 or name == GLASS else TAN, at(a, start, 13.3 + up), at(b, start, 13.3 + up), at(b, hip, zb + up), at(a, hip, za + up), look)
        strip(m, GLASS, [at(c, hip, np.interp(c, *zip(*edge))) for c, _ in rows[1:6]], [at(c, hip, z) for c, z in rows[1:6]], NORTH)
        p = [at(c, south, z) for c, z in rows]
        foot = [at(c, south, 12) for c, z in rows]
        both(m, GLASS if k else TAN, foot, p, SOUTH) if south == WEST_END else strip(m, STONE, foot, p, SOUTH)
        if detail:
            for l in np.arange(hip, south, 5.1):        # the seams of the glass
                for (a, za), (b, zb) in zip(rows[2:4], rows[3:5]):
                    quad(m, ROOF, at(a, l - .1, za + .08), at(b, l - .1, zb + .08), at(b, l + .1, zb + .08), at(a, l + .1, za + .08), UP)
            box(m, ROOF, ridge[0] - .25, ridge[0] + .25, hip, south, ridge[1] - .1, ridge[1] + .2, (0,))
    # South of the first lantern the roof is lower.
    flat(m, ROOF, -6.6, -2.6, 95, WEST_END, 12.7)
    flat(m, ROOF, -2.6, 1.6, 95, 113, 15.8)
    upright(m, TAN, -2.6, 95, 113, 12.7, 15.8, WEST)
    facing(m, TAN, -2.6, 1.6, 113, 12.7, 15.8, SOUTH)
    flat(m, ROOF, -2.6, 1.6, 113, WEST_END, 13.2)
    quad(m, ROOF, at(1.6, 95, 17.8), at(9.1, 95, 14.4), at(9.1, WEST_END, 14.4), at(1.6, WEST_END, 17.8), UP)
    upright(m, TAN, 1.6, 95, WEST_END, 12.7, 17.8, WEST)
    facing(m, TAN, -6.6, 9.1, WEST_END, BASE, 13.2, SOUTH)
    upright(m, BRICK, -6.6, REAR, WEST_END, BASE, 15.9, WEST)
    upright(m, BRICK, -4.7, REAR, GATE, BASE, 16.6, EAST)
    facing(m, STONE, 9.1, PARTY, WEST_END, 9, 14.4, SOUTH)
    if detail:
        west_iron(m)


def west_iron(m):
    """Lattice girders under the valleys on tall round columns, and trusses across."""
    for c in (9.1, 26.7, 43.8):
        for l in (36, 50):
            cylinder(m, STONE, c, l, floor(l), 6.3, .6, .5)
            cylinder(m, STONE, c, l, 6.3, 12.4, .42, .36)
            cylinder(m, STONE, c, l, 12.4, 13, .36, .7)
        for z in (12.9, 14.1):
            box(m, SLATE, c - .15, c + .15, REAR, GATE + 2, z - .12, z + .12)
        ls = np.linspace(REAR, GATE + 1, 13)
        for k, (a, b) in enumerate(zip(ls, ls[1:])):
            bar(m, SLATE, at(c, a, 12.9 if k % 2 else 14.1), at(c, b, 14.1 if k % 2 else 12.9), .14, 3)
    for rows in RIDGES:
        a, ridge, b = rows[0], rows[3], rows[-1]
        for l in np.arange(43, GATE + 4, 7):
            low = 14.1
            for p, q in ((a, ridge), (ridge, b)):
                bar(m, SLATE, at(p[0], l, p[1] - .4), at(q[0], l, q[1] - .5), .16, 3)
            bar(m, SLATE, at(a[0], l, low), at(b[0], l, low), .14, 3)
            for q in (rows[1], rows[5]):
                bar(m, SLATE, at(q[0], l, low), at(q[0], l, q[1] - .3), .12, 3)
                bar(m, SLATE, at(q[0], l, low), at(ridge[0], l, ridge[1] - .6), .12, 3)


def arch_rows(ridge, less=0):
    left = [(ridge - x, z - less) for x, z in ARCH]
    return left + [(ridge + x, z - less) for x, z in ARCH[-2::-1]]


def arched_roofs(m, detail):
    """The two wide roofs of 1908, with a raised lantern along the top."""
    skins = ARCH_SKIN + ARCH_SKIN[::-1]
    plain = [ROOF if k not in (8, 9) else GLASS for k in range(len(skins))]
    for ridge, l0, l1 in SHEDS:
        rows = arch_rows(ridge)
        if not detail:
            keep = [0, 2, 3, 6, 7, 9, 11, 12, 15, 16, 18]
            rows = [rows[k] for k in keep]
            for (a, za), (b, zb) in zip(rows, rows[1:]):
                name = GLASS if min(abs(a - ridge), abs(b - ridge)) < 1 else ROOF
                quad(m, name, at(a, l0, za), at(b, l0, zb), at(b, l1, zb), at(a, l1, za), UP)
                quad(m, TAN, at(a, l0, za - .3), at(b, l0, zb - .3), at(b, l1, zb - .3), at(a, l1, za - .3), DOWN)
        else:
            # Every second bay has a window in the slope.
            n = 2 * round((l1 - l0) / 9)
            ls = np.linspace(l0, l1, n + 1)
            for k, (a, b) in enumerate(zip(ls, ls[1:])):
                folded(m, rows, a, b, skins if k % 2 else plain, .3)
            trusses(m, ridge, np.linspace(l0 + .6, l1 - .8, n // 2 + 1))
            for x in (-13.4, -6.8, 6.8, 13.4):          # the seams that the survey shows
                z = np.interp(abs(x), [p[0] for p in ARCH[::-1]], [p[1] for p in ARCH[::-1]])
                box(m, ROOF, ridge + x - .12, ridge + x + .12, l0, l1, z - .1, z + .18, (0,))
            box(m, ROOF, ridge - .3, ridge + .3, l0, l1, 25.3, 25.75, (0,))
        # The pale arch round the open end, and the screen of glass at the front.
        line = [p for p in rows if abs(p[0] - ridge) > 6.75 or abs(p[0] - ridge) < .1]
        line = [(c, z - (1.6 if abs(c - ridge) < .1 else 0)) for c, z in line]
        for l, look in ((l1, SOUTH), (l0, NORTH)):
            inner = [(ridge + (c - ridge) * .965, z - .75) for c, z in line]
            strip(m, STONE, [at(c, l, z) + .15 * look for c, z in line], [at(c, l, z) + .15 * look for c, z in inner], look)
            strip(m, STONE, [at(c, l, z) - .3 * look for c, z in inner], [at(c, l, z) + .15 * look for c, z in inner], DOWN)
            both(m, GLASS, [at(ridge - 6.7, l, 22.6), at(ridge, l, 23.8), at(ridge + 6.7, l, 22.6)], [at(ridge - 6.7, l, 23.3), at(ridge, l, 25.4), at(ridge + 6.7, l, 23.3)], look)
        foot = 17.4
        glass = [(c, z - .5) for c, z in line if z - .5 > foot]
        both(m, GLASS, [at(c, l0 + .1, foot) for c, _ in glass], [at(c, l0 + .1, z) for c, z in glass], NORTH)
        if detail:
            for k in np.linspace(glass[0][0], glass[-1][0], 13)[1:-1]:
                z = np.interp(k, *zip(*glass))
                box(m, NAVY, k - .09, k + .09, l0, l0 + .25, foot, z, (0, 1))
            for h in (foot, 19.4):
                reach = [c for c, z in glass if z >= h - .01]
                box(m, NAVY, reach[0], reach[-1], l0 - .05, l0 + .3, h - .15, h + .15)
            # The girder that carries the screen.
            for h in (14.6, foot):
                box(m, NAVY, ridge - 18.5, ridge + 18.5, l0 - .1, l0 + .35, h - .2, h + .2)
            xs = np.linspace(ridge - 18.5, ridge + 18.5, 17)
            for k, (a, b) in enumerate(zip(xs, xs[1:])):
                bar(m, NAVY, at(a, l0 + .1, 14.6 if k % 2 else foot), at(b, l0 + .1, foot if k % 2 else 14.6), .2, 4)
    # The valley between the two, on girders and columns.
    for c, l0, l1 in ((66, 17.5, 143), (104.9, 17.5, 142.5), (144.9, 37.5, 142)):
        flat(m, ROOF, c - .7, c + .7, l0, l1, 14.75)
        flat(m, BRICK, c - .7, c + .7, l0, l1, 13.4, DOWN)
        for d, look in ((-.4, WEST), (.4, EAST)):
            upright(m, BRICK, c + d, l0, l1, 13.4, 14.75, look)
    for l in np.linspace(38.5, 141.5, 11 if detail else 6):
        if detail:
            cylinder(m, STONE, 104.9, l, 4, 6.4, .55, .5, 6)
            cylinder(m, STONE, 104.9, l, 6.4, 12.6, .4, .34, 6)
            cylinder(m, STONE, 104.9, l, 12.6, 13.4, .34, .75, 6)
        else:
            box(m, STONE, 104.5, 105.3, l - .4, l + .4, 4, 13.4, (0, 1))


def trusses(m, ridge, stations):
    """Crescents of dark lattice under the arched roofs. Photos 09 to 11 show them."""
    xs = np.linspace(-1, 1, 13)
    outer = [(x * 18.9, np.interp(abs(x) * 18.9, [p[0] for p in ARCH[::-1]], [min(p[1], 22.9) for p in ARCH[::-1]]) - .4) for x in xs]
    inner = [(x * 18.9, 13.9 + 7 * (1 - abs(x) ** 2.2)) for x in xs]
    for l in stations:
        for line, wide in ((outer, .28), (inner, .3)):
            for (a, za), (b, zb) in zip(line, line[1:]):
                flat_bar(m, ridge, l, (a, za), (b, zb), wide)
                quad(m, NAVY, at(ridge + a, l - .15, za - wide / 2), at(ridge + b, l - .15, zb - wide / 2), at(ridge + b, l + .15, zb - wide / 2), at(ridge + a, l + .15, za - wide / 2), DOWN)
        for k in range(len(xs) - 1):
            a, b = (outer[k], inner[k + 1]) if k % 2 else (inner[k], outer[k + 1])
            flat_bar(m, ridge, l, a, b, .16)


def flat_bar(m, ridge, l, a, b, wide):
    """A thin plate in the plane of a truss, with two sides."""
    a, b = np.array(a), np.array(b)
    d = (b - a) / np.linalg.norm(b - a)
    e = np.array([-d[1], d[0]]) * wide / 2
    p = [at(ridge + q[0], l, q[1]) for q in (a - e, b - e, b + e, a + e)]
    for look in (NORTH, SOUTH):
        quad(m, NAVY, *(x + .08 * look for x in p), look)


def corner_roofs(m, detail):
    """The ridges over the eastern concourse, before the arched roofs and beside the first one."""
    reach = lambda l: min(l + 106.5, 146)
    def ridges(points, left, limit):
        for (l0, z0), (l1, z1) in zip(points, points[1:]):
            name = GLASS if z1 > z0 else ROOF
            r0, r1 = limit(l0) - 5 * (z0 > 19), limit(l1) - 5 * (z1 > 19)
            for up, look in ((0, UP), (-.25, DOWN))[:2 if detail else 1]:
                quad(m, name if look is UP or name == GLASS else TAN, at(left, l0, z0 + up), at(r0, l0, z0 + up), at(r1, l1, z1 + up), at(left, l1, z1 + up), look)
        for (l0, z0), (l1, z1), (l2, z2) in zip(points, points[1:], points[2:]):
            if z1 > 19:                     # the hipped end beside the offices
                p = at(limit(l0), l0, z0), at(limit(l1) - 5, l1, z1), at(limit(l2), l2, z2)
                tri(m, ROOF, *p, UP)
                tri(m, TAN, *[q - [0, .2, 0] for q in p], DOWN)
    ridges([(2.2, 18), (7.5, 17.6), (12.3, 20.2), (17.5, 17.4)], PARTY, reach)
    ridges([(17.5, 17.4), (21.5, 20.2), (27.2, 17), (33.4, 20.1), (37.5, 17.6)], 104.5, reach)
    if detail:
        for l, z in ((12.3, 20.2), (21.5, 20.2), (33.4, 20.1)):
            c0 = PARTY if l < 17 else 104.5
            box(m, ROOF, c0, reach(l) - 5, l - .25, l + .25, z - .1, z + .2, (0,))
        for c in np.arange(72, 116, 7):
            bar(m, NAVY, at(c, 2.2, 14.6), at(c, 17.4, 14.6), .22)
            for a, b in (((7.5, 17.2), (9.9, 14.6)), ((9.9, 14.6), (12.3, 19.8)), ((12.3, 19.8), (14.7, 14.6)), ((14.7, 14.6), (17.4, 17.1))):
                bar(m, NAVY, at(c, *a), at(c, *b), .16, 3)
    else:
        p = [en(PARTY, 2.2), en(108.7, 2.2), en(143.8, 37.3), en(104.5, 37.5), en(104.5, 17.5), en(PARTY, 17.5)]
        for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(p))):
            q = [np.array([e, 14.5 - LEVEL, -n]) for e, n in list(t.exterior.coords)[:3]]
            tri(m, TAN, *q, DOWN)
    # The inner side of the offices closes the hall.
    inner = [(c, l) for c, l in ((108.7, 2.2), (145.5, 39))]
    quad(m, STONE, at(*inner[0], BASE), at(*inner[1], BASE), at(*inner[1], 17.6), at(*inner[0], 17.6), WEST + SOUTH)
    facing(m, TAN, 146, 152, 36.6, BASE, 17, SOUTH)


# The floor and what stands on it

WAY = 36, 52                                # the way between the two stations
TRACKS = [(71, 78, 2), (89, 96, 2), (107, 114, 2), (120.6, 124.6, 1), (134.8, 138.8, 1)]


def bed(c, l):
    """The ground of the map rises beside the car park, so one bed rises with it."""
    return np.interp(l, [108, 115, 120, 127, 133, 137], [BED, 4.65, 5.1, 5.1, 4.6, BED]) if 106 < c < 115 else BED


def ground(m, detail):
    lip = 0 if detail else LIP
    # Both concourses.
    for c0, c1, ls in ((-6.4, PARTY, [REAR, 34, GATE]), (PARTY, 146, [2.2, 20, 34, 39.5, 58, RAILS])):
        for l0, l1 in zip(ls, ls[1:]):
            if c0 < 0:
                quad(m, PAVING, at(c0, l0, floor(l0)), at(c1, l0, floor(l0)), at(c1, l1, floor(l1)), at(c0, l1, floor(l1)), UP)
            else:
                r0, r1 = min(l0 + 106.5, c1), min(l1 + 106.5, c1)
                quad(m, PAVING, at(c0, l0, floor(l0)), at(r0, l0, floor(l0)), at(r1, l1, floor(l1)), at(c0, l1, floor(l1)), UP)
    # Short ramps from the street.
    for c0, c1, l0, l1, z in [(78, 91, -7.6, -6.1, 4.25)] + [(c - h, c + h, FACE - 1.5, FACE, 4.05) for c, h, _ in DOORS_WEST]:
        quad(m, PAVING, at(c0, l0, z), at(c1, l0, z), at(c1, l1, floor(l1)), at(c0, l1, floor(l1)), UP)
    # The wall between the two stations, with its wide way through.
    for c, look in ((PARTY - .3, WEST), (PARTY, EAST)):
        l0 = REAR if look is WEST else 2.2
        for a, b, z in ((l0, WAY[0], BASE), (WAY[1], WEST_END, BASE), (*WAY, 9.5)):
            upright(m, BRICK, c, a, b, z, 14.6, look)
    for l, look in ((WAY[0], SOUTH), (WAY[1], NORTH)):
        facing(m, STONE, PARTY - .3, PARTY, l, BASE, 9.5, look)
    flat(m, STONE, PARTY - .3, PARTY, *WAY, 9.5, DOWN)
    upright(m, BRICK, PARTY, WEST_END, 143, BASE, 14.6, EAST)
    upright(m, BRICK, PARTY - .3, WEST_END, 143, BASE, 14.6, WEST)
    # Beside the canopy the hall of the eastern station ends in a wall under its own roof.
    upright(m, STONE, PARTY - .3, 2.2, FACE, BASE, 14.6, WEST)
    for l0, l1, z0, z1 in ((2.2, 7.5, 18, 17.6), (7.5, 12.3, 17.6, 20.2), (12.3, 17.5, 20.2, 17.4)):
        for c, look in ((PARTY - .3, WEST), (PARTY, EAST)):
            quad(m, STONE, at(c, l0, 14.6), at(c, l1, 14.6), at(c, l1, z1 - .1), at(c, l0, z0 - .1), look)
    facing(m, STONE, PARTY - .3, 65.7, 2.2, BASE, 18, NORTH)
    facing(m, STONE, 64.3, PARTY - .3, FACE, BASE, 17.6, NORTH)
    # The gates of the western concourse. The ground of the map climbs to the car park behind them.
    facing(m, STONE, -6.4, PARTY, GATE, BASE, 10.2, NORTH)
    flat(m, ROOF, -6.4, PARTY, GATE, WEST_END, 10.2)
    # Platforms and tracks of the eastern station.
    edges = [PARTY, *[x for a, b, _ in TRACKS for x in (a, b)], 146]
    end = lambda c: 143.2 if c < 104.5 else 142.3
    for c0, c1 in zip(edges[::2], edges[1::2]):
        far = RAFT if c1 < 104 else end(c1)
        flat(m, PAVING, c0, min(c1, 104) if c0 < 104 < c1 else c1, RAILS, RAFT if c0 < 104 else far, PLATFORM)
        if c0 < 104 < c1:
            flat(m, PAVING, 103.5, c1, RAFT, far, PLATFORM)
            flat(m, PAVING, 104, c1, RAILS, RAFT, PLATFORM)
        if c0 > 103:
            facing(m, SLATE, c0, c1, far, BASE, PLATFORM + lip, SOUTH)
    facing(m, SLATE, 103.5, 107, 142.3, BASE, PLATFORM + lip, SOUTH)
    for c0, c1, n in TRACKS:
        stop = RAFT if c0 < 104 else end(c0)
        ls = [RAILS, 108, 115, 120, 127, 133, 137, stop] if c0 == 107 else [RAILS, stop]
        strip(m, SLATE, [at(c0, l, bed(c0, l)) for l in ls], [at(c1, l, bed(c0, l)) for l in ls], UP)
        facing(m, SLATE, c0, c1, RAILS, BED, PLATFORM, SOUTH)
        for c, look, d in ((c0, EAST, -1), (c1, WEST, 1)):
            upright(m, SLATE, c, RAILS, stop, BED, PLATFORM + lip, look)
            if detail:
                flat(m, STONE, min(c, c + d * .4), max(c, c + d * .4), RAILS, stop, PLATFORM + .02)
                flat(m, TAN, min(c + d * 1, c + d * 1.15), max(c + d * 1, c + d * 1.15), RAILS, stop, PLATFORM + .02)
        if c0 > 104:
            # A ramp down to the ground outside.
            foot = stop + 3.5
            quad(m, SLATE, at(c0, stop, BED), at(c1, stop, BED), at(c1, foot, 2.8), at(c0, foot, 2.8), UP)
            facing(m, SLATE, c0, c1, foot, BASE, 2.8 + lip, SOUTH)
            for c, look in ((c0, WEST), (c1, EAST)):
                quad(m, SLATE, at(c, stop, BASE), at(c, foot, BASE), at(c, foot, 2.8 + lip), at(c, stop, BED + lip), look)
        if detail:
            for middle in ((c0 + 1.75, c1 - 1.75) if n == 2 else ((c0 + c1) / 2,)):
                for d in (-.72, .72):
                    strip(m, ROOF, [at(middle + d - .07, l, bed(c0, l) + .14) for l in ls], [at(middle + d + .07, l, bed(c0, l) + .14) for l in ls], UP)
                    for q, look in ((-.07, WEST), (.07, EAST)):
                        strip(m, ROOF, [at(middle + d + q, l, bed(c0, l)) for l in ls], [at(middle + d + q, l, bed(c0, l) + .14) for l in ls], look)
                box(m, BRICK, middle - 1.2, middle + 1.2, RAILS + .8, RAILS + 1.4, BED + .7, BED + 1.15)
                for d in (-.72, .72):
                    box(m, NAVY, middle + d - .15, middle + d + .15, RAILS, RAILS + 1.3, BED, BED + .8, (0,))
    # The car park on its raft, inside the south end of the first arched roof.
    flat(m, SLATE, PARTY, 103.5, RAFT, 143.4, DECK)
    facing(m, NAVY, PARTY, 103.5, RAFT, 4, DECK - .8, NORTH)
    box(m, STONE, PARTY, 103.6, RAFT - .15, RAFT + .3, DECK - .9, DECK + 1)
    upright(m, STONE, 103.5, RAFT, 143.4, BASE, DECK + 1, EAST)
    upright(m, STONE, 103.2, RAFT, 143.4, DECK, DECK + 1, WEST)
    flat(m, STONE, 103.2, 103.5, RAFT, 143.4, DECK + 1)
    facing(m, STONE, PARTY, 103.5, 143.4, BASE, DECK + lip, SOUTH)
    if detail:
        furniture(m)


def furniture(m):
    """The gates, the kiosks and the boards with the departures."""
    f = Face(m, (0, GATE), (1, GATE), (0, 80))
    for x0, x1 in ((3, 14), (18, 25), (29, 41), (46, 57)):          # the ways to platforms 9 to 19
        f.relief(NAVY, s.box(x0, 5, x1, 8), .05, .05, "none")
        gates(m, x0, x1, GATE - .7)
    for x0, x1 in ((14.6, 17.4), (25.6, 28.4), (41.6, 45.4), (57.6, 64)):
        f.relief(GLASS, s.box(x0, 5.4, x1, 7.9), .05, .05, "none")
    f.box(BRICK, 1.2, 64, 8.1, 8.9, 0, .5)
    f.box(NAVY, 14, 46, 9, 12, 0, .8)
    f.box(STONE, 13.8, 46.2, 12, 12.5, 0, .9)
    # The moving stairs up to the shops over the tracks.
    a, b = at(-4.6, 44, floor(44)), at(-4.6, GATE, 10.2)
    quad(m, SLATE, a, a + 5.6 * EAST, b + 5.6 * EAST, b, UP)
    for d in (0, 1.85, 3.7, 5.55):
        p, q = a + d * EAST, b + d * EAST
        for x, look in ((0, WEST), (.12, EAST)):
            quad(m, GLASS, p + x * EAST, q + x * EAST, q + x * EAST + UP, p + x * EAST + UP, look)
        quad(m, NAVY, p + UP, p + .12 * EAST + UP, q + .12 * EAST + UP, q + UP, UP)
    strip(m, STONE, [at(1, 44, 4), at(1, GATE, 4)], [at(1, 44, floor(44)), at(1, GATE, 10.2)], EAST)
    # Two white kiosks, the gates and the long board of the eastern concourse.
    l = 58
    for c0, c1 in ((67, 74), (92.5, 100), (113, 120), (127, 133.5)):
        box(m, STONE, c0, c1, l - 4, l + 1.5, floor(l - 4) - .1, 8.4, (0,))
        box(m, GLASS, c0 + .6, c1 - .6, l - 4.05, l - 3.9, 5.9, 7.8, (0, 1, 4))
    for x0, x1 in ((74, 92.5), (100, 113), (120, 127), (133.5, 145)):
        gates(m, x0 + .5, x1 - .5, l)
        box(m, NAVY, x0, x1, l - .2, l + .2, 7.6, 8.3)
    pattern(m)
    box(m, NAVY, 70, 99, l - 2, l - 1.2, 8.6, 11.8)
    box(m, STONE, 69.8, 99.2, l - 2.1, l - 1.1, 11.8, 12.5)


def pattern(m):
    """Brown terrazzo with pale lines in the eastern concourse, as photo 11 shows it."""
    for k in range(6):
        for turn in (1, -1):
            x = 70 + k * 8
            rows = [(x + turn * q if turn > 0 else x + 24 + turn * q, 24 + q) for q in (0, 10, 24)]
            for wide, up, name in ((.55, .015, BRICK), (.12, .03, STONE)):
                strip(m, name, [at(c - wide, l, floor(l) + up) for c, l in rows], [at(c + wide, l, floor(l) + up) for c, l in rows], UP)


def gates(m, x0, x1, l):
    for x in np.arange(x0 + .4, x1, 1.5):
        box(m, ROOF, x - .14, x + .14, l - .9, l + .9, floor(l) - .05, floor(l) + 1.05, (0,))


# The island

def island(m, detail):
    """The offices north of the bus station. The survey gives their heights. No photo shows them well, so the windows are plain."""
    o = lambda ring: [(e, n) for e, n in ring]
    y = lambda z: z - LEVEL
    west = [(-40.24, 90.5), (-37.81, 88.29), (-37.75, 86.72), (-26.96, 96.48), (-1.2, 93.8), (-1.2, 112.5), (-4.95, 112.52), (-14.24, 112.18), (-20.56, 111.57),
            (-28.37, 110.6), (-32.95, 107.55), (-34.61, 106.72), (-33.58, 97.65), (-33.26, 92.09)]
    m.prism(STONE, o(west), y(BASE), y(11.8), ROOF)
    m.prism(STONE, [(-32.6, 98), (-18, 97), (-18, 105), (-32.6, 106)], y(11.8), y(14.1), ROOF)
    middle = [(9.6, 93.2), (25.9, 93), (25.9, 124), (-1.52, 124.45), (-1.2, 111), (9.6, 111)]
    m.prism(STONE, o(middle), y(BASE), y(31), ROOF)
    m.prism(STONE, [(12.3, 95.4), (23.6, 95.4), (23.6, 121.3), (4.3, 121.3), (4.3, 113.5), (12.3, 113.5)], y(31), y(37.2), ROOF)
    m.prism(STONE, [(2, 110.4), (6.6, 110.4), (6.6, 116.6), (2, 116.6)], y(31), y(40.8), ROOF)
    m.prism(STONE, [(4.4, 104), (9.6, 104), (9.6, 111), (4.4, 111)], y(11), y(14.8), ROOF)
    east = [(25.97, 93), (27.26, 92.76), (44.28, 98.63), (53.09, 100.31), (56.07, 101.53), (55.22, 106.65), (60.79, 107.57), (60.73, 108.53), (52.38, 115.93),
            (32.86, 114.14), (29.09, 114.65), (26.51, 116.91), (25.97, 121)]
    m.prism(STONE, o(east), y(BASE), y(14.2), ROOF)
    m.prism(STONE, [(40, 98.6), (44, 99.4), (44, 113.8), (40, 113.8)], y(14.2), y(16.2), ROOF)
    # Rows of windows on the tall part and round the low ones.
    def rows(ring, z0, z1, step, wide, tall):
        c = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
        for a, b in zip(c, c[1:]):
            long = np.hypot(*(b - a))
            if long < 5:
                continue
            f = Front(m, a, b, s.Polygon(ring).representative_point().coords[0])
            # A yard can lie on the inside of a bent plan, so take the side from the ring.
            out = np.array([(b - a)[1], -(b - a)[0]]) / long
            if np.dot(out, f.out) < 0:
                f = Front(m, a, b, np.asarray(a) - out * 5)
            if not detail:
                for z in np.arange(z0, z1, step * 2):
                    f.relief(GLASS, s.box(.8, y(z), long - .8, y(z + tall * 1.3)), .06, .06, "none")
                continue
            n = max(1, round(long / wide))
            for z in np.arange(z0, z1, step):
                f.relief(GLASS, s.box(.6, y(z), long - .6, y(z + tall)), .06, .06, "none")
                for k in range(1, n):
                    x = long * k / n
                    f.relief(STONE, s.box(x - .3, y(z), x + .3, y(z + tall)), .1, .1, "none")
    rows(middle, 9.2, 29.5, 3.5, 2.7, 1.9)
    rows(west, 8.6, 11, 3.5, 3, 1.8)
    rows(east, 8.6, 13, 3.5, 3, 1.8)
    if detail:
        rows([(12.3, 95.4), (23.6, 95.4), (23.6, 121.3), (4.3, 121.3), (4.3, 113.5), (12.3, 113.5)], 32, 36, 3.5, 2.7, 2)


def build(detail):
    m = Model(MATERIALS)
    west_block(m, detail)
    canopy(m, detail)
    east_front(m, detail)
    wilton(m, detail)
    west_roof(m, detail)
    arched_roofs(m, detail)
    corner_roofs(m, detail)
    ground(m, detail)
    island(m, detail)
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
