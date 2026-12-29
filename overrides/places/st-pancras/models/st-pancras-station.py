"""St Pancras station: the pointed train shed of 1868, the long flat roof to the north of it, and the blocks beside it.

All plans are in a frame that lies along the shed. u runs across it to the east and v along it to the north, both in metres
from the inner corner of the hotel in OSM. Heights are above the street. The survey gives the curve and the ridge of the
shed, the teeth of the long roof (one every 3.748 m), all other roofs, and, beyond the end of the roof, the place and level
of every track and platform. The photos give the glass, the ribs, the screens and the walls. st-pancras-inside.py has what
stands on the platforms and the whole level of the street below them."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

BRICK, STONE, GLASS, CLEAR, SLATE, BLUE, STEEL, DARK = "brick", "stone", "glass", "clear", "slate", "blue", "steel", "dark"
MATERIALS = {BRICK: (0x85503F, 0, .85), STONE: (0xCFC2A4, 0, .85), GLASS: (0x6F858C, .1, .15), CLEAR: (0xCFE0E2, 0, .1),
             SLATE: (0x686E72, .1, .7), BLUE: (0x7E9FB6, .2, .5), STEEL: (0xD9DBD8, .15, .5), DARK: (0x635D54, 0, .95), "roof:far": (0x9DA9B1, .2, .45)}
CORNER = np.array([68.89, -223.64])
V = np.array([-.45716537, .88938171])
U = np.array([V[1], -V[0]])

DECK, BED, STREET = 7.05, 5.85, .45        # platforms, ballast and the floor of the street level
SHED, NORTH = 209, 444.3                    # the ends of the shed and of the long roof
RIB = 8.94                                  # from one rib to the next, 29 feet 4 inches
WEST, EAST = 1.9, 76.8                      # the inner walls of the shed
RIDGE = 39.3
# Half of the roof, from the gutter to the ridge. The outer skin, and the two chords of a rib below it.
SKIN = [(4.6, 18.9), (8, 20.7), (12, 24.7), (16.2, 28.6), (20.5, 31.3), (26, 34.0), (32.5, 36.2), (RIDGE, 37.3)]
UPPER = [(2.2, DECK), (2.5, 11), (3.4, 15), (4.8, 18.2), (8.2, 20.3), (12.3, 24.3), (16.5, 28.2), (20.8, 30.9), (26.2, 33.5), (32.6, 35.7), (RIDGE, 36.8)]
LOWER = [(3.4, DECK), (3.9, 10.6), (5, 14.2), (6.8, 17.2), (9.8, 20.0), (13.8, 23.4), (17.9, 26.8), (21.8, 29.3), (26.9, 31.8), (33, 34), (RIDGE, 35)]
# The outer line of the station on the east side, and the sides of the long roof.
STREET_WALL = [(82.35, -2.4), (82.45, 30.6), (83.6, 100.5), (82.45, 136.5), (81.4, 178.1), (81.4, 190.1), (82.2, 213.2)]
LEFT, RIGHT = -7.8, 99.2
# The beds of the tracks: from, to, where they begin, and the middle of each track. The first four tracks are those of the
# Midland trains, which end north of the shed in OSM and in the photos.
BEDS = [(-4.7, -1.9, 252, [-3.3]), (5.9, 9.5, 252, [7.7]), (19.4, 26, 252, [21.1, 24.4]), (35.4, 42, 26, [37.1, 40.4]),
        (51.1, 57.7, 26, [52.7, 56]), (67.1, 70.8, 252, [69]), (83, 89, 252, [84.5, 87.6])]
# The two halls that are open from the street to the roof, and the passage below the tracks.
HALLS = [(-7.6, 4, 211.5, 232), (76, 98.9, 213.6, 232)]
PASSAGE = (214.5, 231)
UNDER = 5.4                                 # the ceiling of the street level
# The openings in the platforms above the arcade, from OSM: four long ones, and the one of the southeastern escalators.
VOIDS = [(15.8, 27.9, 14.1, 43.2), (16, 28.2, 54.6, 97.1), (16.5, 28.5, 108.5, 151.1), (16.8, 28.9, 162.5, 201), (84.8, 95.7, 235.8, 246.7)]
LANDING = (20.9, 23.3, 54.6, 56)            # the top of the stair in the second one
EXITS = (51.7, 57.9, 14.4, 23.5)            # the escalators down from the trains to the continent
# Ways through the outer walls at the level of the street: the middle of an arch or a door, and half its width.
EAST_ARCHES = ((1, 15), (2, 0))             # the part of the wall to Pancras Road and the number of the arch in it
WEST_ARCHES = (0, 4)                        # the arches of the low block on Midland Road
ROAD = (341.6, 350.8, 5.2)                  # the coach road below the platforms
NORTH_DOOR = (268.7, 272.1, 3.2)            # the door to Pancras Road in the north
TOOTH, TEETH = 3.748, (234.2, 443.6)


def P(u, v, h):
    e = CORNER + u * U + v * V
    return np.array([e[0], h, -e[1]])


def plan(u, v):
    return CORNER + u * U + v * V


def way(u, v, h=0):
    e = u * U + v * V
    return np.array([e[0], h, -e[1]])


def quad(m, name, a, b, c, d, out):
    """A face with four corners that looks the given way, as (u, v, h)."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), way(*out)) > 0 else f[:, ::-1])


def box(m, name, u0, u1, v0, v1, h0, h1, skip=()):
    """Faces: bottom, top, south, east, north, west."""
    c = [P(u, v, h) for h in (h0, h1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    m.hexa(name, c, skip)


def flat(m, name, shape, h, up=True):
    """A level face from a shape in u and v."""
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)) if shape.geom_type == "Polygon" else \
            [t for part in s.get_parts(shape) for t in s.get_parts(s.constrained_delaunay_triangles(part))]:
        c = [P(*q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
        m.add(name, [c if up else c[::-1]])


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def mirror(half):
    return half + [(2 * RIDGE - u, h) for u, h in half[-2::-1]]


def pointed(c, half, h0, h1, steps=3, sharp=1.7):
    """The outline of an opening with a pointed head. sharp is the radius of its two arcs as a share of half its width."""
    r = sharp * half
    rise = np.sqrt(r * r - (r - half) ** 2)
    top = np.arccos((r - half) / r)
    t = np.linspace(0, top, steps + 1)
    right = [(c + half - r + r * np.cos(a), h1 - rise + r * np.sin(a)) for a in t]
    left = [(2 * c - x, y) for x, y in right[-2::-1]]
    return s.Polygon([(c - half, h0), (c + half, h0), *right, *left])


def facade(m, a, b, inside, h0, h1, openings, name=BRICK, deep=.35, trim=.32, glass=GLASS, free=()):
    """A wall between two points of the plan, with openings that have a pale band round their heads. The free ones have no glass."""
    f = Front(m, plan(*a), plan(*b), plan(*inside))
    f.relief(name, s.box(0, h0, f.length, h1).difference(s.union_all(openings)) if openings else s.box(0, h0, f.length, h1), 0, 0, "none")
    for k, o in enumerate(openings):
        if k not in free:
            f.relief(glass, o, -deep, -deep, "none")
        f.reveal(name, o, -deep)
        x0, y0, x1, y1 = o.bounds
        head = o.buffer(trim, join_style="mitre").difference(o).intersection(s.box(x0 - 9, y1 - (x1 - x0) * .85, x1 + 9, y1 + 9))
        f.relief(STONE, head, .05, .05, "none")
        c = (x0 + x1) / 2
        if k not in free:
            f.relief(STONE, s.box(c - .09, y0, c + .09, y1 - .2), -deep + .08, -deep + .08, "none")
    return f


def shed_roof(m):
    """The skin of the arch. The middle is glass under white covers, one every quarter of a bay. The sides are slate."""
    skin, start = mirror(SKIN), 9
    n = len(skin) - 1
    edge = len(SKIN) - 5                    # the segments of slate on each side
    for i, ((u0, h0), (u1, h1)) in enumerate(zip(skin, skin[1:])):
        up = (-(h1 - h0), 0, u1 - u0)
        down = tuple(-x for x in up)
        slate = i < edge or i >= n - edge
        a, b, c, d = P(u0, start, h0), P(u1, start, h1), P(u1, SHED, h1), P(u0, SHED, h0)
        quad(m, SLATE if slate else GLASS, a, b, c, d, up)
        low = np.array([0, .25 if slate else .02, 0])
        quad(m, STONE if slate else CLEAR, a - low, b - low, c - low, d - low, down)
        if slate:
            continue
        for k in range(round((SHED - start) / (RIB / 4))):
            v = start + .3 + k * RIB / 4
            p, q = np.array([P(u0, v, h0), P(u0, v + .3, h0 + .38), P(u0, v + .6, h0)]), np.array([P(u1, v, h1), P(u1, v + .3, h1 + .38), P(u1, v + .6, h1)])
            quad(m, STEEL, p[0], q[0], q[1], p[1], (0, -1, .5))
            quad(m, STEEL, p[1], q[1], q[2], p[2], (0, 1, .5))
            quad(m, BLUE, *(x - [0, .06, 0] for x in (p[0], q[0], q[2], p[2])), down)
    # The lower roofs between the arch and the outer walls. On the west side it is only a gutter.
    quad(m, SLATE, P(-.4, 0, 17.3), P(4.6, 0, 18.9), P(4.6, SHED, 18.9), P(-.4, SHED, 17.3), (0, 0, 1))
    quad(m, STONE, P(-.4, 0, 17.2), P(4.6, 0, 18.7), P(4.6, SHED, 18.7), P(-.4, SHED, 17.2), (0, 0, -1))
    quad(m, STONE, P(74, 0, 18.7), P(82, 0, 13.2), P(82, SHED, 13.2), P(74, SHED, 18.7), (0, 0, -1))
    # The glass roof between the shed and the hotel.
    quad(m, GLASS, P(-.4, -3, 18.2), P(EAST + 1, -3, 18.2), P(EAST + 1, start, 18.2), P(-.4, start, 18.2), (0, 0, 1))
    quad(m, STEEL, P(-.4, -3, 17.9), P(EAST + 1, -3, 17.9), P(EAST + 1, start, 17.9), P(-.4, start, 17.9), (0, 0, -1))


def ribs(m):
    upper, lower = mirror(UPPER), mirror(LOWER)
    for k in range(23):
        v = 9.4 + k * (SHED - .8 - 9.4) / 22
        for i in range(len(upper) - 1):
            a, b, c, d = lower[i], lower[i + 1], upper[i], upper[i + 1]
            down = (b[1] - a[1], 0, a[0] - b[0])
            w = .24
            quad(m, BLUE, P(a[0], v - w, a[1]), P(b[0], v - w, b[1]), P(b[0], v + w, b[1]), P(a[0], v + w, a[1]), down)
            for side in (-1, 1):
                out = (0, side, 0)
                x = v + side * w
                t = .3 / max(.3, np.hypot(c[0] - a[0], c[1] - a[1]))
                e, f = np.array(a) + t * (np.array(c) - a), np.array(b) + t * (np.array(d) - b)
                quad(m, BLUE, P(a[0], x, a[1]), P(b[0], x, b[1]), P(f[0], x, f[1]), P(e[0], x, e[1]), out)
                e, f = np.array(c) - t * (np.array(c) - a), np.array(d) - t * (np.array(d) - b)
                quad(m, BLUE, P(c[0], x, c[1]), P(d[0], x, d[1]), P(f[0], x, f[1]), P(e[0], x, e[1]), out)
                # One brace in each part, seen from both ends of the shed.
                p, q = (a, d) if i % 2 else (c, b)
                g = np.array([-(q[1] - p[1]), q[0] - p[0]]) / np.hypot(q[0] - p[0], q[1] - p[1]) * .11
                quad(m, BLUE, P(p[0] - g[0], v, p[1] - g[1]), P(q[0] - g[0], v, q[1] - g[1]), P(q[0] + g[0], v, q[1] + g[1]), P(p[0] + g[0], v, p[1] + g[1]), out)
    for i in (4, 6, 7, 8, 9, 10):           # the long beams from rib to rib
        for u, h in {upper[i], upper[-1 - i]}:
            bar(m, BLUE, P(u, 9.4, h - .6), P(u, SHED - .8, h - .6), .26)


def below(half, h):
    """Where the skin of the roof stands at a height, on the west side."""
    return np.interp(h, [y for _, y in half], [x for x, _ in half])


def screen(m, v, out, bottom, clock):
    """The glazed end of the shed. It hangs in the arch and leaves the space below it open."""
    arch = mirror(SKIN)
    shape = s.Polygon([(u, h - .15) for u, h in arch] + [(arch[-1][0], bottom), (arch[0][0], bottom)])
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        for name, side in ((GLASS, out), (CLEAR, -out)):
            f = [P(u, v + side * .02, h) for u, h in c]
            m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(0, side)) > 0 else f[::-1]])
    top = lambda u: np.interp(u, *zip(*arch)) - .2
    for u in np.arange(RIDGE - 32, RIDGE + 33, 4):
        if top(u) - bottom > .8:
            bar(m, BLUE, P(u, v, bottom), P(u, v, top(u)), .34)
    for h in (bottom, 20.6, 24.4, 28.2, 32):
        u = below(SKIN, h + .3)
        bar(m, BLUE, P(u, v, h), P(2 * RIDGE - u, v, h), .7 if h == bottom else .3)
    for (u0, h0), (u1, h1) in zip(arch, arch[1:]):
        bar(m, BLUE, P(u0, v, h0 - .5), P(u1, v, h1 - .5), .5)
    if clock:
        x = v - out * .35
        turn = np.arange(20) * 2 * np.pi / 20
        for name, r, dep in ((STONE, 2.25, 0), (STEEL, 1.95, .06)):
            for a, b in zip(turn, np.roll(turn, -1)):
                f = [P(RIDGE, x - out * dep, 23.2), P(RIDGE + r * np.cos(a), x - out * dep, 23.2 + r * np.sin(a)), P(RIDGE + r * np.cos(b), x - out * dep, 23.2 + r * np.sin(b))]
                m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(0, -out)) > 0 else f[::-1]])
        y = x - out * .12
        for k in range(12):
            a = k * np.pi / 6
            bar(m, DARK, P(RIDGE + 1.5 * np.cos(a), y, 23.2 + 1.5 * np.sin(a)), P(RIDGE + 1.85 * np.cos(a), y, 23.2 + 1.85 * np.sin(a)), .12)
        for a, r in ((.35, 1.05), (1.9, 1.6)):
            bar(m, DARK, P(RIDGE, y, 23.2), P(RIDGE + r * np.cos(a), y, 23.2 + r * np.sin(a)), .14)


def shed_walls(m):
    end = SHED - 5
    for u, side in ((WEST, 1), (EAST, -1)):
        n = 22
        openings = [pointed((k + q) * end / n, 1.35, DECK + 1.4, 14.2, 3) for k in range(n) for q in (.27, .73)]
        f = facade(m, (u, 0), (u, end), (u - side * 5, 50), DECK - 1.3, 18.8, openings, glass=DARK, deep=.25)
        for h in (DECK + 1, 14.9):
            f.relief(STONE, s.box(0, h, f.length, h + .25), .06, .06, "none")
        quad(m, BRICK, P(u, -3.05, DECK - 1.3), P(u, 0, DECK - 1.3), P(u, 0, 18.8), P(u, -3.05, 18.8), (side, 0))     # up to the hotel
    # The wall to Pancras Road, with its two rows of arches, and the slates behind it.
    corners = STREET_WALL
    for i, (a, b) in enumerate(zip(corners, corners[1:])):
        L = np.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, round(L / (RIB / 2)))
        doors = [k for j, k in EAST_ARCHES if j == i]
        openings = [pointed((k + .5) * L / n, 1.4, -.62 if k in doors else .5, 5.3, 3, 1.35) for k in range(n)] + [pointed((k + .5) * L / n, 1.15, 7.4, 11, 3) for k in range(n)]
        f = facade(m, a, b, (40, 100), -3.2, 12.4, openings, free=doors)
        for h, t, d in ((6.1, .3, .12), (11.6, .25, .1), (12.2, .45, .3)):
            f.box(STONE, 0, f.length, h, h + t, 0, d, (4,))
        for k in range(0, n + 1, 2):
            f.box(BRICK, max(0, k * L / n - .45), min(L, k * L / n + .45), -3.2, 13.6, 0, .28, (0, 4))
        quad(m, SLATE, P(74, a[1], 18.9), P(*a, 12.6), P(*b, 12.6), P(74, b[1], 18.9), (.3, 0, 1))
    for k in range(23):                     # brick stacks on the slates, one for each rib
        v = 10 + k * 8.95
        box(m, BRICK, 77.6, 79.3, v - .5, v + .5, 15, 20.6, (0,))
        box(m, STONE, 77.45, 79.45, v - .65, v + .65, 20.6, 20.95)
    # The brick piers at the north corners of the shed.
    for u0, u1 in ((-.6, 4.3), (77, 82.2)):
        box(m, BRICK, u0, u1, SHED - 5, SHED + 2.4, -3.2, 20.2, (0,))
        box(m, STONE, u0 - .2, u1 + .2, SHED - 5.2, SHED + 2.6, 20.2, 20.8)
        for h in (6.1, 12.1, 15.4):
            box(m, STONE, u0 - .1, u1 + .1, SHED - 5.1, SHED + 2.5, h, h + .3)
    # The white boards with their points on the north gable.
    arch = mirror(SKIN)
    for (u0, h0), (u1, h1) in zip(arch, arch[1:]):
        c = [P(u, v, h) for h, u, v in ((h0 - .5, u0, SHED), (h1 - .5, u1, SHED), (h1 - .5, u1, SHED + .35), (h0 - .5, u0, SHED + .35),
                                       (h0 + .75, u0, SHED), (h1 + .75, u1, SHED), (h1 + .75, u1, SHED + .35), (h0 + .75, u0, SHED + .35))]
        m.hexa(STEEL, c)
        for k in range(3):
            q = (k + .5) / 3
            u, h = u0 + (u1 - u0) * q, h0 + (h1 - h0) * q + .7
            base = [P(u + x, SHED + .17 + y, h) for x, y in ((-.22, -.22), (.22, -.22), (.22, .22), (-.22, .22))]
            for a, b in zip(base, base[1:] + base[:1]):
                m.add(STEEL, [[a, b, P(u, SHED + .17, h + 1.5)]])


def long_roof(m, detail=True):
    """The flat roof of 2007. Each tooth is a long metal slope with a steep pane that looks north."""
    (a, b), n = TEETH, round((TEETH[1] - TEETH[0]) / TOOTH)
    n = n if detail else 28
    step = (b - a) / n
    lines = [LEFT + 1.8, 28.7, 30, 63.4, 64.8, RIGHT - 2.3] if detail else [LEFT, RIGHT]
    for k in range(n):
        v0, v1, v2 = a + k * step, a + k * step + step * .7, a + (k + 1) * step
        for u0, u1 in zip(lines[::2], lines[1::2]) if not detail else ((lines[0], lines[1]), (lines[2], lines[3]), (lines[4], lines[5])):
            half, mid = v0 + (v1 - v0) * .42, 17.25 + 1.6 * .42      # a pale strip below a dark one, as in photo 09
            quad(m, STEEL, P(u0, v0, 17.25), P(u1, v0, 17.25), P(u1, half, mid), P(u0, half, mid), (0, -.4, 1))
            quad(m, SLATE, P(u0, half, mid), P(u1, half, mid), P(u1, v1, 18.85), P(u0, v1, 18.85), (0, -.4, 1))
            quad(m, GLASS, P(u0, v1, 18.85), P(u1, v1, 18.85), P(u1, v2, 17.25), P(u0, v2, 17.25), (0, 1, .5))
            if detail:
                quad(m, STEEL, P(u0, v0, 17.15), P(u1, v0, 17.15), P(u1, v1, 18.75), P(u0, v1, 18.75), (0, .4, -1))
                quad(m, CLEAR, P(u0, v1, 18.75), P(u1, v1, 18.75), P(u1, v2, 17.15), P(u0, v2, 17.15), (0, -1, -.5))
                for u in np.arange(u0 + 3, u1 - 1, 5.6):        # glazing bars of the panes
                    quad(m, STEEL, P(u, v1, 18.88), P(u + .2, v1, 18.88), P(u + .2, v2, 17.28), P(u, v2, 17.28), (0, 1, .5))
                bar(m, STEEL, P(u0, v2, 17.1), P(u1, v2, 17.1), .3)
    # The low roof over the entrances, of pale panels in shallow folds.
    start = SHED + 2.4
    folds = 3 if detail else 1
    for k in range(folds):
        v0, v2 = start + (a - start) * k / folds, start + (a - start) * (k + 1) / folds
        v1 = (v0 + v2) / 2
        u0, u1 = LEFT + 1, RIGHT - 1
        for p, q, x, y in ((v0, v1, 17.2, 17.6), (v1, v2, 17.6, 17.2)):
            quad(m, STEEL, P(u0, p, x), P(u1, p, x), P(u1, q, y), P(u0, q, y), (0, 0, 1))
            quad(m, STEEL, P(u0, p, x - .2), P(u1, p, x - .2), P(u1, q, y - .2), P(u0, q, y - .2), (0, 0, -1))
    # The deep white edge all round, and the two lines of gutters.
    low = 16.4
    edges = [(LEFT, LEFT + 1.8, start, NORTH), (RIGHT - 2.3, RIGHT, SHED + 4.6, NORTH), (LEFT, RIGHT, TEETH[1], NORTH)]
    for u0, u1, v0, v1 in edges:
        box(m, STEEL, u0, u1, v0, v1, low, 19)
    if detail:
        for u0, u1 in ((28.7, 30), (63.4, 64.8)):
            box(m, STEEL, u0, u1, start, TEETH[1], 15.7, 18.9)
            for k in range(14):
                u, v = (u0 + u1) / 2, start + 5 + k * 16.5
                bar(m, STEEL, P(u, v, DECK), P(u, v, 15.8), .9, 8)
        for u in (LEFT + .9, RIGHT - 1):
            for k in range(8 if u < 0 else 14):
                v = NORTH - 1.5 - k * 15
                bar(m, STEEL, P(u, v, -1 if u > 0 else DECK), P(u, v, low + .1), .8, 8)


def tracks(m, detail=True):
    # In the north the platforms reach the long walls, which are not quite parallel.
    west, east = -8.35, 101.15
    deck = s.union_all([s.box(WEST, -3, EAST, SHED), s.box(LEFT + .3, SHED, RIGHT - .3, NORTH),
                        s.Polygon([(LEFT + .05, 232), (RIGHT, 232), (east, NORTH), (west, NORTH)])])
    wells = s.union_all([s.box(u0 - 1, v0 - 3, u1, v1) if u0 < 0 else s.box(u0, v0 - 6, u1 + 1, v1) for u0, u1, v0, v1 in HALLS])
    hole = lambda u0, u1, v0, v1: s.box(u0, v0, u1, v1)
    wells = wells.union(s.union_all([hole(*q) for q in VOIDS]).difference(hole(*LANDING)))
    if detail:
        wells = wells.union(hole(*EXITS))
    beds = [s.box(u0, v0, u1, NORTH) for u0, u1, v0, _ in BEDS]
    flat(m, STONE, deck.difference(wells).difference(s.union_all(beds)), DECK)
    for (u0, u1, v0, middles), bed in zip(BEDS, beds):
        flat(m, DARK, bed, BED)
        quad(m, DARK, P(u0, v0, BED), P(u0, NORTH, BED), P(u0, NORTH, DECK), P(u0, v0, DECK), (1, 0))
        quad(m, DARK, P(u1, v0, BED), P(u1, NORTH, BED), P(u1, NORTH, DECK), P(u1, v0, DECK), (-1, 0))
        quad(m, DARK, P(u0, v0, BED), P(u1, v0, BED), P(u1, v0, DECK), P(u0, v0, DECK), (0, 1))
        if not detail:
            continue
        for u in (u0 - .75, u1 + .35):      # the pale line along the edge
            quad(m, STEEL, P(u, v0, DECK + .015), P(u + .4, v0, DECK + .015), P(u + .4, NORTH, DECK + .015), P(u, NORTH, DECK + .015), (0, 0, 1))
        for c in middles:
            for r in (-.78, .66):
                box(m, STEEL, c + r, c + r + .12, v0 + 1.5, NORTH, BED, BED + .16, (0, 2, 4))
            box(m, STEEL, c - 1.2, c + 1.2, v0 + .9, v0 + 1.5, BED + .5, BED + 1.15)
            for r in (-.8, .8):
                box(m, DARK, c + r - .15, c + r + .15, v0 + .9, v0 + 2.2, BED, BED + 1, (0,))
    # The end of the deck, where the trains leave.
    front = [(west, DECK)]
    for u0, u1, _, _ in BEDS:
        front += [(u0, DECK), (u0, BED), (u1, BED), (u1, DECK)]
    front += [(east, DECK)]
    for (u0, h0), (u1, h1) in zip(front, front[1:]):
        if u1 > u0:
            quad(m, DARK, P(u0, NORTH, -3.2), P(u1, NORTH, -3.2), P(u1, NORTH, h1), P(u0, NORTH, h0), (0, 1))


def stairs(m, u0, u1, v0, v1, detail=True):
    """A stair from the street up to the platforms. It climbs to the north."""
    n = 40 if detail else 1
    rise, tread = (DECK - STREET) / n, (v1 - v0) / n
    for k in range(n):
        v, h = v0 + k * tread, STREET + k * rise
        if detail:
            quad(m, STONE, P(u0, v, h), P(u1, v, h), P(u1, v, h + rise), P(u0, v, h + rise), (0, -1))
            quad(m, STONE, P(u0, v, h + rise), P(u1, v, h + rise), P(u1, v + tread, h + rise), P(u0, v + tread, h + rise), (0, 0, 1))
        else:
            quad(m, STONE, P(u0, v0, STREET), P(u1, v0, STREET), P(u1, v1, DECK), P(u0, v1, DECK), (0, -1, 1))
    for u, side in ((u0, -1), (u1, 1)):
        f = np.array([P(u, v0, STREET), P(u, v1, STREET), P(u, v1, DECK)])
        m.add(STEEL, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(side, 0)) > 0 else f[::-1]])
        if detail:
            for o in (-1, 1):
                quad(m, CLEAR, P(u, v0, STREET), P(u, v1, DECK), P(u, v1, DECK + 1.1), P(u, v0, STREET + 1.1), (o, 0))
            bar(m, STEEL, P(u, v0, STREET + 1.1), P(u, v1, DECK + 1.1), .1)


# The glass of the east hall, and the shares between which it is open. At their corner stands the gate of the Underground, for
# which the last metres are open too.
EAST_GLASS = [((82.4, 213.5), (99, 213.5), (0, -1), (.2, .8), .87), ((99.1, 213.5), (99.3, 232), (1, 0), (.24, .74), .115)]


def panes(doors, free, h1):
    """The parts of a glass wall: from, to, foot and top."""
    first = free if free and free < .5 else 0
    last = free if free and free > .5 else 1
    return [(0, 1, 3.2, h1), (first, doors[0], -1, 3.2), (doors[1], last, -1, 3.2)]


def glazed(m, a, b, out, doors, free=None, h1=16.4):
    """A tall glass wall in a steel grid. Between the two shares in doors it is open up to 3.2 m, and also from free to its near end."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.hypot(*(b - a))
    at = lambda q, h: P(*(a + (b - a) * q), h)
    parts = panes(doors, free, h1)
    for q0, q1, y0, y1 in parts:
        for sign in (1, -1):
            quad(m, CLEAR, at(q0, y0), at(q1, y0), at(q1, y1), at(q0, y1), (out[0] * sign, out[1] * sign))
    n = max(2, round(L / 3.7))
    for k in range(n + 1):
        q = k / n
        bar(m, STEEL, at(q, 3.2 if not any(q0 <= q <= q1 for q0, q1, *_ in parts[1:]) else -1), at(q, h1), .22)
    for q in (*doors, *([free] if free else [])):
        bar(m, STEEL, at(q, -1), at(q, 3.2), .22)
    for h in (3.2, 5.6, 7.1, 9.4, 11.7):
        bar(m, STEEL, at(0, h), at(1, h), .5 if h == 3.2 else .2)


def hall_floor(m, u0, u1, v0, v1):
    """The floor of a hall. It drops a little at the doors, to meet the pavement."""
    if u0 > 0:                              # the wall between the east hall and the pier of the shed
        for o in (-1, 1):
            quad(m, STONE, P(u0, v0 - .05, -3.2), P(82.4, v0 - .1, -3.2), P(82.4, v0 - .1, DECK), P(u0, v0 - .05, DECK), (0, o))
    low, w = .27, 2.5
    if u0 < 0:
        a, b, c = P(u0 - .4, v0, low), P(u0 - .4, v1, low), [P(u0 + w, v, STREET) for v in (v1, v0)]
        quad(m, STONE, a, b, *c, (0, 0, 1))
        flat(m, STONE, s.box(u0 + w, v0, u1 + .4, v1), STREET)
        return
    # This one has doors on its south and on its east side.
    e, x, y = u1 + .4, u1 - w, v0 + w
    flat(m, STONE, s.box(u0, y, x, v1), STREET)
    quad(m, STONE, P(u0, v0, low), P(e, v0, low), P(x, y, STREET), P(u0, y, STREET), (0, 0, 1))
    quad(m, STONE, P(e, v0, low), P(e, v1, low), P(x, v1, STREET), P(x, y, STREET), (0, 0, 1))


def halls(m):
    for u0, u1, v0, v1 in HALLS:
        west = u0 < 0
        v0 = v0 - 3 if west else v0
        hall_floor(m, u0, u1, v0, v1)
        # The edge of the platforms above, with a glass rail. Below it the east hall runs on to the escalators.
        quad(m, STEEL, P(u0, v1, UNDER), P(u1, v1, UNDER), P(u1, v1, DECK), P(u0, v1, DECK), (0, -1))
        u, side = (u1, -1) if west else (u0, 1)
        quad(m, STEEL, P(u, v0, UNDER), P(u, v1, UNDER), P(u, v1, DECK), P(u, v0, DECK), (side, 0))
        for x, y in ((v0, PASSAGE[0]), (PASSAGE[1], v1)):
            quad(m, STONE, P(u, x, STREET), P(u, y, STREET), P(u, y, UNDER), P(u, x, UNDER), (side, 0))
        for o in (-1, 1):
            quad(m, CLEAR, P(u, v0, DECK), P(u, v1, DECK), P(u, v1, DECK + 1.1), P(u, v0, DECK + 1.1), (o, 0))
        bar(m, STEEL, P(u, v0, DECK + 1.1), P(u, v1, DECK + 1.1), .1)
        w = (u0 + 1.2, u0 + 5.4) if west else (u1, u1)
        if west:
            quad(m, STONE, P(u0, v1, STREET), P(u1, v1, STREET), P(u1, v1, UNDER), P(u0, v1, UNDER), (0, -1))
            stairs(m, *w, v1 - 13.5, v1)
        for x0, x1 in ((u0, w[0]), (w[1], u1)):
            if x1 - x0 < .1:
                continue
            for o in (-1, 1):
                quad(m, CLEAR, P(x0, v1, DECK), P(x1, v1, DECK), P(x1, v1, DECK + 1.1), P(x0, v1, DECK + 1.1), (0, o))
            bar(m, STEEL, P(x0, v1, DECK + 1.1), P(x1, v1, DECK + 1.1), .1)
    # The glass walls to the two streets.
    glazed(m, (-7.9, SHED + 2.4), (-7.9, 232), (-1, 0), (.25, .78))
    for wall in EAST_GLASS:
        glazed(m, *wall)


def long_walls(m, detail=True):
    """The sides of the long station: closed at the street, glass at the platforms, panels above, then open."""
    for a, b, out in (((LEFT, 232), (-8.4, NORTH), -1), ((99.3, 232), (101.2, NORTH), 1)):
        at = lambda q, h, d=0: P(a[0] + (b[0] - a[0]) * q + out * d, a[1] + (b[1] - a[1]) * q, h)
        # The holes for the coach road and, in the east, for the door in the north.
        holes = [(*((v - a[1]) / (b[1] - a[1]) for v in hole[:2]), hole[2]) for hole in ([NORTH_DOOR] if out > 0 else []) + [ROAD]]
        free = [0, *[q for hole in holes for q in hole[:2]], 1]
        for q0, q1 in zip(free[::2], free[1::2]):
            quad(m, BRICK, at(q0, -3.2), at(q1, -3.2), at(q1, 3.9), at(q0, 3.9), (out, 0))
        for q0, q1, top in holes:
            if top < 3.9:
                quad(m, BRICK, at(q0, top), at(q1, top), at(q1, 3.9), at(q0, 3.9), (out, 0))
        q0, q1, top = holes[-1]
        for x0, x1, h0 in ((0, q0, 3.9), (q1, 1, 3.9), (q0, q1, top)):
            quad(m, STEEL, at(x0, h0), at(x1, h0), at(x1, DECK), at(x0, DECK), (out, 0))
        for name, h0, h1 in ((GLASS, DECK, 9.4), (STEEL, 9.4, 13.2)):
            quad(m, name, at(0, h0), at(1, h0), at(1, h1), at(0, h1), (out, 0))
            if h0 >= DECK:
                quad(m, CLEAR if name == GLASS else STEEL, at(0, h0, -.15), at(1, h0, -.15), at(1, h1, -.15), at(0, h1, -.15), (-out, 0))
        # The top of the wall, out to the roof line.
        x = LEFT if out < 0 else RIGHT
        quad(m, STEEL, P(x - out * .6, a[1], 13.2), at(0, 13.2), at(1, 13.2), P(x - out * .6, b[1], 13.2), (0, 0, 1))
        if detail:
            n = 57
            for k in range(n + 1):
                bar(m, STEEL, at(k / n, top if q0 < k / n < q1 else 3.9, .05), at(k / n, 13.2, .05), .16)
            for h in (DECK, 9.4, 11.3, 13.2):
                bar(m, STEEL, at(0, h, .05), at(1, h, .05), .22)
            for k in range(0, n, 2):        # doors and shutters at the street
                if any(x0 < (k + 1) / n and k / n < x1 for x0, x1, _ in holes):
                    continue
                quad(m, DARK, at((k + .15) / n, 0, .05), at((k + .85) / n, 0, .05), at((k + .85) / n, 3, .05), at((k + .15) / n, 3, .05), (out, 0))


def lodge(m, detail=True):
    """The blocks on the west side: the grey wing of the hotel from 2011, and low brick buildings."""
    # The wing: walls of dark metal, a steep lower roof with dormers and an almost flat upper one.
    a, b = 63.6, 152.6
    west = lambda v: np.interp(v, (63.6, 65.7, 97.5, 152.6), (-16.9, -17.1, -17.6, -17.9))
    rows = [((lambda v: west(v)), -3.2), ((lambda v: west(v)), 23.3), ((lambda v: west(v) + 2.6), 29), ((lambda v: -9.5), 30.6), ((lambda v: -3.2), 29.6), ((lambda v: -.9), 24), ((lambda v: -.9), 17)]
    for i, ((f, h0), (g, h1)) in enumerate(zip(rows, rows[1:])):
        for c, d, low in ((a, 97.9, h0), (97.9, b, 13.9)) if i == 0 else ((a, b, h0),):     # the ways from the street run below its north half
            quad(m, SLATE, P(f(c), c, low), P(f(d), d, low), P(g(d), d, h1), P(g(c), c, h1), (-(h1 - h0), 0, g(c) - f(c)))
    for v, side in ((a, -1), (b, 1)):
        ends = s.Polygon([(f(v), h) for f, h in rows] + [(-.9, -3.2)])
        for t in s.get_parts(s.constrained_delaunay_triangles(ends)):
            c = [P(u, v, h) for u, h in np.asarray(t.exterior.coords)[:3]]
            m.add(SLATE, [c if np.dot(np.cross(c[1] - c[0], c[2] - c[0]), way(0, side)) > 0 else c[::-1]])
    # The low brick block in front of its north half, and the one that runs on to the entrance.
    low = [(-26.7, 97.9), (-24.2, 119.3), (-21.5, 147.7), (-20.6, 153)]
    for p, q in zip(low, low[1:]):
        L = np.hypot(q[0] - p[0], q[1] - p[1])
        n = max(1, round(L / 4.6))
        doors = WEST_ARCHES if p == low[0] else ()
        o = [pointed((k + .5) * L / n, 1.25, -.1, 4.6) if k in doors and y0 == 1 else pointed((k + .5) * L / n, 1, y0, y1)
             for k in range(n) for y0, y1 in ((1, 4.6), (7, 10.8)) if detail or (k in doors and y0 == 1)]
        f = facade(m, p, q, (-10, 120), -3.2, 14, o, free=[2 * k for k in doors] if detail else [0, 1])
        if detail:
            f.box(STONE, 0, L, 5.6, 5.9, 0, .1, (4,))
            f.box(STONE, 0, L, 13.4, 14.2, 0, .3, (4,))
    flat(m, SLATE, s.Polygon([*low, (-17.5, 153), (-17.4, 97.9)]), 14)
    quad(m, BRICK, P(-26.7, 97.9, -3.2), P(-17.4, 97.9, -3.2), P(-17.4, 97.9, 14), P(-26.7, 97.9, 14), (0, -1))
    quad(m, BRICK, P(-20.6, 153, 12), P(-17.4, 153, 12), P(-17.4, 153, 14), P(-20.6, 153, 14), (0, 1))
    p, q = (-20.6, 153), (-13.1, 204.6)
    L = np.hypot(q[0] - p[0], q[1] - p[1])
    o = [pointed((k + .5) * L / 11, 1.2, y0, y1) for k in range(11) for y0, y1 in ((.6, 4.8), (7, 10.4))] if detail else []
    f = facade(m, p, q, (0, 180), -3.2, 12, o)
    if detail:
        f.box(STONE, 0, L, 5.7, 6, 0, .1, (4,))
        f.box(STONE, 0, L, 11.5, 12.3, 0, .3, (4,))
    flat(m, SLATE, s.Polygon([p, q, (-.6, 204.6), (-.6, 153)]), 12)
    facade(m, q, (-.6, 204.6), (-5, 190), -3.2, 12, [pointed(3.4, 1.1, .6, 4.6), pointed(8.8, 1.1, .6, 4.6)] if detail else [])
    for k in range(5):                      # five glazed ridges on its roof
        v = 160.5 + k * 9.2
        u0 = np.interp(v, (153, 204.6), (-13, -10.5))
        ridge = [P(u, v + 2.3, 16) for u in (u0, -1)]
        for x, o in ((v, -1), (v + 4.6, 1)):
            quad(m, GLASS, P(u0, x, 12), P(-1, x, 12), ridge[1], ridge[0], (0, o, 1))
        for u, o, r in ((u0, -1, ridge[0]), (-1, 1, ridge[1])):
            f = [P(u, v, 12), P(u, v + 4.6, 12), r]
            m.add(GLASS, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), way(o, 0)) > 0 else f[::-1]])
    # The wall that closes the shed above these roofs.
    stops = [-3.3, 95.2, 99.8, 114.2, 119.2, SHED - 5]     # it leaves two ways free up to 5.4 m
    for k, (y0, y1) in enumerate(zip(stops, stops[1:])):
        h = 5.3 if k % 2 else -3.2
        quad(m, BRICK, P(-.4, y0, h), P(-.4, y1, h), P(-.4, y1, 17.3), P(-.4, y0, 17.3), (-1, 0))
    if not detail:
        return
    n = 18
    for k in range(n):
        v0, v1 = a + 2.6 + (b - a - 5.2) * (k + .3) / n, a + 2.6 + (b - a - 5.2) * (k + .7) / n
        for h in (2, 5.6, 9.2, 12.8, 16.4, 20) if k < 7 else (16.4, 20):
            quad(m, GLASS, P(west(v0) - .03, v0, h), P(west(v1) - .03, v1, h), P(west(v1) - .03, v1, h + 1.7), P(west(v0) - .03, v0, h + 1.7), (-1, 0))
        for u, o in ((west(v0) + .3, -1), (-1.4, 1)):
            box(m, SLATE, *sorted((u, u - o * 2.2)), v0 - .15, v1 + .15, 24.2, 27.2, (0,))
            quad(m, GLASS, P(u + o * .03, v0, 24.7), P(u + o * .03, v1, 24.7), P(u + o * .03, v1, 26.7), P(u + o * .03, v0, 26.7), (o, 0))
        quad(m, GLASS, P(-.87, v0, 19.5), P(-.87, v1, 19.5), P(-.87, v1, 21.2), P(-.87, v0, 21.2), (1, 0))
        box(m, SLATE, west(v0) - .25, west(v0), v1 + .5, v1 + 1.2, 6 if k < 7 else 14, 23.3, (0, 3))


def full():
    m = Model(MATERIALS)
    shed_roof(m)
    ribs(m)
    screen(m, 9, -1, 18.3, True)
    screen(m, SHED - .2, 1, 17.6, False)
    shed_walls(m)
    long_roof(m)
    tracks(m)
    halls(m)
    long_walls(m)
    lodge(m)
    return m


def simple():
    m = Model(MATERIALS)
    skin = mirror(SKIN)
    n, edge = len(skin) - 1, len(SKIN) - 5
    for i, ((u0, h0), (u1, h1)) in enumerate(zip(skin, skin[1:])):
        slate = i < edge or i >= n - edge
        a, b, c, d = P(u0, 9, h0), P(u1, 9, h1), P(u1, SHED, h1), P(u0, SHED, h0)
        up = (-(h1 - h0), 0, u1 - u0)
        if slate:
            quad(m, SLATE, a, b, c, d, up)
            continue
        # The glass and its white covers together, as one pale colour.
        quad(m, "roof:far", a, b, c, d, up)
    quad(m, SLATE, P(-.4, 0, 17.3), P(4.6, 0, 18.9), P(4.6, SHED, 18.9), P(-.4, SHED, 17.3), (0, 0, 1))
    quad(m, GLASS, P(-.4, -3, 18.2), P(EAST + 1, -3, 18.2), P(EAST + 1, 9, 18.2), P(-.4, 9, 18.2), (0, 0, 1))
    for v, out, bottom in ((9, -1, 18.2), (SHED, 1, 17.3)):
        shape = s.Polygon(skin + [(skin[-1][0], bottom), (skin[0][0], bottom)])
        for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
            c = [P(u, v, h) for u, h in np.asarray(t.exterior.coords)[:3]]
            for side in (out, -out):
                m.add(GLASS, [c if np.dot(np.cross(c[1] - c[0], c[2] - c[0]), way(0, side)) > 0 else c[::-1]])
    for u, side in ((WEST, 1), (EAST, -1)):
        quad(m, BRICK, P(u, -3, 5), P(u, SHED - 5, 5), P(u, SHED - 5, 18.8), P(u, -3, 18.8), (side, 0))
    for i, (a, b) in enumerate(zip(STREET_WALL, STREET_WALL[1:])):
        n = max(1, round(np.hypot(b[0] - a[0], b[1] - a[1]) / (RIB / 2)))
        at = lambda q, h: P(a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q, h)
        half = 1.4 / np.hypot(b[0] - a[0], b[1] - a[1])
        ends = [0, *[(k + .5) / n + x for j, k in EAST_ARCHES if j == i for x in (-half, half)], 1]
        for k, (q0, q1) in enumerate(zip(ends, ends[1:])):      # two of the arches are open
            h = 3.6 if k % 2 else -3.2
            quad(m, BRICK, at(q0, h), at(q1, h), at(q1, 12.6), at(q0, 12.6), (1, 0))
        quad(m, SLATE, P(74, a[1], 18.9), P(*a, 12.6), P(*b, 12.6), P(74, b[1], 18.9), (.3, 0, 1))
    for k in range(23):
        v = 10 + k * 8.95
        box(m, BRICK, 77.6, 79.3, v - .5, v + .5, 15, 20.9, (0,))
        for y in (v - 2.2, v + 2.2):        # the two rows of windows to Pancras Road
            x = np.interp(y, [b for _, b in STREET_WALL], [a for a, _ in STREET_WALL]) + .15
            for h0, h1 in ((.6, 4.8), (7.5, 10.6)):
                quad(m, GLASS, P(x, y - 1.2, h0), P(x, y + 1.2, h0), P(x, y + 1.2, h1), P(x, y - 1.2, h1), (1, 0))
    for u0, u1 in ((-.6, 4.3), (77, 82.2)):
        box(m, BRICK, u0, u1, SHED - 5, SHED + 2.4, -3.2, 20.8, (0,))
    long_roof(m, False)
    tracks(m, False)
    long_walls(m, False)
    lodge(m, False)
    # The halls, open to the streets, with ramps for the stairs.
    for u0, u1, v0, v1 in HALLS:
        west = u0 < 0
        v0 = v0 - 3 if west else v0
        hall_floor(m, u0, u1, v0, v1)
        quad(m, STONE, P(u0, v1, STREET if west else UNDER), P(u1, v1, STREET if west else UNDER), P(u1, v1, DECK), P(u0, v1, DECK), (0, -1))
        u, side = (u1, -1) if west else (u0, 1)
        for x, y in ((v0, PASSAGE[0]), (PASSAGE[1], v1)):
            quad(m, STONE, P(u, x, STREET), P(u, y, STREET), P(u, y, DECK), P(u, x, DECK), (side, 0))
        quad(m, STEEL, P(u, PASSAGE[0], UNDER), P(u, PASSAGE[1], UNDER), P(u, PASSAGE[1], DECK), P(u, PASSAGE[0], DECK), (side, 0))
        for o in (-1, 1):                   # the rails above
            quad(m, CLEAR, P(u, v0, DECK), P(u, v1, DECK), P(u, v1, DECK + 1.1), P(u, v0, DECK + 1.1), (o, 0))
            x = u0 + 5.4 if west else u0
            quad(m, CLEAR, P(x, v1, DECK), P(u1, v1, DECK), P(u1, v1, DECK + 1.1), P(x, v1, DECK + 1.1), (0, o))
        if west:
            stairs(m, u0 + 1.2, u0 + 5.4, v1 - 13.5, v1, False)
    for a, b, out, doors, free in (((-7.9, SHED + 2.4), (-7.9, 232), (-1, 0), (.25, .78), None), *EAST_GLASS):
        a, b = np.array(a), np.array(b)
        for q0, q1, y0, y1 in panes(doors, free, 16.4):
            p, q = a + (b - a) * q0, a + (b - a) * q1
            for sign in (1, -1):
                quad(m, CLEAR, P(*p, y0), P(*q, y0), P(*q, y1), P(*p, y1), (out[0] * sign, out[1] * sign))
    return m


if __name__ == "__main__":
    here = Path(__file__)
    full().save(here.with_suffix(".glb"))
    simple().save(here.with_name(here.stem + "-far.glb"))
