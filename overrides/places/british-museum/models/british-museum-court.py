"""The Great Court of the British Museum: the glass roof by Foster and Partners, 2000, the round Reading Room by Sydney Smirke, 1857,
and the four fronts round the court. Nobody can walk in it, because all doors are closed.

OSM has the glass roof as 244 triangles with heights. NET below fits their corners to 0.15 m, and the survey, which caught the glass
in some places, gives the height above sea level. The survey also gives the dome. The photos give the windows and the porticos."""

from pathlib import Path

import numpy as np
import shapely as s

from museum import FOOT, GLASS, SHADE, STONE, Place, column

POINT = 530051, 181722
CLEAR, STEEL, COPPER, WHITE, ZINC, PANE = "clear", "steel", "copper", "white", "zinc", "far"
LOOKS = {STONE: (0xCFC7B7, 0, .85), SHADE: (0x8C8374, 0, .9), WHITE: (0xE2DDD0, 0, .8), GLASS: (0x3E484E, .1, .2), CLEAR: (0x1F8577, 0, .1), STEEL: (0x64787A, .1, .6),
         COPPER: (0xA5C8B6, 0, .7), ZINC: (0xAEB3B0, 0, .7), PANE: (0x578F82, 0, .35)}
FLOOR, RIM = 28.2, 47.4                     # the floor, and the edge of the glass all round and at the drum
MIDDLE, DRUM = np.array([-.19, 101.18]), 22.2
COURT = np.array([(-36.64, 49.77), (36.83, 50.16), (36.06, 147.52), (-37.4, 147.12)])
NET = [[21.81, -.73], [-2.63, 4.86], [9.24, -5.77], [-1.2, 1.28], [-3.79, .82], [.06, -.73], [-2.78, 3.8]]
# The dome from its foot to the lantern, as (radius, height).
DOME = [(19.4, 48), (18, 50.15), (16.4, 52.1), (14.6, 53.9), (12.6, 55.6), (10.2, 57.1), (7.3, 58.6)]
AROUND, RINGS = 108, 14                     # the panes round the drum, and from the drum to the edge


def border(angle):
    """How far the edge of the court is from the middle of the drum. The angle counts from north over east."""
    way = np.array([np.sin(angle), np.cos(angle)])
    best = 1e9
    for a, b in zip(COURT, np.roll(COURT, -1, axis=0)):
        side = b - a
        det = way[0] * -side[1] + side[0] * way[1]
        if abs(det) > 1e-9:
            t, q = np.linalg.solve(np.array([way, -side]).T, a - MIDDLE)
            if t > 0 and -1e-6 <= q <= 1 + 1e-6:
                best = min(best, t)
    return best


CORNERS = [np.arctan2(*(p - MIDDLE)) % (2 * np.pi) for p in COURT[[2, 1, 0, 3]]]        # clockwise from the north east


def spots(count):
    """Angles round the court. Most follow the drum evenly, and each corner of the court gets one."""
    marks = np.array([*CORNERS, CORNERS[0] + 2 * np.pi])
    share = np.round((marks - marks[0]) / (2 * np.pi) * count).astype(int)
    return lambda k: float(np.interp(k % count, share, marks) + 2 * np.pi * (k // count))


def surface(angle, t):
    """A point of the glass, t of the way from the drum to the edge."""
    far = border(angle) - .3
    r = DRUM + .1 + (far - DRUM - .1) * t
    lift = t * (1 - t) * sum((a + b * t) * np.cos(k * angle) for k, (a, b) in enumerate(NET))
    return np.array([MIDDLE[0] + r * np.sin(angle), MIDDLE[1] + r * np.cos(angle), RIM + lift])


def net(around, rings):
    """The corners of the panes and the panes. Every second ring is turned by half a pane."""
    turn = spots(around)
    share = np.linspace(0, 1, rings + 1)
    grid = np.array([[surface(turn(k + (i % 2) / 2) if 0 < i < rings else turn(k), t) for k in range(around)] for i, t in enumerate(share)])
    panes = []
    for i in range(rings):
        shift = i % 2 and 0 < i < rings
        after = (i + 1) % 2 and i + 1 < rings
        for k in range(around):
            n = (k + 1) % around
            a, b, c, d = (i, k), (i, n), (i + 1, k), (i + 1, n)
            panes += [(a, d, b), (a, c, d)] if shift and not after else [(a, c, b), (b, c, d)]
    return grid, panes


def lay(m, name, tris):
    """Triangles (u, v, z) that look up."""
    t = np.asarray(tris)[..., [0, 2, 1]] * [1, 1, -1]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    m.add(name, np.where((n[:, 1] < 0)[:, None, None], t[:, ::-1], t))


def glass(m, near=True):
    if not near:
        grid, panes = net(48, 8)
        lay(m, PANE, [[grid[q] for q in p] for p in panes])
        return
    grid, panes = net(AROUND, RINGS)
    lay(m, CLEAR, [[grid[q] for q in p] for p in panes])
    # The map lets 80% of the light through a pane. Three plainer layers below give the roof its real green from the air.
    plain, wide = net(AROUND // 2, RINGS // 2)
    for k in range(3):
        lay(m, CLEAR, [[plain[q] - [0, 0, .15 + .05 * k] for q in p] for p in wide])
    lines = {tuple(sorted(pair)) for p in panes for pair in zip(p, (*p[1:], p[0]))}
    strips = []
    for a, b in sorted(lines):                              # the steel between the panes, seen from above
        p, q = grid[a] + [0, 0, .07], grid[b] + [0, 0, .07]
        side = np.cross(q - p, [0, 0, 1])
        side *= .07 / np.linalg.norm(side)
        strips += [[p - side, p + side, q + side], [p - side, q + side, q - side]]
    lay(m, STEEL, strips)


def ring(radius, count, start=0):
    t = start + np.arange(count) * 2 * np.pi / count
    return np.stack([MIDDLE[0] + radius * np.cos(t), MIDDLE[1] + radius * np.sin(t)], -1)


def reading_room(m, near=True):
    """The drum in its white stone of 2000, the copper dome and the lantern on it."""
    sides = 60 if near else 20
    if near:
        half = np.radians(5)
        corners = [MIDDLE + DRUM * np.array([np.sin(t), np.cos(t)]) for k in range(20) for t in (k * np.pi / 10 - half, k * np.pi / 10 + half)]
        for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
            w = m.front(b, a, MIDDLE)
            if k % 2:
                w.relief(WHITE, s.box(0, FLOOR - .2, w.length, 46.7), 0, 0, "none")
                continue
            c = w.length / 2
            hole = s.box(c - 1.6, 36.2, c + 1.6, 42.4)
            w.relief(WHITE, s.box(0, FLOOR - .2, w.length, 46.7).difference(hole), 0, 0, "none")
            w.reveal(WHITE, hole, -.8)
            lights = s.union_all([w.opening(c + q * .78, .66, 36.35, 41.9, True, 6) for q in (-1, 1)])
            w.relief(WHITE, hole.difference(lights), -.8, -.8, "none")
            w.relief(GLASS, lights, -.8, -.8, "none")
            for z in (37.8, 39.6):
                w.relief(WHITE, s.box(c - 1.44, z, c + 1.44, z + .07).intersection(lights), -.8, -.76, "none")
        m.lathe(STEEL, *MIDDLE, [(DRUM + .02, 46.6), (DRUM + .3, 46.65), (DRUM + .3, 47.2), (DRUM + .1, 47.3)], sides)
        steps(m)
    m.lathe(STEEL, *MIDDLE, [(DRUM + .1, RIM), (DRUM + .1, 47.85), (19.4, DOME[0][1])], sides)
    m.lathe(COPPER, *MIDDLE, DOME if near else DOME[::2], sides)
    if near:
        for k in range(20):                                 # the ribs of the dome
            t = (k + .5) * np.pi / 10
            way = np.array([np.sin(t), np.cos(t)])
            for (r, z), (q, y) in zip(DOME[::2], DOME[2::2]):
                m.bar(COPPER, (*(MIDDLE + way * (r - .02)), z), (*(MIDDLE + way * (q - .02)), y), .16)
            m.bar(STEEL, (*(MIDDLE + way * 7.3), 60.35), (*(MIDDLE + way * 1), 62.35), .16)
            m.bar(WHITE, (*(MIDDLE + way * 7.05), 58.7), (*(MIDDLE + way * 7.05), 60.2), .2)
    m.lathe(GLASS, *MIDDLE, [(7, 58.6), (7, 60.2)], sides // 2)
    m.lathe(STEEL, *MIDDLE, [(7.3, 58.6), (7.4, 58.9), (7, 58.95)], sides // 2)
    m.lathe(ZINC, *MIDDLE, [(7, 60.1), (7.5, 60.2), (7.5, 60.4), (6.6, 60.55), (1, 62.3), (1, 62.5), (0, 62.6)], sides // 2)


def steps(m):
    """The two stairs that climb round the drum to the terrace on its north side. The wall outside them is an ellipse."""
    marks = np.radians(np.arange(0, 129, 8))
    high = np.interp(np.degrees(marks), [0, 48, 72, 84, 128], [36.4, 36.4, 33, 32.4, FLOOR])
    wide = np.interp(np.degrees(marks), [0, 40, 128], [9.5, 6.5, 3.6])
    for q in (-1, 1):
        at = lambda k, r: MIDDLE + r * np.array([q * np.sin(marks[k]), np.cos(marks[k])])
        for k in range(len(marks) - 1):
            a, b, c, d = at(k, DRUM - .1), at(k + 1, DRUM - .1), at(k + 1, DRUM + wide[k + 1]), at(k, DRUM + wide[k])
            x, y = high[k], high[k + 1]
            m.face(WHITE, [(*a, x), (*b, y), (*c, y), (*d, x)], (0, 0, 1))
            out = (c + d) / 2 - MIDDLE
            m.face(WHITE, [(*d, FLOOR - .1), (*c, FLOOR - .1), (*c, y + 1.1), (*d, x + 1.1)], (*out, 0))
            m.face(WHITE, [(*d, x), (*c, y), (*c, y + 1.1), (*d, x + 1.1)], (*-out, 0))


def front(m, a, b, left, right, deep, lights):
    """One side of the court, from a to b, with a portico between left and right that stands out by deep."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = m.front(a, b, 2 * (a + b) / 2 - MIDDLE)
    length, sill, top = w.length, 31.2, 45.7
    holes = [s.box(q - .7, sill, q + .7, 34.4) for q in lights]
    span = (right - left - 5.2) / 5
    places = [left + 2.6 + span * k for k in range(1, 5)]
    middle = (left + right) / 2
    doors = [middle + span * k for k in (-1, 0, 1)]
    holes += [s.box(q - .95, FLOOR if q == middle else 31.2, q + .95, 34) for q in doors]
    w.relief(STONE, s.box(0, FLOOR - .2, length, top).difference(s.union_all(holes)), 0, 0, "none")
    for hole in holes:
        w.reveal(STONE, hole, -.3)
        w.relief(GLASS, hole, -.3, -.3, "none")
    for x, y in ((0, left), (right, length)):
        w.sweep(STONE, [(0, 44.3), (.15, 44.4), (.15, 44.7), (.8, 44.9), (.8, 45.3), (0, 45.5)], x, y, False)
        w.box(STONE, x, y, 42.2, 42.5, 0, .14, (4,))
        w.box(STONE, x, y, 30.6, 30.9, 0, .1, (4,))
        w.box(STONE, x, y, FLOOR, 29, 0, .12, (4,))
    for q in lights:
        w.box(STONE, q - 1.1, q + 1.1, 34.75, 35, 0, .3, (4,))
    # The portico: two broad piers, four columns between them, the beam on top and the pediment.
    for x, y in ((left, left + 2.6), (right - 2.6, right)):
        w.box(STONE, x, y, FLOOR, 40.7, 0, deep, (0, 1, 4))
        w.box(STONE, x - .15, y + .15, 40.2, 40.7, 0, deep + .15, (4,))
        w.box(STONE, x - .15, y + .15, FLOOR, 28.9, 0, deep + .15, (0, 4))
    w.box(STONE, left, right, 40.7, 43.1, 0, deep, (1, 4))
    w.box(STONE, left - .06, right + .06, 41.6, 41.8, 0, deep + .1, (4,))
    w.box(STONE, left - .7, right + .7, 43.1, 43.55, 0, deep + .7, (4,))
    tri = s.Polygon([(left - .7, 43.55), (right + .7, 43.55), (middle, 46.7)])
    inner = tri.buffer(-.55, join_style="mitre")
    w.relief(STONE, tri.difference(inner), 0, deep + .7)
    w.relief(SHADE, inner, deep, deep, "none")
    along, out = np.array([w.along, w.out])
    look = "v" if abs(out[1]) > .7 else "u"
    for q in places:
        u, v = w.a + along * q + out * (deep - .85)
        column(m, u, v, look, FLOOR, 40.7, .56, False)


def order(corners):
    """Which corner of the smaller court belongs to each corner."""
    small = np.asarray(s.Polygon(corners).buffer(-.45, join_style="mitre").exterior.coords)
    return [int(np.argmin(np.linalg.norm(small - p, axis=1))) for p in corners]


def fronts(m):
    # The walls stand inside those of the ranges around them, so that no two faces lie in one plane.
    sw, se, ne, nw = np.asarray(s.Polygon(COURT).buffer(-.45, join_style="mitre").exterior.coords)[order(COURT)]
    m.flat(WHITE, s.Polygon(COURT), FLOOR)
    row = lambda x, y, n: list(np.linspace(x, y, n))
    front(m, sw, se, 23.95, 48.6, 6.6, row(3.5, 20.5, 4) + row(52, 70, 4))
    front(m, nw, ne, 20.2, 52.3, 3, row(3, 17, 3) + row(55.5, 70.5, 4))
    front(m, sw, nw, 40.1, 62.8, 4.4, row(4, 36, 7) + row(67, 93.5, 6))
    front(m, se, ne, 39.8, 62.8, 4.6, row(4, 36, 7) + row(67, 93.5, 6))


def build(near):
    m = Place(LOOKS)
    m.sides(STEEL, s.Polygon(COURT).buffer(-.12, join_style="mitre"), FOOT, 47.25)
    edge = s.Polygon(COURT).buffer(-.12, join_style="mitre")
    m.flat(STEEL, edge.difference(s.Polygon(COURT).buffer(-.5, join_style="mitre")), 47.25)
    glass(m, near)
    reading_room(m, near)
    if near:
        fronts(m)
    return m


here = Path(__file__).with_suffix("")
build(True).finish(f"{here}.glb", POINT)
build(False).finish(f"{here}-far.glb", POINT)
