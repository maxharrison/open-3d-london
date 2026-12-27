"""London Bridge station: nine waving canopies over the platforms on the viaduct, the concourse below the tracks, the
curved front in Tooley Street, the brick arches beside it and the glass hall beside the Shard.

x is east and y north of the origin, z is metres above sea level. The outlines come from OSM, the roofs, the deck and
their heights from the survey, the walls and the inside from the photos. u goes along the tracks to the east south
east, v across them from Tooley Street to St Thomas Street, both from a point in the middle of the concourse."""

from pathlib import Path

import numpy as np
import shapely as s
from shapely.ops import substring

from kit import Model

LEVEL = 4.07                                # the level of the entry
DEEP = 1.1                                  # the foot of every wall, 2 m below the lowest ground
ROOF, STEEL, PALE, BRICK, GLASS, PAVING, BALLAST, TIMBER = "roof", "steel", "pale", "brick", "glass", "paving", "ballast", "timber"
MATERIALS = {ROOF: (0x8D8D8A, .1, .6), STEEL: (0x4B5359, .2, .6), PALE: (0xCFCFCA, 0, .7), BRICK: (0x918776, 0, .9),
             GLASS: (0xB9C8CB, .2, .15), PAVING: (0x75726F, 0, .9), BALLAST: (0x5E554D, 0, 1), TIMBER: (0xA98766, 0, .7)}

MIDDLE = np.array([-32, 28.])
V = np.array([-73, -149.]) / np.hypot(73, 149)
U = np.array([-V[1], V[0]])

# The outline of OSM, from the north west corner along the south to the east and back along Tooley Street.
OUTLINE = [(-210.41, 202.44), (-200.67, 168.94), (-185.86, 163.13), (-178.49, 159.68), (-168.66, 154.18), (-155.98, 145.39),
           (-148.82, 139.69), (-142.08, 133.7), (-136.85, 128.28), (-131.15, 122.24), (-125.8, 115.35), (-132.43, 107.05),
           (-118.95, 88.66), (-129.21, 77.31), (-134.06, 71.77), (-135.2, 68.56), (-118.52, 54.5), (-121.18, 47.7), (-120.78, 40.93),
           (-111.02, 33.92), (-124.08, 16.34), (-122.45, 14.98), (-113.14, 7.2), (-120, -8.14), (-114.51, -13.43), (-102.04, -25.34),
           (-97.55, -31.45), (-93.5, -35.12), (-86.69, -40.21), (-71.45, -53.55), (-57.9, -63.92), (-48.51, -71.99), (-43.48, -75.23),
           (-23.12, -85.31), (4.6, -99.74), (37.45, -116.16), (58.38, -126.92), (84.47, -141.02), (111.41, -154.69), (115.54, -157.14),
           (119.31, -159.55), (145.79, -171.19), (146.17, -170.18), (175.32, -180.65), (183.56, -183.6), (188.21, -172.43),
           (180.55, -169.17), (185.95, -159.98), (191.39, -151.83), (207.05, -131.74), (208.89, -126.21), (210.79, -119.31),
           (166.55, -85.62), (121.72, -51.69), (107.14, -39.91), (107.78, -39.09), (100.49, -31.65), (89.27, -19.67), (81.27, -10.67),
           (75.02, -2.29), (68.8, 7.8), (42.63, 51.66), (39.98, 56.52), (25.79, 76.39), (12.89, 91.16), (-3.56, 106.93), (-20.42, 120.28),
           (-39.91, 134.25), (-61.96, 150.66), (-72.9, 157.87), (-84.88, 164.19), (-94.94, 168.56), (-116.55, 177.04), (-136.53, 184.32),
           (-149.93, 187.9), (-158.96, 191.25), (-172.59, 194.2), (-188.86, 197.82)]
STATION = s.Polygon(OUTLINE)
RING = s.LineString([*OUTLINE, OUTLINE[0]])

# The canopies: the north edge, the south edge, and rows of the distance from the west end, the height of the low strips
# along both edges, and the heights of the leaning roof between them at its north and its south side.
CANOPIES = {
    "C1": ([(-84.9, 164.2), (-72.9, 157.9), (-62, 150.7), (-39.9, 134.2), (-20.4, 120.3), (-8.4, 111), (-3.6, 106.9), (12.9, 91.2),
            (25.8, 76.4), (40, 56.5), (42.6, 51.7), (75, -2.3), (81.3, -10.7), (89.3, -19.7), (103.5, -34.9)],
           [(-87.8, 158.2), (-76.2, 151.5), (-57.2, 138.3), (-32, 116.5), (-18.4, 102.7), (8.8, 74.7), (23.8, 59.1), (38.4, 41.7),
            (62.4, 6.4), (77.1, -12.7), (85.5, -22), (93.5, -30.6), (100.7, -37.6)],
           [(0, 20, 19.9, 20), (56.8, 19.7, 19.7, 19.7), (73, 19.7, 21.6, 19.8), (89.2, 20.1, 23.9, 20.8), (101.4, 20.6, 24.8, 21.6),
            (113.5, 20.7, 24.8, 22), (125.7, 20.6, 24.1, 21.7), (137.8, 20.3, 22.4, 21), (154.1, 19.4, 20.1, 19.7), (170.3, 18.8, 18.8, 18.8),
            (231.1, 17.9, 17.9, 17.9), (276, 17.7, 17.7, 17.7)]),
    "C2": ([(-61.5, 132.9), (-49.4, 123.6), (-35.2, 111.8), (-2.6, 80), (5.6, 71.6), (20, 55.5), (33.9, 38.1), (56.8, 3.9),
            (74.1, -18.6), (90.5, -36.4), (108.1, -52.1)],
           [(-67.5, 126.2), (-47.4, 106.5), (-11.8, 68.4), (20.9, 35.3), (50.3, -.1), (69.5, -22.7), (86.6, -39.7), (94.7, -46.9), (105.4, -55.5)],
           [(0, 19.9, 19.9, 19.9), (36.5, 19.7, 20.1, 19.8), (64.9, 20.3, 23.2, 21), (73, 20.6, 23.8, 21.5), (89.2, 20.6, 23.9, 21.7),
            (117.6, 19.7, 20.3, 20), (137.9, 18.7, 18.8, 18.7), (239.3, 17.6, 17.6, 17.6), (252, 17.5, 17.5, 17.5)]),
    "C3": ([(-80.6, 129.6), (-49.1, 99.5), (-26.6, 76.1), (-9.5, 58.9), (16.5, 30.9), (53.2, -13.6), (65.2, -27.4), (74.4, -37),
            (83.2, -45.6), (93.7, -54.5), (98.7, -58.5)],
           [(-87.8, 122.1), (-49.8, 82.2), (-34.5, 65.5), (-18.5, 48.6), (36, -6.1), (60.6, -31.2), (79.9, -49), (96.2, -61.9)],
           [(0, 20, 20, 20), (52.1, 19.6, 19.9, 19.7), (88.1, 20.5, 23.6, 21.2), (100.1, 20.7, 24, 21.7), (116.1, 20.4, 22.8, 21.4),
            (136.1, 19.5, 20.1, 19.8), (152.2, 18.8, 18.9, 18.8), (176.2, 18.3, 18.3, 18.3), (252.3, 17.6, 17.6, 17.6)]),
    "C4": ([(-88.5, 112.7), (-52.1, 75.7), (31.9, -11.3), (58.9, -38.4), (68, -47), (89.7, -65.3)],
           [(-94.9, 107), (-68.1, 74.6), (-27.5, 31.2), (24.6, -19.3), (44.4, -36.6), (63.8, -52.4), (86.6, -69.1)],
           [(0, 19.9, 19.9, 19.9), (52.1, 19.5, 19.7, 19.6), (64.2, 19.7, 20.7, 20), (84.2, 20.3, 23.2, 21), (100.3, 20.6, 23.8, 21.6),
            (116.3, 20.3, 22.8, 21.4), (140.4, 19.2, 19.7, 19.4), (156.4, 18.6, 18.7, 18.6), (248.7, 17.6, 17.6, 17.6)]),
    "C5": ([(-112.6, 116.5), (-73.9, 71.9), (-60.9, 57.3), (-43.1, 40), (-25.8, 22.5), (-3.4, -.9), (19.4, -23.7), (41.6, -43),
            (56.3, -55), (63.2, -60.3)],
           [(-117.9, 112.3), (-93.5, 78.4), (-80.8, 62.4), (-66.1, 45.9), (-50.8, 29.7), (-35.2, 12.5), (-11.6, -10.2), (13.1, -31.9),
            (37.9, -49.3), (61.1, -63.7)],
           [(0, 20, 20, 20), (77, 19.4, 19.6, 19.5), (89.2, 19.6, 20.6, 19.9), (117.5, 20.5, 23.7, 21.3), (129.7, 20.6, 23.9, 21.6),
            (141.8, 20.4, 22.8, 21.5), (162.1, 19.4, 20.1, 19.8), (178.3, 18.7, 18.9, 18.8), (235.1, 17.9, 17.9, 17.9), (251, 17.8, 17.8, 17.8)]),
    "T1": ([(-85.8, 27.2), (-41.9, -4.1), (-2.5, -31.5), (36.3, -55.8), (70.7, -75.6), (137.2, -111.7)],
           [(-90, 21.1), (-43.3, -12.2), (-7.8, -35.8), (33.1, -60.6), (68.2, -80.3), (135.9, -114.2)],
           [(0, 17.1, 17.2, 17.1), (13, 17.3, 18.2, 17.4), (26, 17.8, 20.5, 18.3), (40, 18.3, 22.6, 18.7), (53, 18.5, 23.6, 19),
            (66, 18.1, 21.9, 18.6), (79, 17.7, 19.4, 18), (92, 17, 17.5, 17.2), (105, 16.9, 17.1, 16.9), (264, 16.8, 16.8, 16.8)]),
    "T2": ([(-93.4, 16.1), (-45.2, -16.5), (-10.6, -41.1), (29, -65.8), (63.6, -85), (139.3, -122.8)],
           [(-95.1, 4.6), (-16.3, -49), (22.2, -72.3), (60, -92.1), (137.2, -127.6)],
           [(0, 17.1, 17.3, 17.1), (32.1, 18.3, 20.6, 19.1), (44.1, 18.6, 21.6, 19.6), (56.1, 18.6, 21.6, 19.6), (75, 17.8, 19.3, 18.2),
            (92.2, 17.1, 17.4, 17.2), (104.2, 16.8, 16.9, 16.8), (264.5, 16.8, 16.8, 16.8)]),
    "T3": ([(-97.5, -.9), (-52.7, -31), (-20.1, -54.4), (17.2, -77), (54.1, -96.3), (133.4, -133)],
           [(-101.6, -10.8), (-58.6, -41.1), (-25.3, -62.5), (12.6, -84.4), (51.3, -104.1), (131.4, -137.9)],
           [(0, 17, 17.3, 17.1), (32.3, 18.1, 20.8, 19), (48.5, 18.4, 21.5, 19.5), (60.6, 18.4, 21, 19.3), (84.8, 17.4, 18, 17.6),
            (96.9, 16.9, 17.1, 17), (262.4, 16.8, 16.9, 16.8)]),
    "T4": ([(-103.4, -16.5), (-29, -67.8), (9.7, -90.3), (49.1, -110.5), (118.3, -139.1)],
           [(-114.5, -13.4), (-102, -25.3), (-97.5, -31.4), (-86.7, -40.2), (-71.5, -53.5), (-57.9, -63.9), (-43.5, -75.2), (-23.1, -85.3),
            (37.5, -116.2), (58.4, -126.9), (84.5, -141), (111.4, -154.7)],
           [(0, 17, 17.2, 16.7), (24.1, 18, 19.4, 17.6), (32.1, 18.2, 20.4, 17.2), (40.2, 18.4, 21, 16.4), (56.2, 18.4, 21.3, 15.8),
            (80.3, 17.6, 19.2, 17.7), (90, 17, 18, 17.2), (100.4, 16.9, 17.1, 16.4), (116.5, 16.8, 16.9, 15.8), (156, 16.8, 16.8, 15.7),
            (184.8, 16.8, 16.8, 16.4), (208.9, 16.8, 16.8, 15.7), (261, 16.8, 16.8, 16.4)])}
# The roof over the way to platform 10 is wider than that of the other platforms. Its high north edge and the glass roof
# behind it, as rows of the distance along, the way north from the south edge to both, and the heights of the glass roof.
TEN = np.array([(13, 13, 23, 17.8, 18.1), (26, 12.6, 21.5, 18.8, 20), (40, 12, 20, 20, 21.6), (53, 11, 17.5, 20.8, 22.2), (66, 10, 14.8, 19.8, 20.9),
                (79, 8.5, 12.5, 18.4, 19), (92, 7.2, 12.5, 17.2, 17.3), (105, 6.6, 11.8, 17, 17.2), (118, 6.4, 10.2, 16.8, 17)])
TEN_NORTH = [(118, 10.2), (131, 8.6), (144, 7.8), (157, 7.2), (170, 6.9), (184, 6.7), (197, 6.3), (210, 5.7), (224, 5.2), (237, 3.7), (264, 2.8)]
# South of this line the deck of the terminus is level, and lower than that of the through tracks.
STEP = [(-125.8, 115.35), (-102.5, 83.36), (-85.08, 60.76), (-69.1, 43.64), (-16.89, -9.95), (3.44, -28.69), (20.75, -42.44), (33.66, -51.63),
        (48.24, -60.86), (74.14, -75.65), (104.19, -92.4), (128, -105.5)]
TERMINUS, PLATFORM, FLOOR = 11.35, 1.05, 12.4      # the terminus tracks, the height of a platform, and the terminus floor
PAIR, SINGLE = 3.45, 1.75                   # half the width between platforms with two tracks and with one


def at(x, y, z):
    return np.array([x, z - LEVEL, -y])


def way(d, z=0):
    return np.array([d[0], z, -d[1]])


UP, DOWN = np.array([0, 1., 0]), np.array([0, -1., 0])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    f = f[np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-3]
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, left, right, look, two=False):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)
        if two:
            quad(m, name, a, b, c, d, -look)


def bar(m, name, a, b, wide, high, skip=(0, 1)):
    """A straight bar with upright sides. The ends stay open."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    side = np.cross(d, UP) if abs(d[1]) < .95 * np.linalg.norm(d) else np.array([1., 0, 0])
    side *= wide / 2 / np.linalg.norm(side)
    up = np.cross(side, d)
    up *= high / 2 / np.linalg.norm(up)
    m.hexa(name, [a - side - up, a + side - up, a + side + up, a - side + up, b - side - up, b + side - up, b + side + up, b - side + up], skip)


def along(points, n):
    """n points at even steps along a line, and its length."""
    p = np.asarray(points, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]


def square(p):
    """The way to the left of a line at each of its points."""
    d = np.gradient(np.asarray(p, float), axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    return np.c_[-d[:, 1], d[:, 0]]


def uv(u, v):
    return MIDDLE + u * U + v * V


def polygons(shape):
    return [p for p in s.get_parts(shape) if p.geom_type == "Polygon" and p.area > .05]


# The deck.
def rising(x, y):
    """The bed of the through tracks. It climbs by 1 m in 100 m to the west."""
    u = (np.array([x, y]) - MIDDLE) @ U
    return float(np.interp(u, [-260, 160, 200], [16.1, 11.9, 11.3]))


def level(z):
    return lambda x, y: z


def slab(m, name, shape, z, look=UP):
    """A flat or a sloping face. A slope is cut where it bends, so that all pieces stay flat."""
    pieces = polygons(shape)
    if z is rising or getattr(z, "slope", False):
        far = lambda a, b: s.Polygon([uv(a, -300), uv(b, -300), uv(b, 300), uv(a, 300)])
        pieces = [q for p in pieces for a, b in ((-400, 160), (160, 200), (200, 400)) for q in polygons(p.intersection(far(a, b)))]
    faces = []
    for p in pieces:
        for t in s.get_parts(s.constrained_delaunay_triangles(p)):
            if t.area > 1e-4:
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                f = [at(x, y, z(x, y)) for x, y in c]
                faces.append(f if look[1] > 0 else f[::-1])
    if faces:
        m.add(name, faces)


def raised(z, by):
    f = lambda x, y: z(x, y) + by
    f.slope = True
    return f


def sides(m, name, shape, low, high, inward=False, but=None):
    """Upright faces round a shape. but is where they are left out."""
    for p in polygons(shape):
        p = s.geometry.polygon.orient(p)
        for ring in (p.exterior, *p.interiors):
            for part in s.get_parts(s.LineString(ring.coords) if but is None else s.LineString(ring.coords).difference(but)):
                c = np.asarray(part.coords)
                for a, b in zip(c, c[1:]):
                    long = np.linalg.norm(b - a)
                    if long < .02:
                        continue
                    out = way((b[1] - a[1], a[0] - b[0]))
                    quad(m, name, at(*a, low(*a)), at(*b, low(*b)), at(*b, high(*b)), at(*a, high(*a)), -out if inward else out)


# The tracks.
def between(a, b):
    """The line in the middle between two edges."""
    line = s.LineString(b)
    p = along(a, 40)
    return np.array([(q + np.asarray(line.interpolate(line.project(s.Point(q))).coords[0])) / 2 for q in p])


def bend(a, da, b, db, n=10):
    """A smooth curve from a to b that leaves and arrives in the given directions."""
    a, b, da, db = (np.asarray(v, float) for v in (a, b, da, db))
    long = np.linalg.norm(b - a)
    t = np.linspace(0, 1, n + 1)[:, None]
    da, db = da / np.linalg.norm(da) * long, db / np.linalg.norm(db) * long
    return (2 * t**3 - 3 * t**2 + 1) * a + (t**3 - 2 * t**2 + t) * da + (3 * t**2 - 2 * t**3) * b + (t**3 - t**2) * db


WEST, EAST = np.array([(-210.41, 202.44), (-200.67, 168.94)]), np.array([(210.79, -119.31), (185.95, -159.98)])


def gaps():
    """The middle of the tracks between platforms, half the width there, and how far the two tracks lie apart at both ends.
    The survey shows the gaps between the canopies. Where the tracks go beyond them is a guess that fits the deck."""
    result = []
    lay = [(3.6, 3.6), (10.8, 10.8), (18, 18), (25.2, 25.2), (31, 30.6), (None, 36), (None, 40), (None, 44)]
    pairs = [("C1", "C2"), ("C2", "C3"), ("C3", "C4"), ("C4", "C5"), ("C5", None), ("T1", "T2"), ("T2", "T3"), ("T3", "T4")]
    wide, long = ((q[1] - q[0]) / np.linalg.norm(q[1] - q[0]) for q in (WEST, EAST))
    for (a, b), (w, e) in zip(pairs, lay):
        if b:
            line = between(CANOPIES[a][1], CANOPIES[b][0])
            line = line[1:-1]
        else:
            line = along(CANOPIES[a][1], 40)
            line = line - square(line) * .95
        if w is None:
            # Past the buffers.
            line = np.asarray(substring(s.LineString(line), 9, 1000).coords)
        else:
            line = np.concatenate([bend(WEST[0] + wide * w, (.96, -.28), line[0], line[1] - line[0], 8)[:-1], line])
        line = np.concatenate([line, bend(line[-1], line[-1] - line[-2], EAST[0] + long * e, (.853, -.522), 8)[1:]])
        half = PAIR if b else SINGLE
        result.append((line, half, w is None))
    return result


GAPS = gaps()
TRACKS = [s.LineString(line).buffer(half, cap_style="flat", join_style="mitre") for line, half, _ in GAPS]
ALL_TRACKS = s.unary_union(TRACKS)
SOUTH_EDGE = s.Polygon([*STEP, (128, -105.5), (170, -130), (190, -145), (186, -160), (150, -260), (-260, -100), (-200, 60)])
THROUGH, LOWER = STATION.difference(SOUTH_EDGE), STATION.intersection(SOUTH_EDGE)


def shape(name):
    north, south, _ = CANOPIES[name]
    return s.Polygon([*north, *south[::-1]]).buffer(0)


def platforms():
    """The through platforms, as shapes. The terminus has one floor round its tracks."""
    result = []
    for name in ("C1", "C2", "C3", "C4", "C5"):
        p = shape(name).buffer(1.6, join_style="mitre")
        result.append(max(polygons(p.intersection(THROUGH).difference(ALL_TRACKS)), key=lambda q: q.area))
    return result


EAST_END = s.Polygon([(119, -160), (117, -140), (139.8, -127), (144, -108), (128, -105.5), (260, -60), (260, -260), (119, -260)])
THROUGH_PLATFORMS = platforms()
LOWER_FLOOR = LOWER.difference(ALL_TRACKS).difference(EAST_END)

# The rooms below the deck.
band = lambda u0, u1, v0=-200, v1=200: s.Polygon([uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)])
HALL_WEST, HALL_EAST = -54, 38
HALL = STATION.buffer(-1.6, join_style="mitre").intersection(band(HALL_WEST, HALL_EAST))
HALL = max(polygons(HALL.difference(s.Polygon([(-140, 100), (-85, 58), (-124, 14), (-113, 7), (-121, -9), (-113, -16), (-160, -20)]))), key=lambda p: p.area)
ARCADE = s.LineString([(-126, 87.2), (-73.5, 54.2)]).buffer(3.4, cap_style="flat").intersection(STATION).difference(HALL)
JOINER = STATION.intersection(s.Polygon([(-167.5, 200), (-150, 200), (-150, 188), (-182, 113), (-199.5, 118), (-167.5, 192.7)]))
ROAD = s.Polygon([(81.27, -10.67), (104.19, -92.4), (118.28, -142.66), (122.28, -160.26), (120, -170), (136, -170), (133.91, -165.09), (128.56, -145.84),
                  (115.89, -98.95), (99.2, -37), (100.49, -31.65)]).intersection(STATION)
YARD = STATION.intersection(s.Polygon([(-29.5, -90), (-12, -45), (19, -60), (1, -110)]))
STUB = STATION.intersection(s.Polygon([(79, -150), (87, -127), (95, -131), (89, -155)]))


def floor(x, y):
    """The floor of the concourse lies just above the ground of the map, and at most half a metre, which is one step. The passage
    in the west falls with the ground to Tooley Street."""
    p = np.array([x, y]) - MIDDLE
    if p @ U < HALL_WEST - .1:
        return float(np.interp(p @ U, [-107, HALL_WEST], [3.25, 4.48]))
    return float(np.interp(p @ V, [-95, 60, 80, 95], [4.48, 4.56, 4.68, 4.74]))


def canopy_rows(name, step):
    """The stations of a canopy: both edges, and the three heights."""
    north, south, table = CANOPIES[name]
    n = max(3, round(s.LineString(south).length / step) + 1)
    a, b = along(north, n), along(south, n)
    if name == "T4":
        # Its south edge follows the street, so go square from the north edge.
        line = s.LineString(south)
        b = np.array([line.interpolate(line.project(s.Point(p))).coords[0] for p in a])
        b[0], b[-1] = south[0], south[-1]
    middle = (a + b) / 2
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))]
    t = np.array(table)
    heights = np.stack([np.interp(d, t[:, 0], t[:, k]) for k in (1, 2, 3)], 1)
    if name == "T1":
        # The north edge runs further out, up to the glass roof.
        left = square(b)
        reach = np.r_[TEN[:, 1], [q for _, q in TEN_NORTH[1:]]], np.r_[TEN[:, 0], [q for q, _ in TEN_NORTH[1:]]]
        out = np.interp(d, reach[1], reach[0])
        out[d < 12.9] = np.linalg.norm(a - b, axis=1)[d < 12.9]
        a = b + left * out[:, None]
    if name == "C1":
        a = a + square(a) * 1            # it hangs over the street by 1 m
    if name == "T4":
        b = b - square(b) * .7
    return d, a, b, heights


def canopy(m, name, step, detail):
    """A roof of one platform. A broad band leans to the south between two low strips, with glass where they part."""
    d, a, b, h = canopy_rows(name, step)
    if not detail:
        # From afar: one leaning sheet and the low strip in the south, where the heights change.
        t = [q[0] for q, prev, after in zip(CANOPIES[name][2], [(-9, 0, 0, 0), *CANOPIES[name][2]], [*CANOPIES[name][2][1:], (999, 9, 0, 0)])
             if max(q[2] - q[1], prev[2] - prev[1], after[2] - after[1]) > .5 or q[0] == 0 or q[0] > 230]
        t = [0, *[q for q in t[1:-1] if 25 < q < d[-1] - 25], d[-1]]
        keep = np.unique([int(np.argmin(abs(d - q))) for q in t])
        d, a, b, h = d[keep], a[keep], b[keep], h[keep]
    wide = np.linalg.norm(b - a, axis=1)
    across = (b - a) / wide[:, None]
    grow = np.clip((wide - 5.5) / 5, 0, 1)
    left = 0 * wide if name in ("C1", "T1") or not detail else 1.8 * grow
    right = 0 * wide if name == "T4" else (3.2 if name == "T1" else 2.8) * grow
    p, q = a + across * left[:, None], b - across * right[:, None]
    low, high, back = h.T
    low_n = high if left.max() == 0 else low
    row = lambda pts, z: [at(*c, zz) for c, zz in zip(pts, z)]
    A, P0, P1 = row(a, low_n), row(p, low_n), row(p, high)
    Q1, Q0, B = row(q, back), row(q, low), row(b, back if name == "T4" else low)
    thick = .55
    down = lambda r, t: [c - [0, t, 0] for c in r]
    side = way(across[len(across) // 2])
    strip(m, ROOF, P1, Q1, UP)
    if left.max() > 0:
        strip(m, ROOF, A, P0, UP)
    if right.max() > 0:
        strip(m, ROOF, Q0, B, UP)
    if not detail:
        strip(m, GLASS if name not in ("C1", "T1") else PALE, [c - max(.5, y - x) * UP for c, x, y in zip(P1, low, high)], P1, -side)
        strip(m, PALE, down(B, thick), B, side)
        if right.max() > 0:
            strip(m, GLASS, Q0, Q1, side)
        return
    # Below, pale panels, with a glass edge where the roof lifts off its strips.
    strip(m, PALE, down(P1, thick), down(Q1, thick), DOWN)
    strip(m, PALE, A, down(A, .4), -side)
    strip(m, PALE, B, down(B, .4), side)
    for has, outer, inner0, inner1, look in ((left.max() > 0, A, P0, P1, -side), (right.max() > 0, B, Q0, Q1, side)):
        if not has:
            continue
        strip(m, PALE, down(outer, .4), down(inner0, .4), DOWN)
        for k in range(len(outer) - 1):
            if max(inner1[k][1] - inner0[k][1], inner1[k + 1][1] - inner0[k + 1][1]) > .3:
                strip(m, GLASS, inner0[k:k + 2], inner1[k:k + 2], look)
                strip(m, GLASS, down(inner0[k:k + 2], .4), down(inner1[k:k + 2], thick), -look)
        # The dark gutter shows as a line along the roof.
        g = look / np.linalg.norm(look)
        strip(m, STEEL, [c + .02 * UP - .05 * g for c in inner0], [c + .02 * UP + .32 * g for c in inner0], UP)
    # The ends.
    for k, out in ((0, -1), (-1, 1)):
        look = way(square(a)[k][::-1] * [1, -1]) * out
        quad(m, PALE, down(P1, thick)[k], P1[k], Q1[k], down(Q1, thick)[k], look)
        if left.max() > 0:
            quad(m, PALE, down(A, .4)[k], A[k], P0[k], down(P0, .4)[k], look)
        if right.max() > 0:
            quad(m, PALE, down(B, .4)[k], B[k], Q0[k], down(Q0, .4)[k], look)


SPACING = 11


def under(name, step=SPACING):
    """Points along a canopy: the middle, the way across, the width, and the height of the underside there."""
    d, a, b, h = canopy_rows(name, step)
    wide = np.linalg.norm(b - a, axis=1)
    z = (h[:, 1] + h[:, 2]) / 2 - .55
    return d, (a + b) / 2, (b - a) / wide[:, None], wide, z


def ceiling_at(name, wide, h, d):
    """The height of the roof at d metres from the north edge of a canopy."""
    grow = float(np.clip((wide - 5.5) / 5, 0, 1))
    left = 0 if name in ("C1", "T1") else 1.8 * grow
    right = 0 if name == "T4" else (3.2 if name == "T1" else 2.8) * grow
    if d < left or d > wide - right:
        return h[0]
    return h[1] + (h[2] - h[1]) * (d - left) / (wide - right - left)


def columns(m):
    """Dark posts with two arms, in one row, or in two where the platform is broad. A beam joins their heads."""
    for name in CANOPIES:
        d, middle, across, wide, z = under(name)
        _, a, b, h = canopy_rows(name, SPACING)
        through = name[0] == "C"
        rows = [[], []]
        for k in range(len(d)):
            two = wide[k] > 11
            for hand in ((-1, 1) if two else (0,)):
                f = hand * wide[k] * .23
                p = middle[k] + across[k] * f
                top = ceiling_at(name, wide[k], h[k], wide[k] / 2 + f) - .75
                rows[0 if hand < 0 else 1].append((p, top, k))
                if hand == 0:
                    rows[0].append((p, top, k))
                foot = (rising(*p) if through else TERMINUS) + PLATFORM
                if k == 0 or k == len(d) - 1:
                    continue
                fork = foot + (top - foot) * .62
                x = way(across[k])
                y = np.cross(UP, x)
                base, head = at(*p, foot), at(*p, fork)
                m.hexa(STEEL, [base - .34 * x - .22 * y, base + .34 * x - .22 * y, base + .34 * x + .22 * y, base - .34 * x + .22 * y,
                               head - .24 * x - .18 * y, head + .24 * x - .18 * y, head + .24 * x + .18 * y, head - .24 * x + .18 * y], (0,))
                m.hexa(PALE, [base - .37 * x - .25 * y, base + .37 * x - .25 * y, base + .37 * x + .25 * y, base - .37 * x + .25 * y,
                              base - .36 * x - .24 * y + .7 * UP, base + .36 * x - .24 * y + .7 * UP, base + .36 * x + .24 * y + .7 * UP,
                              base - .36 * x + .24 * y + .7 * UP], (0, 1))
                reach = min(wide[k] * (.23 if two else .36), 2.7)
                for t in (-1, 1):
                    # The outer arms stop at the window under the edge of the roof.
                    if (name, t) in (("C1", -1), ("T4", 1)):
                        reach = min(reach, max(.8, wide[k] * (.27 if two else .5) - 4.2))
                    bar(m, STEEL, head - .1 * UP, at(*(p + across[k] * t * reach), ceiling_at(name, wide[k], h[k], wide[k] / 2 + f + t * reach) - .75), .3, .34)
        for row in rows:
            for (p, zp, i), (q, zq, j) in zip(row, row[1:]):
                if j == i + 1 and not (row is rows[1] and wide[i] <= 11 and wide[j] <= 11):
                    bar(m, STEEL, at(*p, zp - .1), at(*q, zq - .1), .3, .4, (0, 1, 4))


def cross_beams(m):
    """Dark beams from canopy to canopy above the tracks."""
    names = list(CANOPIES)
    for a, b in zip(names, names[1:]):
        if a == "C5":
            continue
        d, _, south, h = canopy_rows(a, SPACING)
        _, north, _, k = canopy_rows(b, 4.3)
        for i in range(1, len(d) - 5):
            j = int(np.argmin(np.linalg.norm(north - south[i], axis=1)))
            if 0 < j < len(north) - 1:
                bar(m, STEEL, at(*south[i], h[i, 0] - .2), at(*north[j], k[j, 0] - .2), .24, .32)


def roof_ten(m, detail):
    """The dark glass roof between platform 10 and the through platforms, and the flat roof at the head of the terminus."""
    n = 45 if detail else 12
    d, a, b, h = canopy_rows("T1", 264 / n)
    left = square(b)
    t = np.linspace(13.1, 118, 14 if detail else 6)
    near, far_, z0, z1 = (np.interp(t, TEN[:, 0], TEN[:, k]) for k in range(1, 5))
    foot = np.stack([np.interp(t, d, b[:, k]) for k in (0, 1)], 1)
    side = np.stack([np.interp(t, d, left[:, k]) for k in (0, 1)], 1)
    p, q = foot + side * near[:, None], foot + side * far_[:, None]
    P, Q = [at(*c, z) for c, z in zip(p, z0)], [at(*c, z) for c, z in zip(q, z1)]
    strip(m, GLASS, P, Q, UP)
    if detail:
        strip(m, GLASS, [c - .3 * UP for c in P], [c - .3 * UP for c in Q], DOWN)
    look = way(side[3])
    strip(m, PALE, [c - .5 * UP for c in Q], Q, look)
    # The glass between the high edge of the roof of platform 10 and this one.
    high = np.interp(t, d, h[:, 1])
    strip(m, GLASS, P, [at(*c, z) for c, z in zip(p, high)], look, detail)
    strip(m, PALE, [at(*c, z) + .01 * look for c, z in zip(p, high - .55)], [at(*c, z) + .01 * look for c, z in zip(p, high)], look)
    cut = s.Polygon([foot[0], q[0] + side[0] * 12, (-60, 130), (-160, 80), (-160, -60), (-110, -30)])
    flat = s.Polygon([(-122.45, 14.98), (-113.14, 7.2), (-120, -8.14), (-114.51, -13.43), (-101.64, -10.82), (-97.46, -.9), (-93.41, 16.11), (-90.04, 21.06),
                      (-85.85, 27.22), (-41.91, -4.05), (-16.89, -9.95), (-69.1, 43.64), (-85.08, 60.76), (-87.43, 57.87)]).buffer(0).intersection(cut)
    slab(m, ROOF, flat, level(17.3))
    slab(m, PALE, flat, level(16.7), DOWN)
    sides(m, PALE, flat, level(16.7), level(17.3))
    if not detail:
        return
    for k in range(len(P) - 1):
        for f in (0, .5):
            x, y = (P[k] + (P[k + 1] - P[k]) * f, Q[k] + (Q[k + 1] - Q[k]) * f)
            bar(m, STEEL, x + .05 * UP, y + .05 * UP, .3, .24, (0, 1, 4))
    for f in (.25, .5, .75):
        rows = [x + (y - x) * f + .08 * UP for x, y in zip(P, Q)]
        for x, y in zip(rows, rows[1:]):
            bar(m, STEEL, x, y, .3, .2, (0, 1, 4))
    for x, y in ((-105, 12), (-98, 22), (-91, 33), (-84, 44), (-108, 2)):
        bar(m, STEEL, at(x, y, FLOOR), at(x, y, 16.7), .5, .5, (0, 1))
    for k in range(1, len(q) - 1, 2):
        c = q[k] - side[k] * .8
        bar(m, STEEL, at(*c, FLOOR), at(*c, z1[k] - .3), .4, .4)


def deck(m, detail):
    """The bed of the tracks, the platforms and the floor of the terminus."""
    holes = s.unary_union([hole for hole, *_ in STAIRS])
    thin = (lambda p: p) if detail else (lambda p: p.simplify(.8))
    through = [thin(p).difference(holes) for p in THROUGH_PLATFORMS]
    lower = thin(LOWER_FLOOR.simplify(.1)).difference(holes)
    bed = THROUGH.difference(s.unary_union(through)).difference(holes)
    slab(m, BALLAST, thin(bed) if detail else bed.simplify(.3), rising)
    slab(m, BALLAST, LOWER.difference(lower).difference(holes), level(TERMINUS))
    top = raised(rising, PLATFORM)
    edge = STATION.exterior.buffer(.3)
    for p in through:
        slab(m, PAVING, p, top)
        sides(m, PALE, p, rising, top, but=edge.union(holes.buffer(.1)))
    slab(m, PAVING, lower, level(FLOOR))
    sides(m, PALE, lower, level(TERMINUS), level(FLOOR), but=edge.union(holes.buffer(.1)).union(s.LineString(STEP).buffer(.3)))
    # The wall where the through tracks lie higher.
    c = np.array(STEP[1:] if detail else s.LineString(STEP[1:]).simplify(.5).coords)
    foot = [at(*p, TERMINUS) for p in c]
    head = [at(*p, max(rising(*p) + .02, TERMINUS)) for p in c]
    strip(m, PALE, foot, head, way((-1, -1)))
    strip(m, PALE, [p + .01 * UP for p in head], [p + 1.05 * UP for p in head], way((-1, -1)), detail)
    if not detail:
        return
    bed_at = lambda p, end: TERMINUS if end else rising(*p)
    for (line, half, end), track in zip(GAPS, TRACKS):
        left = square(line)
        n = len(line)
        # The two tracks of a pair of the terminus become one before the end of the deck.
        apart = np.full(n, 1.72 if half == PAIR else 0.)
        if end:
            apart[-9:] = np.linspace(1.72, 0, 9)
        z = np.array([bed_at(p, end) for p in line]) + .16
        for hand in ((-1, 1) if half == PAIR else (0,)):
            for rail in (-.75, .75):
                c = line + left * (apart * hand + rail)[:, None]
                w = left * .07
                strip(m, ROOF, [at(*p, q) for p, q in zip(c - w, z)], [at(*p, q) for p, q in zip(c + w, z)], UP)
            if end:
                c, d = line[0] + left[0] * 1.72 * hand, line[1] - line[0]
                d /= np.linalg.norm(d)
                bar(m, STEEL, at(*(c + d * .6 - left[0] * 1.2), TERMINUS + .85), at(*(c + d * .6 + left[0] * 1.2), TERMINUS + .85), .5, .5, ())
        # A pale edge along the platforms.
        for hand in (-1, 1):
            c0, c1 = line + left * (half + .02) * hand, line + left * (half + .5) * hand
            for k in range(n - 1):
                mid = s.Point((c0[k] + c0[k + 1] + c1[k] + c1[k + 1]) / 4)
                floor_, name = (LOWER_FLOOR, 0) if end else (s.unary_union(THROUGH_PLATFORMS), 1)
                if all(floor_.buffer(.1).contains(s.Point(q)) for q in (c1[k], c1[k + 1], mid)):
                    zs = [bed_at(line[j], end) + PLATFORM + .025 for j in (k, k + 1)]
                    quad(m, PALE, at(*c0[k], zs[0]), at(*c0[k + 1], zs[1]), at(*c1[k + 1], zs[1]), at(*c1[k], zs[0]), UP)


def stairs():
    """The openings in the platforms above the concourse, each with a pair of escalators. Where they lie is a guess."""
    result = []
    for name in CANOPIES:
        d, middle, across, wide, _ = under(name, 3)
        u = (middle - MIDDLE) @ U
        through = name[0] == "C"
        long = 19 if through else 14
        shift = {"C1": .6, "T4": .8}.get(name, 0)
        k = int(np.argmin(abs(u - (-14 if through else -8))))
        p = middle[k] + across[k] * shift
        n = square(middle)[k]
        t = np.array([n[1], -n[0]])
        half = 2.3
        a, b = p - t * long / 2, p + t * long / 2
        top = (rising(*b) if through else TERMINUS) + PLATFORM
        result.append((s.Polygon([a - n * half, b - n * half, b + n * half, a + n * half]), a, b, n, half, top, through))
    return result


STAIRS = stairs()


def escalators(m, detail):
    for hole, a, b, n, half, top, through in STAIRS:
        up = way(n)
        z0 = floor(*a) + .02
        sides(m, PALE, hole, (raised(rising, PLATFORM - .8) if through else level(FLOOR - .8)),
              raised(rising, PLATFORM) if through else level(FLOOR), True)
        inner = half - .25
        for w0, w1, name in ((-inner, -.5, STEEL), (-.5, .5, PALE), (.5, inner, STEEL)) if detail else ((-inner, inner, STEEL),):
            quad(m, name, at(*(a + n * w0), z0), at(*(a + n * w1), z0), at(*(b + n * w1), top), at(*(b + n * w0), top), UP)
        for hand in (-1, 1):
            p, q = at(*(a + n * hand * inner), z0), at(*(b + n * hand * inner), top)
            for look in (up, -up):
                if not detail and look is up:
                    continue
                quad(m, PALE, p - .7 * UP, q - .7 * UP, q + .95 * UP, p + .95 * UP, look)
            if not detail:
                continue
            # The glass round the opening.
            p, q = (at(*(c + n * hand * half), (rising(*c) if through else TERMINUS) + PLATFORM) for c in (a, b))
            strip(m, GLASS, [p, q], [p + 1.1 * UP, q + 1.1 * UP], up, True)
        if not detail:
            continue
        quad(m, PALE, at(*(a - n * inner), z0 - .7), at(*(a + n * inner), z0 - .7), at(*(b + n * inner), top - .7), at(*(b - n * inner), top - .7), DOWN)
        p, q = (at(*(a + n * hand * half), (rising(*a) if through else TERMINUS) + PLATFORM) for hand in (-1, 1))
        strip(m, GLASS, [p, q], [p + 1.1 * UP, q + 1.1 * UP], way(a - b), True)


# The concourse and the ways below the tracks.
def concourse(m, detail):
    """One floor below all the tracks. Timber hangs under the tracks, on concrete piers, with pale ceilings between."""
    holes = s.unary_union([hole for hole, *_ in STAIRS])
    hall = HALL if detail else HALL.buffer(-.2).simplify(1)
    slab(m, PAVING, hall, floor)
    slab(m, PAVING, ARCADE.buffer(.05), floor)
    sides(m, STEEL, hall, level(DEEP), floor, but=None)
    ceiling = raised(rising, PLATFORM - .8)
    parts = hall.difference(holes)
    broad = s.unary_union([s.LineString(line).buffer(half + 1.2, cap_style="flat", join_style="mitre") for line, half, _ in GAPS]) if detail else s.Polygon()
    slab(m, PALE, parts.intersection(THROUGH).difference(broad), ceiling, DOWN)
    slab(m, PALE, parts.intersection(LOWER).difference(broad), level(FLOOR - .8), DOWN)
    wall = lambda x, y: rising(x, y) + .3 if THROUGH.contains(s.Point(x, y)) else FLOOR - .8
    front = STATION.exterior.buffer(2.5)
    sides(m, PALE, hall, floor, wall, True, front.union(ARCADE.buffer(.02)))
    # The arcade to the glass hall and Joiner Street.
    sides(m, BRICK, ARCADE, level(DEEP), level(8.9), True, HALL.buffer(.1).union(STATION.exterior.buffer(.1)))
    slab(m, PALE, ARCADE, level(8.9), DOWN)
    p = np.array([q for q in HALL.exterior.intersection(ARCADE.buffer(.2)).coords])
    quad(m, PALE, at(*p[0], 8.9), at(*p[-1], 8.9), at(*p[-1], wall(*p[-1])), at(*p[0], wall(*p[0])), way(U))
    if not detail:
        return
    for line, half, end in GAPS:
        inside = s.LineString(line).intersection(HALL)
        c = along(max(s.get_parts(inside), key=lambda q: q.length).coords, 6)
        left = square(c)
        bed = [TERMINUS if end else rising(*p) for p in c]
        drop = 1.75 if end else 2.3
        for hand in (-1, 1):
            strip(m, TIMBER, [at(*p, z - drop) for p, z in zip(c + left * hand * (half - .4), bed)],
                  [at(*p, z + PLATFORM - .8) for p, z in zip(c + left * hand * (half + 1.2), bed)], way(left[2] * hand, -.5))
        for f0, f1, name in ((-1, -.34, TIMBER), (-.34, -.24, STEEL), (-.24, .24, TIMBER), (.24, .34, STEEL), (.34, 1, TIMBER)):
            strip(m, name, [at(*p, z - drop) for p, z in zip(c + left * f0 * (half - .4), bed)], [at(*p, z - drop) for p, z in zip(c + left * f1 * (half - .4), bed)], DOWN)
        n = len(c)
        for k in (1, 4) if half == SINGLE else (1, 2, 4):
            f = {1: .6, 2: 2.5, 4: 4.4}[k]
            i = int(f)
            p = c[i] + (c[i + 1] - c[i]) * (f - i)
            z0, z1 = floor(*p) - .1, (bed[i] - drop)
            if hole_near(p):
                continue
            t = np.arange(9) * np.pi / 4 + np.pi / 8
            grow = [(1.15, z0), (.95, z0 + 2.3), (1.3, z1 - .8)]
            rings = [[at(p[0] + r * np.cos(x), p[1] + r * np.sin(x), z) for x in t] for r, z in grow]
            for lo, hi in zip(rings, rings[1:]):
                for j in range(8):
                    quad(m, PALE, lo[j], lo[j + 1], hi[j + 1], hi[j], way((np.cos(t[j] + .39), np.sin(t[j] + .39))))
            x = left[i] * (2.6 if half == PAIR else 1.4)
            y = np.array([left[i][1], -left[i][0]]) * 1.3
            m.hexa(PALE, [at(*(p + a * x * .55 + b * y), z1 - .85) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                   + [at(*(p + a * x + b * y), z1 + .02) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (1,))
    # Dark shop windows along both long walls.
    for u, look in ((HALL_WEST, U), (HALL_EAST, -U)):
        ends = s.LineString([uv(u, -200), uv(u, 200)]).intersection(HALL.buffer(.05))
        if ends.is_empty:
            continue
        a, b = np.array(max(s.get_parts(ends), key=lambda q: q.length).coords)
        long = np.linalg.norm(b - a)
        n = round(long / 8)
        for k in range(n):
            p, q = a + (b - a) * (k + .12) / n + look * .12, a + (b - a) * (k + .88) / n + look * .12
            if s.LineString([p, q]).distance(ARCADE) < 1:
                continue
            quad(m, GLASS, at(*p, 4.9), at(*q, 4.9), at(*q, 8.2), at(*p, 8.2), way(look))
            quad(m, STEEL, at(*p, 8.2), at(*q, 8.2), at(*q, 9), at(*p, 9), way(look))


def hole_near(p):
    return any(hole.buffer(1.6).contains(s.Point(p)) for hole, *_ in STAIRS)


def below(m, detail):
    """The road, the passage and the yard under the deck. Their floor is the ground of the map."""
    mouths = STATION.exterior.buffer(.15)
    for room, z in ((ROAD, 10.3), (JOINER, 10.2), (YARD, 9.2), (STUB, 8.4)):
        sides(m, BRICK, room, level(DEEP), level(z), True, mouths)
        slab(m, STEEL, room, level(z), DOWN)


# The walls towards the streets.
MEASURE = lambda p: RING.project(s.Point(p))


def part(a, b):
    """A piece of the outline from a to b, the way round that the outline goes."""
    x, y = MEASURE(a), MEASURE(b)
    line = substring(RING, x, y) if y > x else s.LineString([*substring(RING, x, RING.length).coords, *substring(RING, 0, y).coords[1:]])
    return np.array([p for i, p in enumerate(line.coords) if i == 0 or np.linalg.norm(np.subtract(p, line.coords[i - 1])) > .05])


TOLERANCE = 0                               # how far the walls of the far file may leave the outline


class Face:
    """A wall along a piece of the outline: t runs along it, d out of it."""

    def __init__(self, a, b, off=0.):
        self.line = np.asarray(s.LineString(part(a, b)).simplify(TOLERANCE).coords)
        self.mark = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.line, axis=0), axis=1))]
        self.long, self.off = self.mark[-1], off

    def point(self, t, d=0.):
        k = int(np.clip(np.searchsorted(self.mark, t, "right") - 1, 0, len(self.line) - 2))
        a, b = self.line[k], self.line[k + 1]
        w = (b - a) / np.linalg.norm(b - a)
        return a + w * (t - self.mark[k]) + np.array([w[1], -w[0]]) * (d + self.off)

    def out(self, t):
        k = int(np.clip(np.searchsorted(self.mark, t, "right") - 1, 0, len(self.line) - 2))
        w = (self.line[k + 1] - self.line[k]) / np.linalg.norm(self.line[k + 1] - self.line[k])
        return way((w[1], -w[0]))

    def stops(self, t0, t1):
        return [t0, *[q for q in self.mark if t0 + .05 < q < t1 - .05], t1]

    def where(self, p):
        return float(s.LineString(self.line).project(s.Point(p)))

    def band(self, m, name, t0, t1, z0, z1, d=0., lean=0., back=False):
        """A face from t0 to t1. Heights are numbers or functions of the place. It moves out by lean on its way up."""
        for a, b in zip(self.stops(t0, t1), self.stops(t0, t1)[1:]):
            e = 1e-3
            p, q = self.point(a + e, d), self.point(b - e, d)
            r, u = self.point(a + e, d + lean), self.point(b - e, d + lean)
            f = lambda z, c: z(*c) if callable(z) else z
            look = self.out((a + b) / 2) - lean * UP * .5
            quad(m, name, at(*p, f(z0, p)), at(*q, f(z0, q)), at(*u, f(z1, q)), at(*r, f(z1, p)), -look if back else look)

    def shelf(self, m, name, t0, t1, z, d0, d1, look=UP):
        for a, b in zip(self.stops(t0, t1), self.stops(t0, t1)[1:]):
            f = lambda c: z(*c) if callable(z) else z
            p = [self.point(a + 1e-3, d0), self.point(b - 1e-3, d0), self.point(b - 1e-3, d1), self.point(a + 1e-3, d1)]
            quad(m, name, *[at(*c, f(c)) for c in p], look)

    def box(self, m, name, t0, t1, z0, z1, d0, d1, skip=()):
        a, b, c, e = self.point(t0, d1), self.point(t1, d1), self.point(t1, d0), self.point(t0, d0)
        f = lambda z, q: z(*q) if callable(z) else z
        m.hexa(name, [at(*q, f(z0, q)) for q in (a, b, c, e)] + [at(*q, f(z1, q)) for q in (a, b, c, e)], skip)

    def fan(self, m, name, points, d):
        """A flat shape on the wall, from its middle at the foot. points are pairs of t and z."""
        k = self.point(np.mean([p[0] for p in points]), d)
        look = self.out(np.mean([p[0] for p in points]))
        first = at(*k, min(p[1] for p in points))
        c = [at(*self.point(t, d), z) for t, z in points]
        for a, b in zip(c, c[1:]):
            f = np.array([first, a, b])
            area = np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look)
            if abs(area) > 1e-4:
                m.add(name, f if area > 0 else f[::-1])


def arch(t, half, z0, z1, n=8):
    """Points of a round-headed opening, from one foot to the other."""
    x = np.linspace(np.pi, 0, n + 1)
    return [(t - half, z0), *[(t + half * np.cos(a), z1 - half + half * np.sin(a)) for a in x], (t + half, z0)]


def brick(m, a, b, top, detail, mouths=(), cap=True, blind=9., name=BRICK):
    """A brick wall with a band, a parapet and closed arches. mouths are pairs of ends and the height of an opening."""
    w = Face(a, b)
    edges = [0]
    for t0, t1, z in sorted(mouths):
        edges += [t0, t1]
        w.band(m, name, t0, t1, z, top)
    edges.append(w.long)
    for t0, t1 in zip(edges[::2], edges[1::2]):
        if t1 - t0 < .1:
            continue
        w.band(m, name, t0, t1, DEEP, top)
        if not detail or not blind:
            continue
        n = max(1, round((t1 - t0) / blind))
        for k in range(n):
            t = t0 + (t1 - t0) * (k + .5) / n
            half = min((t1 - t0) / n * .33, 3)
            if half < 1.2:
                continue
            g = 4.2
            w.fan(m, PALE, arch(t, half + .3, g - .8, 10.0), .04)
            w.fan(m, STEEL, arch(t, half, g - .8, 9.7), .08)
            w.fan(m, GLASS, arch(t, half * .86, g + 2.4, 9.4), .12)
            w.box(m, STEEL, t - .1, t + .1, g, 9.3, .08, .2, (0, 1, 4))
            w.box(m, name, t0 + (t1 - t0) * k / n - .4, t0 + (t1 - t0) * k / n + .4, DEEP, 11, 0, .25, (0, 4))
    if cap:
        w.shelf(m, PALE, 0, w.long, top, -.5, .12)
        w.band(m, name, 0, w.long, lambda x, y: top(x, y) - 1.35, top, -.5, back=True)
        if detail:
            for t0, t1 in zip(edges[::2], edges[1::2]):
                w.band(m, PALE, t0, t1, raised(top, -1.7), raised(top, -1.4), .16)
                w.shelf(m, PALE, t0, t1, raised(top, -1.4), 0, .16)
    return w


PARAPET = raised(rising, 1.35)
SOUTH_TOP = level(FLOOR + .9)
NORTH_TOP = raised(rising, PLATFORM + .9)
cut = lambda u, v0, v1: np.asarray(s.LineString([uv(u, v0), uv(u, v1)]).intersection(RING).representative_point().coords[0])
FRONT_EAST, FRONT_WEST = cut(HALL_EAST, -200, 0), cut(HALL_WEST, -200, 0)
SOUTH_WEST, SOUTH_EAST = np.array((-114.51, -13.43)), cut(HALL_EAST, 0, 200)


def soffit(name):
    """The underside of the outer edge of a canopy, as a function of the place."""
    d, a, b, h = canopy_rows(name, 4)
    line, z = (a, h[:, 1]) if name == "C1" else (b, h[:, 2])
    path = s.LineString(line)
    reach = np.array([path.project(s.Point(p)) for p in line])
    return lambda x, y: float(np.interp(path.project(s.Point(x, y)), reach, z)) - .5


def tooley_street(m, detail):
    """The curved front: dark fins and glass, a metal band, a long wall of brick, and a leaning window under the canopy."""
    w = Face(FRONT_EAST, FRONT_WEST, -.3)
    top = soffit("C1")
    band0, band1 = 10.9, 11.4
    doors = [(k, 5.6) for k in (12, 47, w.long - 8)]
    # The glass stands back behind the fins, with open doors.
    edges = [0, *[q for t, wide in doors for q in (t - wide / 2, t + wide / 2)], w.long]
    for t0, t1 in zip(edges[::2], edges[1::2]):
        w.band(m, GLASS, t0, t1, DEEP, band0, -.6)
    for t, wide in doors:
        w.band(m, GLASS, t - wide / 2, t + wide / 2, 7.7, band0, -.6)
    w.shelf(m, STEEL, 0, w.long, band0, -1.4, 0, DOWN)
    w.band(m, PALE, 0, w.long, band0, band1, .06)
    w.band(m, BRICK, 0, w.long, band1, NORTH_TOP)
    clerestory(m, w, 0, w.long, NORTH_TOP, top, detail, True)
    if not detail:
        for t in np.linspace(0, w.long, 5):
            w.box(m, PALE, min(t, w.long - .6), min(t, w.long - .6) + .6, DEEP, band0, -.9, 0, (0, 1))
        return
    n = round(w.long / 8.2)
    for k in range(n + 1):
        t = np.clip(w.long * k / n, .45, w.long - .45)
        if all(abs(t - d) > wide / 2 for d, wide in doors):
            w.box(m, PALE, t - .4, t + .4, DEEP, band0, -.9, .05, (0, 1, 4))
    fins = round(w.long / 1.64)
    for k in range(fins):
        t = w.long * (k + .5) / fins
        low = 7.7 if any(abs(t - d) < wide / 2 for d, wide in doors) else DEEP
        w.box(m, STEEL, t - .07, t + .07, low, band0, -.6, -.25, (0, 1, 4))
    for t, wide in doors:
        # A glass canopy on steel arms.
        w.shelf(m, GLASS, t - 5, t + 5, 7.75, 0, 2.2)
        w.shelf(m, GLASS, t - 5, t + 5, 7.7, 0, 2.2, DOWN)
        for q in np.linspace(t - 4.8, t + 4.8, 7):
            bar(m, STEEL, at(*w.point(q, -.2), 7.55), at(*w.point(q, 2.2), 7.65), .12, .22, (0, 1))
        for q in (t - wide / 2, t + wide / 2, t):
            w.box(m, PALE, q - .1, q + .1, DEEP, 7.7, -1, -.75, (0, 1))


def clerestory(m, w, t0, t1, low, top, detail, fine):
    """The window between the wall and the canopy. Its upper half leans in."""
    bend_ = lambda x, y: low(x, y) + (top(x, y) - low(x, y)) * .42
    w.shelf(m, PALE, t0, t1, low, -.6, .08)
    w.band(m, GLASS, t0, t1, low, bend_, -.3)
    w.band(m, GLASS, t0, t1, bend_, top, -.3, -1.9)
    # The same glass from the platform.
    if not detail:
        return
    w.band(m, GLASS, t0, t1, low, bend_, -.36, 0, True)
    w.band(m, GLASS, t0, t1, bend_, top, -.36, -1.9, True)
    pitch = 1.64 if fine else 3.3
    n = max(1, round((t1 - t0) / pitch))
    for k in range(n + 1):
        t = np.clip(t0 + (t1 - t0) * k / n, t0 + .1, t1 - .1)
        p, q, r = w.point(t, -.25), w.point(t, -.25), w.point(t, -2.15)
        a, b, c = at(*p, low(*p)), at(*q, bend_(*q)), at(*r, top(*p))
        side = np.cross(UP, w.out(t)) * .07
        o = w.out(t) * .16
        for x, y in ((a, b), (b, c)):
            quad(m, STEEL, x - side + o, x + side + o, y + side + o, y - side + o, w.out(t))
            for hand in (-1, 1):
                quad(m, STEEL, x + side * hand, x + side * hand + o, y + side * hand + o, y + side * hand, side * hand)


def st_thomas_street(m, detail):
    """The south front of the concourse. No photo shows it, so it is a plain version of the other front."""
    w = Face(SOUTH_WEST, SOUTH_EAST)
    band0, band1 = 8.9, 9.4
    doors = [(w.long * .3, 6), (w.long * .72, 6)]
    edges = [0, *[q for t, wide in doors for q in (t - wide / 2, t + wide / 2)], w.long]
    for t0, t1 in zip(edges[::2], edges[1::2]):
        w.band(m, GLASS, t0, t1, DEEP, band0, -.7)
    for t, wide in doors:
        w.band(m, GLASS, t - wide / 2, t + wide / 2, 7.9, band0, -.7)
    w.shelf(m, STEEL, 0, w.long, band0, -1.7, 0, DOWN)
    w.band(m, PALE, 0, w.long, band0, band1, .06)
    w.band(m, BRICK, 0, w.long, band1, SOUTH_TOP)
    n = round(w.long / (8 if detail else 32))
    for k in range(n + 1):
        t = np.clip(w.long * k / n, .6, w.long - .6)
        if all(abs(t - d) > wide / 2 + .3 for d, wide in doors):
            w.box(m, BRICK, t - .6, t + .6, DEEP, band0, -.7, .05, (0, 1, 4))
    if detail:
        fins = round(w.long / 1.9)
        for k in range(fins):
            t = w.long * (k + .5) / fins
            low = 7.9 if any(abs(t - d) < wide / 2 for d, wide in doors) else DEEP
            w.box(m, STEEL, t - .09, t + .09, low, band0, -.7, -.2, (0, 1, 4))
        for t, wide in doors:
            w.shelf(m, GLASS, t - 5, t + 5, 7.95, 0, 1.8)
            w.shelf(m, GLASS, t - 5, t + 5, 7.9, 0, 1.8, DOWN)
            for q in np.linspace(t - 4.8, t + 4.8, 6):
                bar(m, STEEL, at(*w.point(q, -.2), 7.75), at(*w.point(q, 1.8), 7.85), .12, .22, (0, 1))
    clerestory(m, w, 0, w.long, SOUTH_TOP, soffit("T4"), detail, False)


def joiner_street(m, w, t0, t1):
    """The old entrance under the tracks: a grey ribbed screen, a pale board and a lattice girder between the brick piers."""
    top = lambda x, y: PARAPET(x, y) + .15
    foot = lambda x, y: 13.9
    w.band(m, STEEL, t0 - .6, t1 + .6, foot, top, .3)
    w.shelf(m, STEEL, t0 - .6, t1 + .6, top, 0, .3)
    w.shelf(m, STEEL, t0 - .6, t1 + .6, foot, 0, .3, DOWN)
    n = round((t1 - t0) / .6)
    for k in range(n):
        t = t0 + (t1 - t0) * (k + .5) / n
        w.box(m, STEEL, t - .13, t + .13, foot, top, .3, .38, (0, 1, 4))
    # The board and the lattice stand further back, below the tracks.
    w.box(m, PALE, t0, t1, 11.2, 12.6, -3.3, -3)
    w.box(m, STEEL, t0, t1, 10.9, 11.2, -3.4, -2.9)
    for z in (8.9, 10.1):
        w.box(m, STEEL, t0, t1, z, z + .2, -5.2, -4.9)
    n = 13
    for k in range(n):
        a, b = t0 + (t1 - t0) * k / n, t0 + (t1 - t0) * (k + 1) / n
        c = (a + b) / 2
        for p, q in (((a, 9), (c, 10.2)), ((c, 10.2), (b, 9))):
            bar(m, STEEL, at(*w.point(p[0], -5), p[1]), at(*w.point(q[0], -5), q[1]), .2, .2, (0, 1))
    # The sides of the recess above the passage, and the girders of the bridge.
    for t, hand in ((t0, 1), (t1, -1)):
        p, q = w.point(t, 0), w.point(t, -5.4)
        quad(m, BRICK, at(*p, 9.9), at(*q, 9.9), at(*q, 14), at(*p, 14), way(w.point(t + hand, 0) - p))
    for q in np.linspace(t0 + .8, t1 - .8, 9):
        w.box(m, STEEL, q - .15, q + .15, 13.4, 14, -5.3, 0, (1, 3, 5))
    # Stone pillars along the passage.
    for t, hand in ((t0, 1), (t1, -1)):
        for d in np.arange(-7, -34, -4.6):
            p = w.point(t, 0) + AXIS * -d
            q = w.point(t + hand * .5, 0) + AXIS * -d
            for z0, z1, r in ((DEEP, 8.3, .75), (8.3, 8.8, 1)):
                x, y = way((q - p) * 1.0) * (1.1 if r < 1 else 1.5), way(AXIS) * r
                c = at(*p, 0)
                m.hexa(PALE, [c + [0, z0, 0] - y, c + [0, z0, 0] + y, c + [0, z0, 0] + y + x, c + [0, z0, 0] - y + x,
                              c + [0, z1, 0] - y, c + [0, z1, 0] + y, c + [0, z1, 0] + y + x, c + [0, z1, 0] - y + x], (0,))


AXIS = np.array([-32, -75]) / np.hypot(32, 75)


def walls(m, detail):
    # The open ends of the viaduct.
    Face((-210.41, 202.44), (-200.67, 168.94)).band(m, BRICK, 0, 34.8, DEEP, rising)
    e = Face((180.55, -169.17), (210.79, -119.31))
    e.band(m, BRICK, 0, e.long, DEEP, TERMINUS)
    # The south side of the old viaduct. The raised bus station hides its lower half.
    w = Face((-200.67, 168.94), (-125.8, 115.35))
    hits = sorted(w.where(p) for p in np.asarray(JOINER.exterior.intersection(s.LineString(w.line).buffer(.05)).convex_hull.exterior.coords))
    brick(m, (-200.67, 168.94), (-125.8, 115.35), PARAPET, detail, [(hits[0], hits[-1], 10.2)], blind=0)
    # Beside the Shard.
    for a, b, top in (((-125.8, 115.35), (-118.95, 88.66), 21.6), ((-135.2, 68.56), (-124.08, 16.34), 22.9), ((-124.08, 16.34), (-114.51, -13.43), 17.3)):
        w = Face(a, b)
        w.band(m, PALE, 0, w.long, DEEP, top)
    w = Face(SOUTH_EAST, (119.31, -159.55))
    end = w.where((111.41, -154.69))
    spots = [(w.where((-23.9, -84.9)), 3.3, 8.3), (w.where((-8.3, -93.2)), 3.3, 8.3), (w.where((84.5, -141)), 3.4, 8.2)]
    brick(m, SOUTH_EAST, (119.31, -159.55), SOUTH_TOP, detail, [(t - h, t + h, z) for t, h, z in spots], False)
    clerestory(m, w, 0, end, SOUTH_TOP, soffit("T4"), detail, False)
    # The road goes through here.
    w = Face((119.31, -159.55), (145.79, -171.19))
    x0, x1 = w.where((122.28, -160.26)), w.where((133.91, -165.09))
    brick(m, (119.31, -159.55), (145.79, -171.19), level(12.1), detail, [(x0, x1, 10.3)], False)
    brick(m, (146.17, -170.18), (180.55, -169.17), level(12.1), detail, (), False)
    if detail:
        w.box(m, STEEL, x0 - .3, x1 + .3, 10, 11.4, 0, .15)
    # The north side, from the east.
    brick(m, (210.79, -119.31), (107.78, -39.09), raised(rising, 1.35), detail)
    w = Face((107.78, -39.09), (81.27, -10.67))
    y0, y1 = w.where((100.49, -31.65)), w.long
    brick(m, (107.78, -39.09), (81.27, -10.67), NORTH_TOP, detail, [(y0, y1, 10.3)], False)
    if detail:
        w.box(m, STEEL, y0 - .3, y1, 10, 11.6, 0, .15)
        w.band(m, PALE, y0, y1, 11.6, 11.9, .15)
    clerestory(m, w, w.where((103.5, -34.9)), w.long, NORTH_TOP, soffit("C1"), detail, False)
    w = brick(m, (81.27, -10.67), FRONT_EAST, NORTH_TOP, detail, (), False)
    clerestory(m, w, 0, w.long, NORTH_TOP, soffit("C1"), detail, False)
    w = brick(m, FRONT_WEST, (-84.88, 164.19), NORTH_TOP, detail, (), False)
    clerestory(m, w, 0, w.long, NORTH_TOP, soffit("C1"), detail, False)
    w = Face((-84.88, 164.19), (-210.41, 202.44))
    t0, t1 = w.where((-150, 188)), w.where((-167.5, 193.1))
    brick(m, (-84.88, 164.19), (-210.41, 202.44), PARAPET, detail, [(t0, t1, 14 if detail else 10.2)])
    if detail:
        joiner_street(m, w, t0, t1)
        w.shelf(m, STEEL, t0, t1, 14, -5.4, 0, DOWN)
        w.band(m, STEEL, t0, t1, 10.2, 14, -5.3)


def glass_hall(m, detail):
    """The hall beside the Shard. Rows of glass and pale sheets make its roof, and glass canopies hang above the square."""
    ring = [(-118.95, 88.66), (-129.21, 77.31), (-134.06, 71.77), (-135.2, 68.56), (-118.52, 54.5), (-121.18, 47.7), (-120.78, 40.93), (-111.02, 33.92),
            (-124.08, 16.34), (-122.45, 14.98), (-87.43, 57.87), (-115.23, 92.77)]
    side = [(-132.43, 107.05), (-118.95, 88.66), (-115.23, 92.77), (-87.43, 57.87), (-85.08, 60.76), (-102.5, 83.36), (-113.82, 99.5), (-125.8, 115.35)]
    top, low = 22.7, 21.9
    hall, office = s.Polygon(ring), s.Polygon(side)
    slab(m, ROOF, hall, level(top))
    slab(m, PALE, hall, level(low), DOWN)
    slab(m, ROOF, office, level(21.6))
    slab(m, PALE, office, level(17), DOWN)
    # Towards the lower roof of the terminus, and towards the tracks.
    a, b = (-122.45, 14.98), (-85.08, 60.76)
    look = way((1, -.8))
    quad(m, GLASS, at(*a, 16.7), at(*b, 16.7), at(*b, top), at(*a, top), look)
    quad(m, GLASS, at(*a, 16.7), at(*b, 16.7), at(*b, top), at(*a, top), -look)
    back = [(-85.08, 60.76), (-102.5, 83.36), (-113.82, 99.5), (-125.8, 115.35)]
    strip(m, PALE, [at(*p, FLOOR) for p in back], [at(*p, 21.6) for p in back], way((1, .8)))
    strip(m, PALE, [at(*p, FLOOR) - way((.02, .02)) for p in back], [at(*p, 17) - way((.02, .02)) for p in back], way((-1, -.8)))
    strip(m, PALE, [at(*p, 21.6) for p in ((-118.95, 88.66), (-115.23, 92.77), (-87.43, 57.87))],
          [at(*p, top) for p in ((-118.95, 88.66), (-115.23, 92.77), (-87.43, 57.87))], way((1, .8)))
    # The doors open to the raised square of the map, 12.3 m high. Below it stands a brick wall, with the arcade in it.
    w = Face((-118.95, 88.66), (-135.2, 68.56))
    t0, t1 = .6, 7.6
    w.band(m, BRICK, t1, w.long, DEEP, FLOOR)
    w.band(m, BRICK, 0, t0, DEEP, FLOOR)
    w.band(m, BRICK, t0, t1, 8.9, FLOOR)
    # Doors stand open in the middle.
    d0, d1 = 11, 17
    w.band(m, GLASS, 0, d0, FLOOR, top, 0)
    w.band(m, GLASS, d1, w.long, FLOOR, top, 0)
    w.band(m, GLASS, d0, d1, 15.6, top, 0)
    if not detail:
        w.shelf(m, GLASS, 0, w.long, 15.7, 0, 2.2)
        w.shelf(m, GLASS, 0, w.long, 15.6, 0, 2.2, DOWN)
        w.shelf(m, PALE, 0, w.long, top + .1, 0, 3)
        w.shelf(m, PALE, 0, w.long, top, 0, 3, DOWN)
        return
    across = np.array([(-87.43, 57.87), (-122.45, 14.98)])
    d = (across[1] - across[0]) / np.linalg.norm(across[1] - across[0])
    n = np.array([d[1], -d[0]])
    n = n if n @ (np.array([-130, 72]) - across[0]) > 0 else -n
    # The rows run beside the wall to the terminus, 4.6 m apart. The survey shows nine of them.
    shrunk = hall.buffer(-.4, join_style="mitre")
    for k in range(10):
        s0 = 1 + 4.6 * k
        row = lambda x, y: s.Polygon([across[0] - d * 60 + n * x, across[1] + d * 30 + n * x, across[1] + d * 30 + n * y, across[0] - d * 60 + n * y]).intersection(shrunk)
        slab(m, GLASS, row(s0, s0 + 2.6), level(top + .35))
        sides(m, PALE, row(s0, s0 + 2.6), level(top), level(top + .35))
        slab(m, GLASS, row(s0, s0 + 2.6), level(low - .02), DOWN)
    for k in range(17):
        t = np.clip(w.long * k / 16, .06, w.long - .06)
        z0 = 15.6 if d0 < t < d1 else FLOOR
        w.box(m, PALE, t - .06, t + .06, z0, top, 0, .16, (0, 1, 4))
        for z, reach, high in ((15.55, 2.2, .28), (top - .05, 3, .42)):
            bar(m, PALE, at(*w.point(t, 0), z), at(*w.point(t, reach), z + .12), .1, high, (0,))
    for z in (15.6, top - .35):
        w.box(m, PALE, 0, w.long, z, z + .35, 0, .24)
    for z, reach in ((15.85, 2.3), (top + .32, 3.1)):
        w.shelf(m, GLASS, 0, w.long, z, .2, reach)
        w.shelf(m, GLASS, 0, w.long, z - .05, .2, reach, DOWN)
    for x, y in ((-122, 72), (-112, 60), (-108, 76), (-98, 62), (-108, 44), (-101, 52)):
        bar(m, PALE, at(x, y, FLOOR), at(x, y, low), .55, .55)


def south_block(m, detail):
    """The pale building at the end of platform 15, and its lower part."""
    tall = [(115.54, -157.14), (119.31, -159.55), (145.79, -171.19), (152.87, -154.73), (122.67, -141.17)]
    longer = [(146.17, -170.18), (175.32, -180.65), (183.56, -183.6), (188.21, -172.43), (180.55, -169.17), (152.13, -156.51)]
    for ring, z0, z1 in ((tall, 12.05, 22.3), (longer, 12.05, 16.1)):
        shape_ = s.Polygon(ring)
        sides(m, PALE, shape_, level(z0), level(z1))
        slab(m, ROOF, shape_, level(z1))
    if not detail:
        return
    for x, y in ((128, -153), (140, -158)):
        ring = s.Point(x, y).buffer(2.2, quad_segs=1)
        sides(m, STEEL, ring, level(22.3), level(23.6))
        slab(m, STEEL, ring, level(23.6))
    c = np.array([*tall[2:], tall[0]])
    for a, b in zip(c, c[1:]):
        if np.linalg.norm(b - a) < 12:
            continue
        w = (b - a) / np.linalg.norm(b - a)
        o = np.array([w[1], -w[0]])
        n = int(np.linalg.norm(b - a) // 4)
        for k in range(1, n):
            p = a + (b - a) * k / n + o * .03
            quad(m, STEEL, at(*(p - w * .05), 12.1), at(*(p + w * .05), 12.1), at(*(p + w * .05), 22.3), at(*(p - w * .05), 22.3), way(o))
        for z in (15.4, 18.8):
            p, q = a + o * .03, b + o * .03
            quad(m, STEEL, at(*p, z), at(*q, z), at(*q, z + .1), at(*p, z + .1), way(o))


def build(detail):
    global TOLERANCE
    TOLERANCE = 0 if detail else .7
    m = Model(MATERIALS)
    for name in CANOPIES:
        canopy(m, name, 7, detail)
    roof_ten(m, detail)
    deck(m, detail)
    escalators(m, detail)
    concourse(m, detail)
    below(m, detail)
    tooley_street(m, detail)
    st_thomas_street(m, detail)
    walls(m, detail)
    glass_hall(m, detail)
    south_block(m, detail)
    if detail:
        columns(m)
        cross_beams(m)
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
