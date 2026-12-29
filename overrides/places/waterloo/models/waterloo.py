"""Waterloo station: the stone front with the Victory Arch, the nine long roof ridges over the platforms, the short
ridges over the concourse, and the blue curve of the former international platforms.

e and n are metres east and north of the origin, z is the height above the sea. The 1 m survey gives every roof, OSM the
outline, the photos the rest. The map has no viaduct south of the station, so the platforms end in a brick wall there."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 3.61                                # the level of the entry
STONE, BRICK, ROOF, GLASS, BLUE, CLEAR, DARK, WHITE = "stone", "brick", "roof", "glass", "blue", "clear", "dark", "white"
PAVING = ROOF                               # the platforms are grey
MATERIALS = {STONE: (0xDDD6C6, 0, .85), BRICK: (0x74503F, 0, .9), ROOF: (0x6E6F6C, .1, .75), GLASS: (0x9FB0B6, .1, .12),
             BLUE: (0x3D8FC8, .1, .5), CLEAR: (0xE4ECEC, 0, .1), DARK: (0x413E3B, 0, .9), WHITE: (0xA3A19A, 0, .35)}
# From afar, one colour stands for the brick, the stone bands and the windows of the front, and the floors are grey.
MIXED = "brick:front"
FAR = {name: look for name, look in MATERIALS.items() if name != CLEAR} | {MIXED: (0x8E7B70, 0, .9)}

DEPTH = -.8
FLOOR, BED = 11.7, 10.7                     # the concourse and the platforms, and the tracks, from the survey
# A rise of .5 to .6 m neither stops people nor lets them step up. So in the simple file the edges stand this much higher.
LIP = .35
# The map's pavement is 7.4 m high at the Victory Arch, its side road 10.4 m. The streets in the west and the ground in
# the south lie at 3 to 5 m, so the station stands on a brick viaduct there.

# The main roof
RIDGE, VALLEY, EAVE = 29.85, 25.5, 25.2
# Each ridge is a curve n(e), fitted to the survey, from the south to the north. They lie 18.4 m apart.
RIDGES = [(2.272e-05, -.00162916, -.84594638, -64.537), (3.512e-05, -.0026399, -.8291064, -40.302),
          (3.455e-05, -.00359122, -.76959128, -16.657), (3.27e-05, -.00452191, -.68634408, 6.140),
          (2.306e-05, -.00429037, -.62089291, 28.006), (1.236e-05, -.00340014, -.5889459, 49.801),
          (1.748e-05, -.00476635, -.46344385, 70.163), (1.63e-05, -.00542859, -.31837903, 88.522),
          (8.53e-06, -.00393412, -.34617134, 108.276)]
SOUTH = [(-64.5, -34.8), (-56.88, -40.72), (-46.39, -46.37), (-37.49, -51.67), (-31.6, -56.01), (-19.39, -64.76), (-13.93, -69.45),
         (-7.17, -75.24), (41.1, -116)]
WEST = [(-64.5, -34.8), (-60, -25), (-52.5, -7.5), (-47.5, 5.5), (-41, 17), (-34, 30), (-26, 38), (-22.5, 46), (-34.5, 52), (-31, 60),
        (-21, 77), (-16, 84), (-8, 93.5), (0, 105), (9, 115.5)]
EAST = [(41.1, -116), (143.3, .6), (161.7, 21.4), (163.3, 25.8)]
# The bands of a slope from the valley to the ridge
BANDS = [0, .24, .4, .6, .76, 1]
SKINS = [ROOF, CLEAR, ROOF, CLEAR, ROOF]
GATES = 7                                   # The platforms end below this valley
SCREEN = 17.4                               # The lower edge of the glass screens round the roof

# The concourse roof: a point near the south end and one 8 m further north on each short ridge
SHORT = [((-33, 124), (-28, 130)), ((-27, 118), (-20, 128)), ((-15, 120), (-7, 129)), ((-2, 121), (4, 129)), ((8, 120), (15, 127)),
         ((18, 118), (24, 125)), ((28, 116), (34, 122)), ((37, 112), (42, 119)), ((46, 109), (51, 115)), ((54, 105), (59, 111)),
         ((62, 100), (67, 107)), ((70, 96), (75, 102)), ((78, 91), (83, 97)), ((85, 86), (90, 92)), ((93, 80), (98, 86)),
         ((100, 74), (105, 81)), ((107, 69), (112, 75)), ((114, 62), (119, 69)), ((120, 56), (125, 63)), ((127, 50), (132, 56)),
         ((134, 44), (139, 50)), ((140, 37), (145, 44)), ((147, 31), (151, 38)), ((154, 25), (158, 32))]
SHORT_RIDGE, SHORT_VALLEY = 27.6, 25.45
INNER = [(-34.89, 138.44), (-13, 138.7), (0, 137.5), (20, 133.3), (47.7, 125.5), (62, 121), (76.7, 115.3), (91.7, 109), (96.7, 105),
         (113.3, 90), (126.7, 76.7), (143.3, 55), (163.3, 25.8)]        # the wall between the concourse and the front

# The flat glass hall between the two stations
HALL = [(-57.5, 114), (-52.56, 119.23), (-45.86, 128.57), (-9, 98), (-16, 84)]
HALL_TOP = 32.2
HALL_POSTS = [(-51, 112.5), (-31, 98.2), (-25.3, 93), (-41.5, 122.2), (-25.2, 108.7)]

# The ways through the front, as strips of floor in the plan, with the height of the opening on the street and in the
# concourse: the door on the side road, the footbridge to the next station, and the moving stairs to the road below.
def lane(p, q, half, start=0, stop=0):
    """The four corners of a strip along the line from p to q, longer by start and stop."""
    p, q = np.array(p, float), np.array(q, float)
    d = (q - p) / np.hypot(*(q - p))
    p, q, r = p - d * start, q + d * stop, np.array([d[1], -d[0]]) * half
    return [tuple(x) for x in (p + r, q + r, q - r, p - r)]


# The side road reaches the front only on a path 1.8 m wide, and its deck runs 9 m into the front of the map above the
# moving stairs. So the door is narrow, and the stairs begin in the hall.
DOOR, BRIDGE, STAIRS = ((89.82, 109.52), (97.82, 124.12)), ((103.8, 98.6), (116.1, 108.7)), ((142.7, 50.83), (155.8, 62.9))
WAYS = [(lane(*DOOR, 1, 6, 6), (10.9, 14.4), (FLOOR - .5, 15.2)), (lane(*BRIDGE, 2.2, 6, 6), (17.3, 19.9), (17.3, 19.9)),
        (lane(*STAIRS, 5.4, 6, 6), (2.6, 9.2), (FLOOR - .5, 15.2))]
# The holes in the floor: the way down to the Underground, the stairs to the lower hall, and the hall below the glass roof
# on both sides of a wide bridge.
WELL = ((7.1, 103.8), (-.7, 93.9))
DOWN_STAIRS = ((3, 110.8), (-6.2, 114.8))
CROSSING = ((-41.2, 102.2), (-31.8, 116.9))
VOID = [*HALL[:3], (-10.5, 99.24), (-25, 90.5)]           # the glass hall without its corner above the moving stairs of the Underground
SUBWAY = ((105.2, 54.4), (99.1, 60))

# The international platforms: t runs along the west edge from the south, c across from there to the east.
EDGE = [(-126.5, -267.9), (-127.4, -247.7), (-127.6, -227.4), (-127.4, -207), (-126.95, -181.6), (-126.5, -156.3), (-126.4, -136.4),
        (-127.9, -112), (-130.2, -84), (-131.6, -61), (-130.9, -40), (-126.9, -16.3), (-121.4, 4.9), (-111.9, 30.8), (-102.3, 50),
        (-90, 69.8), (-78.1, 86.9), (-63.6, 107.1), (-57.5, 114)]
WIDTH = [(0, 36), (47, 36.7), (90, 37.6), (133, 36.8), (154, 38), (176, 42), (197, 46.5), (219, 49.3), (240, 50.3), (420, 50.3)]
# The section where the hall is 37 m wide, and where it is 50.5 m wide, as (c, z). Glass up to the fifth point.
NARROW = [(0, 11.4), (1.4, 14.9), (4.2, 18.6), (7.8, 20.7), (11.5, 21.6), (15.5, 21.95), (20.5, 21.6), (26, 20.4), (31.5, 18.2), (37, 14.8)]
BROAD = [(0, 11.4), (1.6, 15.5), (4.7, 19.4), (8.6, 22.3), (13, 24.1), (18.5, 25), (25.5, 25), (34, 23.5), (42.5, 20.5), (50.5, 15.6)]
CROWN = 4
# The seams of the metal roof, which dip in the survey. An arch stands halfway between two seams.
SEAMS = [8, 19.5, 31, 41, 51, 61, 71, 81, 91.5, 102, 112, 122, 131.5, 141, 151.5, 162.5, 173.5, 184.5, 196.5, 208.5, 221.5, 234, 247.5,
         261, 274.5, 288.5, 302.5, 316, 330, 344, 357.5, 370, 382, 393]
TUBE_END = 399.5
TUBE_GATES = 346                            # The tracks end here
STREET_DOOR = 385.5, 393.5                  # The door of the lower hall on the street in the west

# The platforms at the south edge, in metres along it. The canopies in the survey give the first four. With
# the two in the yard they make 19 tracks.
PLATFORMS = [(0, 6.4), (13.4, 20.3), (27, 35.7), (43, 58), (65.4, 72.8), (80, 87), (94, 100.5), (107.5, 113.5), (120.5, 126), (129.6, 133.5)]
CANOPIES = [[(-56.88, -40.72), (-61, -51.61), (-64.02, -61.54), (-67.04, -73.67), (-69.14, -84.67), (-70.67, -96.18), (-66.49, -96.7),
             (-64.57, -85.57), (-62.94, -78.05), (-59.6, -65.96), (-56.81, -57.81), (-53.11, -48.69), (-50.83, -43.98)],
            [(-44.93, -47.16), (-49.04, -56.82), (-52.73, -67.95), (-55.83, -78.55), (-58.32, -90.04), (-60.29, -101.99), (-54.44, -102.75),
             (-51.6, -91.19), (-48, -78.94), (-43.89, -66.53), (-39.96, -56.79), (-37.49, -51.67)],
            [(-31.6, -56.01), (-37.67, -70.55), (-43.75, -89.08), (-47.59, -103.61), (-49.33, -111.92), (-42.74, -114.41), (-37.2, -101.38),
             (-28.41, -82.5), (-19.39, -64.76)],
            [(-13.93, -69.45), (-20.45, -81.94), (-26.66, -94.55), (-33.23, -109.3), (-38.05, -121.52), (-34.49, -123.09), (-29.34, -112.47),
             (-21.63, -97.86), (-13.31, -82.68), (-8.3, -74.27)]]

# The front. Its western part is stone, the rest is brick with stone bands.
STONE_FRONT = [(-47.02, 147.24), (-39.71, 160.67), (-29.49, 152.5), (-9.92, 151.09), (-6.09, 155.01), (3.94, 152.13), (3.67, 150.73),
               (46.07, 139.07)]
BASE, HEAD, CORNICE, PARAPET = 15.6, 25.2, 27.9, 30.2
# The brick blocks: the height of the top, the street side, and the corners on the concourse
BLOCKS = [(33.9, [(46.07, 139.07), (75.97, 131.94)], [(76.7, 115.3), (62, 121), (47.7, 125.5)]),
          (38.4, [(75.97, 131.94), (82.95, 129.78), (83.78, 131.33), (91.54, 128.59), (98.08, 124.32), (101.5, 122.1)],
           [(93.5, 107.5), (91.7, 109), (76.7, 115.3)]),
          (34.1, [(101.5, 122.1), (104.94, 119.84), (109.87, 113.88), (121.83, 103.75), (122.89, 104.88), (127.4, 99.9)],
           [(117, 86.3), (113.3, 90), (96.7, 105), (93.5, 107.5)]),
          (29.9, [(127.4, 99.9), (125.56, 97.48), (130.61, 90.96), (151.17, 66.96), (158.47, 56.54), (168.49, 44.13), (172.33, 41.18),
                  (174.48, 37.44), (173.61, 34.11), (164.62, 24.61)], [(163.3, 25.8), (143.3, 55), (126.7, 76.7), (117, 86.3)])]


def at(e, n, z):
    return np.array([e, z - LEVEL, -n], float)


UP, DOWN = np.array([0, 1., 0]), np.array([0, -1., 0])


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


def cover(m, name, shape, z, up=True):
    """A flat shape in (e, n) at one height."""
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part))]
            t = np.array([[at(*p, z) for p in q] for q in t])
            m.add(name, t if up else t[:, ::-1])


def side(a, b, right=True):
    """The way that a wall from a to b looks, to the right of it or to the left."""
    d = np.subtract(b, a) / np.hypot(*np.subtract(b, a))
    return np.array([d[1], 0, d[0]]) * (1 if right else -1)


def wall(m, name, points, z0, z1, right=True, both=False):
    for a, b in zip(points, points[1:]):
        if np.hypot(*np.subtract(b, a)) < .02:
            continue
        for look in (side(a, b, right),) + ((side(a, b, not right),) if both else ()):
            quad(m, name, at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1), look)


def ribbon(m, name, a, b, wide, look, both=True):
    """A flat bar from a to b that shows its broad side."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = np.cross(b - a, look)
    d *= wide / 2 / np.linalg.norm(d)
    quad(m, name, a - d, a + d, b + d, b - d, look)
    if both:
        quad(m, name, a - d, a + d, b + d, b - d, -np.asarray(look))


def bar(m, name, a, b, thick, sides=3):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    across = np.cross(along, UP if abs(along[1]) < .95 else [1, 0, 0])
    across /= np.linalg.norm(across)
    up = np.cross(across, along)
    turn = np.arange(sides) * 2 * np.pi / sides + np.pi / 2
    ring = thick / 2 * (np.cos(turn)[:, None] * across + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def post(m, name, e, n, z0, z1, r, sides=6):
    bar(m, name, at(e, n, z0), at(e, n, z1), 2 * r, sides)


def resample(points, u):
    p = np.asarray(points, float)
    long = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    return np.stack([np.interp(np.asarray(u) * long[-1], long, p[:, k]) for k in (0, 1)], -1)


def length(points):
    return np.hypot(*np.diff(np.asarray(points), axis=0).T).sum()


def arched(m, name, a, b, middle, half, z0, z1, off, right=True, n=6):
    """A flat shape with a round head on the wall from a to b."""
    a, d, look = np.array(a, float), np.subtract(b, a) / np.hypot(*np.subtract(b, a)), side(a, b, right)
    t = np.linspace(np.pi, 0, n + 1)
    outline = [(-half, z0), *zip(half * np.cos(t), z1 - half + half * np.sin(t)), (half, z0)]
    points = [at(*(a + d * (middle + x)), z) + look * off for x, z in outline]
    for p, q in zip(points[1:], points[2:]):
        tri(m, name, points[0], p, q, look)


def viaduct(m, points, top, right, detail):
    """A brick wall with blind arches."""
    for a, b in zip(points, points[1:]):
        wall(m, BRICK, [a, b], DEPTH, top, right)
        long = np.hypot(*np.subtract(b, a))
        if not detail or long < 4:
            continue
        look = side(a, b, right)
        quad(m, STONE, *(at(*p, z) + .08 * look for p, z in ((a, top - .45), (b, top - .45), (b, top), (a, top))), look)
        count = max(1, round(long / 7.2))
        for k in range(count):
            arched(m, DARK, a, b, long * (k + .5) / count, min(2.6, long / count / 2 - .7), DEPTH, 9.5, .06, right)


def gaps(a, b, street):
    """The openings in a wall from a to b, as (from, to, bottom, top) along it."""
    found, line, long = [], s.LineString([a, b]), np.hypot(*np.subtract(b, a))
    for strip_, outer, inner in WAYS:
        cut = line.intersection(s.Polygon(strip_))
        if cut.length > .05:
            x = sorted(line.project(s.Point(p)) for p in cut.coords)
            found.append((max(x[0], 0), min(x[-1], long), *(outer if street else inner)))
    return found


# The main roof

def lines(count):
    """The eave, the ridges and the valleys between them, from the south to the north, each with the same number of points."""
    x = np.linspace(-90, 175, 266)
    curves = [np.polyval(f, x) for f in RIDGES]
    rows = [np.array(SOUTH, float)]
    west, east = s.LineString(WEST), s.LineString([(0, -163.1), *EAST[1:]])
    slope = np.polyval(np.polyder(RIDGES[-1]), x)
    for k, y in enumerate(curves):
        above = (y + curves[k + 1]) / 2 if k < 8 else y + 9.2 * np.hypot(1, slope)
        for c in (y, above):
            line = s.LineString(np.stack([x, c], 1))
            a, b = (np.array(s.get_coordinates(line.intersection(w))) for w in (west, east))
            a, b = a[0], b[-1]
            inside = (x > a[0] + .5) & (x < b[0] - .5)
            rows.append(np.vstack([a, np.stack([x[inside], c[inside]], 1), b]))
    return [resample(row, np.linspace(0, 1, count + 1)) for row in rows]


def height(k):
    return EAVE if k == 0 else RIDGE if k % 2 else VALLEY


def main_roof(m, detail):
    rows = lines(8 if detail else 2)
    bands, skins = (BANDS, SKINS) if detail else ([0, .35, .65, 1], [ROOF, GLASS, ROOF])
    for k in range(18):
        low, high = (np.array([at(*p, height(j)) for p in rows[j]]) for j in ((k, k + 1) if k % 2 == 0 else (k + 1, k)))
        for a, b, name in zip(bands, bands[1:], skins):
            strip(m, name, low + (high - low) * a, low + (high - low) * b, UP)
        for a, b, name in zip(BANDS, BANDS[1:], SKINS) if detail else ():
            strip(m, CLEAR if name == CLEAR else WHITE, low + (high - low) * a - .15 * UP, low + (high - low) * b - .15 * UP, DOWN)
    if not detail:
        cover(m, ROOF, s.Polygon([*rows[0], *rows[-1][::-1]]), VALLEY - .3, False)
        return
    fine = lines(24)
    for k in range(18):
        for i in range(1, 24):
            ribbon(m, ROOF, at(*fine[k][i], height(k) + .07), at(*fine[k + 1][i], height(k + 1) + .07), .22, UP, False)
        if k % 2:
            strip(m, WHITE, *([at(*p, RIDGE + .1) + d for p in rows[k]] for d in ([-.1, 0, .25], [.1, 0, -.25])), UP)
    # Lattice girders under the valleys and the eave, with a panel every 6 m.
    for k in range(0, 19, 2):
        # The first one hangs just behind the long screen.
        back = at(.45, .55, LEVEL) if k == 0 else 0
        for z in (25.05, 22.6):
            p = np.array([at(*q, z) for q in rows[k]]) + back
            for a, b in zip(p, p[1:]):
                ribbon(m, WHITE, a, b, .4, np.cross(b - a, UP))
        for i in range(24):
            a, b = fine[k][i], fine[k][i + 1]
            z = (25, 22.6) if i % 2 else (22.6, 25)
            ribbon(m, WHITE, at(*a, z[0]) + back, at(*b, z[1]) + back, .24, side(a, b))
    # The trusses that cross each ridge.
    for k in range(1, 18, 2):
        for i in range(2, 24, 3):
            a, top, b = (fine[j][i] for j in (k - 1, k, k + 1))
            look = side(a, b)
            foot = lambda x: at(*(a + (top - a) * x if x < 1 else top + (b - top) * (x - 1)), 23.4)
            head = lambda x: at(*(a + (top - a) * x if x < 1 else top + (b - top) * (x - 1)), VALLEY - .3 + 4.35 * (1 - abs(x - 1)))
            for p, q in ((foot(0), foot(2)), (head(0), head(1)), (head(1), head(2)), (foot(1), head(.55)), (foot(1), head(1.45))):
                ribbon(m, WHITE, p, q, .22, look)


def columns(m, detail):
    """The columns stand on every second platform."""
    rows, long = lines(20), length(SOUTH)
    for k in range(0, 15, 2) if detail else (0,):       # none stands in the hall
        spots = []
        for a, b in PLATFORMS[1::2]:
            u = (a + b) / 2 / long
            spots.append(resample(rows[k], u))
        for e, n in spots:
            if k == 0:
                e, n = e + .5, n + .6
            post(m, WHITE, e, n, BED, 22.6 if detail else 25, .45, 6 if detail else 3)


def screens(m, detail):
    """The glass round the main roof."""
    south = SOUTH if detail else [SOUTH[k] for k in (0, 2, 5, 8)]
    rows = lines(2)
    west, east = ([(row[j], height(k)) for k, row in enumerate(rows)] for j in (0, -1))
    for edge, right in ((west, False), (east, True)):
        low = SCREEN if edge is west else 14.6
        points = [(p, z) for p, z in edge]
        if edge is west:
            # The step in the west edge, and the hall further north, which needs no screen.
            points = points[:14]
        for (a, za), (b, zb) in zip(points, points[1:]):
            if np.hypot(*(b - a)) < .05:
                continue
            look = side(a, b, right)
            for f in (look, -look) if detail else (look,):
                quad(m, GLASS, at(*a, low), at(*b, low), at(*b, zb), at(*a, za), f)
            wide = .75 if detail else 1
            quad(m, WHITE, *(p + .25 * look for p in (at(*a, za - wide), at(*b, zb - wide), at(*b, zb + .25), at(*a, za + .25))), look)
            if detail:
                p, q = at(*a, za + .25), at(*b, zb + .25)
                quad(m, WHITE, p + .25 * look, q + .25 * look, q - .2 * look, p - .2 * look, UP)
                long = np.hypot(*(b - a))
                n = max(2, round(long / 1.55))
                for i in range(n + 1):
                    p, z = a + (b - a) * i / n, za + (zb - za) * i / n
                    ribbon(m, WHITE, at(*p, low) + .07 * look, at(*p, z) + .07 * look, .3 if i in (0, n) else .12, look, False)
                for z in np.arange(low + .15, 25, 2.55):
                    ribbon(m, WHITE, at(*a, z) + .08 * look, at(*b, z) + .08 * look, .3 if z < low + 1 else .16, look, False)
    # The long screen over the tracks, with a white board above it.
    look = [side(a, b) for a, b in zip(south, south[1:])]
    wall(m, GLASS, south, SCREEN, 24.1, True, True)
    for (a, b), way in zip(zip(south, south[1:]), look):
        a, b = np.array(a), np.array(b)
        for z0, z1, d in ((24.05, 25.45, .3), (SCREEN - .35, SCREEN + .1, .15)) if detail else ((24.05, 25.45, .3),):
            for f in (way, -way) if detail else (way,):
                quad(m, WHITE, *(p + d * f for p in (at(*a, z0), at(*b, z0), at(*b, z1), at(*a, z1))), f)
            if detail:
                for z, f in ((z1, UP), (z0, DOWN)):
                    quad(m, WHITE, at(*a, z) + d * way, at(*b, z) + d * way, at(*b, z) - d * way, at(*a, z) - d * way, f)
        if detail:
            n = max(1, round(np.hypot(*(b - a)) / 1.5))
            for i in range(n):
                p = a + (b - a) * (i + .5) / n
                ribbon(m, WHITE, at(*p, SCREEN) + .08 * way, at(*p, 24.1) + .08 * way, .12, way, False)
            for z in (19.6, 21.9):
                ribbon(m, WHITE, at(*a, z) + .09 * way, at(*b, z) + .09 * way, .15, way, False)
            bar(m, DARK, at(*a, 26.5) + .1 * way, at(*b, 26.5) + .1 * way, .12)
    if detail:
        # The scrolls over the columns, and the brackets of the rail.
        for a, b in PLATFORMS[1::2]:
            u = min((a + b) / 2 / length(SOUTH), .97)
            p, q = resample(SOUTH, [u - .004, u + .004])
            f = Front(m, p, q, p + [30, 30])
            shape = s.Polygon([(-2.4, 25.4), (-1, 25.7), (-.75, 26.3), *[(.55 + .95 * np.cos(x) - .05, 26.7 + .95 * np.sin(x))
                                                                         for x in np.linspace(np.pi, 0, 7)], (1.75, 26.3), (2, 25.7), (3.4, 25.4)])
            shape = s.transform(shape, lambda x: x - [0, LEVEL])
            f.relief(WHITE, shape, -.6, .35)
            f.relief(GLASS, s.Point(.5, 26.7 - LEVEL).buffer(.62, 2), .35, .38, "none")
        for p in resample(SOUTH, np.linspace(.01, .99, 46)):
            bar(m, DARK, at(*p, 25.4), at(*p, 26.5), .12)
    # The brick wall beside the side road, below the glass.
    for a, b in zip(EAST[:3], EAST[1:3]):
        wall(m, BRICK, [a, b], DEPTH, 14.6, True)
        wall(m, WHITE, [a, b], FLOOR, 14.6, False)
        long, look = np.hypot(*np.subtract(b, a)), side(a, b)
        if detail:
            quad(m, STONE, *(at(*p, z) + .1 * look for p, z in ((a, 14.1), (b, 14.1), (b, 14.6), (a, 14.6))), look)
            count = round(long / 6.2)
            for k in range(count):
                arched(m, DARK, a, b, long * (k + .5) / count, 1.9, 10.3, 13.6, .06, True, 5)
    wall(m, BRICK, EAST[2:], DEPTH, 14.6, True, True)               # the short piece up to the front
    a, b = np.array(rows[-1][-1]), np.array(EAST[2])
    for look in (side(a, b), -side(a, b)):
        quad(m, GLASS, at(*a, 14.6), at(*b, 14.6), at(*b, 26.4), at(*a, 25.4), look)
    n = 14 if detail else 0
    for i in range(1, n):
        p = a + (b - a) * i / n
        ribbon(m, WHITE, at(*p, 14.6) + .07 * side(a, b), at(*p, 26) + .07 * side(a, b), .12, side(a, b), False)
    quad(m, WHITE, *(p + .2 * side(a, b) for p in (at(*a, 25.3), at(*b, 25.3), at(*b, 27.6), at(*a, 26))), side(a, b))
    if not detail:
        return
    chimney = [(-20.4, -53.6), (-17, -53.6), (-17, -51), (-20.4, -51)]          # two flues that the survey and photo 04 show
    m.prism(ROOF, chimney, 26 - LEVEL, 29.6 - LEVEL)
    for e in (-19.6, -17.8):
        post(m, ROOF, e, -52.3, 29.5, 34.2, .75, 8)


def region():
    """The plan of the concourse roof."""
    edge = lines(24)[18]
    return s.Polygon([(-45.86, 128.57), (-44.01, 127.06), *INNER, (161.7, 21.4), *edge[::-1], (0, 105), (-9, 98)]).buffer(0)


def concourse_roof(m, detail):
    plan = region()
    border = s.LineString(lines(24)[18])
    ridges = []
    for a, b in SHORT:
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.hypot(*(b - a))
        inside = s.LineString([a - 60 * d, a + 60 * d]).intersection(plan)
        inside = min(s.get_parts(inside), key=lambda x: x.distance(s.Point((a + b) / 2)))
        ridges.append((*np.array(inside.coords)[[0, -1]], d))
    # Each valley lies halfway between two ridges.
    first = ridges[0]
    middle = [((p[0] + q[0]) / 2, (p[1] + q[1]) / 2) for p, q in zip(ridges, ridges[1:])]
    middle = [(first[0] - [3.5, -2.6], first[1] - [5, -.5]), *middle, (np.array([152.6, 11.3]), np.array(INNER[-1]))]
    for i, (a, b, d) in enumerate(ridges):
        # A ridge that starts at the main roof runs on into its slope.
        start = a - 4.4 * d if border.distance(s.Point(a)) < 1 else a
        for (p, q), hand in ((middle[i], -1), (middle[i + 1], 1)):
            look = UP
            low, high = (at(*p, SHORT_VALLEY), at(*q, SHORT_VALLEY)), (at(*start, SHORT_RIDGE), at(*b, SHORT_RIDGE))
            for x, y, name in ((0, .3, ROOF), (.3, .75, CLEAR), (.75, 1, ROOF)) if detail else ((0, 1, GLASS if hand < 0 else ROOF),):
                f = [low[k] + (high[k] - low[k]) * t for k, t in ((0, x), (1, x), (1, y), (0, y))]
                quad(m, name, *f, look)
                if detail:
                    quad(m, CLEAR if name == CLEAR else WHITE, *[r - .15 * UP for r in f], DOWN)
        if detail:
            p, q = middle[i]
            for x in (.25, .75):
                at_ = lambda l, r, z: at(*(l + (r - l) * x), z)
                p1, p2, top = at_(p, q, 23.6), at_(*middle[i + 1], 23.6), at_(a, b, SHORT_RIDGE - .3)
                way = at(*(b - a), LEVEL)
                for r, t in ((p1, p2), (p1 + 1.7 * UP, top), (p2 + 1.7 * UP, top), ((p1 + p2) / 2, top)):
                    ribbon(m, WHITE, r, t, .18, way)
            a_, b_ = at(*p, 25.1), at(*q, 25.1)
            for z in (0, -1.5):
                ribbon(m, WHITE, a_ + z * UP, b_ + z * UP, .3, np.cross(b_ - a_, UP))
            for k in range(4):
                p, q = a_ + (b_ - a_) * k / 4, a_ + (b_ - a_) * (k + 1) / 4
                ribbon(m, WHITE, p - (1.5 * UP if k % 2 else 0), q - (0 if k % 2 else 1.5 * UP), .16, np.cross(b_ - a_, UP))
    if not detail:
        cover(m, ROOF, plan, SHORT_VALLEY - .3, False)


# The international platforms

def stations():
    return np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(EDGE), axis=0).T))]


KNOTS = stations()


def tube(t, c, z=0.):
    """A point c metres to the east of the west edge."""
    def edge(x):
        return np.array([np.interp(x, KNOTS, np.array(EDGE)[:, k]) for k in (0, 1)])
    t = min(t, KNOTS[-1])
    p = (edge(max(t - 5, 0)) + 2 * edge(t) + edge(min(t + 5, KNOTS[-1]))) / 4 if 5 < t < KNOTS[-1] - 5 else edge(t)
    d = edge(min(t + 9, KNOTS[-1])) - edge(max(t - 9, 0))
    d /= np.hypot(*d)
    return at(*(p + c * np.array([d[1], -d[0]])), z)


def wide(t):
    return np.interp(t, *zip(*WIDTH))


def share(t):
    return np.clip((wide(t) - 37) / 13.5, -.1, 1)


def section(t):
    """The corners of the roof at t, as (c, z)."""
    return np.array(NARROW) + (np.array(BROAD) - NARROW) * share(t)


# Where the simple file cuts the platforms, their walls and their panels, so that no slits open between them.
CUTS = [0, 58, 114, 154, 208, 234, 266, 302, 332, TUBE_GATES]
ARCHES = [1, *[(a + b) / 2 for a, b in zip(SEAMS, SEAMS[1:])], TUBE_END - 1]


def tube_roof(m, detail):
    # How far the glass strip reaches from the arch at each corner of the section
    half = np.array([0, 0, 0, 0, .15, 1.2, 1.8, 1.6, 1.2, .7])
    rise = np.array([0, 0, 0, 0, 0, .3, .35, .35, .3, 0])
    if detail:
        rows = []                           # rows of points, and whether glass follows
        edges = [None, *SEAMS]
        for t, before in zip(ARCHES, edges):
            if before:
                rows.append(([tube(before, c, z - r) for (c, z), r in zip(section(before), rise)], False))
            for hand in (-1, 1):
                x = [np.clip(t + hand * h, 0, TUBE_END) for h in half]
                rows.append(([tube(y, c, z + r) for y, (c, z), r in zip(x, section(t), rise)], hand < 0))
        order = range(9)
    else:
        rows = [([tube(t, c, z) for c, z in section(t)[[0, 2, 4, 6, 9]]], False) for t in np.linspace(0, TUBE_END, 10)]
        order = range(4)
    for (p, strip_), (q, _) in zip(rows, rows[1:]):
        for k in order:
            name = (CLEAR if detail else GLASS) if strip_ or k < (CROWN if detail else 2) else ROOF
            if np.linalg.norm(p[k] - q[k]) + np.linalg.norm(p[k + 1] - q[k + 1]) < .05:
                continue
            look = np.cross(q[k] - p[k], p[k + 1] - p[k])
            look = look if look[1] > 0 else -look
            quad(m, name, p[k], p[k + 1], q[k + 1], q[k], look)
            quad(m, name, *(x - .12 * UP for x in (p[k], p[k + 1], q[k + 1], q[k])), -look)
    # The low wall below the eastern edge of the roof.
    ts = np.linspace(0, TUBE_END, 28) if detail else np.array([*CUTS, TUBE_END])
    east = [tube(t, section(t)[-1][0], 0) for t in ts]
    top = [tube(t, *section(t)[-1]) for t in ts]
    for a, b, c, d in zip(east, east[1:], top[1:], top):
        look = np.cross(b - a, UP)
        lift = lambda p, z: np.array([p[0], z - LEVEL, p[2]])
        for f in (look, -look) if detail else (look,):
            quad(m, WHITE, lift(a, FLOOR - .8), lift(b, FLOOR - .8), c, d, f)


def lattice(m, line, z_out, bow, thick):
    """A curved truss: a tube along the line, a second one that bows away from it, and the struts between them."""
    line = np.array(line)
    way = np.gradient(line, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    across = np.cross(way[0], way[-1])
    out = np.cross(way, across / np.linalg.norm(across))
    out *= np.sign(out[len(out) // 2][1]) * z_out
    deep = bow * np.sin(np.linspace(0, np.pi, len(line)))
    p, q = line + out * .4, line + out * (.4 + deep[:, None])
    for k in range(len(line) - 1):
        bar(m, BLUE, p[k], p[k + 1], thick)
        ribbon(m, BLUE, q[k], q[k + 1], thick * .7, across)
        if 0 < k:
            ribbon(m, BLUE, p[k], q[k], thick * .6, way[k])
            if k < len(line) - 2:
                a, b = (p[k], q[k + 1]) if k % 2 else (q[k], p[k + 1])
                ribbon(m, BLUE, a, b, thick * .5, np.cross(b - a, across))


def tube_frame(m, detail):
    """The blue arches: outside over the glass, inside under the metal. The glass has pale bars."""
    if not detail:
        for t in np.linspace(1, TUBE_END - 1, 9):
            points = section(t)[[0, 2, 4]]
            for (c0, z0), (c1, z1) in zip(points, points[1:]):
                a, b = tube(t, c0 - .3, z0 + .25), tube(t, c1 - .3, z1 + .25)
                way = tube(t, -1) - tube(t, 0) + UP
                ribbon(m, BLUE, a, b, .9, way, False)
        return
    for t in ARCHES:
        points = [tube(t, c, z) for c, z in section(t)]
        lattice(m, points[:CROWN + 1], 1, 1.7, .42)
        lattice(m, points[CROWN:], -1, 1.9, .42)
        bar(m, BLUE, tube(t, -.5, 11.5), tube(t, .8, 11.5), .9, 4)
    for a, b in zip(ARCHES, ARCHES[1:]):
        for k, name in ((1, BLUE), (2, BLUE), (4, BLUE)):
            p, q = (tube(t, *section(t)[k]) for t in (a, b))
            out = (tube(a, -1) - tube(a, 0)) * .25 + .3 * UP
            bar(m, name, p + out, q + out, .26)
        for x in (.25, .5, .75):
            t = a + (b - a) * x
            points = [tube(t, c, z) for c, z in section(t)[:CROWN + 1]]
            way = tube(t, -1) - tube(t, 0) + .8 * UP
            for p, q in zip(points, points[1:]):
                ribbon(m, WHITE, p + .08 * way, q + .08 * way, .14, way, False)


def tube_floor(m, detail):
    # The simple file has its cuts where the platforms bend most, so that people stand on what they see.
    ts = [*np.linspace(0, TUBE_GATES, 17)] if detail else CUTS
    def edges(t):
        w = wide(t)
        room = (w - .4 - 3.8 - 14) / 3 * np.array([1.08, 1.08, .84])
        x = np.cumsum([.4, 3.8, room[0], 7, room[1], 7, room[2]])
        x[-1] = w
        return x
    rows = np.array([[tube(t, c, 0) for c in edges(t)] for t in ts])
    lift = lambda p, z: p + [0, z, 0]
    for k in range(6):
        track = k % 2 == 0
        z = BED if track else FLOOR
        strip(m, DARK if track else PAVING, lift(rows[:, k], z), lift(rows[:, k + 1], z), UP)
        if track and detail:
            for j, hand in ((k, 1), (k + 1, -1)):
                if j:
                    a, b = lift(rows[:, j], BED), lift(rows[:, j], FLOOR)
                    strip(m, STONE, a, b, hand * (rows[0, k + 1] - rows[0, k]))
            a, b = rows[-1, k], rows[-1, k + 1]
            quad(m, STONE, *(lift(p, z) for p, z in ((a, BED), (b, BED), (b, FLOOR), (a, FLOOR))), rows[-2, k] - rows[-1, k])
        if not detail:
            continue
        across = (rows[:, k + 1] - rows[:, k]) / np.linalg.norm(rows[:, k + 1] - rows[:, k], axis=1)[:, None]
        if track:
            for x in ((1.1, 2.55) if k == 0 else (1, 2.45, 4.55, 6)):
                strip(m, WHITE, lift(rows[:, k] + across * (x - .06), BED + .09), lift(rows[:, k] + across * (x + .06), BED + .09), UP)
        else:
            for x, y in ((rows[:, k] + across * .1, 1), (rows[:, k + 1] - across * .1, -1)):
                strip(m, WHITE, lift(x, FLOOR + .02), lift(x + across * .4 * y, FLOOR + .02), UP)
    # The panels along the street, and the columns that carry them.
    ts = np.linspace(0, TUBE_END, 28) if detail else np.array([*CUTS, TUBE_END])
    out = [tube(t, -.12) for t in ts]
    west = tube(100, -1) - tube(100, 0)
    strip(m, WHITE, [lift(p, 8.2) for p in out], [lift(p, 11.6) for p in out], west)
    if detail:
        inner = [tube(t, .4) for t in ts]
        strip(m, WHITE, [lift(p, BED) for p in inner], [lift(p, 11.6) for p in inner], -west)
        strip(m, WHITE, [lift(p, 11.6) for p in out], [lift(p, 11.6) for p in inner], UP)
    back = [tube(t, 3.2) for t in ts]
    # The wall behind them, with the door of the lower hall.
    for a, b, low in ((0, STREET_DOOR[0], DEPTH), (*STREET_DOOR, 8), (STREET_DOOR[1], TUBE_END, DEPTH)):
        cuts = [tube(t, 3.2) for t in (a, *ts[(ts > a) & (ts < b)], b)]
        strip(m, DARK, [lift(p, low) for p in cuts], [lift(p, 8.2) for p in cuts], west)
    strip(m, DARK, [lift(p, 8.2) for p in out], [lift(p, 8.2) for p in back], DOWN)
    for t in ARCHES[::2] if detail else ():
        e, _, n = tube(t, 1.1)
        post(m, STONE, e, -n, DEPTH, 8.3, .75, 8)
    if detail:
        for t in np.arange(1.5, TUBE_END, 4):
            p, w = tube(t, -.17), tube(t, -1) - tube(t, 0)
            ribbon(m, ROOF, lift(p, 8.2), lift(p, 11.6), .14, w, False)
    # The end over the lawn, and the brick side along the tracks.
    ends = [tube(0, c)[[0, 2]] * [1, -1] for c in (-.12, .4 + 3.8 + .1, wide(0))]
    viaduct(m, [ends[0], ends[2]], BED, True, detail)
    x = edges(0)
    for k in (1, 3, 5):
        a, b = (tube(0, c) for c in (x[k], x[k + 1]))
        quad(m, STONE, *(lift(p, z) for p, z in ((a, BED), (b, BED), (b, FLOOR), (a, FLOOR))), tube(0, 0) - tube(9, 0))
    ts = np.linspace(0, 245, 15) if detail else CUTS[:7]
    points = [tube(t, wide(t) + .02)[[0, 2]] * [1, -1] for t in ts]
    viaduct(m, points, FLOOR - .75, True, detail)


def hall(m, detail):
    """The glass hall that joins the two stations, under a flat white roof."""
    ring = s.Polygon(HALL)
    cover(m, ROOF, ring, HALL_TOP)
    cover(m, WHITE, ring, HALL_TOP - 1.4, False)
    border = [*HALL, HALL[0]]
    wall(m, WHITE, border, HALL_TOP - 1.4, HALL_TOP, False)
    west = HALL[:3]
    wall(m, GLASS, west, FLOOR, HALL_TOP - 1.4, False, True)
    wall(m, BRICK, west, DEPTH, FLOOR, False)
    # Above the roofs beside it. They meet it at different heights.
    wall(m, GLASS, [HALL[2], HALL[3]], 25.2, HALL_TOP - 1.4, False, detail)
    wall(m, GLASS, [HALL[3], HALL[4]], 25.2, HALL_TOP - 1.4, False, detail)
    end = section(TUBE_END)
    end = end if detail else end[[0, 2, 5, 9]]
    for (c0, z0), (c1, z1) in zip(end, end[1:]):
        a, b = tube(TUBE_END, c0), tube(TUBE_END, c1)
        way = tube(TUBE_END - 9, 0) - tube(TUBE_END, 0)
        if detail:
            for x in (.25, .75):
                p = a + (b - a) * x
                ribbon(m, WHITE, p + (z0 + (z1 - z0) * x) * UP + .01 * way, p + (HALL_TOP - 1.4) * UP + .01 * way, .16, way, False)
        for f in (way, -way) if detail else (way,):
            quad(m, GLASS, a + z0 * UP, b + z1 * UP, b + (HALL_TOP - 1.4) * UP, a + (HALL_TOP - 1.4) * UP, f)
    # The end of the short ridges, beside the hall.
    gap = [HALL[2], (-44.01, 127.06), (-34.89, 138.44)]
    wall(m, GLASS, gap, FLOOR, 25.6, False, True)
    wall(m, BRICK, gap, DEPTH, FLOOR, False)
    wall(m, WHITE, [(-44.2, 127.2), (-35.1, 138.6)], 25.3, 27.6, False)
    if not detail:
        return
    for a, b in zip(west + gap[1:], west[1:] + gap[1:][1:]):
        a, b = np.array(a, float), np.array(b, float)
        look, n = side(a, b, False), max(1, round(np.hypot(*(b - a)) / 1.8))
        high = HALL_TOP - 1.4 if a[1] < 125 else 25.6
        for i in range(n + 1):
            p = at(*(a + (b - a) * i / n), FLOOR) + .08 * look
            ribbon(m, WHITE, p, p + (high - FLOOR) * UP, .16, look)
        for z in np.arange(FLOOR + .2, high, 3.1):
            ribbon(m, WHITE, at(*a, z) + .09 * look, at(*b, z) + .09 * look, .2, look)
    for e, n in HALL_POSTS:
        post(m, WHITE, e, n, FLOOR, HALL_TOP - 1.4, .4, 8)


# Tracks and platforms

def ground(m, detail):
    long = length(SOUTH)
    south, north = SOUTH, lines(12)[2 * GATES]
    def line(x):
        return resample(south, x / long), resample(north, x / long)
    end = .985
    beds = [(a[1], b[0]) for a, b in zip(PLATFORMS, PLATFORMS[1:])]
    for x0, x1 in PLATFORMS:
        # The south edge bends, so a platform can have more than one piece.
        cuts = [x0, x1] if x1 - x0 < 9 else [x0, (x0 + x1) / 2, x1]
        for p, q in zip(cuts, cuts[1:]):
            (a, d), (b, c) = line(p), line(q)
            quad(m, PAVING, *(at(*r, FLOOR) for r in (a, b, c, d)), UP)
            if detail:
                quad(m, STONE, at(*a, BED), at(*b, BED), at(*b, FLOOR), at(*a, FLOOR), side(a, b))
    for x0, x1 in beds:
        (a, d), (b, c) = line(x0), line(x1)
        d, c = a + (d - a) * end, b + (c - b) * end
        quad(m, DARK, *(at(*r, BED) for r in (a, b, c, d)), UP)
        quad(m, STONE, at(*d, BED), at(*c, BED), at(*c, FLOOR), at(*d, FLOOR), side(d, c))
        quad(m, PAVING, at(*d, FLOOR), at(*c, FLOOR), at(*line(x1)[1], FLOOR), at(*line(x0)[1], FLOOR), UP)
        for p, q, hand in ((a, d, True), (b, c, False)):
            if detail:
                wall(m, STONE, [p, q], BED, FLOOR, hand)
        if not detail:
            continue
        for x, y in ((x0 - .1, x0 - .5), (x1 + .1, x1 + .5)):
            (p, t), (q, r) = line(max(x, 0)), line(y)
            quad(m, WHITE, *(at(*k, FLOOR + .02) for k in (p, q, r, t)), UP)
        for middle in ([x0 + 1.75, x1 - 1.75] if x1 - x0 > 5 else [(x0 + x1) / 2]):
            for x in (middle - .72, middle + .72):
                p, q = line(x)
                q = p + (q - p) * (end - .02)
                ribbon(m, WHITE, at(*p, BED + .14), at(*q, BED + .14), .1, UP, False)
                for hand in (True, False):
                    way = side(p, q, hand) * .05
                    quad(m, ROOF, at(*p, BED) + way, at(*q, BED) + way, at(*q, BED + .14) + way, at(*p, BED + .14) + way, way)
            p, q = line(middle)
            spot, d = p + (q - p) * (end - .016), (q - p) / np.hypot(*(q - p))
            r = np.array([d[1], -d[0]])
            m.prism(DARK, [spot - r * 1.2, spot + r * 1.2, spot + r * 1.2 + d * .8, spot - r * 1.2 + d * .8], BED + .6 - LEVEL, BED + 1.2 - LEVEL)
    # The brick face below the south edge, between the platforms that go on.
    viaduct(m, SOUTH, BED, True, detail)
    # The canopies south of the roof, on platforms of their own.
    for ring in CANOPIES:
        half = len(ring) // 2
        if not detail:
            # The two corners at the southern end, and one in the middle of each side.
            low = min(range(len(ring) - 1), key=lambda k: ring[k][1] + ring[k + 1][1])
            ring = [ring[0], ring[low // 2], ring[low], ring[low + 1], ring[(low + len(ring)) // 2], ring[-1]]
        shape = s.Polygon(ring)
        cover(m, PAVING, shape, FLOOR)
        viaduct(m, ring, FLOOR + (0 if detail else LIP), False, False)
        cover(m, WHITE, shape, 15.35)
        cover(m, ROOF, shape, 15, False)
        wall(m, WHITE, ring, 14.85, 15.35, False)
        if detail:
            for a, b in zip(ring[:half], ring[::-1][:half]):
                a, b = np.array(a), np.array(b)
                middle = (a + b) / 2
                post(m, ROOF, *middle, FLOOR, 15, .3, 4)
            for a, b in zip(ring[:half], ring[1:half]):
                count = max(1, round(np.hypot(*np.subtract(b, a)) / 7))
                for k in range(count):
                    arched(m, DARK, a, b, np.hypot(*np.subtract(b, a)) * (k + .5) / count, 2.2, DEPTH, 9.4, .06, False, 5)
            for a, b in zip(ring[::-1][:half], ring[::-1][1:half]):
                count = max(1, round(np.hypot(*np.subtract(b, a)) / 7))
                for k in range(count):
                    arched(m, DARK, a, b, np.hypot(*np.subtract(b, a)) * (k + .5) / count, 2.2, DEPTH, 9.4, .06, True, 5)
    # The open yard between the two stations.
    ts = np.linspace(238, 385, 9)
    inner = [tube(t, wide(t))[[0, 2]] * [1, -1] for t in ts]
    outside = [p for p in WEST if p[1] < 78]
    tracks = s.Polygon([(-77.65, -29.54), *inner[:7], (-22.5, 46), *outside[:8][::-1], (-64.5, -34.8)]).buffer(0)
    cover(m, DARK, tracks, BED)
    viaduct(m, [tuple(tube(245 if detail else 266, wide(245 if detail else 266) + .02)[[0, 2]] * [1, -1]), (-77.65, -29.54), (-64.5, -34.8)], BED, True, detail)
    platform = s.Polygon([tube(t, wide(t))[[0, 2]] * [1, -1] for t in np.linspace(270, 372, 8)]
                         + [tube(t, wide(t) + 7.3)[[0, 2]] * [1, -1] for t in np.linspace(270, 372, 8)[::-1]])
    cover(m, PAVING, platform, FLOOR + .01)
    points = [tube(t, wide(t) + 7.3)[[0, 2]] * [1, -1] for t in np.linspace(270, 372, 8)]
    wall(m, STONE, points, BED, FLOOR, True)
    points = [tube(270, wide(270))[[0, 2]] * [1, -1], points[0]]
    wall(m, STONE, points, BED, FLOOR, True)
    cover(m, ROOF, platform, 15.3)
    cover(m, WHITE, platform, 15, False)
    ring = list(platform.exterior.coords)
    wall(m, WHITE, ring, 14.9, 15.3, s.LinearRing(ring).is_ccw)
    if detail:
        for t in np.linspace(276, 366, 9):
            e, _, n = tube(t, wide(t) + 3.8)
            post(m, WHITE, e, -n, FLOOR, 15, .25, 6)
        for c in (9.2, 10.65, 13, 14.45):
            points = [tube(t, wide(t) + c, BED + .08) for t in np.linspace(238, 325, 8)]
            strip(m, WHITE, [p - [.06, 0, 0] for p in points], [p + [.06, 0, 0] for p in points], UP)


def concourse(m, detail):
    """The floor of the concourse. waterloo-inside.py has everything that stands on it, and the hall below."""
    rows = lines(12)[2 * GATES]
    front = s.union_all([s.Polygon([*STONE_FRONT, (47.7, 125.5), (20, 133.3), (0, 137.5), (-13, 138.7), (-34.89, 138.44)]),
                         *[s.Polygon([*street, *back]) for _, street, back in BLOCKS]])
    around = s.Polygon([*[tube(TUBE_GATES, c)[[0, 2]] * [1, -1] for c in (.4, wide(TUBE_GATES))], (-32.3, 44), *rows, *EAST[1:],
                        *INNER[::-1], (-44.01, 127.06), (-45.86, 128.57), (-52.56, 119.23), (-57.5, 114), (-63.6, 107.1), (-78.1, 86.9)]).buffer(0)
    south = s.Polygon([*SOUTH, *rows[::-1]])
    plan = around.difference(south.buffer(.01)).difference(front)
    # The new hall in the west has tiles, the old one a white floor.
    glass_hall = s.Polygon(HALL)
    crossing = s.Polygon(lane(*CROSSING, 5, 9, 9))
    holes = s.union_all([s.Polygon(lane(*WELL, 2.7)), s.Polygon(lane(*DOWN_STAIRS, 2.2)), s.Polygon(lane(*SUBWAY, 1.8)), s.Polygon(lane(*STAIRS, 5.4, 1, -12)),
                          s.Polygon(VOID).difference(crossing)])
    new = s.union_all([glass_hall, s.Polygon([*(tube(t, c)[[0, 2]] * [1, -1] for t, c in ((TUBE_GATES, .4), (TUBE_GATES, wide(TUBE_GATES)))),
                                              *HALL[::-1][:1], HALL[0], (-63.6, 107.1), (-78.1, 86.9)]).buffer(0)])
    plan = plan.simplify(.05).difference(holes)
    cover(m, PAVING, plan.intersection(new), FLOOR)
    cover(m, WHITE, plan.difference(new), FLOOR)
    # A strip below the joint with the platforms, whose ends do not follow its curve exactly.
    cover(m, PAVING, s.LineString(rows).simplify(.1).buffer(.5, cap_style="flat", join_style="mitre"), FLOOR - .02)


# The front

def h(z):
    return z - LEVEL


def zbox(s0, s1, z0, z1):
    return s.box(s0, h(z0), s1, h(z1))


def pierced(f, name, shape, windows, deep=.4, d=0, bars=True):
    """A wall with windows that lie back in it."""
    holes = s.union_all(windows) if windows else s.Polygon()
    f.relief(name, shape.difference(holes), d - deep, d, "holes")
    for w in windows:
        f.relief(GLASS, w, d - deep, d - deep, "none")
        if bars:
            x0, y0, x1, y1 = w.bounds
            f.relief(WHITE, s.box((x0 + x1) / 2 - .06, y0, (x0 + x1) / 2 + .06, y1), d - deep, d - deep + .06, "none")
            f.relief(WHITE, s.box(x0, y0 + (y1 - y0) * .55, x1, y0 + (y1 - y0) * .55 + .12), d - deep, d - deep + .07, "none")


def courses(f, x0, x1, windows, d=0, z0=6.2, z1=BASE - .7, pitch=1.62):
    """The deep joints of the ground floor."""
    free = s.union_all([w.buffer(.25, join_style="mitre") for w in windows]) if windows else s.Polygon()
    for z in np.arange(z0, z1 - .4, pitch):
        f.relief(STONE, zbox(x0, x1, z, z + pitch - .25).difference(free), d, d + .12)


def top_storey(f, x0, x1, detail, ends=True):
    """The cornice and the parapet with its openings."""
    if not detail:
        f.box(STONE, x0, x1, h(CORNICE - .9), h(CORNICE), 0, .9, (0, 3, 4, 5))
        f.relief(STONE, zbox(x0, x1, CORNICE, PARAPET), 0, 0, "none")
        return
    f.box(STONE, x0, x1, h(CORNICE - 2.1), h(CORNICE - 1.75), 0, .14)
    f.cornice(STONE, x0, x1, h(CORNICE - .95), h(CORNICE), .95, 0, ends)
    f.row(STONE, x0 + .2, x1 - .2, 1.6, .5, h(CORNICE - .62), h(CORNICE - .3), 0, .72)
    f.box(STONE, x0, x1, h(CORNICE), h(CORNICE + .6), -.55, 0)
    f.box(STONE, x0, x1, h(PARAPET - .3), h(PARAPET), -.62, .1)
    # Solid pieces of the parapet, with four short posts in each opening.
    n = max(1, round((x1 - x0) / 5.2))
    step = (x1 - x0) / n
    for k in range(n):
        a = x0 + k * step
        for p, q in ((a, a + step * .27), (a + step * .73, a + step)):
            f.box(STONE, p, q, h(CORNICE + .6), h(PARAPET - .3), -.5, -.04, (0, 1))
        for i in range(4):
            c = a + step * (.27 + .46 * (i + .5) / 4)
            f.box(STONE, c - .13, c + .13, h(CORNICE + .6), h(PARAPET - .3), -.4, -.14, (0, 1))


def shaft(f, c, z0, z1, r, d):
    """A round column with a base and a wide capital."""
    f.box(STONE, c - 1.3 * r, c + 1.3 * r, h(z0), h(z0 + .3), d - 1.3 * r, d + 1.3 * r, (0,))
    f.lathe(STONE, c, d, [(1.2 * r, h(z0 + .3)), (r, h(z0 + .6)), (.84 * r, h(z1 - .8)), (1.15 * r, h(z1 - .35))], 8)
    f.box(STONE, c - 1.45 * r, c + 1.45 * r, h(z1 - .45), h(z1), d - 1.2 * r, d + 1.2 * r, (1,))


def crest(f, c, z, half):
    """The shield and the small gable over a window."""
    f.pediment(STONE, c - half * 1.5, c + half * 1.5, h(z + .9), .6, 0, .38)
    f.bump(STONE, c, h(z + .45), .5, .05, .3)


def heap(f, c, z, wide_, high, d, seed, count=12):
    """A group of stone figures: upright bodies with heads, over a mass of folds."""
    rng = np.random.default_rng(seed)
    f.box(STONE, c - wide_ * .46, c + wide_ * .46, h(z), h(z + high * .3), d - .9, d + .7, (0,))
    for k in range(count):
        x = (k + .5) / count * 2 - 1
        up = high * (.92 - .5 * abs(x) ** 1.5) * rng.uniform(.75, 1.05)
        q, depth = c + x * wide_ * .47, d + rng.uniform(-.3, .5)
        f.lathe(STONE, q, depth, [(.62, h(z + .1)), (.52, h(z + up * .55)), (.15, h(z + up * .83))], 5)
        f.lathe(STONE, q, depth, [(.05, h(z + up * .8)), (.27, h(z + up * .92)), (.02, h(z + up * 1.03))], 5)
    for k in range(5):
        q = c + (k - 2) * wide_ * .19
        p, r = f.at(q, h(z + high * .3), d + .75), f.at(q + rng.uniform(-.8, .8), h(z + high * rng.uniform(.45, .8)), d + .9)
        bar(f.m, STONE, p, r, .34, 4)


def victory_arch(m, detail):
    a, b = STONE_FRONT[2], STONE_FRONT[3]
    f = Front(m, a, b, (0, 100))
    long, c = f.length, f.length / 2
    half, spring = 3.6, 17.3
    lintel = 16.5
    opening = s.union(zbox(c - half, c + half, DEPTH, spring), s.Point(c, h(spring)).buffer(half, 6 if detail else 2))
    deep = 2.3
    small = [zbox(x - .75, x + .75, 22.3, 24.6) for x in (2.6, long - 2.6)] + [zbox(x - .75, x + .75, 18.8, 20.4) for x in (2.6, long - 2.6)]
    whole = zbox(0, long, DEPTH, CORNICE)
    f.relief(STONE, whole.difference(s.union_all([opening, *(small if detail else [])])), -deep, 0, "none")
    f.reveal(STONE, opening, -deep, 0)
    if detail:
        for w in small:
            f.reveal(STONE, w, -.4, 0)
            f.relief(GLASS, w, -.4, -.4, "none")
            x0, y0, x1, y1 = w.bounds
            f.relief(WHITE, s.box((x0 + x1) / 2 - .06, y0, (x0 + x1) / 2 + .06, y1), -.34, -.34, "none")
    # The fan window, its dark ring and the board below it.
    disc = s.Point(c, h(spring)).buffer(half + .05, 6 if detail else 2).intersection(zbox(0, long, spring - .1, 30))
    f.relief(DARK if detail else GLASS, disc, -deep, -deep + .02, "none")
    f.box(DARK, c - half, c + half, h(lintel), h(spring), -deep - .3, -deep + .35)
    if detail:
        inner = s.Point(c, h(spring)).buffer(half - .75, 6).intersection(zbox(0, long, spring, 30))
        f.relief(GLASS, inner, -deep, -deep + .08, "none")
        for x in np.linspace(-2.4, 2.4, 9):
            f.relief(DARK, s.box(c + x - .06, h(spring), c + x + .06, h(spring) + (2.85 ** 2 - x * x) ** .5), -deep, -deep + .14, "none")
    if detail:
        # The rings round the arch and the garland between them.
        def ring(r0, r1):
            return s.Point(c, h(spring)).buffer(r1, 8).difference(s.Point(c, h(spring)).buffer(r0, 8)).intersection(zbox(0, long, spring - .4, 40))
        f.relief(STONE, ring(3.62, 3.95), 0, .3)
        f.relief(STONE, ring(5, 5.45), 0, .5)
        for k, t in enumerate(np.radians(np.linspace(4, 176, 19))):
            f.bump(STONE, c + 4.47 * np.cos(t), h(spring) + 4.47 * np.sin(t), .56 if k % 3 == 1 else .42, .02, .42 if k % 3 == 1 else .3, 6)
        f.bump(STONE, c, h(23), .75, .4, .7, 6)
        for hand in (-1, 1):
            for k in range(3):
                f.bump(STONE, c + hand * (.8 + .35 * k), h(22.9 - .12 * k), .34, .4, .3)
        # The clock in its rays.
        rays = [(c + r * np.cos(t), h(17.3) + r * .85 * np.sin(t)) for t, r in zip(np.linspace(0, 2 * np.pi, 45)[:-1], [2.05, 1.35] * 22)]
        f.relief(STONE, s.Polygon(rays), -.2, .05)
        f.relief(DARK, s.Point(c, h(17.3)).buffer(1.02, 5), .05, .22)
        f.relief(WHITE, s.Point(c, h(17.3)).buffer(.8, 5), .22, .26, "none")
        for angle, reach in ((1.1, .7), (3.9, .5)):
            tip = (c + reach * np.cos(angle), h(17.3) + reach * np.sin(angle))
            f.relief(DARK, s.LineString([(c, h(17.3)), tip]).buffer(.05, cap_style="flat"), .26, .29, "none")
        # Rough blocks beside the windows and over the arch.
        clear = s.union_all([opening.buffer(2.2), *[w.buffer(.3) for w in small]])
        for z in np.arange(17.9, 25.4, 1.32):
            for x0, x1 in ((.15, 1.5), (3.7, c - .2), (c + .2, long - 3.7), (long - 1.5, long - .15)):
                part = zbox(x0, x1, z, z + .85).difference(clear)
                if part.area > .7:
                    f.relief(STONE, max(s.get_parts(part), key=lambda p: p.area), 0, .13)
    # The two pedestals with their groups, and the banded piers of the arch.
    for hand in (-1, 1):
        mid = c + hand * 6.55
        f.box(STONE, mid - 1.95, mid + 1.95, h(DEPTH), h(16.4), 0, 2.1, (0, 1))
        f.box(STONE, mid - 2.35, mid + 2.35, h(16.4), h(17.7), 0, 2.5)
        if detail:
            f.box(STONE, mid - 2.15, mid + 2.15, h(DEPTH), h(9.3), 0, 2.35, (0,))
            f.box(STONE, mid - 2.2, mid + 2.2, h(15.7), h(16.4), 0, 2.3)
            f.relief(DARK, zbox(mid - 1.05, mid + 1.05, 10.9, 14.7), 2.1, 2.13, "none")
            for k in range(4):
                f.relief(WHITE, zbox(mid - .93 + k * .62 - .05, mid - .93 + k * .62 + .05, 10.9, 14.7), 2.13, 2.17, "none")
            heap(f, mid, 17.7, 4.4, 4.2, 1.2, 5 + hand)
            for z in np.arange(7.6, 16.2, 1.25):
                inner = c + hand * half
                x0, x1 = sorted((inner, inner + hand * .95))
                f.box(STONE, x0, x1, h(z), h(z + .95), -deep, .32)
        else:
            f.box(STONE, mid - 1.8, mid + 1.8, h(17.7), h(20.6), .4, 1.9, (0,))
    top_storey(f, 0, long, detail, False)
    # Britannia sits on the parapet.
    if detail:
        f.box(STONE, c - 3.1, c + 3.1, h(CORNICE), h(28.9), -.7, .55, (0,))
        heap(f, c, 28.7, 4.6, 2.4, .1, 3, 9)
        f.lathe(STONE, c, .1, [(1, h(28.9)), (.85, h(30.4)), (.5, h(31.7)), (.2, h(32))], 7)
        f.bump(STONE, c, h(32.1), .36, .1, .3, 6)
        f.lathe(STONE, c, .1, [(.05, h(31.8)), (.34, h(32.1)), (.34, h(32.5)), (.05, h(32.9))], 6)
        bar(m, STONE, f.at(c - .5, h(31.4), .1), f.at(c - .9, h(33.6), .1), .28, 4)
        bar(m, DARK, f.at(c + 1.3, h(29.2), .3), f.at(c + 1.6, h(33.2), .3), .12)
        for d in (-.3, .3):
            bar(m, DARK, f.at(c + 1.57 + d, h(32.6), .3), f.at(c + 1.6 + d, h(33.3), .3), .1)
    else:
        f.box(STONE, c - 1.6, c + 1.6, h(PARAPET), h(32.4), -.4, .6, (0,))
    # The steps through the arch, from the pavement to the concourse.
    start, stop, z0 = 1.6, -6.4, 7.3
    side_walls = [(c - half, 1), (c + half, -1)]
    count = 26 if detail else 1
    if detail:
        run, rise = (start - stop) / count, (FLOOR - z0) / count
        for k in range(count):
            d, z = start - run * k, z0 + rise * k
            p = lambda x, y, w: f.at(x, h(y), w)
            quad(m, STONE, p(c - half, z, d), p(c + half, z, d), p(c + half, z + rise, d), p(c - half, z + rise, d), f.normal)
            quad(m, STONE, p(c - half, z + rise, d), p(c + half, z + rise, d), p(c + half, z + rise, d - run), p(c - half, z + rise, d - run), UP)
        for x in (c - 1.2, c + 1.2):
            bar(m, DARK, f.at(x, h(z0 + .95), start), f.at(x, h(FLOOR + .95), stop), .1, 4)
            for t in np.linspace(0, 1, 5):
                d, z = start + (stop - start) * t, z0 + (FLOOR - z0) * t
                bar(m, DARK, f.at(x, h(z - .1), d), f.at(x, h(z + .95), d), .1)
    else:
        quad(m, STONE, f.at(c - half, h(z0), start), f.at(c + half, h(z0), start), f.at(c + half, h(FLOOR), stop), f.at(c - half, h(FLOOR), stop), UP)
        quad(m, STONE, *(f.at(x, h(z), start) for x, z in ((c - half, DEPTH), (c + half, DEPTH), (c + half, z0), (c - half, z0))), f.normal)
    edge = (z0 + (FLOOR - z0) * start / (start - stop))
    for x, hand in side_walls:
        # A low wall holds the steps outside the arch.
        across = f.at(x - hand, 0, 0) - f.at(x, 0, 0)
        for x_, way in ((x, -across), (x - hand * .45, across)):
            quad(m, STONE, f.at(x_, h(DEPTH), start), f.at(x_, h(DEPTH), 0), f.at(x_, h(edge + 1), 0), f.at(x_, h(z0 + .9), start), way)
        y = x - hand * .45
        quad(m, STONE, f.at(x, h(z0 + .9), start), f.at(y, h(z0 + .9), start), f.at(y, h(edge + 1), 0), f.at(x, h(edge + 1), 0), UP)
        quad(m, STONE, f.at(x, h(DEPTH), start), f.at(y, h(DEPTH), start), f.at(y, h(z0 + .9), start), f.at(x, h(z0 + .9), start), f.normal)
        # The passage behind.
        quad(m, STONE, f.at(x, h(6), -deep), f.at(x, h(6), -13.6), f.at(x, h(lintel), -13.6), f.at(x, h(lintel), -deep), -across)
    # The passage and the gate in the wall of the concourse do not quite line up. A wall closes the gap on both sides.
    q, r = np.array(INNER[0]), np.array(INNER[1])
    along = (r - q) / np.hypot(*(r - q))
    gate = [at(*(q + along * s_), FLOOR) for s_ in (15.2 - 3.6, 15.2 + 3.6)]
    for x, hand in side_walls:
        a = f.at(x, h(6), -13.6)
        b = min(gate, key=lambda g: np.hypot(*(g - a)[[0, 2]]))
        b = np.array([b[0], a[1], b[2]])
        tall = (h(lintel) - h(6)) * UP
        quad(m, STONE, a, b, b + tall, a + tall, f.at(c, 0, 0) - f.at(x, 0, 0))
    quad(m, WHITE, *(f.at(x, h(lintel), d) for x, d in ((c - half, -deep), (c + half, -deep), (c + half, -13.6), (c - half, -13.6))), DOWN)
    quad(m, PAVING, f.at(c - half, h(FLOOR), stop), f.at(c + half, h(FLOOR), stop), f.at(c + half, h(FLOOR), -14), f.at(c - half, h(FLOOR), -14), UP)
    if detail:
        # The two lamps on stone posts.
        for hand in (-1, 1):
            q, d = c + hand * 5.4, 4.6
            f.box(DARK, q - .8, q + .8, h(6), h(8.2), d - .8, d + .8, (0,))
            f.lathe(STONE, q, d, [(.72, h(8.2)), (.55, h(9.9)), (.36, h(11.9)), (.05, h(12.6))], 4)
            for x in (-1.05, 1.05):
                f.lathe(DARK, q + x, d, [(.12, h(9.4)), (.32, h(9.8)), (.36, h(10.6)), (.04, h(11.1))], 6)
                f.box(DARK, min(q, q + x), max(q, q + x), h(9.6), h(9.75), d - .06, d + .06)
    return c


def stone_front(m, detail):
    points = STONE_FRONT
    victory_arch(m, detail)
    inside = (0, 100)
    # The wing beside the tower, the short one, and the square pavilion.
    for k, windows in ((1, 4), (3, 1), (4, 0)):
        f = Front(m, points[k], points[k + 1], inside)
        long = f.length
        wall_ = zbox(0, long, DEPTH, CORNICE)
        if not detail:
            f.relief(STONE, wall_, 0, 0, "none")
            top_storey(f, 0, long, False)
            continue
        if k == 4:
            continue
        spots = [long * (i + .5) / 3 for i in range(3)] if windows == 4 else [long / 2 + .2]
        low = [zbox(x - w - .5, x - w + .5, 11.6, 13.8) for x in spots for w in ((-.95, .95) if long > 5 else (0,))]
        high = [zbox(x - .85, x + .85, 17.2, 20.6) for x in spots] + [zbox(x - .8, x + .8, 22.6, 24.9) for x in spots]
        cellar = [zbox(x - .8, x + .8, 8, 9.1) for x in spots]
        pierced(f, STONE, wall_, low + high + cellar)
        courses(f, .1, long - .1, low + cellar)
        for x in spots:
            crest(f, x, 20.6, .95)
        f.box(STONE, 0, long, h(BASE - .5), h(BASE), 0, .3)
        top_storey(f, 0, long, True, False)
    if detail:
        # The pavilion: two pairs of columns in a deep bay with a balcony.
        f = Front(m, points[4], points[5], inside)
        long = f.length
        bay = zbox(2.3, long - 2.3, BASE + .3, HEAD - .3)
        low = [zbox(x - .55, x + .55, 11.6, 13.8) for x in (1.3, 3.9, long - 3.9, long - 1.3)] + [zbox(long / 2 - 1.1, long / 2 + 1.1, 7.4, 14.2)]
        pierced(f, STONE, zbox(0, long, DEPTH, CORNICE).difference(bay), low)
        f.reveal(STONE, bay, -1.5, 0)
        f.relief(GLASS, bay, -1.5, -1.5, "none")
        for z in (18.7, 21.6):
            f.relief(STONE, zbox(2.3, long - 2.3, z, z + .6), -1.5, -1.35, "all")
        courses(f, .1, long - .1, low)
        for x in (3, 4.35, long - 4.35, long - 3):
            shaft(f, x, BASE + .3, HEAD - .3, .43, -.55)
        f.box(STONE, 2.6, long - 2.6, h(BASE - .2), h(BASE + .25), 0, 1.6)
        for x in (3.4, long - 3.4):
            f.box(STONE, x - .3, x + .3, h(BASE - 1.7), h(BASE - .2), 0, 1.2)
        f.box(STONE, 2.6, long - 2.6, h(BASE + .25), h(BASE + 1.25), 1.35, 1.6)
        f.box(STONE, 0, long, h(BASE - .5), h(BASE), 0, .3)
        top_storey(f, 0, long, True)
    wall(m, STONE, [points[5], points[6]], DEPTH, PARAPET, False)
    # The long colonnade, and the pavilion that ends it.
    f = Front(m, points[6], points[7], inside)
    long, end = f.length, 6.4
    back = -1.9
    if detail:
        reach = long - end
        count = 10
        step = (reach - 1.2) / count
        spots = [1.2 + step * (i + .5) for i in range(count)]
        low = [zbox(x + w - .48, x + w + .48, 11.6, 13.8) for x in spots for w in (-.85, .85)]
        cellar = [zbox(x - .9, x + .9, 8.6, 9.7) for x in spots]
        last = long - end / 2
        tail = [zbox(last - .9, last + .9, 17.4, 20.8), zbox(last - .85, last + .85, 22.4, 24.6), zbox(last - .55, last + .55, 11.6, 13.8)]
        bay = zbox(1.2, reach, BASE, HEAD)
        pierced(f, STONE, zbox(0, long, DEPTH, CORNICE).difference(bay), low + cellar + tail, bars=False)
        f.reveal(STONE, bay, back, 0)
        tall = [zbox(x - 1.3, x + 1.3, BASE + .9, HEAD - .6) for x in spots]
        f.relief(STONE, bay.difference(s.union_all(tall)), back, back, "none")
        for w in tall:
            x0, y0, x1, y1 = w.bounds
            f.relief(GLASS, w, back - .02, back - .02, "none")
            for p in (.33, .67):
                f.relief(DARK, s.box(x0 + (x1 - x0) * p - .07, y0, x0 + (x1 - x0) * p + .07, y1), back + .04, back + .04, "none")
            f.relief(DARK, s.box(x0, y0 + 4, x1, y0 + 4.9), back + .06, back + .06, "none")
            f.bump(STONE, (x0 + x1) / 2, y1 + .1, .4, back, .4)
        for x in [1.2 + step * i for i in range(1, count)] + [1.75, reach - .55]:
            shaft(f, x, BASE, HEAD, .6, -.45)
        courses(f, .1, long - .1, [zbox(x - 1.4, x + 1.4, z, z + 2) for x in spots for z in (8.4, 11.7)] + tail[2:])
        crest(f, last, 20.8, .95)
        f.box(STONE, 0, long, h(BASE - .5), h(BASE), 0, .3)
        f.box(STONE, 1.2, reach, h(HEAD), h(HEAD + .35), 0, .12)
    else:
        f.relief(STONE, zbox(0, long, DEPTH, CORNICE).difference(zbox(1.2, long - end, BASE, HEAD)), 0, 0, "none")
        f.relief(GLASS, zbox(1.2, long - end, BASE, HEAD), back, back, "none")
        for x in np.linspace(1.75, long - end - .55, 8):
            f.box(STONE, x - .5, x + .5, h(BASE), h(HEAD), back, 0, (0, 1, 4))
        for look, z in ((UP, BASE), (DOWN, HEAD)):
            quad(m, STONE, f.at(1.2, h(z), back), f.at(long - end, h(z), back), f.at(long - end, h(z), 0), f.at(1.2, h(z), 0), look)
    top_storey(f, 0, long, detail)
    # The roof, the end beside the tower and the boxes that the survey shows.
    plan = s.Polygon([*points, (47.7, 125.5), (20, 133.3), (0, 137.5), (-13, 138.7), (-34.89, 138.44)])
    cover(m, ROOF, plan, PARAPET - .5)
    wall(m, BRICK, [(-34.89, 138.44), points[0]], DEPTH, PARAPET, False)
    wall(m, STONE, points[:2], DEPTH, PARAPET, False)
    if not detail:
        return
    for ring, z in (([(-35, 139.5), (-29, 140.5), (-28, 147.5), (-34, 146.5)], 32.4), ([(-1.5, 140.5), (3, 140), (4, 147), (-.5, 147.8)], 31.8),
                    ([(20, 135), (30, 133), (31, 137.5), (21, 139.5)], 32.4)):
        m.prism(ROOF, ring, h(PARAPET - .5), h(z))


def brick_front(m, detail):
    for number, (top, street, back) in enumerate(BLOCKS):
        ring = [*street, *back]
        middle = np.mean(ring, axis=0)
        roof = s.Polygon(ring)
        if number == 1:
            # The tall block has a steep grey roof.
            cover(m, ROOF, roof.buffer(-1.6, join_style="mitre").buffer(0), top)
            inner = s.geometry.polygon.orient(roof.buffer(-1.6, join_style="mitre"))
            outer = s.geometry.polygon.orient(roof)
            for a, b in zip(outer.exterior.coords, outer.exterior.coords[1:]):
                p, q = (np.array(inner.exterior.coords)[np.argmin(np.hypot(*(np.array(inner.exterior.coords) - x).T))] for x in (a, b))
                quad(m, ROOF, at(*a, 34.4), at(*b, 34.4), at(*q, top), at(*p, top), side(a, b) + UP)
            wall_top = 34.4
        else:
            cover(m, ROOF, roof, top - .8)
            wall_top = top
        for a, b in zip(ring, ring[1:] + ring[:1]):
            outside = a in street and b in street
            long = np.hypot(*np.subtract(b, a))
            foot = 17 if outside else DEPTH if a in street or b in street else 24
            cuts = gaps(a, b, True) if outside else []
            doors = s.union_all([zbox(*cut) for cut in cuts])
            if any(top_ > foot for *_, top_ in cuts):
                Front(m, a, b, middle).relief(MIXED if not detail else BRICK, zbox(0, long, foot, wall_top).difference(doors), 0, 0, "none")
            else:
                wall(m, MIXED if outside and not detail else BRICK, [a, b], foot, wall_top, False)
            if number != 1 and detail:
                wall(m, BRICK, [a, b], wall_top - .8, wall_top, True)
            if not outside:
                continue
            f = Front(m, a, b, middle)
            f.relief(STONE, zbox(0, long, DEPTH, 17.1).difference(doors), 0, .15, "none")
            if not detail:
                f.relief(STONE, zbox(0, long, wall_top - 1, wall_top - .2), 0, .5, "none")
                continue
            f.box(STONE, -.1, long + .1, h(16.7), h(17.3), 0, .4)
            f.box(STONE, -.1, long + .1, h(wall_top - 1), h(wall_top - .2), 0, .7)
            if long < 2.5:
                continue
            count = max(1, round(long / 3.4))
            floors = [z for z in (18.4, 22.1, 25.6, 29.2) if z + 2.6 < wall_top - 1]
            for z in floors:
                f.relief(STONE, zbox(0, long, z - .5, z - .2).difference(doors), 0, .12, "none")
                for i in range(count):
                    x = long * (i + .5) / count
                    if doors.intersects(zbox(x - .95, x + .95, z - .2, z + 2.55)):
                        continue
                    f.relief(STONE, zbox(x - .95, x + .95, z - .2, z + 2.55), 0, .07, "none")
                    f.relief(GLASS, zbox(x - .65, x + .65, z, z + 2.25), 0, .11, "none")
                    f.relief(WHITE, zbox(x - .65, x + .65, z + 1.1, z + 1.22), 0, .14, "none")
            for i in range(count):
                x = long * (i + .5) / count
                if doors.intersects(zbox(x - 1.15, x + 1.15, 10.3, 14.8)):
                    continue
                f.relief(DARK, zbox(x - 1.15, x + 1.15, 10.3, 14.8), 0, .19, "none")
                f.relief(GLASS, zbox(x - 1, x + 1, 10.4, 14.6), 0, .22, "none")


def inner_front(m, detail):
    """The wall on the concourse: stone below, brick with white windows above."""
    for a, b in zip(INNER, INNER[1:]):
        f = Front(m, b, a, np.add(a, [60, 90]) if a[0] > 0 else np.add(a, [0, 90]))
        long = f.length
        shape = zbox(0, long, FLOOR - .2, 20.6)
        gate = None
        if a[0] < -30:
            c = long - 15.2
            gate = zbox(c - 3.6, c + 3.6, FLOOR - .5, 16.5)
            shape = shape.difference(gate)
        doors = s.union_all([zbox(long - x1, long - x0, z0, z1) for x0, x1, z0, z1 in gaps(a, b, False)])
        shape = shape.difference(doors)
        f.relief(STONE, shape, 0, 0, "none")
        f.relief(BRICK, zbox(0, long, 20.6, 29.8), 0, -.1, "none")
        if not detail:
            continue
        f.cornice(STONE, 0, long, h(20), h(20.9), .7, 0, False)
        count = max(1, round(long / 5.6))
        for i in range(count):
            x = long * (i + .5) / count
            for w in (-1.3, 1.3):
                f.relief(WHITE, zbox(x + w - .8, x + w + .8, 21.5, 24.4), 0, .02, "none")
                f.relief(GLASS, zbox(x + w - .65, x + w + .65, 21.65, 24.25), 0, .06, "none")
        if gate is not None:
            arch = s.Point(c, h(16.6)).buffer(4.1, 7).intersection(zbox(0, 99, 16.5, 40))
            f.relief(STONE, arch.buffer(.7).difference(arch).intersection(zbox(0, 99, 16.5, 40)), 0, .3)
            f.relief(DARK, arch, 0, .06, "none")
            f.relief(GLASS, s.Point(c, h(16.9)).buffer(3.1, 7).intersection(zbox(0, 99, 17, 40)), 0, .12, "none")
            for x in np.linspace(-2.5, 2.5, 8):
                f.relief(DARK, s.box(c + x - .06, h(17), c + x + .06, h(17) + (3 ** 2 - x * x) ** .5 - .1), 0, .16, "none")
            for hand in (-1, 1):
                for z in np.arange(FLOOR, 16.2, .82):
                    f.box(STONE, *sorted((c + hand * 3.6, c + hand * 5)), h(z), h(z + .6), 0, .35, (3,))


def build(detail):
    m = Model(MATERIALS if detail else FAR)
    main_roof(m, detail)
    columns(m, detail)
    screens(m, detail)
    concourse_roof(m, detail)
    tube_roof(m, detail)
    tube_frame(m, detail)
    tube_floor(m, detail)
    hall(m, detail)
    ground(m, detail)
    concourse(m, detail)
    stone_front(m, detail)
    brick_front(m, detail)
    inner_front(m, detail)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
