"""Marylebone station: the red brick front with its gables, the iron canopy towards the hotel, the concourse under five
glass ridges, and the train shed with two lanterns.

The station is a straight grid that is turned by 17.25 degrees. u runs along the front to the east and v along the tracks
to the north, both from the origin, and z is the height above the sea. The 1 m survey gives every roof, the photos the
front, the ironwork and the colours."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 30.11                               # the level of the entry
BRICK, STONE, SLATE, GLASS, WHITE, RED, PAVING, DARK = "brick", "stone", "slate", "glass", "white", "red", "paving", "dark"
MATERIALS = {BRICK: (0x8C5843, 0, .9), STONE: (0xCBB28E, 0, .85), SLATE: (0x585B5F, .05, .75), GLASS: (0x9FB0B6, .1, .12),
             WHITE: (0xD6D9D8, 0, .6), RED: (0xA8242A, 0, .55), PAVING: (0xA99C90, 0, .85), DARK: (0x3B3A3C, 0, .9)}
TURN = np.radians(17.25)
EAST, NORTH = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
DEPTH = 27.2

# The train shed. The map's ground inside rises to 31.5 m, higher than the real tracks at 29.2 m, so the platforms lie at
# 32 m instead of 30.3 m, and each track bed just above the ground.
SOUTH, END = -44, 107
PLATFORM = 32
WALL_W, ROW_W, ROW_E, WALL_E = -5.2, 4, 20, 32.8        # the west wall, the two rows of columns, the east wall
# The section of the roof, as (u, z), with the skin of each piece. The lanterns stand on the slopes.
LOW = [(-5.2, 35.6), (4, 38.6)]
SPANS = [([(4, 38.9), (5.6, 39.4), (8.4, 40.6), (9.4, 41.0)], [(9.2, 41.9), (13, 43.5), (16.8, 41.9)],
          [(16.6, 41.0), (17.6, 40.6), (18.8, 39.9), (20, 39.35)]),
         ([(20, 39.35), (21.2, 39.7), (22.9, 40.5), (23.6, 40.9)], [(23.4, 41.5), (26.5, 42.7), (29.6, 41.5)],
          [(29.4, 40.9), (30.1, 40.5), (31.5, 39.9), (32.8, 39.6)])]
BAYS = 16                                   # bays between the columns, counted in photos 05 and 10 as far as they show
# Platforms and beds across the shed, from the survey north of it. Each bed has its own level and its number of tracks.
PLATFORMS = [(-.6, 9.2), (15.2, 24.4)]
BEDS = [(-5, -.6, 31.6, 1), (9.2, 15.2, 30.95, 2), (24.4, 32.4, 31.25, 2)]
# People walk on the simple file. The viewer cuts its walls into level strips, so the top of a long wall that slopes can be
# missing, and a rise of .5 to .6 m neither stops people nor lets them step up. There the edges of the floors rise this much.
LIP = .35
HEADS = -30                                 # the ends of the tracks, a guess

# The concourse: ridges every 6 m
WEST, HALL_E, BACK = -61.7, 27.3, -75.8
RIDGE, VALLEY = 41.7, 40.65
# The floor climbs from the street to the platforms, because the ground of the map does.
FLOOR = [(-85, 30.35), (-76, 30.5), (-72, 30.65), (-68, 30.85), (-60, 31), (-56, 31.1), (-52, 31.2), (-48, 31.5), (-44, 31.75), (-40, 32)]

# The front. Heights from photo 00, set by the survey.
STREET, SILL, EAVES = -84.4, 36.6, 41.2
# The canopy towards the hotel: v and z of its roofs, from the survey
BIG = [(-102.8, 36.6), (-101, 36.95), (-99, 37.7), (-97.2, 38.6), (-96.6, 38.6), (-94.8, 37.8), (-93, 37.05), (-91.9, 36.7)]
SMALL = [(-91.9, 36.7), (-91, 37.1), (-90, 37.5), (-89.2, 37.3), (-88.4, 37)]
CANOPY = -36.4, -8.9
LINK = [(-27, 36.6), (-26, 37.35), (-24.7, 37.95), (-23.3, 37.95), (-22, 37.35), (-20.6, 36.6)]


def xy(u, v):
    return EAST * u + NORTH * v


def at(u, v, z):
    e, n = xy(u, v)
    return np.array([e, z - LEVEL, -n])


def way(u, v, z=0):
    return at(u, v, z + LEVEL)


UP, DOWN, RIGHT, LEFT, AWAY, NEAR = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def h(z):
    return z - LEVEL


def zbox(s0, s1, z0, z1):
    return s.box(s0, h(z0), s1, h(z1))


def floor(v):
    return np.interp(v, *zip(*FLOOR))


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def tri(m, name, a, b, c, look):
    m.add(name, [[a, b, c] if np.dot(np.cross(b - a, c - a), look) > 0 else [a, c, b]])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def flat(m, name, u0, u1, v0, v1, z, look=UP):
    quad(m, name, at(u0, v0, z), at(u1, v0, z), at(u1, v1, z), at(u0, v1, z), look)


def ramp(m, name, u0, u1, v0, z0, v1, z1):
    """A floor that climbs from v0 to v1."""
    quad(m, name, at(u0, v0, z0), at(u1, v0, z0), at(u1, v1, z1), at(u0, v1, z1), UP)


def box(m, name, u0, u1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(u, v, z) for z in (z0, z1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], skip)


def wall(m, name, a, b, z0, z1, look, both=False):
    for way_ in (look, -look) if both else (look,):
        quad(m, name, at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1), way_)


def ribbon(m, name, a, b, wide, look, both=True):
    """A flat bar from a to b that shows its broad side."""
    d = np.cross(b - a, look)
    d *= wide / 2 / np.linalg.norm(d)
    for way_ in (look, -look) if both else (look,):
        quad(m, name, a - d, a + d, b + d, b - d, way_)


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    along = (b - a) / np.linalg.norm(b - a)
    across = np.cross(along, UP if abs(along[1]) < .95 else RIGHT)
    across /= np.linalg.norm(across)
    up = np.cross(across, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * across + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def post(m, name, u, v, z0, z1, r, sides=6):
    bar(m, name, at(u, v, z0), at(u, v, z1), 2 * r, sides)


def arched(m, name, corner, along, half, z0, z1, look, off=.05, n=6):
    """A flat shape with a round head on a wall. corner is the middle of its foot as (u, v), along the way of the wall."""
    t = np.linspace(np.pi, 0, n + 1)
    outline = [(-half, z0), *zip(half * np.cos(t), z1 - half + half * np.sin(t)), (half, z0)]
    points = [at(corner[0] + along[0] * x, corner[1] + along[1] * x, z) + look * off for x, z in outline]
    for p, q in zip(points[1:], points[2:]):
        tri(m, name, points[0], p, q, look)


def facing(m, a, b, inside):
    """A wall from a to b in (u, v), to draw on in metres along and in heights above the ground."""
    return Front(m, xy(*a), xy(*b), xy(*inside))


# The train shed

def shed_roof(m, detail):
    vs = [SOUTH, END]
    def sheet(points, skins, rows=vs):
        for (a, za), (b, zb), name in zip(points, points[1:], skins):
            p = [at(a, rows[0], za), at(b, rows[0], zb), at(b, rows[-1], zb), at(a, rows[-1], za)]
            quad(m, name, *p, UP)
            quad(m, WHITE if name == SLATE and detail else name, *(x - .14 * UP for x in p), DOWN)
    # The low roof in the west, with one strip of glass
    low = [np.add(LOW[0], np.subtract(LOW[1], LOW[0]) * x) for x in (0, .3, .62, 1)]
    sheet(low, (SLATE, GLASS, SLATE), [-41, 98])
    for left, lantern, right in SPANS:
        if not detail:
            (a, za), (b, zb) = left[0], right[-1]
            sheet([left[0], left[1], left[2], lantern[0], lantern[1], lantern[2], right[1], right[2], right[3]],
                  (SLATE, GLASS, SLATE, SLATE, SLATE, SLATE, GLASS, SLATE))
            continue
        sheet(left, (SLATE, GLASS, SLATE))
        sheet(lantern, (SLATE, SLATE))
        sheet(right, (SLATE, GLASS, SLATE))
        for (u, z), look in ((lantern[0], LEFT), (lantern[2], RIGHT)):
            # The upright slit under the lantern
            wall(m, WHITE, (u, SOUTH), (u, END), z - .2, z + .06, look)
            for v in np.arange(SOUTH + 1, END, 4.72):
                post(m, WHITE, u - look @ RIGHT * .3, v, z - 1, z, .06, 4)
        quad(m, WHITE, *(at(lantern[1][0] + d, v, lantern[1][1] + .06) for d, v in ((-.2, SOUTH), (.2, SOUTH), (.2, END), (-.2, END))), UP)
        # The bars of the glass, across the slope
        for side_ in (left, right):
            a, b = side_[1], side_[2]
            for v in np.arange(SOUTH + 2.4, END, 2.36):
                ribbon(m, SLATE, at(a[0], v, a[1] + .06), at(b[0], v, b[1] + .06), .14, UP, False)


def southern_end(m):
    """The boards that close the ends of the roofs above the concourse."""
    for left, lantern, right in SPANS:
        line = [*left, lantern[0], lantern[1], lantern[2], *right]
        foot, head = [at(u, SOUTH, 40.3) for u, _ in line], [at(u, SOUTH, max(z, 40.3)) for u, z in line]
        for look in (NEAR, AWAY):
            strip(m, SLATE, foot, head, look)


def trusses(m):
    """White trusses with a curved lower bar, twice in each bay."""
    for k, v in enumerate(np.linspace(SOUTH + .3, END - .1, 2 * BAYS + 1)):
        for left, lantern, right in SPANS:
            a, b, top = left[0][0], right[-1][0], lantern[1]
            last = k == 2 * BAYS
            width = .3 if last else .2
            low = lambda u: 37.75 + .95 * (1 - ((u - (a + b) / 2) / ((b - a) / 2)) ** 2)
            peak = top[0], 41.9 if top[1] > 43 else 41.3
            heads = [left[0], left[1], left[2], peak, right[1], right[2], right[3]]
            high = lambda u: np.interp(u, *zip(*heads)) - .3
            us = np.linspace(a, b, 9)
            line = [at(u, v, low(u)) for u in us]
            for p, q in zip(line, line[1:]):
                ribbon(m, WHITE, p, q, width, AWAY)
            for u0, u1 in ((us[0], us[4]), (us[4], us[8])):
                ribbon(m, WHITE, at(u0, v, high(u0) - .1), at(u1, v, high(u1) - .1), width, AWAY)
            for i in range(1, 8):
                ribbon(m, WHITE, at(us[i], v, low(us[i])), at(us[i], v, high(us[i])), .13, AWAY)
                j = i + (1 if i < 4 else -1)
                if i != 4:
                    ribbon(m, WHITE, at(us[i], v, high(us[i])), at(us[j], v, low(us[j])), .11, AWAY)
            if last:
                # The white edge of the roof, seen from the platforms
                for (p, zp), (q, zq) in (*zip(left, left[1:]), *zip(lantern, lantern[1:]), *zip(right, right[1:])):
                    quad(m, WHITE, *(at(u, END + .1, z) for u, z in ((p, zp - .3), (q, zq - .3), (q, zq + .1), (p, zp + .1))), AWAY)
                    quad(m, WHITE, at(p, END + .1, zp + .1), at(q, END + .1, zq + .1), at(q, END - .3, zq + .1), at(p, END - .3, zp + .1), UP)


def girders(m, detail):
    """The two rows of red columns, with arched girders of grey iron between them."""
    vs = np.linspace(SOUTH, END, BAYS + 1)
    for u, top in ((ROW_W, 38.7), (ROW_E, 39.2)):
        if not detail:
            for v in vs[2::2]:
                post(m, RED, u, v, PLATFORM - .1, top, .26, 4)
            continue
        for v in vs[1:]:
            v = min(v, END - .4)
            box(m, RED, u - .55, u + .55, v - .55, v + .55, PLATFORM - .1, PLATFORM + 1.3, (0,))
            box(m, WHITE, u - .62, u + .62, v - .62, v + .62, PLATFORM + 1.3, PLATFORM + 1.42)
            for d in (-.26, .26):
                box(m, RED, u - .2, u + .2, v + d - .1, v + d + .1, PLATFORM + 1.42, top, (0, 1))
            box(m, RED, u - .1, u + .1, v - .2, v + .2, PLATFORM + 1.42, top, (0, 1, 2, 4))
            # Two lamps on curved arms
            for hand in (-1, 1):
                t = np.linspace(np.pi, 0, 4)
                line = [at(u + hand * (1.35 + 1.05 * np.cos(x)), v, 36.2 + 1.05 * np.sin(x)) for x in t]
                line = [at(u + hand * .3, v, 35), *line, at(u + hand * 2.4, v, 35.7)]
                for p, q in zip(line, line[1:]):
                    bar(m, RED, p, q, .08, 3)
                for r0, r1, z0, z1 in ((.1, .27, 35.7, 35.4), (.27, .1, 35.4, 35.05)):
                    ring0, ring1 = ([at(u + hand * 2.4 + r * np.cos(x), v + r * np.sin(x), z) for x in np.linspace(0, 2 * np.pi, 6)]
                                    for r, z in ((r0, z0), (r1, z1)))
                    for i in range(5):
                        x = (i + .5) * np.pi / 2.5
                        quad(m, WHITE, ring0[i], ring0[i + 1], ring1[i + 1], ring1[i], way(np.cos(x), np.sin(x)))
        for a, b in zip(vs, vs[1:]):
            for d, look in ((-.16, LEFT), (.16, RIGHT)):
                t = np.linspace(-1, 1, 9)
                low = [at(u + d, (a + b) / 2 + (b - a) / 2 * x, top - .55 - 1.75 * x ** 4 * abs(x) ** .5) for x in t]
                for p, q in zip(low, low[1:]):
                    ribbon(m, DARK, p, q, .24, look, False)
                quad(m, DARK, at(u + d, a, top - .25), at(u + d, b, top - .25), at(u + d, b, top + .1), at(u + d, a, top + .1), look)
                for i in (1, 2, 3, 5, 6, 7):
                    p = low[i]
                    ribbon(m, DARK, p, np.array([p[0], top - .2 - LEVEL, p[2]]), .14, look, False)


def shed_walls(m, detail):
    """The long brick walls, with blind arches on both sides of the eastern one."""
    for look, u in ((RIGHT, WALL_E + .25), (LEFT, WALL_E - .25)):
        wall(m, BRICK, (u, -44), (u, END), DEPTH, 39.75, look)
    box(m, STONE if detail else BRICK, WALL_E - .4, WALL_E + .4, -44, END, 39.75, 40, ())
    quad(m, BRICK, at(WALL_E - .25, END, DEPTH), at(WALL_E + .25, END, DEPTH), at(WALL_E + .25, END, 39.75), at(WALL_E - .25, END, 39.75), AWAY)
    for look, u in ((LEFT, WALL_W - .25), (RIGHT, WALL_W + .25)):
        wall(m, BRICK, (u, -44), (u, 82), DEPTH, 35.5, look)
    quad(m, BRICK, at(WALL_W - .25, -44, 35.5), at(WALL_W + .25, -44, 35.5), at(WALL_W + .25, 82, 35.5), at(WALL_W - .25, 82, 35.5), UP)
    if not detail:
        return
    step = (END - SOUTH) / BAYS
    for k in range(BAYS):
        v = SOUTH + step * k
        for look, u, foot in ((LEFT, WALL_E - .25, 31.2), (RIGHT, WALL_E + .25, 30)):
            out = .14 if look is RIGHT else -.14
            for c in (.2, .5, .8):
                arched(m, DARK, (u, v + step * c), (0, 1), 1.02, foot + 3.6, 38.2, look, .02, 4)
                arched(m, BRICK, (u, v + step * c), (0, 1), .9, foot + 3.6, 38.06, look, .05, 4)
            for d in (.35, .65):
                box(m, STONE, *sorted((u, u + out)), v + step * d - .35, v + step * d + .35, 36.4, 37, ())
            box(m, BRICK, *sorted((u, u + out * 1.6)), v - .3, v + .3, DEPTH, 39.7, (0, 1))
        if v < 78:
            for c in (.25, .75):
                arched(m, DARK, (WALL_W + .25, v + step * c), (0, 1), 1.3, 32.6, 35, RIGHT, .04, 5)


def screen_boards(m, detail):
    """The grey boards at the northern ends of the low roofs, with a curved and toothed edge."""
    def boards(us, tops, v, low, rise):
        lows = [low + rise * (1 - (2 * k / (len(us) - 1) - 1) ** 2) for k in range(len(us))]
        foot, head = [at(u, v, z) for u, z in zip(us, lows)], [at(u, v, z) for u, z in zip(us, tops)]
        for look in (AWAY, NEAR):
            strip(m, WHITE, foot, head, look)
        if detail:
            for k, (a, b) in enumerate(zip(us, us[1:])):
                for j in range(3):
                    p, q = a + (b - a) * j / 3, a + (b - a) * (j + 1) / 3
                    zp, zq = (np.interp(x, us, lows) for x in (p, q))
                    for look in (AWAY, NEAR):
                        tri(m, WHITE, at(p, v, zp), at(q, v, zq), at((p + q) / 2, v, (zp + zq) / 2 - .35), look)
                if 1 < k < len(us) - 3:
                    top = (tops[k] + tops[k + 1]) / 2
                    arched(m, DARK, ((a + b) / 2, v), (1, 0), .3, lows[k] + .9, top - .35, AWAY, .04, 4)
    n = 9 if detail else 3
    us = np.linspace(LOW[0][0], LOW[1][0], n)
    boards(us, [np.interp(u, *zip(*LOW)) for u in us], 98.05, 34.4, .9)
    # The long canopy further north, and its toothed edges
    ridge = [(-15.4, 35.4), (-10.7, 36.6), (-6, 35.4)]
    us = np.linspace(-15.4, -6, n)
    boards(us, [np.interp(u, *zip(*ridge)) for u in us], 178, 34.5, .7)
    for (a, za), (b, zb), look in ((ridge[0], ridge[1], LEFT), (ridge[1], ridge[2], RIGHT)):
        p = [at(a, 82.6, za), at(b, 82.6, zb), at(b, 178, zb), at(a, 178, za)]
        quad(m, SLATE, *p, UP)
        quad(m, SLATE, *(x - .12 * UP for x in p), DOWN)
    # The piece that joins the canopy to the shed
    p = [at(-6, 82.6, 35.4), at(-5.2, 82.6, 35.6), at(-5.2, 98, 35.6), at(-6, 98, 35.4)]
    quad(m, SLATE, *p, UP)
    for u, look, v0 in ((-15.4, LEFT, 82.6), (-6, RIGHT, 98)):
        wall(m, WHITE, (u, v0), (u, 178), 34.5, 35.4, look, True)
        if detail:
            for v in np.arange(v0, 177.6, .9):
                for way_ in (look, -look):
                    tri(m, WHITE, at(u, v, 34.5), at(u, v + .9, 34.5), at(u, v + .45, 34.15), way_)
    wall(m, WHITE, (-15.4, 82.6), (-6, 82.6), 34.5, 35.4, NEAR, True)
    tri(m, WHITE, at(-15.4, 82.6, 35.4), at(-6, 82.6, 35.4), at(-10.7, 82.6, 36.6), NEAR)
    if detail:
        for v in np.arange(87, 176, 9.4):
            for u in (-12.3, -9.1):
                post(m, RED, u, v, PLATFORM, 35.3, .16, 6)
                for d in (-1.3, 1.3):
                    ribbon(m, DARK, at(u, v, 34.4), at(u, v + d, 35.5), .16, RIGHT)
            ribbon(m, DARK, at(-15.2, v, 35), at(-6.2, v, 35), .25, AWAY)


def tracks(m, detail):
    """Platforms, tracks and the ramps at their northern ends."""
    slope, low = END - 7, 30.45
    lip = 0 if detail else LIP
    flat(m, PAVING, WALL_W + .25, WALL_E - .25, -40, HEADS, PLATFORM)
    ramp(m, PAVING, WALL_W + .25, WALL_E - .25, -44, floor(-44), -40, PLATFORM)
    for u0, u1 in PLATFORMS:
        flat(m, PAVING, u0, u1, HEADS, slope, PLATFORM)
        ramp(m, PAVING, u0, u1, slope, PLATFORM, END + 1.8, low)
    flat(m, PAVING, WALL_E - .4, WALL_E - .25, HEADS, END, 31.4)
    for u0, u1, bed, count in BEDS:
        stop = 97.6 if u0 < 0 else END
        flat(m, DARK, u0, u1, HEADS, stop - 6, bed)
        ramp(m, DARK, u0, u1, stop - 6, bed, stop + 1.8, low)
        quad(m, DARK, at(u0, stop + 1.8, DEPTH), at(u1, stop + 1.8, DEPTH), at(u1, stop + 1.8, low + lip), at(u0, stop + 1.8, low + lip), AWAY)
        quad(m, STONE, at(u0, HEADS, bed), at(u1, HEADS, bed), at(u1, HEADS, PLATFORM), at(u0, HEADS, PLATFORM), AWAY)
        for u, look, edge in ((u0, RIGHT, -1), (u1, LEFT, 1)):
            if u < WALL_W + .3 or u > WALL_E - .5:
                continue
            quad(m, STONE, at(u, HEADS, DEPTH), at(u, slope, DEPTH), at(u, slope, PLATFORM + lip), at(u, HEADS, PLATFORM + lip), look)
            quad(m, STONE, at(u, slope, DEPTH), at(u, END + 1.8, DEPTH), at(u, END + 1.8, low + lip), at(u, slope, PLATFORM + lip), look)
            if detail:
                for a, b, name in ((0, .4, WHITE), (1.1, 1.25, STONE)):
                    flat(m, name, *sorted((u + edge * a, u + edge * b)), HEADS, slope, PLATFORM + .02)
        if not detail:
            continue
        for c in ((u0 + u1) / 2 + d for d in ((-1.7, 1.7) if count == 2 else (0,))):
            for d in (-.72, .72):
                box(m, WHITE, c + d - .05, c + d + .05, HEADS + 1.4, stop - 6, bed, bed + .13, (0, 2, 4))
            box(m, RED, c - 1.2, c + 1.2, HEADS + .6, HEADS + 1.2, bed + .55, bed + 1.05, ())
            for d in (-.72, .72):
                box(m, DARK, c + d - .14, c + d + .14, HEADS + .2, HEADS + 1.2, bed, bed + .6, (0,))
    wall(m, PAVING, (PLATFORMS[0][0], END + 1.8), (PLATFORMS[1][1], END + 1.8), DEPTH, low + lip, AWAY)
    if not detail:
        # The map's own platforms drop just before the end, and people got in below the floor there. A step catches them.
        flat(m, PAVING, PLATFORMS[0][0], BEDS[-1][1], END + 1.8, END + 2.6, low - .3)
    # West of the first bed the wall of the shed ends early. In the south-east a wall closes the shed beside the concourse.
    u0, _, bed, _ = BEDS[0]
    strip(m, STONE, [at(u0, v, DEPTH) for v in (82, 91.6, 99.4)], [at(u0, v, z + lip) for v, z in ((82, bed), (91.6, bed), (99.4, low))], LEFT)
    wall(m, BRICK, (HALL_E, SOUTH), (WALL_E, SOUTH), DEPTH, 38.4, NEAR, True)
    # The platform under the long canopy
    ends = 88, 170
    flat(m, PAVING, -15, -6.2, *ends, PLATFORM)
    for a, b in ((ends[0], 83), (ends[1], 178)):
        z = 30.65 if a < 100 else 31.3
        ramp(m, PAVING, -15, -6.2, a, PLATFORM, b, z)
    wall(m, STONE, (-15, 178), (-6.2, 178), DEPTH, 31.3 + lip, AWAY)
    for u, look in ((-15, LEFT), (-6.2, RIGHT)):
        points = [(83, 30.65), (88, PLATFORM), (170, PLATFORM), (178, 31.3)]
        strip(m, STONE, [at(u, v, DEPTH) for v, _ in points], [at(u, v, z + lip) for v, z in points], look)
        if detail:
            d = .4 if look is LEFT else -.4
            flat(m, WHITE, *sorted((u, u + d)), *ends, PLATFORM + .02)
    if detail:
        # The gates between the concourse and the platforms
        for u in np.arange(-3.6, 31, 1.15):
            box(m, DARK, u - .12, u + .12, -39.6, -38, PLATFORM, PLATFORM + 1.05, (0,))
        for a, b in ((-4.8, 8), (12, 31)):
            box(m, DARK, a, b, -39.1, -38.6, PLATFORM + 2.6, PLATFORM + 3.4, ())
            for u in np.linspace(a + .2, b - .2, 4):
                post(m, DARK, u, -38.85, PLATFORM, PLATFORM + 2.6, .15, 4)


# The concourse

def concourse(m, detail):
    ridges = np.arange(-47, -72, -6.)
    lines = [(-44, 40.6)]
    for v in ridges:
        lines += [(v, RIDGE), (v - 3, VALLEY)]
    lines += [(BACK, 41.2)]
    for (a, za), (b, zb) in zip(lines, lines[1:]):
        # Glass on both slopes, between bands of slate
        for p, q, name in ((0, .16, SLATE), (.16, .84, GLASS), (.84, 1, SLATE)) if detail else ((0, 1, GLASS),):
            c = [at(u, a + (b - a) * x, za + (zb - za) * x) for u, x in ((WEST, p), (HALL_E, p), (HALL_E, q), (WEST, q))]
            quad(m, name, *c, UP)
            if detail:
                quad(m, name, *(x - .12 * UP for x in c), DOWN)
        if detail:
            for u in np.arange(WEST + 2.2, HALL_E, 2.2):
                ribbon(m, SLATE, at(u, a, za + .05), at(u, b, zb + .05), .12, UP, False)
    if not detail:
        flat(m, SLATE, WEST, HALL_E, BACK, SOUTH, VALLEY - .3, DOWN)
    # The walls. Shops line the northern one, with a glass screen above them.
    # The pub and the building in the west of the map reach a little into the outline, so the walls stand clear of them.
    clear_u, clear_v = -60, -75.2
    for a, b, look in (((clear_u, clear_v), (clear_u, -60.6), RIGHT), ((clear_u, -60.6), (WEST, -60.6), AWAY),
                       ((WEST, -60.6), (WEST, -57.5), RIGHT), ((WEST, -46), (WEST, SOUTH), RIGHT), ((HALL_E, BACK), (HALL_E, SOUTH), LEFT)):
        wall(m, BRICK, a, b, 30.2, 41, look)
    wall(m, BRICK, (WEST, -57.5), (WEST, -46), 35.6, 41, RIGHT)
    wall(m, BRICK, (clear_u, clear_v), (-36.1, clear_v), 30, 41.2, AWAY)
    wall(m, BRICK, (-36.1, clear_v), (-36.1, BACK), 30, 41.2, RIGHT)
    for a, b in ((-36.1, 8.4), (17.1, HALL_E)):
        wall(m, BRICK, (a, BACK), (b, BACK), 30, 41.2, AWAY)
    wall(m, BRICK, (8.4, BACK), (17.1, BACK), 36, 41.2, AWAY)
    wall(m, BRICK, (WEST, BACK), (-36.4, BACK), DEPTH, 41.2, NEAR)
    gap = WALL_W - .25
    wall(m, BRICK, (WEST, SOUTH), (gap, SOUTH), DEPTH, 40.7, AWAY)
    wall(m, BRICK, (WEST, -61), (WEST, BACK), 37.5, 41, LEFT)
    wall(m, BRICK, (WEST, -60.6), (WEST, BACK), DEPTH, 31.4, LEFT)
    wall(m, BRICK, (WEST, -44), (WEST, -61), 36.4, 41, LEFT)
    wall(m, STONE, (WEST, SOUTH - .1), (gap, SOUTH - .1), 31, 36.6, NEAR)
    wall(m, GLASS, (WEST, SOUTH - .1), (gap, SOUTH - .1), 36.6, 40.6, NEAR)
    # The iron beam over the way to the platforms, and the wall above the lower roofs of the shed
    for u0, u1, z0 in ((gap, ROW_W, 35.4), (ROW_W, WALL_E, 38.4)):
        wall(m, DARK, (u0, SOUTH), (u1, SOUTH), z0 if detail else z0 + 1, 40.7, AWAY, True)
    for v0, v1 in zip([v for v, _ in FLOOR][1:9], [v for v, _ in FLOOR][2:9]):
        ramp(m, PAVING, WEST, HALL_E, v0, floor(v0), v1, floor(v1))
    if not detail:
        return
    # Arches and a band of stone on the wall behind the front
    for u0, u1, v, places in ((clear_u, -36.1, clear_v, (-56, -48, -40)), (-36.1, HALL_E, BACK, (-32, -24, -16, -8, 2, 22.5))):
        f = facing(m, (u0, v), (u1, v), (0, -90))
        f.box(STONE, 0, f.length, h(36.4), h(36.8), 0, .3)
        for u in places:
            f.relief(STONE, f.opening(u - u0, 1.75, h(30.5), h(35.4), True, 6), 0, .08, "none")
            f.relief(GLASS, f.opening(u - u0, 1.45, h(30.8), h(35.1), True, 6), 0, .14, "none")
    # Shop fronts, and arches of iron before the glass
    for k in range(8):
        a = WEST + .6 + k * 6.95
        f = facing(m, (a, SOUTH - .1), (a + 6.4, SOUTH - .1), (a, 0))
        f.box(STONE, -.25, 6.65, h(36.1), h(36.6), 0, .4)
        f.box(DARK, .3, 6.1, h(34.9), h(35.9), 0, .12)
        f.relief(GLASS, zbox(.4, 6, 31.6, 34.8), 0, .06, "none")
        for x in (.4, 2.2, 4.2, 6):
            f.relief(WHITE, zbox(x - .07, x + .07, 31.6, 34.8), 0, .1, "none")
        t = np.linspace(np.pi, 0, 9)
        line = [f.at(3.2 + 3.1 * np.cos(x), h(37 + 2.6 * np.sin(x)), .1) for x in t]
        for p, q in zip(line, line[1:]):
            ribbon(m, DARK, p, q, .22, NEAR, False)
        for x in (-.1, 1.6, 3.2, 4.8):
            f.relief(DARK, zbox(x - .09, x + .09, 36.6, 40.6), 0, .08, "none")
    # Grey trusses along the valleys on columns with red feet, and trusses across them
    for v in (-50, -56, -62, -68):
        for z in (40.35, 38.9):
            for look in (AWAY, NEAR):
                quad(m, DARK, at(WEST, v, z), at(HALL_E, v, z), at(HALL_E, v, z + .22), at(WEST, v, z + .22), look)
        us = np.linspace(WEST, HALL_E, 33)
        for k, (a, b) in enumerate(zip(us, us[1:])):
            z = (39.1, 40.4) if k % 2 else (40.4, 39.1)
            ribbon(m, DARK, at(a, v, z[0]), at(b, v, z[1]), .16, AWAY)
    for u in np.linspace(WEST + 11, HALL_E - 11, 6):
        for v in (-56, -68):
            post(m, RED, u, v, 30.6, 34.6, .24, 6)
            post(m, DARK, u, v, 34.6, 40.4, .2, 6)
        t = np.linspace(-1, 1, 9)
        for v0, v1 in ((-44.2, -56), (-56, -68), (-68, BACK)):
            line = [at(u, (v0 + v1) / 2 + (v1 - v0) / 2 * x, 38.9 - 2.4 * x ** 4) for x in t]
            for p, q in zip(line, line[1:]):
                ribbon(m, DARK, p, q, .22, RIGHT)
            quad(m, DARK, at(u, v0, 40.1), at(u, v1, 40.1), at(u, v1, 40.35), at(u, v0, 40.35), RIGHT)
            quad(m, DARK, at(u, v0, 40.1), at(u, v1, 40.1), at(u, v1, 40.35), at(u, v0, 40.35), LEFT)
            for p in line[1:-1]:
                ribbon(m, DARK, p, np.array([p[0], 40.2 - LEVEL, p[2]]), .13, RIGHT)
    # The round bench of the photo, in red
    for r0, r1, z in ((1.4, 2, .45), (1.2, 1.4, .95)):
        t = np.linspace(0, 2 * np.pi, 13)
        z += floor(-60)
        a, b = ([at(-2 + r * np.cos(x), -60 + r * np.sin(x), z) for x in t] for r in (r0, r1))
        strip(m, RED, a, b, UP)
        strip(m, RED, b, [p - .45 * UP for p in b], UP + .01 * RIGHT)


def west_hall(m, detail):
    """The low entrance hall in the west: a brick wall with three arches and a parapet."""
    a, b = (-77.4, -44.4), (-75.4, -56)
    f = facing(m, a, b, (0, -50))
    long, top = f.length, 38.1
    spots = [(2.3, 1.75), (6.35, 1.35), (9.9, 1.05)]            # the doors, the way in and the small doors, from the north
    def arch(x, half, z0=DEPTH):
        t = np.linspace(0, np.pi, 9 if detail else 5)
        return s.Polygon([(x - half, h(z0)), (x + half, h(z0)), *zip(x + half * np.cos(t), h(33.9) + half * .62 * np.sin(t))])
    way_in = arch(*spots[1])
    holes = [arch(*p) for p in spots]
    f.relief(BRICK, zbox(0, long, DEPTH, top).difference(s.union_all(holes) if detail else way_in), -.6, 0, "holes")
    for z0, z1, d in ((33.55, 33.85, .15), (top - .25, top, .22)) if detail else ():
        part = zbox(-.15, long + .1, z0, z1).difference(s.union_all([x.buffer(.3) for x in holes]))
        f.relief(STONE, part, 0, d)
    if detail:
        for hole, (x, half) in zip(holes, spots):
            ring = hole.buffer(.36).difference(hole).intersection(zbox(-1, 20, 33.7, 40))
            f.relief(BRICK, ring, 0, .22)
            f.relief(STONE, hole.buffer(.46).difference(hole.buffer(.36)).intersection(zbox(-1, 20, 33.7, 40)), 0, .24)
            for hand in (-1, 1):
                for z in (30.6, 31.8, 33):
                    f.box(STONE, *sorted((x + hand * half, x + hand * (half + .45))), h(z), h(z + .6), 0, .07)
            f.box(STONE, x - 1.05, x + 1.05, h(36.95), h(37.1), 0, .14)
            f.box(STONE, x - 1.05, x + 1.05, h(35.55), h(35.7), 0, .14)
            for k in range(4):
                f.box(STONE, x - 1 + k * .58, x - .74 + k * .58, h(35.7), h(36.95), 0, .1)
            f.relief(DARK, zbox(x - 1, x + 1, 35.7, 36.95), 0, .03, "none")
            if x == spots[1][0]:
                continue
            f.relief(DARK, hole.intersection(zbox(0, 20, 27, 33.1)), -.5, -.45, "none")
            f.relief(WHITE, hole.intersection(zbox(0, 20, 33.1, 33.7)), -.5, -.4, "none")
            f.relief(GLASS, hole.intersection(zbox(0, 20, 33.7, 40)), -.5, -.45, "none")
            for k in range(-2, 3):
                f.relief(WHITE, s.box(x + k * half / 3 - .04, h(33.7), x + k * half / 3 + .04, h(34.4)).intersection(hole), -.5, -.4, "none")
    else:
        for x, half in (spots[0], spots[2]):
            f.relief(DARK, zbox(x - half, x + half, 30, 34), 0, .05, "none")
        lines(f, 0, long, 37.8)
    # The northern side, the inside and the roof with its low ridges
    wall(m, BRICK, a, (WEST, SOUTH - .2), DEPTH, 37.6, AWAY)
    wall(m, BRICK, (-76.8, -45), (WEST, -45), 30.3, 37, NEAR)
    wall(m, BRICK, (-75, -57.5), (WEST, -57.5), 30.3, 37, AWAY)
    wall(m, BRICK, (-75.4, -56), (-68.7, -61.2), DEPTH, 37.4, NEAR)
    roof = [(-44.3, 36.8), (-47.2, 37.9), (-50, 36.6), (-53, 37.7), (-56, 36.6), (-59.5, 37.8), (-61, 37)]
    left = lambda v: np.interp(v, [-61, -56, -44.4], [-68.7, -75.2, -77.2])
    for (p, zp), (q, zq) in zip(roof, roof[1:]):
        quad(m, SLATE, at(left(p), p, zp), at(WEST, p, zp), at(WEST, q, zq), at(left(q), q, zq), UP)
    flat(m, WHITE, -75.3, WEST, -57.5, -45, 36.2, DOWN)
    for p, q, zp, zq in ((-58, -51.5, 31.2, 31.2), (-51.5, -44.6, 31.2, 31.6)):
        quad(m, PAVING, at(-73.4, p, zp), at(WEST, p, floor(p)), at(WEST, q, floor(q)), at(-73.4, q, zq), UP)
    quad(m, PAVING, at(-73.4, -58, 31.2), at(-73.4, -51.5, 31.2), at(-76, -51.5, 30.72), at(-75, -58, 30.72), UP)
    quad(m, PAVING, at(-73.4, -51.5, 31.2), at(-73.4, -44.6, 31.6), at(-77.2, -44.6, 30.72), at(-76, -51.5, 30.72), UP)


# The brick buildings

def sash(f, w, pediment=False, arch=False, d=-.22):
    """A window with a frame of stone. The wall already has the hole."""
    x0, y0, x1, y1 = w.bounds
    f.relief(GLASS, w, d, d, "none")
    f.reveal(BRICK, w, d, 0)
    middle = y0 + (y1 - y0) * (.62 if arch else .5)
    f.relief(WHITE, s.box(x0, middle - .06, x1, middle + .06), d, d + .08, "none")
    f.relief(WHITE, s.box((x0 + x1) / 2 - .05, y0, (x0 + x1) / 2 + .05, y1).intersection(w), d, d + .07, "none")
    if arch:
        for q in (.25, .75):
            f.relief(WHITE, s.box(x0 + (x1 - x0) * q - .03, middle, x0 + (x1 - x0) * q + .03, y1).intersection(w), d, d + .06, "none")
        spring = y1 - (x1 - x0) / 2
        f.relief(STONE, w.buffer(.3).difference(w).intersection(s.box(x0 - 9, spring, x1 + 9, 99)), 0, .1)
        for a, b in ((x0 - .3, x0), (x1, x1 + .3)):
            for k in range(3):
                f.relief(STONE, s.box(a, y0 + k * (spring - y0) / 3, b, y0 + (k + .62) * (spring - y0) / 3), 0, .08, "none")
        f.box(STONE, (x0 + x1) / 2 - .14, (x0 + x1) / 2 + .14, y1, y1 + .5, 0, .2)
    else:
        f.relief(STONE, w.buffer(.28, join_style="mitre").difference(w), 0, .1)
        f.box(STONE, x0 - .42, x1 + .42, y1 + .28, y1 + .46, 0, .24)
        if pediment:
            f.pediment(STONE, x0 - .45, x1 + .45, y1 + .52, .55, 0, .26)
    f.box(STONE, x0 - .32, x1 + .32, y0 - .16, y0, 0, .2)


def plain(f, places, half, z0, z1):
    """Windows for the simple file: glass on a frame of stone."""
    for x in places:
        f.relief(STONE, zbox(x - half - .28, x + half + .28, z0 - .2, z1 + .5), 0, .06, "none")
        f.relief(GLASS, zbox(x - half, x + half, z0, z1), 0, .12, "none")


def lines(f, x0, x1, *heights):
    """Bands of stone for the simple file."""
    for z in heights:
        f.relief(STONE, zbox(x0, x1, z, z + .3), 0, .08, "none")


def dutch(c, half, z0, z1):
    """The outline of a gable with shoulders and a small flat top."""
    k = (z1 - z0) / 5.8
    right = [(half, z0), (half, z0 + .5 * k), (half * .9, z0 + .75 * k), (half * .53, z0 + 3.1 * k), (half * .53, z0 + 3.65 * k),
             (half * .44, z0 + 3.75 * k), (half * .1, z1)]
    return s.Polygon([*((c + x, h(z)) for x, z in right), *((c - x, h(z)) for x, z in right[::-1])])


def urn(f, c, z, size=1.):
    f.lathe(STONE, c, -.2, [(.42 * size, h(z)), (.46 * size, h(z + .5 * size)), (.2 * size, h(z + .75 * size)), (.42 * size, h(z + 1.15 * size)),
                           (.2 * size, h(z + 1.55 * size)), (.14 * size, h(z + 1.8 * size)), (.22 * size, h(z + 2.05 * size)),
                           (.01, h(z + 2.35 * size))], 8)


def gable(f, c, half, z0, z1, windows, detail, size=1.):
    shape = dutch(c, half, z0, z1)
    solid = shape.difference(s.union_all(windows)) if windows and detail else shape
    f.relief(BRICK, solid, -.4, 0, "all" if detail else "none")
    # Its back, which looks over the roof
    t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
    back = f.map(np.array(t), -.4)
    f.m.add(BRICK, back if f.flip else back[:, ::-1])
    if not detail:
        f.relief(STONE, shape.difference(shape.buffer(-.35, join_style="mitre")).intersection(zbox(-99, 99, z0 + .35, 99)), 0, .08, "none")
        f.box(STONE, c - .25, c + .25, h(z1), h(z1 + 1.8 * size), -.45, .05)
    if detail:
        inner = shape.buffer(-.26, join_style="mitre")
        f.relief(STONE, shape.difference(inner).intersection(zbox(-99, 99, z0 + .35, 99)), -.45, .1)
        for hand in (-1, 1):
            f.box(STONE, *sorted((c + hand * half * .42, c + hand * half * .6)), h(z0 + (z1 - z0) * .63), h(z0 + (z1 - z0) * .67), -.4, .2)
        urn(f, c, z1 - .1, size)


def band(f, x0, x1, z, deep=.16, tall=.22):
    f.box(STONE, x0, x1, h(z), h(z + tall), 0, deep)


def chimney(m, u, v, long, deep, z0, z1, detail, pots=4):
    box(m, BRICK, u - long / 2, u + long / 2, v - deep / 2, v + deep / 2, z0, z1, (0,))
    if detail:
        for z, d in ((z1 - 1.05, .1), (z1 - .4, .16)):
            box(m, BRICK, u - long / 2 - d, u + long / 2 + d, v - deep / 2 - d, v + deep / 2 + d, z, z + .3, ())
        for k in range(pots):
            q = (k + .5) / pots - .5
            post(m, STONE, u + (q * long if long > deep else 0), v + (q * deep if long <= deep else 0), z1, z1 + .55, .15, 5)


def cross_roof(m, u, half, z0, z1, v0, back):
    """The small roof behind a gable of the front, which runs into the main slope."""
    for hand, look in ((-1, LEFT), (1, RIGHT)):
        tri(m, SLATE, at(u, v0, z1), at(u, back, z1), at(u + hand * half, v0, z0), look + UP)


def front(m, detail):
    """The three gables along the street, with the way in between them."""
    left, right = -9, 22.6
    f = facing(m, (left, STREET), (right, STREET), (0, 0))
    q = lambda u: u - left                                  # a place on the wall
    wall_ = zbox(0, q(right), DEPTH, EAVES)
    portal = zbox(q(6.5), q(19), DEPTH, 36.7)
    def bow(u, half, spring, rise):
        t = np.linspace(0, np.pi, 13 if detail else 5)
        return s.Polygon([(q(u) - half, h(DEPTH)), (q(u) + half, h(DEPTH)), *zip(q(u) + half * np.cos(t), h(spring) + rise * np.sin(t))])
    main = bow(12.75, 3, 34.1, 1.35)
    doors = [main, bow(8.1, .85, 34.3, .85), bow(17.4, .85, 34.3, .85)]
    if detail:
        ground = [f.opening(q(u), .8, h(31.7), h(35.2), True, 8) for u in (-6.9, -4.6, -1.3, 1.5, 4.9, 20.7)]
        upper = [zbox(q(u) - .65, q(u) + .65, 36.95, 39.2) for u in (-6.9, -4.6, -1.3, 1.5, 4.9, 8.2, 11.2, 14.3, 17.4, 20.7)]
        attic = [zbox(q(.1) - .85, q(.1) + .85, 41.6, 43.4)]
        round_ = [f.opening(q(12.75), .6, h(41.2), h(43.4), True, 8)]
        f.relief(BRICK, wall_.difference(s.union_all([portal, *ground, *upper, *round_])), 0, 0, "none")
        for w in ground:
            sash(f, w, arch=True)
        for k, w in enumerate(upper):
            sash(f, w, k in (6, 7))
        f.relief(STONE, portal.difference(s.union_all(doors)), -.5, .25)
        for d in doors:
            ring = d.buffer(.35).difference(d).intersection(zbox(0, 99, 33.9, 40))
            f.relief(STONE, ring, .25, .42)
        for u in (6.9, 9.35, 16.15, 18.6):
            for z in (31.2, 32.4):
                f.box(STONE, q(u) - .45, q(u) + .45, h(z), h(z + .16), .25, .34)
            f.box(STONE, q(u) - .5, q(u) + .5, h(33.95), h(34.25), .25, .42)
        f.cornice(STONE, q(6.3), q(19.2), h(36.35), h(36.85), .35, .25)
        f.bump(STONE, q(12.75), h(35.95), .4, .4, .3, 6)
        # The globe lamp over the arch
        f.lathe(WHITE, q(12.75), 1.1, [(.02, h(36.55)), (.24, h(36.7)), (.24, h(36.95)), (.02, h(37.1))], 6)
        for z0, z1, d0, d1 in ((37.8, 37.9, 0, 1.15), (37.1, 37.8, 1.05, 1.15)):
            f.box(DARK, q(12.7), q(12.8), h(z0), h(z1), d0, d1, ())
        for a, b, z in ((left, 6.5, SILL - .05), (19, right, SILL - .05), (left, right, EAVES - .25), (left, 6.5, 33.45), (19, right, 33.45)):
            pieces = zbox(q(a), q(b), z, z + .22).difference(s.union_all([w.buffer(.45) for w in ground + round_]))
            f.relief(STONE, pieces, 0, .14)
        gable(f, q(.1), 3.1, 41.2, 45.4, attic, True, .8)
        sash(f, attic[0], True)
        gable(f, q(12.75), 2.5, 41.2, 45.2, round_, True, .8)
        sash(f, round_[0], arch=True)
        # The parapet between the gables, with two stone balls
        for a, b in ((left, -3), (3.2, 10.2), (15.3, right)):
            f.relief(BRICK, zbox(q(a), q(b), EAVES, EAVES + .55), -.35, 0)
            f.box(STONE, q(a), q(b), h(EAVES + .55), h(EAVES + .7), -.42, .1)
        for u in (8.6, 16.9):
            f.lathe(STONE, q(u), -.18, [(.26, h(41.9)), (.2, h(42.4)), (.3, h(42.7)), (.02, h(43.2))], 6)
        for u in (3.35, -3.1):
            f.box(DARK, q(u) - .07, q(u) + .07, h(29.5), h(41), .02, .18, (0,))
    else:
        f.relief(BRICK, wall_.difference(portal), 0, 0, "none")
        f.relief(STONE, portal.difference(s.union_all(doors)), 0, .2, "none")
        plain(f, [q(u) for u in (-6.9, -4.6, -1.3, 1.5, 4.9, 20.7)], .8, 31.7, 34.9)
        plain(f, [q(u) for u in (-6.9, -4.6, -1.3, 1.5, 4.9, 8.2, 11.2, 14.3, 17.4, 20.7)], .65, 36.95, 39.2)
        lines(f, 0, q(6.5), 33.45, 36.4)
        lines(f, q(19), q(right), 33.45, 36.4)
        lines(f, 0, q(right), 40.9)
        gable(f, q(.1), 3.1, 41.2, 45.4, [], False)
        gable(f, q(12.75), 2.5, 41.2, 45.2, [], False)
        plain(f, [q(.1)], .85, 41.6, 43.4)
        plain(f, [q(12.75)], .6, 41.4, 43.2)
    # The passage to the concourse
    u0, u1 = 7.2, 18.3
    ramp(m, PAVING, u0, u1, STREET + .2, floor(STREET), BACK, floor(BACK))
    ramp(m, PAVING, u0, u1, STREET - .6, 30.05, STREET + .2, floor(STREET))
    quad(m, WHITE, at(u0, STREET + .4, 35.95), at(u1, STREET + .4, 35.95), at(u1, BACK, 36), at(u0, BACK, 36), DOWN)
    for u, look in ((u0, RIGHT), (u1, LEFT)):
        wall(m, STONE, (u, STREET + .4), (u, BACK), 29.9, 36, look)
    if detail:
        for u in (9.35, 16.15):
            for v in (-80, -77):
                box(m, STONE, u - .4, u + .4, v - .4, v + .4, 30.3, 36, (0, 1))
    # The roofs behind
    top, rear = 45.6, -75.8
    middle = -80
    for v, z, look in ((STREET + .3, EAVES + .1, NEAR), (rear, 41.3, AWAY)):
        quad(m, SLATE, at(left, v, z), at(27.8, v, z), at(27.8, middle, top), at(left, middle, top), look + UP)
    cross_roof(m, .1, 3, 41.4, 44.9, STREET + .35, -80.8)
    cross_roof(m, 12.75, 2.4, 41.4, 44.6, STREET + .35, -81.1)
    if detail:
        for u in (6.4, 19.5):
            # Dormers with white gables
            d = facing(m, (u - 1.25, STREET + 1.3), (u + 1.25, STREET + 1.3), (u, 0))
            d.box(WHITE, 0, 2.5, h(42), h(43.4), -2, 0)
            d.relief(GLASS, zbox(.2, 2.3, 42.2, 43.25), 0, .04, "none")
            for x in (.72, 1.25, 1.78):
                d.relief(WHITE, zbox(x - .04, x + .04, 42.2, 43.25), 0, .08, "none")
            d.pediment(WHITE, -.2, 2.7, h(43.5), .85, -.3, .2)
            for hand, look in ((-1.45, LEFT), (1.45, RIGHT)):
                quad(m, SLATE, at(u + hand, STREET + 1.1, 43.5), at(u, STREET + 1.1, 44.4), at(u, -81, 44.4), at(u + hand, -82, 43.5), look + UP)
        flat(m, DARK, left, right, middle - .12, middle + .12, top + .05)
    for u, v in ((-8, -79.2), (4.2, -78.8), (11, -79.6), (18, -80.6), (23.9, -80.4)):
        chimney(m, u, v, 1.3, 2.1, 43, 48.4, detail)


def east_wing(m, detail):
    """The tall gable at the corner, and the long range behind it."""
    u0, u1, v0 = 22.6, 32.9, -85.65
    f = facing(m, (u0, v0), (u1, v0), (28, 0))
    long, c = f.length, f.length / 2
    side_ = facing(m, (u1, v0), (u1 - .1, SOUTH), (0, -60))
    if detail:
        ground = [f.opening(c + x, .95, h(31.7), h(35.3), True, 8) for x in (-2.75, 0, 2.75)]
        upper = [zbox(c + x - .8, c + x + .8, 36.95, 39.25) for x in (-2.75, 0, 2.75)]
        attic = [zbox(c - 1.35, c + 1.35, 41.6, 43.7)]
        f.relief(BRICK, zbox(0, long, DEPTH, EAVES).difference(s.union_all(ground + upper)), 0, 0, "none")
        for w in ground:
            sash(f, w, arch=True)
        for k, w in enumerate(upper):
            sash(f, w, k == 1)
        gable(f, c, long / 2, EAVES, 47, attic, True)
        sash(f, attic[0], True)
        for z in (SILL - .1, EAVES - .25):
            band(f, 0, long, z)
        f.relief(STONE, zbox(0, long, 33.45, 33.7).difference(s.union_all([w.buffer(.45) for w in ground])), 0, .14)
        f.relief(STONE, zbox(0, long, DEPTH, 31).difference(s.union_all(ground)), 0, .12)
        # The side towards the street in the east
        rows = [side_.length * (k + .5) / 12 for k in range(12)]
        low = [zbox(x - .65, x + .65, 31.8, 34.4) for x in rows]
        high = [zbox(x - .6, x + .6, 36.9, 39) for x in rows]
        side_.relief(BRICK, zbox(0, side_.length, DEPTH, 41.2).difference(s.union_all(low + high)), 0, 0, "none")
        for w in low + high:
            sash(side_, w)
        for z in (SILL - .1, 40.9):
            band(side_, 0, side_.length, z)
    else:
        f.relief(BRICK, zbox(0, long, DEPTH, EAVES), 0, 0, "none")
        plain(f, [c + x for x in (-2.75, 0, 2.75)], .95, 31.7, 35)
        plain(f, [c + x for x in (-2.75, 0, 2.75)], .8, 36.95, 39.25)
        plain(f, [c], 1.35, 41.6, 43.7)
        lines(f, 0, long, 36.4, 40.9)
        gable(f, c, long / 2, EAVES, 47, [], False)
        side_.relief(BRICK, zbox(0, side_.length, DEPTH, 41.2), 0, 0, "none")
        places = [side_.length * (k + .5) / 12 for k in range(12)]
        plain(side_, places, .65, 31.8, 34.4)
        plain(side_, places, .6, 36.9, 39)
        lines(side_, 0, side_.length, 36.4, 40.9)
    wall(m, BRICK, (u0, v0), (u0, STREET), DEPTH, EAVES, LEFT)
    middle, rear = (u0 + u1) / 2, -73.8
    for u, look in ((u0, LEFT), (u1, RIGHT)):
        quad(m, SLATE, at(u, v0 + .3, EAVES + .1), at(u, rear, EAVES + .1), at(middle, rear, 46.5), at(middle, v0 + .3, 46.5), look + UP)
    tri(m, BRICK, at(u0, rear, 41), at(u1, rear, 41), at(middle, rear, 46.5), AWAY)
    chimney(m, 32.2, -80.5, 1.1, 2.2, 41, 47.6, detail)
    # The roof of the long range
    ridge = 28.2
    quad(m, SLATE, at(ridge, rear, 42.4), at(u1, rear, 41.2), at(u1, SOUTH, 41.2), at(ridge, SOUTH, 42.4), RIGHT + UP)
    wall(m, BRICK, (HALL_E, BACK), (HALL_E, SOUTH), 40.4, 42.2, LEFT)
    quad(m, SLATE, at(HALL_E, rear, 42.2), at(ridge, rear, 42.4), at(ridge, SOUTH, 42.4), at(HALL_E, SOUTH, 42.2), UP)
    quad(m, BRICK, at(HALL_E, SOUTH, 38), at(u1, SOUTH, 38), at(u1, SOUTH, 41.2), at(HALL_E, SOUTH, 42.3), AWAY)
    for v in (-52, -61, -70):
        chimney(m, 31.2, v, 1.9, 1.1, 41, 44.2, detail)


def pavilion(m, detail):
    """The tall building behind the canopy, with two gables and two towers with pointed roofs."""
    u0, u1, v0, v1 = -36.4, -9, -88.2, BACK
    top, peak = 44.6, 49
    a, b = -33.2, -12.2
    f = facing(m, (a, v0), (b, v0), (-20, 0))
    long = f.length
    q = lambda u: u - a
    halls = (-28.9, -16.6)                  # the middles of the gables
    shape = zbox(0, long, DEPTH, top)
    if detail:
        doors = [f.opening(q(u), .95, h(30), h(34.4), True, 8) for u in (-31.4, -28.9, -26.4, -22.7, -19.1, -16.6, -14.1)]
        first = [zbox(q(u) - .6, q(u) + .6, 38.4, 40.6) for u in (-30.6, -27.2, -22.7, -18.3, -14.9)]
        second = [zbox(q(u) - .55, q(u) + .55, 41.9, 43.7) for u in (-30.6, -27.2, -22.7, -18.3, -14.9)]
        f.relief(BRICK, shape.difference(s.union_all(doors + first + second)), 0, 0, "none")
        for w in doors:
            f.reveal(STONE, w, -.4, 0)
            f.relief(DARK, w, -.4, -.4, "none")
            f.relief(STONE, w.buffer(.3).difference(w).intersection(zbox(0, 99, 30, 60)), 0, .12)
        for k, w in enumerate(first + second):
            sash(f, w, k in (0, 1, 3, 4))
        for z in (37.7, 41.1, top - .3):
            band(f, 0, long, z)
        f.relief(BRICK, zbox(q(-24.6), q(-20.8), top, top + .6), -.35, 0)
    else:
        f.relief(BRICK, shape, 0, 0, "none")
        places = [q(u) for u in (-30.6, -27.2, -22.7, -18.3, -14.9)]
        plain(f, places, .6, 38.4, 40.6)
        plain(f, places, .55, 41.9, 43.7)
        lines(f, 0, long, 37.7, 41.1, top - .3)
    for u in halls:
        attic = [zbox(q(u) - .8, q(u) + .8, 45.2, 46.8)] if detail else []
        gable(f, q(u), 4.2, top, peak + .5, attic, detail, .9)
        if detail:
            sash(f, attic[0], True)
        # Two long roofs, with a third one across between them
        for hand, look in ((-1, LEFT), (1, RIGHT)):
            quad(m, SLATE, at(u + hand * 4.3, v0 + .3, top), at(u + hand * 4.3, v1, top), at(u, v1, peak), at(u, v0 + .3, peak), look + UP)
        tri(m, BRICK, at(u - 4.3, v1, top), at(u + 4.3, v1, top), at(u, v1, peak), AWAY)
    for v, look in ((-85, NEAR), (-77, AWAY)):
        quad(m, SLATE, at(halls[0], v, top + .02), at(halls[1], v, top + .02), at(halls[1], -81, peak - .1), at(halls[0], -81, peak - .1), look + UP)
    flat(m, SLATE, u0, u1, v0 + .2, v1, top)
    # Its other sides
    wall(m, BRICK, (u0, v1), (u1, v1), 40.6, top, AWAY)
    for u, look, d in ((u0, LEFT, a), (u1, RIGHT, b)):
        wall(m, BRICK, (u, -86.2), (u, v1), DEPTH, top, look)
        wall(m, BRICK, (d, v0), (d, -86.2), DEPTH, top, look)
        wall(m, BRICK, (u, -86.2), (d, -86.2), DEPTH, top, NEAR)
    for hand, u in ((LEFT, u0), (RIGHT, u1)):
        # The towers: a band of stone with round windows under a steep roof
        x0, x1 = (u, u + 4.2) if hand is LEFT else (u - 4.2, u)
        y0, y1 = -86.25, -82
        box(m, BRICK, x0, x1, y0, y1, top - .1, 45, (0, 1))
        box(m, STONE, x0 - .08, x1 + .08, y0 - .08, y1 + .08, 43.2, 45, (0, 1))
        box(m, STONE, x0 - .3, x1 + .3, y0 - .3, y1 + .3, 45, 45.3, ())
        middle = at((x0 + x1) / 2, (y0 + y1) / 2, 50)
        corners = [(x0 - .3, y0 - .3), (x1 + .3, y0 - .3), (x1 + .3, y1 + .3), (x0 - .3, y1 + .3)]
        for (p, r), look in zip(zip(corners, corners[1:] + corners[:1]), (NEAR, RIGHT, AWAY, LEFT)):
            tri(m, SLATE, at(*p, 45.3), at(*r, 45.3), middle, look + UP)
        if not detail:
            continue
        bar(m, STONE, middle - .5 * UP, middle + .6 * UP, .5, 6)
        bar(m, DARK, middle + .5 * UP, middle + 1.9 * UP, .14, 4)
        t = facing(m, (x0, y0), (x1, y0), (0, 0))
        e = facing(m, (u, y0), (u, y1), (-20, y0))
        for g, wide in ((t, 4.2), (e, 4.25)):
            for x in (wide * .3, wide * .7) if g is e else (wide / 2,):
                g.relief(WHITE, s.Point(x, h(44.1)).buffer(.62, 3), .08, .16)
                g.relief(GLASS, s.Point(x, h(44.1)).buffer(.47, 3), .16, .18, "none")
            for z in (37.7, 41.1):
                band(g, 0, wide, z)
            for z in (38.4, 32):
                w = zbox(wide / 2 - .55, wide / 2 + .55, z, z + 2.3)
                g.relief(STONE, w.buffer(.28, join_style="mitre"), 0, .1)
                g.relief(GLASS, w, .1, .12, "none")
                g.relief(WHITE, s.box(wide / 2 - .55, h(z + 1.1), wide / 2 + .55, h(z + 1.22)), .12, .15, "none")
    for u, v in ((-31.5, -76.4), (-14, -76.4), (-24.8, -79.3), (-20.7, -79.3)):
        chimney(m, u, v, 2.2, 1.2, top, 51, detail)


# The canopy between the front and the hotel

def canopy(m, detail):
    a, b = CANOPY
    for section in (BIG, SMALL):
        if not detail:
            section = [section[k] for k in ((0, 3, 4, 7) if section is BIG else (0, 2, 4))]
        for k, ((p, zp), (q, zq)) in enumerate(zip(section, section[1:])):
            name = GLASS if section is BIG and k in ((1, 5) if detail else ()) else SLATE
            c = [at(a, p, zp), at(b, p, zp), at(b, q, zq), at(a, q, zq)]
            quad(m, name, *c, UP)
            quad(m, name, *(x - .12 * UP for x in c), DOWN)
    for k, ((p, zp), (q, zq)) in enumerate(zip(LINK, LINK[1:])):
        c = [at(p, -116.4, zp), at(q, -116.4, zq), at(q, -101.5, zq), at(p, -101.5, zp)]
        quad(m, GLASS if k in (1, 3) else SLATE, *c, UP)
        quad(m, GLASS if k in (1, 3) else SLATE, *(x - .12 * UP for x in c), DOWN)
    # The ends of the roofs: glass in a white frame over a flat arch
    def lunette(points, spring, crown, look):
        """points gives the line of the roof as (place, z), and place turns into a point of the model."""
        x = np.array([p for p, _ in points])
        z = np.array([y for _, y in points])
        n = 13 if detail else 5
        xs = np.linspace(x[0], x[-1], n)
        top = np.interp(xs, x, z)
        share = np.linspace(-1, 1, n)
        low = np.minimum(spring + (crown - spring) * (1 - share ** 2) ** .5, top - .15)
        return xs, low, top
    ends = [(lambda p, z, u=u: at(u, p, z), look, x) for u, look in ((a, LEFT), (b, RIGHT)) for x in (BIG, SMALL)]
    for put, look, points in ends:
        big = points is BIG
        xs, low, top = lunette(points, 34.9, 36.5 if big else 36, look)
        for f in (look, -look):
            strip(m, GLASS, [put(x, z) for x, z in zip(xs, low)], [put(x, z) for x, z in zip(xs, top)], f)
        if not detail:
            strip(m, WHITE, [put(x, z - .3) + .05 * look for x, z in zip(xs, top)], [put(x, z + .1) + .05 * look for x, z in zip(xs, top)], look)
            continue
        for line, wide in ((low, .3), (top, .42), ((low + top) / 2, .12)):
            for i in range(len(xs) - 1):
                p, q = put(xs[i], line[i]), put(xs[i + 1], line[i + 1])
                ribbon(m, WHITE, p + .07 * look, q + .07 * look, wide, look, False)
                ribbon(m, WHITE, p - .07 * look, q - .07 * look, wide, look)
        for i in range(1, len(xs) - 1):
            ribbon(m, WHITE, put(xs[i], low[i]) + .06 * look, put(xs[i], top[i]) + .06 * look, .1, look, False)
        # The crest of small spikes
        fine = np.linspace(xs[0], xs[-1], 27 if big else 10)
        for x, y in zip(fine, fine[1:]):
            zx, zy = (np.interp(t, xs, top) + .2 for t in (x, y))
            tri(m, WHITE, put(x, zx), put(y, zy), put((x + y) / 2, (zx + zy) / 2 + .42), look)
            tri(m, WHITE, put(x, zx), put(y, zy), put((x + y) / 2, (zx + zy) / 2 + .42), -look)
    rows = [(-102.4, 7), (-92, 7), (-88.8, 7)]
    if not detail:
        for v in (-102.4, -92):
            for u in np.linspace(a + .5, b - .5, 5):
                post(m, WHITE, u, v, DEPTH, 36.6, .22, 4)
        for v, look in ((-102.6, NEAR),):
            wall(m, WHITE, (a, v), (b, v), 35.9, 36.6, look, True)
        return
    for v, count in rows:
        us = np.linspace(a + .35, b - .35, count)
        if v != rows[-1][0]:
            for u in us:
                post(m, STONE, u, v, 29, 31.1, .3, 8)
                post(m, WHITE, u, v, 31.1, 35.2, .15, 8)
                post(m, WHITE, u, v, 35.05, 35.3, .32, 8)
        for z, wide in ((36.45, .34), (35.45, .2)):
            for look in (AWAY, NEAR):
                y = v + look @ AWAY * .05
                wall(m, WHITE, (a, y), (b, y), z - wide / 2, z + wide / 2, look)
        for p, q in zip(us, us[1:]):
            # Curved brackets, and a lattice between the two bars
            for c, hand in ((p, 1), (q, -1)):
                t = np.linspace(0, np.pi / 2, 4)
                line = [at(c + hand * 1.5 * (1 - np.cos(x)), v, 33.9 + 1.5 * np.sin(x)) for x in t]
                for x, y in zip(line, line[1:]):
                    ribbon(m, WHITE, x, y, .14, AWAY)
            n = 6
            for k in range(n):
                x0, x1 = p + (q - p) * k / n, p + (q - p) * (k + 1) / n
                z0, z1 = (35.5, 36.35) if k % 2 else (36.35, 35.5)
                ribbon(m, WHITE, at(x0, v, z0), at(x1, v, z1), .1, AWAY)
    # Dark trusses under the big roof
    for u in np.linspace(a + 4.8, b - 4.8, 5):
        t = np.linspace(-1, 1, 9)
        line = [at(u, -97.3 + 5.2 * x, 35.4 + 1.5 * (1 - x * x) ** .5) for x in t]
        for p, q in zip(line, line[1:]):
            ribbon(m, DARK, p, q, .22, RIGHT)
        for x, p in list(zip(t, line))[1:-1]:
            ribbon(m, DARK, p, at(u, -97.3 + 5.2 * x, np.interp(-97.3 + 5.2 * x, *zip(*BIG)) - .15), .12, RIGHT)
    for u in (LINK[0][0] + .2, LINK[-1][0] - .2):
        for v in (-107.5, -112, -116):
            post(m, STONE, u, v, 29, 31.1, .28, 8)
            post(m, WHITE, u, v, 31.1, 36.4, .15, 8)
        for z, wide in ((36.4, .34), (35.45, .2)):
            ribbon(m, WHITE, at(u, -116.5, z), at(u, -102.8, z), wide, RIGHT)
        for k in range(16):
            v0, v1 = (-116.5 + 13.7 * (k + x) / 16 for x in (0, 1))
            z0, z1 = (35.5, 36.35) if k % 2 else (36.35, 35.5)
            ribbon(m, WHITE, at(u, v0, z0), at(u, v1, z1), .1, RIGHT)


def build(detail):
    m = Model(MATERIALS)
    shed_roof(m, detail)
    southern_end(m)
    if detail:
        trusses(m)
    girders(m, detail)
    shed_walls(m, detail)
    screen_boards(m, detail)
    tracks(m, detail)
    concourse(m, detail)
    west_hall(m, detail)
    front(m, detail)
    east_wing(m, detail)
    pavilion(m, detail)
    canopy(m, detail)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
