"""King's Cross station: the brick front with its clock tower, the two barrel roofs of 1852, the offices on both sides, the
western concourse with its steel tree and the suburban shed.

u runs along the front to the east and v along the tracks to the north, in metres from the origin. This frame is turned by
0.8 degrees, as OSM way/260720558 is. The 1 m survey gives every roof: the section of the barrels, the towers, the ridges of
the offices, and the concourse, whose height depends only on the distance from one point. Photo 04, straightened with the
survey, gives the arches of the front. Photo 13 gives the north end, photos 14 to 18 the inside of the concourse."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"brick": (0xAE9467, 0, .9), "stone": (0xCDBE9C, 0, .85), "glass": (0x7E98A4, 0, .08), "steel": (0x565F68, .2, .55),
             "white": (0xE4E5E3, 0, .55), "metal": (0x9AA0A0, .3, .5), "dark": (0x2C2F33, 0, .8), "floor": (0x8B857B, 0, .85)}
TURN = .01418
EAST, NORTH = np.array([np.cos(TURN), -np.sin(TURN)]), np.array([np.sin(TURN), np.cos(TURN)])
BASE = -2.6
LIFT = 15.81 - 16.74                                        # Heights here start at 15.81 m above the sea. The map puts the model at 16.74 m
SOUTH, END = -112.6, 133.6                                  # The ends of the barrel roofs
MIDDLE = 21.7                                               # The middle of the front
BARRELS = [(5.7, 23.5), (38.6, 23)]                         # The middle of each barrel and the height of its ridge
# Half of the section of a barrel, as (distance from the middle, height). The last piece is the raised lantern.
SECTION = [(16.1, 13.1), (14.6, 15.2), (13, 17), (10.6, 18.8), (8.2, 20.6), (6.2, 21.1)]
SKINS = ["steel", "steel", "glass", "glass", "steel", "glass"]
HALL, PLATFORM = 1.4, 1.8                                   # The floors lie just above the paving of the map
# The middles of the tracks, and the beds that hold two each. The survey shows them just north of the roofs.
TRACKS = [-.6, 3.9, 13.8, 18, 27.3, 31.7, 42.8, 47]
BEDS = [(-2.6, 5.8), (11.9, 20), (25.4, 33.6), (40.8, 48.9)]
GATE = (-95, -88)                                           # The way from the concourse to the platforms
BUFFERS, LAST_V = -84, 134.4                                # The ends of the tracks. The buffers are a guess
RIBS = 40                                                   # Bays between the iron arches, guessed from photo 13
CENTRE = np.array([-22.5, -47.9])                           # The middle of the concourse
SHELL = [(22.5, 20.3), (24, 19.7), (27, 19.3), (30, 19), (33, 18.5), (36, 18), (39, 17.4), (42, 16.5), (45, 15.5), (48, 14.3),
         (51, 13), (54, 11.7), (57, 10.3), (60, 9), (63, 8.15), (65.6, 7.8)]
CANOPY = [(65.6, 7.8), (69, 7.95), (72, 8.3), (74.2, 8.5)]
FACE = -26.3                                                # The west wall of the old offices
HOTEL = (210.8, 254)                                        # The hotel stands here, in degrees round the concourse


def at(u, v):
    return EAST * u + NORTH * v


def p3(u, v, z):
    q = at(u, v)
    return np.array([q[0], z, -q[1]])


def quad(m, name, a, b, c, d, way):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), way) > 0 else f[:, ::-1])


UP, DOWN = np.array([0., 1, 0]), np.array([0., -1, 0])


def flat_way(u, v):
    return p3(u, v, 0)


def slab(m, name, ring, z0, z1, top=None, under=None):
    """A block over a ring of (u, v), with an underside if a material is given."""
    xy = [at(*p) for p in ring]
    m.prism(name, xy, z0, z1, top)
    if under:
        cover(m, under, s.Polygon(ring), z0, False)


def box(m, name, u0, u1, v0, v1, z0, z1, top=None, under=None):
    slab(m, name, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], z0, z1, top, under)


def cover(m, name, shape, z, up=True):
    """A flat shape in (u, v) at one height, or at a height that depends on the place."""
    z = z if callable(z) else (lambda u, v, z=z: z)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part))]
            t = np.array([[p3(u, v, z(u, v)) for u, v in q] for q in t])
            m.add(name, t if up else t[:, ::-1])


def front(m, a, b, inside):
    return Front(m, at(*a), at(*b), at(*inside))


def flat(f, name, x0, x1, z0, z1, d):
    f.relief(name, s.box(x0, z0, x1, z1), d, d, "none")


def bar(m, name, a, b, thick, sides=3, deep=None):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, UP if abs(along[1]) < .95 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = np.arange(sides) * 2 * np.pi / sides - np.pi / 2
    ring = thick / 2 / np.cos(np.pi / sides) * np.cos(turn)[:, None] * side + (deep or thick) / 2 / np.cos(np.pi / sides) * np.sin(turn)[:, None] * up
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + ring, a + n, b + n], 1), np.stack([a + ring, b + n, b + ring], 1)])[:, ::-1])


def arc(c, z, r, n, a0=0, a1=180):
    t = np.radians(np.linspace(a0, a1, n + 1))
    return list(zip(c + r * np.cos(t), z + r * np.sin(t)))


# The two train sheds

def section(middle, ridge, less=0):
    """The whole section of a barrel from west to east, and the skin of each piece."""
    half = [(x - less * .6, z - less) for x, z in SECTION]
    points = [(middle - x, z) for x, z in half] + [(middle, ridge - less)] + [(middle + x, z) for x, z in half[::-1]]
    return points, SKINS + SKINS[::-1]


def barrels(m, far):
    for middle, ridge in BARRELS:
        points, skins = section(middle, ridge)
        inner, _ = section(middle, ridge, .35)
        for k, name in enumerate(skins):
            (u0, z0), (u1, z1) = points[k], points[k + 1]
            quad(m, name, p3(u0, SOUTH, z0), p3(u1, SOUTH, z1), p3(u1, END, z1), p3(u0, END, z0), UP)
            (u0, z0), (u1, z1) = inner[k], inner[k + 1]
            quad(m, "white" if name == "glass" else "steel", p3(u0, SOUTH, z0), p3(u1, SOUTH, z1), p3(u1, END, z1), p3(u0, END, z0), DOWN)
        # The cap on the ridge, and the edges of the ledges.
        box(m, "steel", middle - .5, middle + .5, SOUTH, END, ridge - .35, ridge + .12)
        # The screens of glass at the north end, over an open truss.
        f = front(m, (middle - 16, END), (middle + 16, END), (middle, 0))
        shape = s.Polygon([(16 + u - middle, z) for u, z in points] + [(16 + 15.9, 12.4), (.1, 12.4)])
        rim = shape.difference(s.Polygon(shape.exterior).buffer(-.75, join_style="mitre"))
        f.relief("steel", rim, -.4, .2 if far else .3, "none" if far else "all")
        f.relief("glass", shape, 0, 0, "none")
        back = front(m, (middle + 16, END - .4), (middle - 16, END - .4), (middle, 999))
        if not far:
            back.relief("white", s.transform(shape, lambda q: np.c_[32 - q[:, 0], q[:, 1]]), 0, 0, "none")
        if far:
            f.box("steel", .3, 31.7, 10.2, 12.4, -.3, .1, (3, 5))
            continue
        for x in np.linspace(0, 32, 10)[1:-1]:
            top = np.interp(x, [16 + u - middle for u, _ in points], [z for _, z in points]) - .5
            flat(f, "steel", x - .14, x + .14, 12.5, top, .12)
            for q in (x - 1.18, x + 1.18) if .5 < x < 31 else ():
                flat(f, "steel", q - .05, q + .05, 12.5, np.interp(q, [16 + u - middle for u, _ in points], [z for _, z in points]) - .5, .06)
        for z in (15.6, 18.7):
            reach = middle - np.interp(z, [q[1] for q in points[:7]], [q[0] for q in points[:7]])
            flat(f, "steel", 16.5 - reach, 15.5 + reach, z - .12, z + .12, .1)
        for z in (10.3, 12.3):
            f.box("steel", .3, 31.7, z - .2, z + .2, -.35, .1, ())
        for n in range(16):
            a, b = .5 + 31 * n / 16, .5 + 31 * (n + 1) / 16
            q = ((a, 10.3), (b, 12.3)) if n % 2 else ((a, 12.3), (b, 10.3))
            bar(m, "steel", f.at(*q[0], -.1), f.at(*q[1], -.1), .2)
        # The iron arches, their feet on the walls, and the glazing bars on the roof.
        stations = np.clip(np.linspace(SOUTH, END, RIBS + 1), SOUTH + .3, END - .8)
        ring = arc(middle, 6.6, 15.35, 10)
        outer = arc(middle, 6.6, 15.95, 10)
        for v in stations:
            for (a, b), (c, d) in zip(zip(ring, ring[1:]), zip(outer, outer[1:])):
                low = [p3(a[0], v + q, a[1]) for q in (-.14, .14)] + [p3(b[0], v + q, b[1]) for q in (.14, -.14)]
                quad(m, "steel", *low, p3(middle, v, 6.6) - low[0])
                for q in (-.14, .14):
                    quad(m, "steel", p3(a[0], v + q, a[1]), p3(b[0], v + q, b[1]), p3(d[0], v + q, d[1]), p3(c[0], v + q, c[1]), flat_way(0, q))
            for k, (a, b) in enumerate(zip(points, points[1:])):
                if skins[k] == "glass":
                    lift = np.array([0, .07, 0])
                    quad(m, "steel", *(p3(u, v + q, z) + lift for (u, z), q in ((a, -.13), (a, .13), (b, .13), (b, -.13))), UP)
        for k in (2, 3, 8, 9):
            # A purlin in the middle of each glass strip.
            (u0, z0), (u1, z1) = points[k], points[k + 1]
            for t in (.33, .66):
                u, z = u0 + (u1 - u0) * t, z0 + (z1 - z0) * t + .06
                w, h = .09 * (u1 - u0) / np.hypot(u1 - u0, z1 - z0), .09 * (z1 - z0) / np.hypot(u1 - u0, z1 - z0)
                quad(m, "steel", p3(u - w, SOUTH, z - h), p3(u + w, SOUTH, z + h), p3(u + w, END, z + h), p3(u - w, END, z - h), UP)
    # The valley gutters, and the walls that carry the roofs.
    for u0, u1 in ((-11.8, -10.3), (21.7, 22.6), (54.6, 55.5)):
        box(m, "steel", u0, u1, SOUTH, END, 12.9, 13.25)


def arcade(m, far):
    """The brick walls inside. The one in the middle is an open row of arches. Photo 13 shows both."""
    length = END - SOUTH
    count = RIBS
    pitch = length / count
    wide = pitch / 2 - 1
    holes = [s.Polygon([(c - wide, HALL - .1), (c + wide, HALL - .1), *arc(c, 6.6, wide, 8)]) for c in (np.arange(count) + .5) * pitch]
    wall = s.box(0, BASE, length, 12.9)
    if far:
        box(m, "brick", 21.55, 22.75, SOUTH, END, 8, 12.9, None, "brick")
        for k in range(1, count, 3):
            box(m, "brick", 21.55, 22.75, SOUTH + k * pitch - 1, SOUTH + k * pitch + 1, BASE, 8)
    for u, way in ((21.55, -1), (22.75, 1)) if not far else ():
        f = front(m, (u, SOUTH), (u, END), (u - way, 0))
        f.relief("brick", wall.difference(s.union_all(holes)), -1.2 if way > 0 else 0, 0, "holes" if way > 0 else "none")
    # A pier closes the north end of the wall.
    box(m, "brick", 21.2, 23.1, END - .2, END + 1, BASE, 14, "stone")
    for u, way in ((-10.3, 1), (54.6, -1)):
        f = front(m, (u, SOUTH), (u, END), (u - way, 0))
        gap = s.box(GATE[0] - SOUTH, HALL - .1, GATE[1] - SOUTH, 6.2) if way > 0 else s.Polygon()
        f.relief("brick", wall.difference(gap), 0, 0, "none")
        if far:
            continue
        for k in range(count):
            c = (k + .5) * pitch
            f.box("brick", k * pitch - .45, k * pitch + .45, 6.3 if gap.intersects(s.box(k * pitch - 1, 2, k * pitch + 1, 5)) else HALL, 12.9, 0, .3, (1, 4))
            if not gap.intersects(s.box(c - wide, 0, c + wide, 9)):
                f.relief("glass" if k % 2 else "dark", s.Polygon([(c - 1.6, 5.6), (c + 1.6, 5.6), *arc(c, 8.6, 1.6, 5)]), .04, .04, "none")
        flat(f, "stone", 0, length, 11.9, 12.3, .33)


def platform(u, v):
    """The height of a platform. It falls towards the open end, as far as the ground of the map allows."""
    if u > 33:
        return float(np.interp(v, [BUFFERS, 55, 99, 118, LAST_V], [PLATFORM, 2, 2, 1.5, 1.1]))
    return float(np.interp(v, [BUFFERS, 20, LAST_V], [PLATFORM, 1.45, 1]))


def bed(u, v):
    """The height of the ballast. The map's ground is higher in the east."""
    if u > 34:
        return float(np.interp(v, [BUFFERS, -60, 55, 77, 86, 99, 112, 118, 129, LAST_V], [1.1, 1.05, 1.15, 1.37, 1.37, 1.27, 1.2, 1, .55, .5]))
    return float(np.interp(v, [BUFFERS, -40, 20, LAST_V], [.95, .62, .5, .2]))


# People walk on the simple file. The viewer cuts its walls into level strips, so the top of a long wall that slopes can be
# missing. There the sides of the platforms rise this much above them, which still lets people step down.
# A rise of .5 to .6 m neither stops people nor lets them step up, so the ends of the track beds have the edge too.
LIP = .35


def lane(m, name, u0, u1, stops, height, lift=0, sides=(), lip=0):
    """A strip along the tracks that follows a height. sides also draws its flanks down to another height."""
    for v0, v1 in zip(stops, stops[1:]):
        z0, z1 = height((u0 + u1) / 2, v0) + lift, height((u0 + u1) / 2, v1) + lift
        quad(m, name, p3(u0, v0, z0), p3(u1, v0, z0), p3(u1, v1, z1), p3(u0, v1, z1), UP)
        for u, way, deep in sides:
            quad(m, name if deep < .5 else "stone", p3(u, v0, z0 + lip), p3(u, v1, z1 + lip), p3(u, v1, z1 - deep), p3(u, v0, z0 - deep), flat_way(way, 0))


def tracks(m, far):
    """Platforms and track beds. Every floor lies just above the ground of the map."""
    # The hall behind the front rises half a metre to the platforms.
    slope = lambda u, v: float(np.interp(v, [-108, BUFFERS - 6], [HALL, PLATFORM]))
    edges = [-10.4, *[u for pair in BEDS for u in pair], 54.7]
    for v0, v1 in ((-120.4, -108), (-108, BUFFERS - 6), (BUFFERS - 6, BUFFERS)):
        cover(m, "floor", s.box(-10.4, v0, 54.7, v1), slope)
    stops = [BUFFERS, 77, 112, LAST_V] if far else [BUFFERS, -60, -40, 20, 55, 77, 86, 99, 112, 118, 129, LAST_V]
    for a, b in zip(edges[::2], edges[1::2]):
        sides = [(u, way, 1.2) for u, way in ((a, -1), (b, 1)) if -10 < u < 54]
        lane(m, "floor", a, b, stops, platform, 0, sides, LIP if far else 0)
        z = platform((a + b) / 2, LAST_V)
        # A ramp down at the end of each platform.
        quad(m, "floor", p3(a, LAST_V, z), p3(b, LAST_V, z), p3(b, LAST_V + .3, BASE), p3(a, LAST_V + .3, BASE), flat_way(0, 1))
        for u, way, _ in () if far else sides:
            lane(m, "white", *sorted((u, u - way * .35)), stops, lambda q, v, c=(a + b) / 2: platform(c, v), .03)
    for u0, u1 in BEDS:
        lane(m, "dark", u0, u1, stops, bed)
        quad(m, "stone", p3(u0, BUFFERS, .5), p3(u1, BUFFERS, .5), p3(u1, BUFFERS, PLATFORM), p3(u0, BUFFERS, PLATFORM), flat_way(0, 1))
        z = bed(u0, LAST_V) + (LIP if far else 0)
        quad(m, "dark", p3(u0, LAST_V, BASE), p3(u1, LAST_V, BASE), p3(u1, LAST_V, z), p3(u0, LAST_V, z), flat_way(0, 1))
    if far:
        return
    for u in TRACKS:
        z = bed(u, BUFFERS)
        for q in (-.72, .72):
            lane(m, "metal", u + q - .06, u + q + .06, [BUFFERS + 2, *stops[1:]], bed, .13, ((u + q - .06, -1, .13), (u + q + .06, 1, .13)))
        for v in np.arange(BUFFERS + 3, LAST_V, 3.2):
            cover(m, "stone", s.box(u - 1.25, v, u + 1.25, v + .5), lambda e, n: bed(u, n) + .03)
        box(m, "dark", u - 1.3, u + 1.3, BUFFERS + 1.4, BUFFERS + 2, z, z + 1.5)
        box(m, "white", u - 1.3, u + 1.3, BUFFERS + 2, BUFFERS + 2.1, z + .9, z + 1.3)


# The south front

def big_arch(c, r, n=20):
    return s.Polygon([(c - r, 6), (c + r, 6), *arc(c, 7.6, r, n)])


def facade(m, far):
    """The high wall with the two arches, the low wall in front of it, and the three towers."""
    west, east, face, low = -9.4, 52.7, -115.2, -120.7
    n = 8 if far else 24
    f = front(m, (west, face), (east, face), (0, 0))
    # x is the distance along the wall.
    x = lambda u: u - west
    wall = s.box(0, BASE, x(east), 23)
    arches = [x(MIDDLE - 16.9), x(MIDDLE + 16.9)]
    doors = [MIDDLE + side * q for q in (9, 16.9, 24.8) for side in (-1, 1)]
    gaps = s.union_all([s.box(x(u) - 2.9, HALL - .3, x(u) + 2.9, 5.2) for u in doors])
    # The brick steps back four times round each window.
    rings = [12.8, 12.2, 11.6, 11]
    f.relief("brick", wall.difference(s.union_all([big_arch(c, rings[0], n) for c in arches])).difference(gaps), -2, 0, "none" if far else "all")
    for c in arches if far else ():
        # From afar: the face of the arch and the glass, without the depth of the brick.
        upper = s.box(0, 7.6, 99, 99)
        f.relief("brick", big_arch(c, 13.3, n).difference(big_arch(c, 11, n).intersection(upper)).difference(gaps), -.7, -.7, "none")
        f.relief("glass", big_arch(c, 11.5, n).intersection(upper), -1.4, -1.4, "none")
    for c in () if far else arches:
        for k, (r, q) in enumerate(zip(rings, rings[1:])):
            step = .5
            band = big_arch(c, r, n).difference(big_arch(c, q, n)).difference(gaps)
            f.relief("brick", band.intersection(s.box(0, 7.6, 99, 99)), -step * (k + 2), -step * (k + 1), "all")
        under = big_arch(c, rings[0], n).intersection(s.box(0, BASE, 99, 7.6)).difference(gaps)
        f.relief("brick", under, -2, -.4, "all")
        window = big_arch(c, 11, n).intersection(s.box(0, 7.6, 99, 99))
        f.relief("glass", window, -1.75, -1.75, "none")
        inside = front(m, (east, face + 1.95), (west, face + 1.95), (0, -999))
        turned = s.transform(window, lambda q: np.c_[x(east) - q[:, 0], q[:, 1]])
        inside.relief("glass", turned, 0, 0, "none")
        for k in range(-11, 12):
            thick = .17 if k % 4 == 0 else .055
            q = c + k * .92
            top = 7.6 + np.sqrt(max(0, 11 ** 2 - (abs(q - c) + thick) ** 2))
            flat(f, "steel", q - thick, q + thick, 7.6, top, -1.62 if k % 4 == 0 else -1.68)
        for z in np.arange(8.7, 18.3, 1.1):
            half = np.sqrt(121 - (z - 7.6 + .06) ** 2)
            flat(f, "steel", c - half, c + half, z - .055, z + .055, -1.66)
        f.relief("steel", window.difference(window.buffer(-.3, join_style="mitre")), -1.72, -1.6, "none")
    back = front(m, (east, face + 2), (west, face + 2), (0, -999))
    turn = lambda shape: s.transform(shape, lambda q: np.c_[x(east) - q[:, 0], q[:, 1]])
    holes = s.union_all([big_arch(c, 11, n).intersection(s.box(0, 7.6, 99, 99)) for c in arches] + [gaps])
    if not far:
        back.relief("brick", turn(wall.difference(holes)), 0, 0, "none")
    box(m, "stone", west, east, face - .25, face + 2.1, 22.7, 23.15)
    if not far:
        f.sweep("stone", [(0, 21.3), (.18, 21.4), (.18, 21.6), (0, 21.7)], 0, x(east))
    # The low wall with its six wide arches, and its flat roof.
    g = front(m, (west, low), (east, low), (0, 0))
    lows = s.union_all([s.Polygon([(x(u) - 3, HALL - .3), (x(u) + 3, HALL - .3), *arc_low(x(u), 3, 4.6, 6.1, 2 if far else 8)]) for u in doors])
    sheet = s.box(0, BASE, x(east), 7.6).difference(lows)
    g.relief("brick", sheet, -1.1, 0, "none" if far else "holes")
    h = front(m, (east, low + 1.1), (west, low + 1.1), (0, -999))
    if not far:
        h.relief("brick", turn(sheet), 0, 0, "none")
    box(m, "stone", west, east, low - .2, face, 7.35, 7.75, "steel", "white")
    # The end towers.
    for u0, u1 in ((-12.1, west), (east, 55.4)):
        box(m, "brick", u0, u1, -119.9, -112.8, BASE, 23.3)
        box(m, "stone", u0 - .15, u1 + .15, -120.05, -112.6, 22.9, 23.7, "steel")
        box(m, "brick", u0, u1, low, -119.8, BASE, 7.7, "stone")
        if not far:
            t = front(m, (u0, -119.9), (u1, -119.9), (u0, 0))
            slot(t, t.length / 2, 11.6, 15.8, .33)
            c = (u0 + u1) / 2
            bar(m, "metal", p3(c, -117, 23.6), p3(c, -117, 30), .12, 4)
    # The clock tower: a broad foot, the shaft with four clocks, and a wide cornice.
    c = MIDDLE - .1
    box(m, "brick", c - 3.5, c + 3.5, -119.3, face + .1, BASE, 25.6, "stone")
    box(m, "brick", c - 2.7, c + 2.7, -121, -119.2, BASE, 25.9, "stone")
    for grow, z0, z1 in ((.2, 25.1, 26.1), (-.15, 26.1, 26.8)):
        box(m, "stone", c - 2.7 - grow, c + 2.7 + grow, -121 - grow, -115 + grow, z0, z1)
    v0, v1 = -120.5, -115.7
    box(m, "brick", c - 2.35, c + 2.35, v0, v1, 26.6, 31.4)
    for grow, z0, z1 in ((.9, 31.4, 32.5),) if far else ((.2, 31.1, 31.6), (.55, 31.6, 32.1), (1, 32.1, 32.5)):
        box(m, "stone", c - 2.35 - grow, c + 2.35 + grow, v0 - grow, v1 + grow, z0, z1, None, "stone")
    ring = [(c - 3.45, v0 - 1.1), (c + 3.45, v0 - 1.1), (c + 3.45, v1 + 1.1), (c - 3.45, v1 + 1.1)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        t = np.array([p3(*a, 32.5), p3(*b, 32.5), p3(c, (v0 + v1) / 2, 33.6)])
        m.add("steel", [t])
    for a, b in (((c - 2.35, v0), (c + 2.35, v0)), ((c + 2.35, v0), (c + 2.35, v1)), ((c + 2.35, v1), (c - 2.35, v1)), ((c - 2.35, v1), (c - 2.35, v0))):
        t = front(m, a, b, (c, (v0 + v1) / 2))
        clock(t, t.length / 2, 29, 1.45, far)
        if not far:
            for q in np.arange(.2, t.length, .72):
                t.box("stone", q - .14, q + .14, 31.35, 32.1, .15, .75, (4,))
    if far:
        for way in (UP, DOWN):
            quad(m, "steel", p3(west, low, 5.1), p3(east, low, 5.1), p3(east, low - 4.9, 4.8), p3(west, low - 4.9, 4.8), way)
        return
    middle = p3(c, (v0 + v1) / 2, 0)
    bar(m, "dark", middle + [0, 33.4, 0], middle + [0, 36.6, 0], .14, 4)
    bar(m, "dark", middle + [-.8, 35.4, 0], middle + [.8, 35.4, 0], .1, 4)
    bar(m, "dark", middle + [0, 35.4, -.8], middle + [0, 35.4, .8], .1, 4)
    t = front(m, (c - 2.7, -121), (c + 2.7, -121), (c, 0))
    slot(t, 2.7, 15, 19.8, .4)
    t.relief("dark", s.Polygon([(1.4, 1), (4, 1), *arc_low(2.7, 1.3, 4.6, 5.4, 6)]), .03, .03, "none")
    for z in (2.4, 3.5, 4.6, 5.7, 6.8):
        t.box("stone", 0, 1.2, z - .06, z + .06, 0, .05, (3, 5))
        t.box("stone", 4.2, 5.4, z - .06, z + .06, 0, .05, (3, 5))
    entrance(m, west, east, low, doors)


def arc_low(c, half, z0, z1, n):
    """The points of a flat arch from right to left."""
    q = np.linspace(1, -1, n + 1)
    return [(c + half * t, z0 + (z1 - z0) * np.sqrt(max(0, 1 - t * t))) for t in q]


def slot(f, c, z0, z1, half):
    """A tall narrow opening with louvres."""
    f.relief("dark", s.Polygon([(c - half, z0), (c + half, z0), *arc(c, z1 - half, half, 6)]), .03, .03, "none")
    f.box("stone", c - half - .3, c + half + .3, z0 - .3, z0, 0, .18)
    f.relief("stone", s.Polygon([(c - half - .3, z1 - half), (c + half + .3, z1 - half), *arc(c, z1 - half, half + .3, 6)]).difference(
        s.Polygon([(c - half, z1 - half - .1), (c + half, z1 - half - .1), *arc(c, z1 - half, half, 6)])), 0, .12)


def clock(f, c, z, r, far):
    disc = s.Point(c, z).buffer(r, quad_segs=2 if far else 6)
    f.relief("white", disc, 0, .1, "all" if not far else "none")
    if far:
        return
    f.relief("stone", disc.buffer(.18).difference(disc), 0, .16)
    for k in range(12):
        t = np.radians(30 * k)
        a, b = (np.array([c + q * r * np.sin(t), z + q * r * np.cos(t)]) for q in (.68, .9))
        f.relief("dark", s.LineString([a, b]).buffer(.055, cap_style="flat"), .13, .13, "none")
    # Ten past ten.
    for turn, reach, wide in ((305, .5, .07), (60, .8, .05)):
        t = np.radians(turn)
        f.relief("dark", s.LineString([(c, z), (c + reach * r * np.sin(t), z + reach * r * np.cos(t))]).buffer(wide), .15, .15, "none")


def entrance(m, west, east, low, doors):
    """The steel and glass roof before the doors, and the glass doors behind the arches."""
    out = low - 5
    for u in np.arange(west + .5, east, 2.52):
        a, b = p3(u, low, 5.15), p3(u, out, 4.75)
        bar(m, "steel", a, b, .16, 4, .34)
    for q, z in ((.4, 5.15), (2.6, 4.97), (4.9, 4.78)):
        bar(m, "steel", p3(west, low - q, z), p3(east, low - q, z), .16, 4, .3)
    for u in doors:
        f = front(m, (u - 3, low + .9), (u + 3, low + .9), (u, 0))
        flat(f, "glass", 0, 6, 4.1, 6, 0), flat(f, "steel", 0, 6, 3.7, 4.2, .05)
        g = front(m, (u + 3, low + .95), (u - 3, low + .95), (u, -999))
        flat(g, "glass", 0, 6, 4.1, 6, 0), flat(g, "steel", 0, 6, 3.7, 4.2, .05)
        for q in (.06, 1.5, 4.5, 5.94):
            f.box("steel", q - .06, q + .06, HALL - .1, 3.8, -.1, .05, (0, 1))


# The offices on both sides

def windows(f, cells, rows, half, tall, far, arch=False, name="glass", trim="stone"):
    if far:
        for z in rows:
            for c in cells:
                flat(f, name, c - half, c + half, z, z + tall, .05)
        return
    for z in rows:
        for c in cells:
            shape = s.Polygon([(c - half, z), (c + half, z), *arc(c, z + tall - half, half, 6)]) if arch else s.box(c - half, z, c + half, z + tall)
            f.relief(name, shape, .04, .04, "none")
            f.relief(trim, shape.buffer(.22, join_style="mitre").difference(shape), 0, .1, "none")
            flat(f, "white", c - .04, c + .04, z, z + tall - .05, .07), flat(f, "white", c - half, c + half, z + tall * .5 - .04, z + tall * .5 + .04, .07)
            f.box(trim, c - half - .3, c + half + .3, z - .25, z, 0, .2, (3, 5))


def gable_roof(m, name, u0, u1, v0, v1, eaves, ridge, top, wall="brick", hip=0):
    """A roof with its ridge along v. eaves holds the heights in the west and the east."""
    a, b = [p3(u0, v, eaves[0]) for v in (v0, v1)], [p3(u1, v, eaves[1]) for v in (v0, v1)]
    r = [p3(ridge, v0 + hip, top), p3(ridge, v1 - hip, top)]
    quad(m, name, a[0], r[0], r[1], a[1], UP), quad(m, name, r[0], b[0], b[1], r[1], UP)
    for k, way in ((0, -1), (1, 1)):
        t = np.array([a[k], b[k], r[k]])
        look = np.dot(np.cross(t[1] - t[0], t[2] - t[0]), flat_way(0, way) + (UP if hip else 0))
        m.add(name if hip else wall, [t if look > 0 else t[::-1]])


def offices_east(m, far):
    """The long range on York Way."""
    u0, u1, v0, v1 = 55.4, 67.4, -113.4, 131.1
    box(m, "brick", u0, u1, v0, v1, BASE, 18.9)
    box(m, "stone", u0, u1 + .2, v0 - .2, v1, 18.6, 19.2, "steel")
    gable_roof(m, "steel", u0 + .3, u1 - .3, v0 + .4, v1 - .4, (19.2, 19.2), 61.5, 21.6)
    f = front(m, (u1, v0), (u1, v1), (0, 0))
    count = 32
    pitch = f.length / count
    cells = (np.arange(count) + .5) * pitch
    if far:
        for c in cells[::2]:
            flat(f, "glass", c - .8, c + .8, 11.6, 14.5, .05)
    else:
        # Tall blind arches between piers, a window in every third, and small windows above them. Photo 12.
        for k in range(count + 1):
            q = min(max(k * pitch, .5), f.length - .5)
            f.box("brick", q - .5, q + .5, BASE, 17.6, 0, .18, (0, 1, 4))
        for k, c in enumerate(cells):
            shape = s.Polygon([(c - 1.35, 3.4), (c + 1.35, 3.4), *arc(c, 7.6, 1.35, 6)])
            if k % 3 == 0:
                f.relief("glass", shape, .04, .04, "none")
            f.relief("stone", s.Polygon(arc(c, 7.6, 1.75, 6) + arc(c, 7.6, 1.35, 6)[::-1]), 0, .12, "none")
        windows(f, cells, (11.6,), .75, 2.9, False)
        for z in (9.9, 16.6):
            f.box("stone", 0, f.length, z, z + .3, 0, .22, (3, 5))
        f.box("stone", 0, f.length, 3.1, 3.35, 0, .24, (3, 5))
    g = front(m, (u0, v0), (u1, v0), (60, 0))
    windows(g, (2.2, 6, 9.8), (3.1, 8.6, 14), .7, 2.7, far)
    if not far:
        for z in (6.9, 12.6):
            g.box("stone", 0, g.length, z, z + .3, 0, .2)
        # Four chimneys on the ridge.
        for v in (-96, -60, 20, 70):
            box(m, "brick", 60.9, 62.1, v, v + 1.6, 21, 23)
    f = front(m, (u1, v1), (u0, v1), (60, 0))
    for c in (3.4, 8.6) if not far else ():
        f.relief("dark", s.Polygon([(c - 1.7, 1), (c + 1.7, 1), *arc(c, 5.4, 1.7, 8)]), .04, .04, "none")
        f.relief("stone", s.Polygon(arc(c, 5.4, 2.1, 8) + arc(c, 5.4, 1.7, 8)[::-1]), 0, .12, "none")
        f.relief("glass", s.box(c - .8, 11.6, c + .8, 14.5), .04, .04, "none")


def offices_west(m, far):
    """The old booking offices between the shed and the concourse. The middle block stands out."""
    e, w = -11.7, FACE
    gate = GATE
    for v in (gate[0] - 1, gate[1]):
        box(m, "brick", -11.75, -10.35, v, v + 1, BASE, 12.8)
    for v0, v1, top in ((-114.2, gate[0], 16.6), (gate[1], -66, 16.6), (-31.5, 22.4, 21.3), (22.4, 35, 20.6)):
        box(m, "brick", w, e, v0, v1, BASE, top)
    box(m, "brick", w, e, *gate, 6.2, 16.6, None, "white")
    box(m, "floor", w, e, *gate, BASE, HALL)
    cover(m, "floor", s.box(-11.7, gate[0], -10.2, gate[1]), lambda u, v: PLATFORM - .05 if u > -11 else HALL)
    box(m, "brick", -30.5, e, -66, -31.5, BASE, 21.2, "steel")
    for v0, v1, eaves, top, hip in ((-114.2, -66, 16.7, 19.6, 0), (-31.5, 22.4, 21.4, 24.2, 3), (22.4, 35, 20.7, 23.8, 0)):
        box(m, "stone", w - .2, e + .1, v0, v1, eaves - .5, eaves, "steel")
        gable_roof(m, "steel", w + .2, e - .2, v0 + .1, v1 - .1, (eaves, eaves), -18.8, top, hip=hip)
    box(m, "stone", -30.8, e, -66.2, -31.3, 20.8, 21.4, "steel")
    # The higher block behind the middle, and the glass roof between them.
    box(m, "brick", -16.6, e, -64.5, -33, 21.2, 22.8, "steel")
    box(m, "glass", -27, -20, -62, -36, 21.3, 21.9)
    for v in (-104, -22, 12) if far else (-104, -97, -82, -73, -22, -14, 12, 19, 29, -8):
        box(m, "brick", -19.6, -18, v, v + 1.9, 19, 21.4 if v < -66 else 26 if v < 22 else 25.6, "stone")
    # The walls to the concourse.
    for v0, v1, rows, u in ((-114, gate[0] - .4, (2.2, 7, 12), w), (gate[1] + .4, -66.5, (2.2, 7, 12), w), (-65.6, -31.9, (1.7, 7.7, 14), -30.5), (-31, 34.6, (2.2, 7.7, 13.6), w)):
        f = front(m, (u, v0), (u, v1), (0, v0))
        n = max(1, round(f.length / 5.6))
        cells = (np.arange(n) + .5) * f.length / n
        if far:
            # The rest is under the roof of the concourse.
            rows = rows[2:] if v0 == -31 else ()
        for k, z in enumerate(rows):
            windows(f, cells, (z,), 1.15 if k == 0 else .85, 2.9 if k else 3, far, k == 0)
        if not far:
            for z in (6.1, 12.2):
                f.box("stone", 0, f.length, z, z + .35, 0, .2)
    f = front(m, (w, -114.2), (e, -114.2), (-18, 0))
    windows(f, (2.6, 7.3, 12), (2.2, 7, 12), .85, 2.9, far)


# The western concourse

def polar(a, r, z):
    t = np.radians(a)
    return p3(*(CENTRE + r * np.array([np.cos(t), np.sin(t)])), z)


def edge(r, side, wall=FACE):
    """The angle at which a ring meets the wall of the offices: in the north or in the south."""
    a = np.degrees(np.arccos((wall - CENTRE[0]) / r))
    return a if side else 360 - a


def shell(m, name, rows, columns, up, span=None):
    """A piece of the roof between two rings or more. A row is (radius, height)."""
    t = np.linspace(0, 1, columns + 1)
    lines = []
    for r, z in rows:
        a0, a1 = span or (edge(r, 1), edge(r, 0))
        lines.append([polar(a0 + (a1 - a0) * q, r, z) for q in t])
    way = UP if up else DOWN
    for low, high in zip(lines, lines[1:]):
        for k in range(columns):
            quad(m, name, low[k], low[k + 1], high[k + 1], high[k], way)


def height(r, less=0):
    return np.interp(r, *zip(*SHELL)) - less


def concourse(m, far):
    columns = 12 if far else 48
    skin = [SHELL[k] for k in (0, 3, 7, 11, 13, 15)] if far else SHELL
    split = 4 if far else 13
    shell(m, "metal", skin[:split + 1], columns, True)
    shell(m, "glass", skin[split:], columns, True)
    if not far:
        # The metal ends in long teeth over the glass.
        lift = np.array([0, .06, 0])
        for k in range(columns):
            for (r0, r1), (w0, w1) in (((60, 63), (.5, .25)), ((63, 65.6), (.25, .02))):
                c = [edge(r, 1) + (edge(r, 0) - edge(r, 1)) * (k + .5 + w * q) / columns for r, w in ((r0, w0), (r1, w1)) for q in (-1, 1)]
                quad(m, "metal", *(polar(a, r, height(r)) + lift for a, r in ((c[0], r0), (c[1], r0), (c[3], r1), (c[2], r1))), UP)
    shell(m, "metal", [(r, z - .45) for r, z in (skin[::2] + skin[-1:] if far else skin)], columns, False)
    # The glass eye above the tree. Its rim stands a little higher than the metal.
    a = [(q, 22.4) for q in np.linspace(edge(22.4, 1), edge(22.4, 0), 7 if far else 25)]
    rim = [polar(q, r, 20.9) for q, r in a]
    top, low = p3(FACE, CENTRE[1], 21), p3(FACE, CENTRE[1], 20.5)
    for p, q in zip(rim, rim[1:]):
        m.add("glass", [[top, p, q]]), m.add("white", [[low, q - [0, .5, 0], p - [0, .5, 0]]])
        out = (p + q) / 2 - top
        quad(m, "steel", p - [0, .8, 0], q - [0, .8, 0], q, p, out)
    # The roof over the pavement goes on past the glass wall.
    span = (edge(70, 1), HOTEL[0])
    for less, up in ((0, True), (.3, False)):
        shell(m, "glass", [(r, z - less) for r, z in (CANOPY[::3] if far else CANOPY)], 7 if far else 40, up, span)
    if not far:
        shell(m, "metal", [(74.2, 8.2), (74.25, 8.5)], 40, False, span)
    slab(m, "glass", [(-39.7, -109.9), (-41.6, -116.6), (-34.6, -117.6), (FACE, -117.9), (FACE, -112), (-33, -112.2)], 6.5, 6.8, None, "glass")
    glass_wall(m, far)
    # The floor, with a slope to the pavement outside the doors.
    disc = s.Point(CENTRE).buffer(65.9, quad_segs=6 if far else 16).intersection(s.box(-99, -120, FACE + .2, 60))
    m.prism("floor", [at(*q) for q in disc.exterior.coords[:-1]], BASE, HALL)
    shell(m, "floor", [(65.6, HALL), (69.4, .7)], 7 if far else 40, True, (edge(68, 1), HOTEL[0]))
    slab(m, "floor", [(-41, -109.8), (-41.6, -116.4), (-34.6, -117.4), (FACE, -117.7), (FACE, -108)], BASE, HALL)
    balcony(m, far)
    if not far:
        lattice(m)
        gap_glass(m)
        # Thin pale lines in the floor.
        for r in (20, 34, 46):
            shell(m, "stone", [(r, HALL + .02), (r + .12, HALL + .02)], 40, True)
        # Six dark skylights in the metal.
        for a in (166, 175, 184, 197, 206, 215):
            r = 51
            p = [polar(a - 2.2, r, height(r) + .12), polar(a, r - 3, height(r - 3) + .12), polar(a + 2.2, r, height(r) + .12), polar(a, r + 3, height(r + 3) + .12)]
            quad(m, "dark", *p, UP)
        # Joints of the metal skin, in two directions.
        for k in range(24):
            for way in (-1, 1):
                a = 100 + 160 * (k + .5) / 24
                line = [(a + way * (r - 24) * .55, r) for r, _ in SHELL[1:14]]
                line = [q for q in line if edge(q[1], 1) < q[0] < edge(q[1], 0)]
                for (a0, r0), (a1, r1) in zip(line, line[1:]):
                    p, q = polar(a0, r0, height(r0) + .05), polar(a1, r1, height(r1) + .05)
                    side = np.cross(q - p, UP)
                    side *= .05 / np.linalg.norm(side)
                    quad(m, "steel", p - side, p + side, q + side, q - side, UP)


DOORS = [(108, 115), (148, 154), (177, 184), (202, 207.5), (256.5, 263)]


def gap_glass(m):
    """Glass over the lower part of the old offices, up to the edge of the roof."""
    r = np.linspace(18.6, 41, 9)
    top = [(CENTRE[1] - np.sqrt(q * q - (FACE - CENTRE[0]) ** 2), 20.2 if q < 22.5 else height(q, .2)) for q in r]
    for u, way in ((FACE - .1, -1), (FACE + .1, 1)):
        f = front(m, (u, top[0][0]), (u, top[-1][0]), (u - way, 0))
        f.relief("glass", s.Polygon([(0, 16.2), *((top[0][0] - v, max(z, 16.3)) for v, z in top), (top[0][0] - top[-1][0], 16.2)]), 0, 0, "none")


def glass_wall(m, far):
    """The outer wall of the concourse. It is open where the doors are."""
    start, stop = edge(65.6, 1), edge(65.6, 0)
    step = 18 if far else 2.4
    marks = sorted({start, stop, *HOTEL, *(q for door in DOORS for q in door), *np.arange(np.ceil(start), stop, step)})
    for a, b in zip(marks, marks[1:]):
        if b - a < .05:
            continue
        middle = (a + b) / 2
        door = any(q[0] < middle < q[1] for q in DOORS)
        hotel = HOTEL[0] < middle < HOTEL[1]
        p, q = polar(a, 65.6, 0), polar(b, 65.6, 0)
        out = (p + q) / 2 - polar(0, 0, 0)
        low = 4.4 if door else 0
        for way, name in ((out, "stone" if hotel else "glass"), (-out, "white" if hotel else "glass")):
            shift = way / np.linalg.norm(way) * .1
            quad(m, name, *(x + shift + [0, z, 0] for x, z in ((p, low), (q, low), (q, 7.6), (p, 7.6))), way)
        if far or hotel:
            continue
        bar(m, "white", p + [0, .5 if not door else 4.4, 0], p + [0, 7.6, 0], .16, 4, .3)
        for z in (4.4, 5.9):
            bar(m, "steel", p + [0, z, 0], q + [0, z, 0], .16, 4, .3)
        # White struts carry the edge of the roof over the pavement.
        if middle < HOTEL[0]:
            bar(m, "white", p + [0, 5.9, 0], polar(a, 72, 8), .16)


def balcony(m, far):
    """Two storeys of shops along the outer wall, below a balcony with a rounded white edge. Photos 15 and 18."""
    for a, b in ((118, 146.5), (156, 175.5), (185.5, 201), (209, 236)):
        n = 2 if far else 10
        turns = np.linspace(a, b, n + 1)
        ring = lambda r0, r1: [tuple(CENTRE + r * np.array([np.cos(np.radians(q)), np.sin(np.radians(q))])) for r, qs in ((r0, turns), (r1, turns[::-1])) for q in qs]
        slab(m, "white", ring(51, 61.5), BASE, 4.6, "floor")
        if far:
            continue
        slab(m, "white", ring(55.5, 61), 5.7, 8.05, "white")
        for r, z0, z1, cells in ((51, 1.5, 4.2, 5), (55.5, 5.9, 7.8, 5)):
            for q0, q1 in zip(turns, turns[1:]):
                p, q = polar(q0 + .35, r - .06, 0), polar(q1 - .35, r - .06, 0)
                way = polar(0, 0, 0) - p
                quad(m, "glass", p + [0, z0, 0], q + [0, z0, 0], q + [0, z1, 0], p + [0, z1, 0], way)
                p, q = polar(q0, r - .1, 0), polar(q1, r - .1, 0)
                quad(m, "steel", p + [0, z1 - .55, 0], q + [0, z1 - .55, 0], q + [0, z1, 0], p + [0, z1, 0], way)
    # The balcony runs without a gap. Its inner edge comes forward in the middle.
    turns = np.linspace(116, 238, 6 if far else 33)
    inner = lambda a: 49.5 - 3.2 * np.cos(np.radians((a - 177) * 3)) * (abs(a - 177) < 60)
    rows = [(.35, 4.55, "white"), (.1, 5.6, "white")] if far else [(.35, 4.55, "white"), (0, 4.9, "white"), (.1, 5.6, "white")]
    for a, b in zip(turns, turns[1:]):
        way = polar(0, 0, 0) - polar(a, 50, 0)
        for (d0, z0, name), (d1, z1, _) in zip(rows, rows[1:]):
            quad(m, name, polar(a, inner(a) + d0, z0), polar(b, inner(b) + d0, z0), polar(b, inner(b) + d1, z1), polar(a, inner(a) + d1, z1), way)
        quad(m, "floor", polar(a, inner(a) + .1, 5.6), polar(b, inner(b) + .1, 5.6), polar(b, 61.5, 5.6), polar(a, 61.5, 5.6), UP)
        quad(m, "white", polar(a, inner(a) + .35, 4.55), polar(b, inner(b) + .35, 4.55), polar(b, 61.5, 4.55), polar(a, 61.5, 4.55), DOWN)
        if not far:
            for z, thick in ((5.95, .06), (6.25, .06), (6.6, .1)):
                bar(m, "steel", polar(a, inner(a) + .2, z), polar(b, inner(b) + .2, z), thick)
            bar(m, "steel", polar(a, inner(a) + .2, 5.6), polar(a, inner(a) + .2, 6.6), .1)


def lattice(m):
    """The white steel: a funnel in front of the old offices that opens into a net under the whole roof. Photo 17."""
    # A foot is on a half circle round (-31, middle). The top of the funnel is the rim of the eye.
    def funnel(q, t):
        """q runs from 0 in the north to 1 in the south, t from the floor to the rim."""
        a = np.radians(90 + 180 * q)
        foot = np.array([-31.2, CENTRE[1]]) + 4.6 * np.array([np.cos(a), np.sin(a)])
        a = np.radians(edge(22.6, 1, -30.9) + (edge(22.6, 0, -30.9) - edge(22.6, 1, -30.9)) * q)
        head = CENTRE + 22.6 * np.array([np.cos(a), np.sin(a)])
        lean = .1 * t + .9 * t ** 3.2
        z = HALL + (19.6 - HALL) * (1 - (1 - t) ** 1.35)
        return p3(*(foot + (head - foot) * lean), z)
    n, steps = 9, 9
    for way in (-1, 1):
        for k in range(-4, n + 5):
            line = [((k + way * 4 * t) / n, t) for t in np.linspace(0, 1, steps + 1)]
            for (q0, t0), (q1, t1) in zip(line, line[1:]):
                # Cut a bar where it meets the edge of the net.
                a, b = sorted(np.clip([-q0 / (q1 - q0), (1 - q0) / (q1 - q0)], 0, 1))
                if b - a < .01:
                    continue
                q0, q1, t0, t1 = q0 + (q1 - q0) * a, q0 + (q1 - q0) * b, t0 + (t1 - t0) * a, t0 + (t1 - t0) * b
                bar(m, "white", funnel(q0, t0), funnel(q1, t1), .34 - .14 * t0, 4)
    for q in (0, 1):
        for t0, t1 in zip(np.linspace(0, 1, 11), np.linspace(0, 1, 11)[1:]):
            bar(m, "white", funnel(q, t0), funnel(q, t1), .55 - .2 * t0, 4)
    # The net under the roof: ribs in two directions, and rings.
    rings = [22.6, 27, 32, 37, 42, 47, 52, 57, 61.5]
    count = 34
    for i, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for k in range(count + 1):
            for way in (-1, 1):
                j = k + (.5 if i % 2 else 0)
                q0, q1 = j / count, (j + way * .5) / count
                if not (0 <= q0 <= 1 and 0 <= q1 <= 1):
                    continue
                a0, a1 = (edge(r, 1) + (edge(r, 0) - edge(r, 1)) * q for r, q in ((r0, q0), (r1, q1)))
                rib(m, polar(a0, r0, height(r0, .45)), polar(a1, r1, height(r1, .45)), .16, .55)
        ks = np.linspace(0, 1, count + 1)
        if i % 2 == 0:
            for q0, q1 in zip(ks, ks[1:]):
                a0, a1 = (edge(r0, 1) + (edge(r0, 0) - edge(r0, 1)) * q for q in (q0, q1))
                rib(m, polar(a0, r0, height(r0, .45)), polar(a1, r0, height(r0, .45)), .16, .5)


def rib(m, a, b, wide, deep):
    """A rib that hangs from the roof: two sides that meet in an edge below."""
    side = np.cross(b - a, UP)
    side *= wide / np.linalg.norm(side)
    down = np.array([0, -deep, 0])
    for w in (side, -side):
        quad(m, "white", a + w, b + w, b + down, a + down, w + DOWN * .1)


# The suburban shed and the buildings beside it

WEST_FOOT, WEST_END = np.array([-61.2, 18.8]), np.array([-32.9, 133.5])
ALONG = (WEST_END - WEST_FOOT) / np.linalg.norm(WEST_END - WEST_FOOT)
ACROSS = np.array([ALONG[1], -ALONG[0]])
WIDTH, FIRST, LAST, BAYS = 20.3, 12, 117.2, 11


def sub(off, along):
    return tuple(WEST_FOOT + ACROSS * off + ALONG * along)


def suburban(m, far):
    """The low shed for the local trains: eleven ridges across the tracks, with hips at both ends."""
    step = (LAST - FIRST) / BAYS
    low, high = 10.1, 12.3
    for k in range(BAYS):
        s0, s1 = FIRST + k * step, FIRST + (k + 1) * step
        sm = (s0 + s1) / 2
        c = [p3(*sub(o, a), low) for o, a in ((0, s0), (WIDTH, s0), (WIDTH, s1), (0, s1))]
        r = [p3(*sub(o, sm), high) for o in (4.6, WIDTH - 4.6)]
        for shift, way, name in ((0, UP, "steel"), (-.3, DOWN, "white"))[:1 if far else 2]:
            q, t = [x + [0, shift, 0] for x in c], [x + [0, shift, 0] for x in r]
            quad(m, name, q[0], q[1], t[1], t[0], way), quad(m, name, q[2], q[3], t[0], t[1], way)
            for tri in ((q[1], q[2], t[1]), (q[3], q[0], t[0])):
                tri = np.array(tri)
                m.add(name, [tri if np.dot(np.cross(tri[1] - tri[0], tri[2] - tri[0]), way) > 0 else tri[::-1]])
        # Glass beside every ridge.
        lift = np.array([0, .07, 0])
        for a, b in ((c[0], c[1]), (c[3], c[2])):
            p = [r[0] + (a - r[0]) * .08, r[1] + (b - r[1]) * .08, r[1] + (b - r[1]) * .55, r[0] + (a - r[0]) * .55]
            quad(m, "glass", *(x + lift for x in p), UP)
        if not far:
            f = Front(m, at(*sub(0, s0)), at(*sub(0, s1)), at(*sub(5, sm)))
            f.box("brick", 0, .7, BASE, 9.8, 0, .2, (0, 1, 4))
            bar(m, "steel", p3(*sub(WIDTH / 2, s0), PLATFORM), p3(*sub(WIDTH / 2, s0), low - .6), .3, 6)
            bar(m, "steel", p3(*sub(0, s0), low - .75), p3(*sub(WIDTH, s0), low - .75), .2, 4, .5)
    # The long walls, the beam at the north end and the floor.
    slab(m, "brick", [sub(o, a) for o, a in ((0, 0), (.6, 0), (.6, LAST), (0, LAST))], BASE, low + .2, "stone")
    slab(m, "brick", [sub(o, a) for o, a in ((WIDTH, 22), (WIDTH + .6, 22), (WIDTH + .6, LAST - 3), (WIDTH, LAST - 3))], BASE, low + .3, "stone")
    slab(m, "steel", [sub(o, a) for o, a in ((0, LAST - .5), (WIDTH, LAST - .5), (WIDTH, LAST), (0, LAST))], 8, low + .1, None, None if far else "steel")
    start = 34
    beds = [(4.2, 8), (12.2, 16)]
    floors = [(.5, 4.2), (8, 12.2), (16, WIDTH + .1)]
    slab(m, "floor", [sub(o, a) for o, a in ((.5, 21), (WIDTH, 21), (WIDTH, start), (.5, start))], BASE, PLATFORM)
    for a, b in floors:
        slab(m, "stone", [sub(o, q) for o, q in ((a, start), (b, start), (b, LAST), (a, LAST))], BASE, PLATFORM, "floor")
        for o in (a, b):
            if not far and 1 < o < WIDTH:
                inner = o + (.35 if o == a else -.35)
                cover(m, "white", s.Polygon([sub(*q) for q in ((o, start), (inner, start), (inner, LAST), (o, LAST))]), PLATFORM + .03)
    # The map's own platforms and ballast go on about .5 m lower. That is too low for a wall to stop people and too high for a
    # step, so they got in below the floor. A step halfway lets them walk up.
    for a, b, z in [(a, b, PLATFORM) for a, b in floors] + [(a, b, 1.15) for a, b in beds] if far else ():
        quad(m, "floor", *(p3(*sub(o, q), z - .26) for o, q in ((a, LAST), (b, LAST), (b, LAST + .7), (a, LAST + .7))), UP)
    for a, b in beds:
        slab(m, "dark", [sub(o, q) for o, q in ((a, start), (b, start), (b, LAST), (a, LAST))], BASE, 1.15)
        if not far:
            for q in ((a + b) / 2 - .72, (a + b) / 2 + .72):
                slab(m, "metal", [sub(o, t) for o, t in ((q - .06, start + 2), (q + .06, start + 2), (q + .06, LAST), (q - .06, LAST))], 1.15, 1.27)
            slab(m, "white", [sub(o, t) for o, t in ((a + .5, start + 1.4), (b - .5, start + 1.4), (b - .5, start + 1.8), (a + .5, start + 1.8))], 1.15, 2.5)


def between(m, far):
    """The low roofs between the concourse and the shed, the old parcels office and the wedge north of it."""
    ring = s.Point(CENTRE).buffer(74.1, quad_segs=5 if far else 16)
    floor = s.Point(CENTRE).buffer(65.7, quad_segs=5 if far else 16)
    link = s.Polygon([sub(0, -9), sub(0, 21.2), sub(WIDTH + .3, 21.2), (-26.5, 35), (-26.4, 8), (-40, 0)])
    roof = link.difference(ring).intersection(s.box(-62, 0, -26.4, 60))
    for part in s.get_parts(roof):
        if part.area > 5:
            m.prism("steel", [at(*q) for q in part.exterior.coords[:-1]], 7.2, 7.7)
            cover(m, "white", part, 7.2, False)
    # The floor under them rises to the platforms.
    rise = lambda u, v: float(np.interp(np.dot(np.array([u, v]) - WEST_FOOT, ALONG), [8, 21], [HALL, PLATFORM]))
    cover(m, "floor", link.difference(floor).segmentize(20 if far else 6), rise)
    # A wall closes the gap between the shed and the parcels office.
    f = Front(m, at(*sub(WIDTH + .3, 21.2)), at(-26.5, 35), at(-30, 10))
    flat(f, "brick", 0, f.length, BASE, 7.2, 0)
    f = Front(m, at(*sub(0, -7)), at(*sub(0, FIRST)), at(*sub(5, 0)))
    flat(f, "brick", 0, f.length, BASE, 7.7, .02)
    # The parcels office: a hipped roof with a flat top and a glass lantern.
    yard = [(-33, 35), (-11.7, 35), (-11.7, 70.5), sub(WIDTH + .7, 58)]
    inner = [(-25, 41), (-14, 41), (-14, 66), (-21, 66)]
    slab(m, "brick", yard, BASE, 11.2, "steel")
    for k in range(4):
        a, b, c, d = yard[k], yard[(k + 1) % 4], inner[(k + 1) % 4], inner[k]
        quad(m, "steel", p3(*a, 11.2), p3(*b, 11.2), p3(*c, 14.6), p3(*d, 14.6), UP)
    if far:                                                 # without the hidden sides
        cover(m, "steel", s.Polygon(inner), 14.6)
    else:
        slab(m, "steel", inner, 14, 14.6)
    box(m, "glass", -23, -15.6, 43, 60, 14.6, 15.7)
    wedge = [sub(WIDTH + .6, 56), (-11.7, 70.4), (-11.7, 121), sub(WIDTH + .6, 104)]
    slab(m, "brick", wedge, BASE, 13.1, "steel")
    slab(m, "brick", [(-11.75, 35), (-10.35, 35), (-10.35, END), (-11.75, END)], BASE, 15.4, "stone")
    if not far:
        for v in np.arange(74, 118, 7):
            box(m, "glass", -15.5, -13.2, v, v + 3.5, 13.1, 13.9, "glass")


def build(far):
    m = Model(MATERIALS)
    for part in (barrels, arcade, tracks, facade, offices_east, offices_west, concourse, suburban, between):
        part(m, far)
    for parts in m.tris.values():
        for t in parts:
            t[..., 1] += LIFT
    return m


here = Path(__file__)
build(False).save(here.with_suffix(".glb"))
build(True).save(here.with_name(here.stem + "-far.glb"))
